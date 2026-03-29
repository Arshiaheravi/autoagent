#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Session analytics, cost tracking, hooks config, and session logging.

Extracted from session_helpers.py to keep each module under 300 lines.
Pure functions where possible: Path → dict/list/float.
"""
import json
import re
import subprocess
from datetime import date, datetime, timedelta
from pathlib import Path

from registry import ProjectContext


# ── Cost summaries ───────────────────────────────────────────
def lifetime_cost_summary(budget_file: Path) -> float:
    """Sum all date entries in daily_budget.json. Returns 0.0 if file missing."""
    if not budget_file.exists():
        return 0.0
    try:
        data = json.loads(budget_file.read_text(encoding="utf-8"))
    except Exception:
        return 0.0
    return sum(v for v in data.values() if isinstance(v, (int, float)))


def weekly_cost_summary(budget_file: Path) -> float:
    """Sum entries from the last 7 days in daily_budget.json. Returns 0.0 if file missing."""
    if not budget_file.exists():
        return 0.0
    try:
        data = json.loads(budget_file.read_text(encoding="utf-8"))
    except Exception:
        return 0.0
    cutoff = date.today() - timedelta(days=7)
    total = 0.0
    for k, v in data.items():
        if not isinstance(v, (int, float)):
            continue
        try:
            d = date.fromisoformat(k)
        except ValueError:
            continue
        if d > cutoff:
            total += v
    return total


# ── Session analytics ────────────────────────────────────────
def parse_session_analytics(sessions_file: Path) -> dict:
    """Parse sessions.json and return structured analytics.

    Returns dict with:
      total_sessions, tests_added, test_count_latest,
      type_counts, avg_quality, recent (last 5 newest-first)
    """
    empty = {
        "total_sessions": 0, "tests_added": 0, "test_count_latest": 0,
        "type_counts": {}, "avg_quality": 0, "recent": [],
    }
    if not sessions_file.exists():
        return empty
    try:
        sessions = json.loads(sessions_file.read_text(encoding="utf-8"))
    except Exception:
        return empty
    if not sessions:
        return empty

    total = len(sessions)
    type_counts = {}
    tests_added = 0
    test_count_latest = 0
    quality_scores = []

    for s in sessions:
        stype = s.get("type", "work")
        type_counts[stype] = type_counts.get(stype, 0) + 1

        tests = s.get("tests", {})
        before = tests.get("before", 0) or 0
        after = tests.get("after", 0) or 0
        if after > before:
            tests_added += after - before
        if after > 0:
            test_count_latest = after

        q = s.get("quality", {})
        if isinstance(q, dict) and q.get("score") is not None:
            quality_scores.append(q["score"])

    avg_quality = round(sum(quality_scores) / len(quality_scores)) if quality_scores else 0

    recent = []
    for s in reversed(sessions[-5:]):
        recent.append({
            "session": s.get("session", 0),
            "type": s.get("type", "work"),
            "summary": s.get("summary", ""),
        })

    return {
        "total_sessions": total,
        "tests_added": tests_added,
        "test_count_latest": test_count_latest,
        "type_counts": type_counts,
        "avg_quality": avg_quality,
        "recent": recent,
    }


# ── Session filtering ────────────────────────────────────────
def filter_sessions(
    sessions_file: Path,
    session_type: str | None = None,
    last_n: int | None = None,
    search: str | None = None,
) -> list[dict]:
    """Filter sessions from sessions.json by type, recency, and/or search term.

    Filters are applied in order: type → search → last_n.
    Returns list of matching session dicts (oldest-first within the result).
    """
    if not sessions_file.exists():
        return []
    try:
        sessions = json.loads(sessions_file.read_text(encoding="utf-8"))
    except Exception:
        return []
    if not sessions:
        return []

    result = list(sessions)

    if session_type:
        result = [s for s in result if s.get("type") == session_type]

    if search:
        term = search.lower()
        result = [s for s in result if term in s.get("summary", "").lower()]

    if last_n is not None and last_n > 0:
        result = result[-last_n:]

    return result


# ── Infrastructure-level session logging ─────────────────────
def _extract_test_command(ctx: ProjectContext) -> str | None:
    """Parse the test command from PROJECT.md (code block under ### Test Command)."""
    if not ctx.project_file.exists():
        return None
    content = ctx.project_file.read_text(encoding="utf-8")
    m = re.search(r'###\s*Test Command\s*\n```[^\n]*\n(.+?)\n```', content, re.DOTALL)
    if not m:
        return None
    return m.group(1).strip()


def log_session_entry(ctx: ProjectContext, session_num: int,
                      session_type: str, success: bool):
    """Append a session entry to sessions.json from infrastructure data.

    Runs AFTER the Claude process finishes. Checks if the agent already
    logged this session (by session number). If not, builds a minimal
    entry from git log and test results so no session is ever lost.
    """
    sessions = []
    if ctx.sessions_file.exists():
        try:
            sessions = json.loads(ctx.sessions_file.read_text(encoding="utf-8"))
        except Exception:
            sessions = []

    # Skip if agent already logged this session
    if any(s.get("session") == session_num for s in sessions):
        return

    # Extract summary from latest git commit (if agent committed)
    summary = ""
    files_changed = []
    try:
        result = subprocess.run(
            ["git", "log", "-1", "--format=%s"],
            cwd=str(ctx.project_root), capture_output=True, text=True, timeout=10,
        )
        if result.returncode == 0:
            summary = result.stdout.strip()
            # Strip "agent: " prefix for cleaner summary
            if summary.lower().startswith("agent: "):
                summary = summary[7:]
    except Exception:
        pass

    try:
        result = subprocess.run(
            ["git", "diff", "--name-only", "HEAD~1", "HEAD"],
            cwd=str(ctx.project_root), capture_output=True, text=True, timeout=10,
        )
        if result.returncode == 0:
            files_changed = [f for f in result.stdout.strip().splitlines() if f]
    except Exception:
        pass

    # Count tests via test command
    test_count = 0
    test_status = "skip"
    test_cmd = _extract_test_command(ctx)
    if test_cmd and session_type == "work":
        try:
            result = subprocess.run(
                test_cmd, shell=True, cwd=str(ctx.project_root),
                capture_output=True, text=True, timeout=300,
            )
            test_status = "pass" if result.returncode == 0 else "fail"
            # Try to extract test count from pytest output
            m = re.search(r'(\d+) passed', result.stdout)
            if m:
                test_count = int(m.group(1))
        except Exception:
            test_status = "skip"

    # Determine if this was a ghost (success=False but commit exists)
    is_ghost = not success and summary != ""

    entry = {
        "session": session_num,
        "date": date.today().isoformat(),
        "time": datetime.now().strftime("%H:%M"),
        "type": session_type,
        "summary": summary or f"Session #{session_num} ({session_type})"
                              + (" — crashed before logging" if not success else ""),
        "files": files_changed,
        "tests": {
            "before": 0,
            "after": test_count,
            "status": test_status,
        },
        "frontend": {
            "status": "skip",
            "checks": 0,
            "failures": 0,
            "notes": "Logged by infrastructure (agent did not log)",
        },
    }
    if is_ghost:
        entry["notes"] = "GHOST — agent committed but crashed before logging"

    sessions.append(entry)
    ctx.sessions_file.write_text(
        json.dumps(sessions, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"  [AutoAgent] Session #{session_num} logged to sessions.json (infrastructure fallback)")


# ── Quality score ─────────────────────────────────────────────
def compute_quality_score(
    tasks_completed: int, tests_added: int, tests_broken: int, retries: int
) -> int:
    """Compute a 0-100 quality score for a session.

    Formula:
      task_pts  = 40 if tasks_completed >= 1 else 0
      test_pts  = min(tests_added * 12, 60)          # up to 60 for 5+ tests
      broken_penalty = tests_broken * 20             # -20 per broken test
      retry_penalty  = retries * 5                   # -5 per retry
      score = clamp(task_pts + test_pts - broken_penalty - retry_penalty, 0, 100)
    """
    task_pts = 40 if tasks_completed >= 1 else 0
    test_pts = min(tests_added * 12, 60)
    penalty = tests_broken * 20 + retries * 5
    return max(0, min(100, task_pts + test_pts - penalty))


# ── Session type ──────────────────────────────────────────────
def get_session_type(session_num: int) -> str:
    if session_num % 20 == 0: return "deep"
    if session_num % 10 == 0: return "brain"
    if session_num % 5  == 0: return "meta"
    return "work"


# ── Hooks config generation ───────────────────────────────────
def generate_hooks_config(ctx: ProjectContext) -> dict:
    """Generate Claude Code hooks configuration for automated quality enforcement.

    Returns a dict suitable for writing to .claude/settings.local.json.
    Hooks:
      - PreToolUse (Write|Edit): Block edits to .gitignored paths
      - PreToolUse (Bash): Block dangerous commands (rm -rf, force push, drop table)
      - PostToolUse (Write|Edit): Python syntax check on .py files
      - PostToolUse (Write|Edit): Auto-run relevant pytest after .py file edits
    """
    gitignore_check = (
        "python3 -c \""
        "import sys, json, subprocess; "
        "d = json.load(sys.stdin); "
        "p = d.get('tool_input', {}).get('file_path', ''); "
        "r = subprocess.run(['git', 'check-ignore', '-q', p], capture_output=True) "
        "if p else None; "
        "sys.exit(1) if r and r.returncode == 0 else sys.exit(0)"
        "\""
    )
    dangerous_cmd_check = (
        "python3 -c \""
        "import sys, json, re; "
        "d = json.load(sys.stdin); "
        "c = d.get('tool_input', {}).get('command', ''); "
        "patterns = [r'rm\\s+-rf\\s+/', r'git\\s+push\\s+.*--force', "
        "r'git\\s+reset\\s+--hard', r'DROP\\s+TABLE', r'DROP\\s+DATABASE']; "
        "blocked = any(re.search(p, c, re.IGNORECASE) for p in patterns); "
        "sys.exit(2) if blocked else sys.exit(0)"
        "\""
    )
    syntax_check = (
        "python3 -c \""
        "import sys, json, py_compile; "
        "d = json.load(sys.stdin); "
        "p = d.get('tool_input', {}).get('file_path', ''); "
        "py_compile.compile(p, doraise=True) if p.endswith('.py') else None"
        "\""
    )
    auto_test = (
        "python3 -c \""
        "import sys, json, subprocess, os; "
        "d = json.load(sys.stdin); "
        "p = d.get('tool_input', {}).get('file_path', ''); "
        "exit() if not p.endswith('.py') else None; "
        "d2 = os.path.dirname(p); bn = os.path.basename(p); "
        "tf = os.path.join(d2, 'test_' + bn) if not bn.startswith('test_') else p; "
        "subprocess.run(['python3', '-m', 'pytest', tf, '-x', '-q'], "
        "capture_output=True) if os.path.exists(tf) else None"
        "\""
    )

    return {
        "hooks": {
            "PreToolUse": [
                {
                    "matcher": "Write|Edit",
                    "hooks": [
                        {"type": "command", "command": gitignore_check}
                    ],
                },
                {
                    "matcher": "Bash",
                    "hooks": [
                        {"type": "command", "command": dangerous_cmd_check}
                    ],
                },
            ],
            "PostToolUse": [
                {
                    "matcher": "Write|Edit",
                    "hooks": [
                        {"type": "command", "command": syntax_check},
                        {"type": "command", "command": auto_test},
                    ],
                }
            ],
        }
    }


def write_hooks_config(ctx: ProjectContext):
    """Write hooks config to .claude/settings.local.json in the project root."""
    config = generate_hooks_config(ctx)
    claude_dir = ctx.project_root / ".claude"
    claude_dir.mkdir(exist_ok=True)
    settings_file = claude_dir / "settings.local.json"
    existing = {}
    if settings_file.exists():
        try:
            existing = json.loads(settings_file.read_text(encoding="utf-8"))
        except Exception:
            pass
    existing["hooks"] = config["hooks"]
    settings_file.write_text(json.dumps(existing, indent=2), encoding="utf-8")
