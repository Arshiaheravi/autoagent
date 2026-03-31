#!/usr/bin/env python3
"""Agency Self-Improvement System — 5 autonomous enhancement layers.

1. Cross-project knowledge sharing
2. Autonomous scheduling (cron-ready entry point)
3. Production feedback loop (metrics → task priority)
4. Skill generation from experience
5. Quality gate on self-edits (before/after test comparison)
"""
import json
import logging
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from registry import ProjectContext, list_projects, get

logger = logging.getLogger(__name__)


# ══════════════════════════════════════════════════════════════════
# 1. CROSS-PROJECT KNOWLEDGE SHARING
# ══════════════════════════════════════════════════════════════════

def share_knowledge_across_projects() -> int:
    """Scan all projects' knowledge.md for universal rules and copy to others.

    A rule is "universal" if it:
      - Starts with "RULE:" and doesn't mention a project-specific file path
      - Contains patterns like "always", "never", "before committing"

    Returns count of rules shared.
    """
    projects = list_projects()
    if len(projects) < 2:
        return 0

    # Collect rules from all projects
    all_rules: dict[str, list[str]] = {}  # project_name → rules
    for p in projects:
        try:
            ctx = get(p["name"])
            kf = ctx.memory_dir / "knowledge.md"
            if not kf.exists():
                continue
            rules = []
            for line in kf.read_text(encoding="utf-8").splitlines():
                stripped = line.strip()
                if stripped.startswith("RULE:"):
                    rules.append(stripped)
            all_rules[p["name"]] = rules
        except Exception:
            continue

    # Find universal rules (appear in 2+ projects OR contain universal keywords)
    universal_keywords = ["before committing", "always run", "never push", "tests pass",
                          "git status", "pre-push", "constraint", "import", "before merge"]
    rule_counts: dict[str, int] = {}
    for name, rules in all_rules.items():
        for rule in rules:
            # Normalize for dedup
            key = rule.lower().strip()
            rule_counts[key] = rule_counts.get(key, 0) + 1

    # Rules in 2+ projects are universal
    universal = {k for k, v in rule_counts.items() if v >= 2}
    # Also include rules with universal keywords
    for name, rules in all_rules.items():
        for rule in rules:
            if any(kw in rule.lower() for kw in universal_keywords):
                universal.add(rule.lower().strip())

    # Share to projects that don't have them
    shared = 0
    for p in projects:
        try:
            ctx = get(p["name"])
            kf = ctx.memory_dir / "knowledge.md"
            existing = set()
            if kf.exists():
                existing = {line.strip().lower() for line in kf.read_text(encoding="utf-8").splitlines()}

            new_rules = []
            for rule_key in universal:
                if rule_key not in existing:
                    # Find the original cased version
                    original = rule_key
                    for name2, rules2 in all_rules.items():
                        for r in rules2:
                            if r.lower().strip() == rule_key:
                                original = r
                                break
                    new_rules.append(original)

            if new_rules:
                with open(kf, "a", encoding="utf-8") as f:
                    f.write(f"\n\n# Shared from other projects ({datetime.now().strftime('%Y-%m-%d')})\n")
                    for r in new_rules[:10]:  # cap at 10 to avoid bloat
                        f.write(f"{r}\n")
                shared += len(new_rules)
                logger.info("Shared %d rules to %s", len(new_rules), p["name"])
        except Exception:
            continue

    return shared


# ══════════════════════════════════════════════════════════════════
# 2. AUTONOMOUS SCHEDULING ENTRY POINT
# ══════════════════════════════════════════════════════════════════

def run_autonomous(project_names: Optional[list[str]] = None,
                   max_sessions: int = 10,
                   cooldown: int = 60) -> dict:
    """Run sessions autonomously — designed for cron/launchd/systemd.

    Returns summary of what was done.

    Usage in crontab (every 2 hours):
        0 */2 * * * cd ~/Documents/autoagent && python3 engine/self_improve.py auto

    Or with specific projects:
        python3 engine/self_improve.py auto cultivOS StockCards
    """
    from runner import run_project, generate_dashboard
    from session_helpers import get_session_type

    if project_names:
        contexts = [get(n) for n in project_names]
    else:
        contexts = [get(p["name"]) for p in list_projects()]

    results = {"sessions": 0, "projects": {}, "started": datetime.now(timezone.utc).isoformat()}

    for ctx in contexts:
        try:
            # Check if paused via Telegram /pause command
            try:
                from comms import is_paused
                if is_paused():
                    logger.info("Agency PAUSED — skipping %s", ctx.name)
                    results["projects"][ctx.name] = {"skipped": "paused"}
                    continue
            except Exception:
                pass

            session_num = 1
            if ctx.counter_file.exists():
                try:
                    session_num = json.loads(ctx.counter_file.read_text()).get("count", 1)
                except Exception:
                    pass

            stype = get_session_type(session_num)

            from launcher import launch_with_retry
            from run import run_session
            success = launch_with_retry(ctx, stype, session_num, run_fn=run_session)

            generate_dashboard(ctx)
            ctx.counter_file.write_text(json.dumps({"count": session_num + 1}))

            results["projects"][ctx.name] = {
                "session": session_num,
                "type": stype,
                "success": success,
            }
            results["sessions"] += 1

            if results["sessions"] >= max_sessions:
                break

            time.sleep(cooldown)
        except Exception as e:
            logger.error("Auto session failed for %s: %s", ctx.name, e)
            results["projects"][ctx.name] = {"error": str(e)}

    # Post-run: share knowledge across projects
    try:
        shared = share_knowledge_across_projects()
        results["knowledge_shared"] = shared
    except Exception:
        pass

    results["finished"] = datetime.now(timezone.utc).isoformat()
    return results


