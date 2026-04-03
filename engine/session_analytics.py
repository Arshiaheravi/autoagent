#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Session analytics, cost tracking, hooks config, and session logging."""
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

    # Task impact score — derive from available infrastructure data
    prev_tc = next((s.get("tests", {}).get("after", 0) or 0
                     for s in reversed(sessions)
                     if (s.get("tests", {}).get("after", 0) or 0) > 0), 0)
    entry["impact_score"] = compute_task_impact_score(
        tests_added=max(test_count - prev_tc, 0) if test_count else 0,
        quality_delta=0, commit_produced=summary != "",
        regressions=1 if test_status == "fail" else 0,
    )

    sessions.append(entry)
    ctx.sessions_file.write_text(
        json.dumps(sessions, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"  [AutoAgent] Session #{session_num} logged to sessions.json (infrastructure fallback)")


# ── Quality score ─────────────────────────────────────────────
def compute_quality_score(
    tasks_completed: int, tests_added: int, tests_broken: int, retries: int
) -> int:
    """Compute a 0-100 quality score for a session."""
    task_pts = 40 if tasks_completed >= 1 else 0
    test_pts = min(tests_added * 12, 60)
    penalty = tests_broken * 20 + retries * 5
    return max(0, min(100, task_pts + test_pts - penalty))


# ── Task impact score ────────────────────────────────────────
def compute_task_impact_score(
    tests_added: int, quality_delta: int,
    commit_produced: bool, regressions: int,
) -> int:
    """Score a completed task 0-10: tests(0-3) + quality(0-3) + commit(0-2) + no_regressions(0-2)."""
    t = 3 if tests_added >= 5 else 2 if tests_added >= 3 else 1 if tests_added >= 1 else 0
    q = 3 if quality_delta >= 25 else 2 if quality_delta >= 10 else 1 if quality_delta >= 1 else 0
    return min(t + q + (2 if commit_produced else 0) + (2 if regressions == 0 else 0), 10)


# ── Session type ──────────────────────────────────────────────
def get_session_type(session_num: int) -> str:
    if session_num % 50 == 0: return "knowledge"
    if session_num % 25 == 0: return "audit"
    if session_num % 20 == 0: return "deep"
    if session_num % 10 == 0: return "brain"
    if session_num % 5  == 0: return "meta"
    return "work"


# ── Hooks config (moved to session_hooks.py) ─────────────────
from session_hooks import generate_hooks_config, write_hooks_config  # noqa: F401 — backward compat
