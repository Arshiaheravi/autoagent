#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Session helper functions extracted from run.py.

Pure/semi-pure functions for prompt building, quality scoring,
frontend detection, test gates, and template syncing.
"""
import json
import re
import subprocess
from datetime import date, datetime, timedelta
from pathlib import Path

from registry import ProjectContext
from orchestrator import parse_agent_hint
from constraint_checker import (
    extract_constraints, extract_all_constraints,
    classify_constraint, check_file_constraints,
)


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


# ── Build prompt ──────────────────────────────────────────────
def build_prompt(ctx: ProjectContext, session_type: str) -> str:
    def tail(path, chars=1500):
        if not path.exists(): return ""
        return path.read_text(encoding="utf-8", errors="replace")[-chars:]

    base = ctx.prompt_file.read_text(encoding="utf-8") if ctx.prompt_file.exists() else ""
    project = ctx.project_file.read_text(encoding="utf-8") if ctx.project_file.exists() else ""

    skills_list = ", ".join(p.name for p in ctx.all_skills())

    # Quality score summary from sessions.json
    quality_summary = ""
    if ctx.sessions_file.exists():
        try:
            all_sessions = json.loads(ctx.sessions_file.read_text(encoding="utf-8"))
            scored = [s for s in all_sessions if s.get("quality", {}).get("score") is not None]
            if scored:
                last5 = scored[-5:]
                avg = round(sum(s["quality"]["score"] for s in last5) / len(last5))
                quality_summary = f"\n\n## QUALITY SCORES (last {len(last5)} sessions)\nAverage quality score: {avg}/100"
        except Exception:
            pass

    memory = (
        f"\n\n## RECENT SESSIONS\n{tail(ctx.memory_dir / 'activity_log.md', 800)}"
        f"\n\n## BACKLOG\n{tail(ctx.memory_dir / 'backlog.md', 1200)}"
        f"\n\n## KNOWLEDGE\n{tail(ctx.memory_dir / 'knowledge.md', 1500)}"
        f"{quality_summary}"
    )

    # Load project-specific prompt overlay if it exists
    overlay_file = ctx.project_home / "PROMPT_OVERLAY.md"
    overlay = overlay_file.read_text(encoding="utf-8") if overlay_file.exists() else ""

    if session_type == "work":
        skills_note = f"\nAVAILABLE SKILLS: {skills_list}\nRead relevant skill files before starting your task." if skills_list else ""
        return project + "\n\n" + base + "\n\n" + overlay + skills_note + memory

    meta_file = ctx.meta_dir / "PROMPT.md"
    brain_file = ctx.meta_dir / "BRAIN_PROMPT.md"

    if session_type == "meta":
        meta_prompt = meta_file.read_text(encoding="utf-8") if meta_file.exists() else ""
        return meta_prompt + memory

    if session_type in ("brain", "deep"):
        brain_prompt = brain_file.read_text(encoding="utf-8") if brain_file.exists() else ""
        meta_prompt = meta_file.read_text(encoding="utf-8") if meta_file.exists() else ""
        if session_type == "deep":
            return brain_prompt + "\n\n" + meta_prompt + memory
        return brain_prompt + memory

    return base + memory


# ── Agent detection ───────────────────────────────────────────
def _detect_agent(ctx: ProjectContext, session_type: str) -> str | None:
    """Detect which agent should run this session from backlog hints or current_task."""
    if session_type != "work":
        return None  # meta/brain/deep don't use agent scoping

    # Check current_task first — if it has AGENT: X, use that
    ct = ctx.memory_dir / "current_task.md"
    if ct.exists():
        content = ct.read_text(encoding="utf-8")
        m = re.search(r'AGENT:\s*(\S+)', content)
        if m and m.group(1).lower() not in ("(none)", "none"):
            return m.group(1)

    # Check top backlog task for [agent: X] hint
    bl = ctx.memory_dir / "backlog.md"
    if bl.exists():
        for line in bl.read_text(encoding="utf-8").splitlines():
            hint = parse_agent_hint(line)
            if hint:
                # Verify agent exists
                agent_file = ctx.agents_dir / f"{hint}.md"
                if agent_file.exists():
                    return hint
                break  # first task hint found but agent doesn't exist — skip

    return None


# ── Frontend change detection ─────────────────────────────────
_FRONTEND_EXTENSIONS = {".html", ".js", ".css"}


def detect_frontend_changes(events_file: Path) -> bool:
    """Scan emitted events for tool_use actions targeting .html/.js/.css files.

    Returns True if any frontend file was written or edited during the session.
    """
    if not events_file or not events_file.exists():
        return False
    try:
        content = events_file.read_text(encoding="utf-8").strip()
    except Exception:
        return False
    if not content:
        return False
    for line in content.split("\n"):
        if not line.strip():
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") != "tool_use":
            continue
        action = ev.get("action", "")
        if action not in ("writing", "editing"):
            continue
        target = ev.get("target", "")
        if any(target.endswith(ext) for ext in _FRONTEND_EXTENSIONS):
            return True
    return False


# ── Screenshot capture ────────────────────────────────────────
def capture_screenshot(ctx: ProjectContext, session_num: int,
                       url: str | None = None) -> str | None:
    """Capture a screenshot of the project's frontend using playwright.

    Returns the screenshot path relative to project_home, or None if
    playwright is not available or the capture fails.
    """
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return None

    screenshots_dir = ctx.project_home / "screenshots"
    screenshots_dir.mkdir(exist_ok=True)
    filename = f"session_{session_num}.png"
    filepath = screenshots_dir / filename

    # Default to localhost:8080 (dashboard server) if no URL specified
    target_url = url or "http://127.0.0.1:8080"

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto(target_url, timeout=10000)
            page.screenshot(path=str(filepath))
            browser.close()
        return f"screenshots/{filename}"
    except Exception:
        return None


# ── Pre-push test gate ────────────────────────────────────────
def _extract_test_command(ctx: ProjectContext) -> str | None:
    """Parse the test command from PROJECT.md (code block under ### Test Command)."""
    if not ctx.project_file.exists():
        return None
    content = ctx.project_file.read_text(encoding="utf-8")
    m = re.search(r'###\s*Test Command\s*\n```[^\n]*\n(.+?)\n```', content, re.DOTALL)
    if not m:
        return None
    return m.group(1).strip()


def _pre_push_gate(ctx: ProjectContext, session_num: int = 0) -> bool:
    """Run the project's test suite. Return True if all tests pass, False if any fail."""
    test_cmd = _extract_test_command(ctx)
    if not test_cmd:
        return True  # no test command configured — pass by default
    try:
        result = subprocess.run(
            test_cmd, shell=True, cwd=str(ctx.project_root),
            capture_output=True, text=True, timeout=300,
        )
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        return False
    except Exception:
        return True  # gate shouldn't block on unexpected errors


# ── Constraint gate ───────────────────────────────────────────
def _constraint_gate(ctx: ProjectContext) -> list[dict]:
    """Extract NEVER/ALWAYS/MUST constraints from project .md files and check
    changed files against file-pattern constraints.

    Returns list of violation dicts (empty = pass).
    """
    # Collect constraints from prompt files
    all_rules = []
    for md_file in [ctx.prompt_file, ctx.project_file]:
        if md_file and md_file.exists():
            all_rules.extend(extract_constraints(md_file))

    # Also scan skills/ and meta/ directories
    skills_dir = ctx.project_home / "skills"
    if skills_dir.exists():
        all_rules.extend(extract_all_constraints(skills_dir))

    if not all_rules:
        return []

    # Classify each rule to find file-pattern constraints
    classified = [classify_constraint(r) for r in all_rules]
    file_rules = [r for r in classified if r.get("type") == "file_pattern"]

    if not file_rules:
        return []

    # Get changed files from git
    try:
        result = subprocess.run(
            ["git", "diff", "--name-only", "HEAD"],
            cwd=str(ctx.project_root), capture_output=True, text=True, timeout=30,
        )
        changed = [f.strip() for f in result.stdout.splitlines() if f.strip()]
    except Exception:
        return []  # can't determine changed files — don't block

    return check_file_constraints(file_rules, changed)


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
    # PreToolUse: block edits to gitignored files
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

    # PreToolUse: block dangerous bash commands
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

    # PostToolUse: syntax-check .py files after Write/Edit
    syntax_check = (
        "python3 -c \""
        "import sys, json, py_compile; "
        "d = json.load(sys.stdin); "
        "p = d.get('tool_input', {}).get('file_path', ''); "
        "py_compile.compile(p, doraise=True) if p.endswith('.py') else None"
        "\""
    )

    # PostToolUse: auto-run relevant test file after .py edits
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
    # Merge with existing settings if present
    existing = {}
    if settings_file.exists():
        try:
            existing = json.loads(settings_file.read_text(encoding="utf-8"))
        except Exception:
            pass
    existing["hooks"] = config["hooks"]
    settings_file.write_text(json.dumps(existing, indent=2), encoding="utf-8")


# ── Template syncing ──────────────────────────────────────────
def _sync_templates(ctx: ProjectContext):
    """Copy shared templates into project_home so the .autoagent symlink exposes them.
    Project-specific files always take precedence (are not overwritten)."""
    import shutil as _sh
    templates = ctx.agency_home / "templates"

    # PROMPT.md → project_home/PROMPT.md (only if no project-specific override)
    for fname in ["PROMPT.md"]:
        src = templates / fname
        dst = ctx.project_home / fname
        if src.exists() and not dst.exists():
            _sh.copy2(src, dst)

    # meta/ directory
    meta_src = templates / "meta"
    meta_dst = ctx.project_home / "meta"
    if meta_src.exists():
        meta_dst.mkdir(exist_ok=True)
        for f in meta_src.glob("*.md"):
            dst = meta_dst / f.name
            if not dst.exists():
                _sh.copy2(f, dst)

    # Merge skills: shared → project_home/skills/ (don't overwrite domain skills)
    shared_skills = ctx.agency_home / "skills"
    project_skills = ctx.project_home / "skills"
    project_skills.mkdir(exist_ok=True)
    if shared_skills.exists():
        for f in shared_skills.glob("*.md"):
            dst = project_skills / f.name
            if not dst.exists():
                _sh.copy2(f, dst)