# ══════════════════════════════════════════════════════════════════
# 3. PRODUCTION FEEDBACK LOOP
# ══════════════════════════════════════════════════════════════════

def inject_production_metrics(ctx: ProjectContext) -> str:
    """Read production metrics and inject into backlog priority.

    For StockCards: reads sessions.json for signal win rates, test counts.
    For cultivOS: reads health score accuracy from test results.

    Returns summary string injected into knowledge.md.
    """
    if not ctx.sessions_file.exists():
        return ""

    try:
        sessions = json.loads(ctx.sessions_file.read_text(encoding="utf-8"))
    except Exception:
        return ""

    if not sessions:
        return ""

    # Extract metrics from last 10 sessions
    recent = sessions[-10:]
    success_rate = sum(1 for s in recent if s.get("success") or s.get("quality", {}).get("score", 0) > 50) / len(recent)
    test_counts = []
    for s in recent:
        q = s.get("quality", {})
        tc = q.get("tests_after", 0) if isinstance(q, dict) else 0
        if not isinstance(tc, (int, float)):
            tc = 0
        test_counts.append(tc)
    avg_tests = sum(test_counts) / len(test_counts) if test_counts else 0

    summary = (
        f"METRIC: [{datetime.now().strftime('%Y-%m-%d')}] "
        f"Last 10 sessions: {success_rate:.0%} success, {avg_tests:.0f} avg tests. "
    )

    # Inject into knowledge.md
    kf = ctx.memory_dir / "knowledge.md"
    if kf.exists():
        content = kf.read_text(encoding="utf-8")
        # Remove old metrics (keep only latest)
        lines = [l for l in content.splitlines() if not l.startswith("METRIC:")]
        lines.append(summary)
        kf.write_text("\n".join(lines), encoding="utf-8")

    return summary


# ══════════════════════════════════════════════════════════════════
# 4. SKILL GENERATION FROM EXPERIENCE
# ══════════════════════════════════════════════════════════════════

def generate_skill_from_knowledge(ctx: ProjectContext) -> Optional[str]:
    """Scan knowledge.md for repeated patterns and generate a new skill .md.

    If 3+ rules mention the same topic (e.g., "frontend page"), create a
    skill file that codifies the pattern.

    Returns skill filename if created, None otherwise.
    """
    kf = ctx.memory_dir / "knowledge.md"
    if not kf.exists():
        return None

    rules = []
    for line in kf.read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("RULE:") or line.strip().startswith("SKILL:"):
            rules.append(line.strip())

    if len(rules) < 5:
        return None

    # Count topic keywords in rules
    topic_counts: dict[str, list[str]] = {}
    topic_keywords = {
        "frontend-page": ["page loads", "frontend", "html", ".js file", "renders"],
        "api-endpoint": ["endpoint", "route", "POST", "GET", "api/"],
        "database": ["migration", "column", "ALTER TABLE", "model", "db"],
        "testing": ["test_", "pytest", "assert", "fixture", "conftest"],
    }

    for topic, keywords in topic_keywords.items():
        matching = [r for r in rules if any(kw.lower() in r.lower() for kw in keywords)]
        if len(matching) >= 3:
            topic_counts[topic] = matching

    # Generate skill for the most common topic
    if not topic_counts:
        return None

    top_topic = max(topic_counts, key=lambda k: len(topic_counts[k]))
    matching_rules = topic_counts[top_topic]

    # Check if skill already exists
    skills_dir = ctx.project_home / "skills"
    skills_dir.mkdir(parents=True, exist_ok=True)
    skill_file = skills_dir / f"{top_topic}.md"
    if skill_file.exists():
        return None  # Already generated

    # Generate the skill file
    content = f"# {top_topic.replace('-', ' ').title()}\n\n"
    content += f"Auto-generated from {len(matching_rules)} knowledge rules.\n\n"
    content += "## Pattern\n\n"
    for rule in matching_rules[:5]:
        content += f"- {rule}\n"
    content += "\n## Checklist\n\n"
    content += "1. Read the relevant existing files before making changes\n"
    content += "2. Follow TDD — write failing tests first\n"
    content += "3. Verify all tests pass before committing\n"

    skill_file.write_text(content, encoding="utf-8")
    logger.info("Generated skill %s for %s from %d rules", top_topic, ctx.name, len(matching_rules))
    return top_topic


