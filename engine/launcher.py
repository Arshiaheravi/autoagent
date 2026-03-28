"""
Self-healing session launcher — wraps run_session with retry logic.

When a WORK session fails (tests red, constraint violation, crash),
the launcher runs a short repair session to diagnose and fix, then retries.

Pure functions: build_repair_prompt (str in, str out).
Orchestrator: launch_with_retry (injectable run_fn for testing).
"""
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from registry import ProjectContext

_MAX_FAILURE_CHARS = 3000


def _find_claude() -> str:
    found = shutil.which("claude")
    if found:
        return found
    if sys.platform == "win32":
        npm_bin = os.path.join(os.environ.get("APPDATA", ""), "npm")
        win_path = os.path.join(npm_bin, "claude.cmd")
        if os.path.exists(win_path):
            return win_path
    return "claude"


def build_repair_prompt(failure_reason: str, session_num: int,
                        project_name: str) -> str:
    """Build a focused prompt for Claude to diagnose and fix a session failure.

    Pure function: strings in, string out. No I/O.
    """
    # Truncate long failure reasons to prevent prompt bloat
    truncated = failure_reason[:_MAX_FAILURE_CHARS]

    return f"""You are fixing a failed session for project '{project_name}'.

## What happened
Session #{session_num} failed with this error:
{truncated}

## Your task
1. Read .autoagent/memory/current_task.md to understand what was being worked on
2. Run `git diff` to see what changes were made
3. Run the test command from .autoagent/PROJECT.md to see which tests fail
4. Fix the failing tests or constraint violations with minimal changes
5. Do NOT start new work — only fix what broke
6. Run tests again to verify they pass
7. If tests pass, commit the fix with prefix "agent: fix — <what you fixed>"

## Rules
- Fix ONLY what caused the failure — nothing else
- Do not refactor, clean up, or improve surrounding code
- If you cannot identify the root cause after 2 attempts, write BLOCKED to .autoagent/memory/current_task.md and stop
"""


def run_repair_session(ctx: ProjectContext, failure_reason: str,
                       session_num: int) -> bool:
    """Run a short Claude session to fix the failure.

    Returns True if the repair session completed successfully (exit 0).
    """
    claude = _find_claude()
    prompt = build_repair_prompt(failure_reason, session_num, ctx.name)

    try:
        result = subprocess.run(
            [claude, "-p", prompt,
             "--output-format", "stream-json",
             "--dangerously-skip-permissions",
             "--max-turns", "20"],
            cwd=str(ctx.project_root),
            capture_output=True, text=True,
            encoding="utf-8", errors="replace",
            timeout=600,
        )
        return result.returncode == 0
    except (subprocess.TimeoutExpired, Exception):
        return False


def _log_heal(ctx: ProjectContext, session_num: int, attempt: int,
              failure_reason: str, repaired: bool):
    """Append a heal attempt to memory/self_heal_log.md."""
    heal_log = ctx.memory_dir / "self_heal_log.md"
    status = "REPAIRED" if repaired else "FAILED"
    entry = (
        f"\n## {datetime.now().strftime('%Y-%m-%d %H:%M')} — "
        f"Session #{session_num} — Attempt {attempt} — {status}\n"
        f"Failure: {failure_reason[:500]}\n"
    )
    existing = ""
    if heal_log.exists():
        existing = heal_log.read_text(encoding="utf-8")
    heal_log.write_text(existing + entry, encoding="utf-8")


def launch_with_retry(ctx: ProjectContext, session_type: str,
                      session_num: int, run_fn=None,
                      max_retries: int = 2) -> bool:
    """Run a session with automatic retry on failure.

    Args:
        ctx: Project context.
        session_type: work, meta, brain, deep.
        session_num: Current session number.
        run_fn: Callable(ctx, session_type, session_num) -> bool.
                Defaults to run.run_session if not provided.
        max_retries: Max repair attempts for failed work sessions.

    Returns:
        True if the session (or a retry) succeeded.
    """
    if run_fn is None:
        from run import run_session
        run_fn = run_session

    # First attempt
    success = run_fn(ctx, session_type, session_num)
    if success:
        return True

    # Only retry work sessions — meta/brain/deep don't produce fixable failures
    if session_type != "work":
        return False

    # Retry loop
    for attempt in range(1, max_retries + 1):
        failure_reason = (
            f"Session #{session_num} ({session_type}) failed. "
            f"Likely cause: tests red or constraint violation after code changes."
        )

        print(f"  [Launcher] Session failed — running repair attempt {attempt}/{max_retries}...")

        repaired = run_repair_session(ctx, failure_reason, session_num)
        _log_heal(ctx, session_num, attempt, failure_reason, repaired)

        # Re-run the original session function to check if the fix worked
        success = run_fn(ctx, session_type, session_num)
        if success:
            print(f"  [Launcher] Repair attempt {attempt} succeeded.")
            return True

    print(f"  [Launcher] Max retries ({max_retries}) reached for session #{session_num}.")
    return False