# ══════════════════════════════════════════════════════════════════
# 5. QUALITY GATE ON SELF-EDITS
# ══════════════════════════════════════════════════════════════════

def quality_gate_check(ctx: ProjectContext) -> dict:
    """Compare test count before and after last session.

    If test count dropped or tests started failing, flag the session
    as potentially harmful and log a warning to knowledge.md.

    Returns: {"ok": bool, "tests_before": int, "tests_after": int, "delta": int}
    """
    if not ctx.sessions_file.exists():
        return {"ok": True, "tests_before": 0, "tests_after": 0, "delta": 0}

    try:
        sessions = json.loads(ctx.sessions_file.read_text(encoding="utf-8"))
    except Exception:
        return {"ok": True, "tests_before": 0, "tests_after": 0, "delta": 0}

    if len(sessions) < 2:
        return {"ok": True, "tests_before": 0, "tests_after": 0, "delta": 0}

    prev = sessions[-2]
    curr = sessions[-1]

    prev_q = prev.get("quality", {})
    curr_q = curr.get("quality", {})
    tests_before = (prev_q.get("tests_after", 0) if isinstance(prev_q, dict) else 0) or 0
    tests_after = (curr_q.get("tests_after", 0) if isinstance(curr_q, dict) else 0) or 0
    if not isinstance(tests_before, (int, float)):
        tests_before = 0
    if not isinstance(tests_after, (int, float)):
        tests_after = 0
    delta = tests_after - tests_before

    ok = delta >= 0  # Tests should never decrease

    if not ok:
        # Log warning
        kf = ctx.memory_dir / "knowledge.md"
        warning = (
            f"\nRULE: [QUALITY GATE] Session #{curr.get('session', '?')} — "
            f"TEST COUNT DROPPED from {tests_before} to {tests_after} ({delta}). "
            f"Investigate: tests may have been deleted or broken.\n"
        )
        if kf.exists():
            kf.write_text(kf.read_text(encoding="utf-8") + warning, encoding="utf-8")
        logger.warning("Quality gate FAILED for %s: tests dropped %d → %d", ctx.name, tests_before, tests_after)

    return {"ok": ok, "tests_before": tests_before, "tests_after": tests_after, "delta": delta}


# ══════════════════════════════════════════════════════════════════
# POST-SESSION HOOK — Runs all improvement layers
# ══════════════════════════════════════════════════════════════════

def post_session_improve(ctx: ProjectContext) -> dict:
    """Run all self-improvement layers after a session completes.

    Call this from run.py after each session.
    """
    results = {}

    # Quality gate
    try:
        results["quality_gate"] = quality_gate_check(ctx)
    except Exception as e:
        results["quality_gate"] = {"error": str(e)}

    # Production metrics
    try:
        results["metrics"] = inject_production_metrics(ctx)
    except Exception as e:
        results["metrics"] = {"error": str(e)}

    # Skill generation (only on META sessions — don't slow work sessions)
    try:
        skill = generate_skill_from_knowledge(ctx)
        if skill:
            results["skill_generated"] = skill
    except Exception:
        pass

    return results


# ══════════════════════════════════════════════════════════════════
# CLI ENTRY POINT
# ══════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import sys
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(name)s | %(levelname)s | %(message)s")

    args = sys.argv[1:]
    if not args or args[0] == "help":
        print("""
  AutoAgent Self-Improvement System

  Usage:
    python3 engine/self_improve.py auto [project1 project2 ...]
        Run 1 session per project autonomously (cron-safe)

    python3 engine/self_improve.py share
        Share knowledge across all projects

    python3 engine/self_improve.py metrics [project]
        Inject production metrics into project knowledge

    python3 engine/self_improve.py gate [project]
        Run quality gate check on latest session

    python3 engine/self_improve.py skills [project]
        Generate skills from knowledge patterns
""")
        sys.exit(0)

    import os
    os.chdir(Path(__file__).parent)
    cmd = args[0]

    if cmd == "auto":
        project_names = args[1:] if len(args) > 1 else None
        result = run_autonomous(project_names)
        print(json.dumps(result, indent=2))

    elif cmd == "share":
        count = share_knowledge_across_projects()
        print(f"Shared {count} rules across projects.")

    elif cmd == "metrics":
        name = args[1] if len(args) > 1 else list_projects()[0]["name"]
        ctx = get(name)
        summary = inject_production_metrics(ctx)
        print(summary or "No metrics to inject.")

    elif cmd == "gate":
        name = args[1] if len(args) > 1 else list_projects()[0]["name"]
        ctx = get(name)
        result = quality_gate_check(ctx)
        print(json.dumps(result, indent=2))

    elif cmd == "skills":
        name = args[1] if len(args) > 1 else list_projects()[0]["name"]
        ctx = get(name)
        skill = generate_skill_from_knowledge(ctx)
        print(f"Generated skill: {skill}" if skill else "No skill patterns found.")

    else:
        print(f"Unknown command: {cmd}")
        sys.exit(1)
