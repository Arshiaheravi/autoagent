#!/usr/bin/env python3
"""Director helpers — pure/semi-pure functions for Telegram bot responses.

Extracted from director.py to keep both files under the 300-line limit.
These functions handle agency context building, slash commands, Claude CLI
calls, and database-backed fallback answers.
"""
import sys
import subprocess
from pathlib import Path

import requests


def get_agency_context() -> str:
    """Build context string for Claude to understand the agency state."""
    try:
        from agency_db import agency_summary, get_recent_sessions
        from registry import list_projects

        summary = agency_summary()
        recent = get_recent_sessions(limit=5)
        projects = list_projects()

        ctx = f"""You are the Director of AutoAgent Agency — an autonomous AI development organization.
You manage {summary['projects']} projects with {summary['agents']} specialized agents.
You report to Seb (the human founder) via Telegram. Be concise, direct, no fluff.

Projects: {', '.join(p['name'] for p in projects)}
Sessions: {summary['total_sessions']} total
Agents: {summary['agents']}
Knowledge: {summary['knowledge_rules']} rules
Tasks: {summary['tasks_pending']} pending, {summary['tasks_done']} done

Recent sessions:
"""
        for s in recent:
            icon = "OK" if s["success"] else "FAIL"
            ctx += f"  #{s['session_num']} [{icon}] {s['project']} ({s['session_type']}) agent={s.get('agent') or 'generic'} summary={s.get('summary','')[:60]}\n"

        # Add recent failures for context
        failed = [s for s in get_recent_sessions(limit=20) if not s["success"]]
        if failed:
            ctx += f"\nRecent failures ({len(failed)}):\n"
            for s in failed[:5]:
                ctx += f"  #{s['session_num']} {s['project']} — {s.get('summary','no details')[:80]}\n"

        return ctx
    except Exception as e:
        return f"Agency context unavailable: {e}"


def handle_command(cmd: str) -> str:
    """Handle slash commands directly."""
    if cmd == "/status":
        try:
            from agency_db import agency_summary, get_recent_sessions
            s = agency_summary()
            recent = get_recent_sessions(limit=3)
            recent_lines = ""
            for r in recent:
                icon = "✅" if r["success"] else "❌"
                recent_lines += f"\n  {icon} #{r['session_num']} {r['project']} ({r.get('agent') or 'generic'})"
            return (
                f"📊 <b>Agency Status</b>\n\n"
                f"🏗 Projects: <b>{s['projects']}</b>\n"
                f"🔄 Sessions: <b>{s['total_sessions']}</b>\n"
                f"🤖 Agents: <b>{s['agents']}</b>\n"
                f"🧠 Knowledge: <b>{s['knowledge_rules']}</b> rules\n"
                f"📋 Tasks: <b>{s['tasks_pending']}</b> pending, <b>{s['tasks_done']}</b> done\n"
                f"💬 Messages: <b>{s['messages']}</b>"
                f"\n\n<b>Latest:</b>{recent_lines}"
            )
        except Exception as e:
            return f"Error: {e}"

    elif cmd == "/backlog":
        try:
            from registry import list_projects, get
            lines = []
            for p in list_projects():
                ctx = get(p["name"])
                bf = ctx.memory_dir / "backlog.md"
                if bf.exists():
                    items = [l.strip() for l in bf.read_text(encoding="utf-8").splitlines()
                             if l.strip().startswith("### ")][:3]
                    if items:
                        lines.append(f"\n<b>{p['name']}</b>:")
                        for item in items:
                            lines.append(f"  {item[:70]}")
            return "📋 <b>Backlogs</b>" + "\n".join(lines) if lines else "All backlogs empty."
        except Exception as e:
            return f"Error: {e}"

    elif cmd == "/deploy":
        try:
            resp = requests.get("https://www.stockcards.ca/api/health", timeout=10)
            sc_status = "UP" if resp.status_code == 200 else f"DOWN ({resp.status_code})"
        except Exception:
            sc_status = "UNREACHABLE"
        return f"🚀 <b>Deploy Status</b>\n\nStockCards: {sc_status}\ncultivOS: Local only (not deployed)"

    elif cmd == "/agents":
        try:
            from agency_db import get_top_agents
            agents = get_top_agents(limit=10)
            if not agents:
                return "No agent data yet."
            lines = ["🤖 <b>Top Agents</b>\n"]
            for a in agents:
                lines.append(f"  {a['project']}/{a['name']}: {a['total_sessions']}s, {a['success_rate']*100:.0f}%")
            return "\n".join(lines)
        except Exception as e:
            return f"Error: {e}"

    elif cmd.startswith("/screenshot") or cmd.startswith("/ss"):
        parts = cmd.split()
        project = parts[1] if len(parts) > 1 else "StockCards"
        try:
            from visual_check import take_screenshots
            from registry import get
            from comms import send_photo
            ctx = get(project)
            results = take_screenshots(ctx, pages=["/"])
            sent = 0
            for r in results:
                if r.get("file"):
                    overflow_warn = " ⚠️ OVERFLOW" if r.get("overflow") else ""
                    errors_warn = f" ⚠️ {r['console_errors']} JS errors" if r.get("console_errors", 0) > 0 else ""
                    send_photo(r["file"], f"<b>{project}</b> — {r['viewport']} ({r['width']}px){overflow_warn}{errors_warn}")
                    sent += 1
            return f"📸 Sent {sent} screenshots for {project}."
        except Exception as e:
            return f"Screenshot failed: {e}"

    elif cmd.startswith("/projects"):
        try:
            from registry import list_projects, get
            from agency_db import get_session_stats
            lines = ["🏗 <b>Projects</b>\n"]
            for p in list_projects():
                stats = get_session_stats(p["name"])
                total = stats.get("total", 0)
                success = stats.get("successes", 0) or 0
                rate = f"{success/max(total,1)*100:.0f}%" if total > 0 else "—"
                lines.append(f"  <b>{p['name']}</b> — {total} sessions, {rate} success")
            return "\n".join(lines)
        except Exception as e:
            return f"Error: {e}"

    elif cmd.startswith("/new"):
        try:
            from telegram_intake import start_intake
            desc = cmd[4:].strip()
            return start_intake(6850361597, desc)
        except Exception as e:
            return f"Error starting intake: {e}"

    elif cmd == "/help":
        return (
            "🤖 <b>Director Commands</b>\n\n"
            "<b>Build</b>\n"
            "/new [idea] — Start a new project\n"
            "/run [project] — Trigger a session\n"
            "/projects — All projects overview\n\n"
            "<b>Monitor</b>\n"
            "/status — Agency overview\n"
            "/backlog — Current backlogs\n"
            "/deploy — Check deploy health\n"
            "/agents — Top performers\n"
            "/ss [project] — Take screenshots\n\n"
            "<b>Decide</b>\n"
            "/council [question] — Ask the Bull/Bear/Pragmatist council\n"
            "/graph [project] — Task dependency analysis\n\n"
            "<b>Control</b>\n"
            "/pause — Pause cron\n"
            "/resume — Resume cron\n"
            "/help — This message\n\n"
            "Or just talk to me — I know everything about your projects."
        )

    elif cmd.startswith("/run"):
        parts = cmd.split()
        project = parts[1] if len(parts) > 1 else None
        if project:
            try:
                result = subprocess.run(
                    [sys.executable, "engine/self_improve.py", "auto", project],
                    cwd=str(Path(__file__).parent.parent),
                    capture_output=True, text=True, timeout=600
                )
                return f"Session complete:\n<pre>{result.stdout[-500:]}</pre>"
            except subprocess.TimeoutExpired:
                return "Session timed out (10min limit)."
            except Exception as e:
                return f"Error: {e}"
        return "Usage: /run <project_name>"

    elif cmd.startswith("/graph"):
        parts = cmd.split()
        project = parts[1] if len(parts) > 1 else None
        if not project:
            return "Usage: /graph <project_name>"
        try:
            from registry import get
            from task_graph import TaskGraph
            ctx = get(project)
            backlog = ctx.memory_dir / "backlog.md"
            if not backlog.exists():
                return f"No backlog for {project}."
            graph = TaskGraph.from_backlog(backlog.read_text(encoding="utf-8"))
            s = graph.summary()
            ready = graph.find_ready()
            ready_list = "\n".join(f"  - {t.name}" for t in ready[:5])
            return (
                f"📊 <b>{project} Task Graph</b>\n\n"
                f"Total: {s['total']} | Done: {s['done']} | Remaining: {s['remaining']}\n"
                f"Ready: {s['ready_now']} | Blocked: {s['blocked']}\n"
                f"Parallel batches: {s['parallel_batches']}\n"
                f"Critical path: {s['critical_path_length']} steps\n\n"
                f"<b>Ready now:</b>\n{ready_list}"
            )
        except Exception as e:
            return f"Error: {e}"

    elif cmd.startswith("/flags"):
        parts = cmd.split()
        if len(parts) < 2:
            return "Usage: /flags <project> [flag on|off]"
        try:
            from registry import get
            from features import list_flags, set_flag
            ctx = get(parts[1])
            if len(parts) == 2:
                flags = list_flags(ctx)
                lines = [f"🏴 <b>{ctx.name} Feature Flags</b>\n"]
                for name, on in flags.items():
                    lines.append(f"  {'ON' if on else 'OFF'}  {name}")
                return "\n".join(lines)
            elif len(parts) >= 4:
                flag, state = parts[2], parts[3].lower()
                set_flag(ctx, flag, state in ("on", "true", "1"))
                return f"{'ON' if state in ('on','true','1') else 'OFF'}  {flag} for {ctx.name}"
            return "Usage: /flags <project> <flag> <on|off>"
        except Exception as e:
            return f"Error: {e}"

    elif cmd.startswith("/council"):
        question = cmd[8:].strip()
        if not question:
            return "Usage: /council <question>\n\nExample: /council Should we deploy cultivOS to Railway this week?"
        try:
            from council import convene_council
            result = convene_council(question)
            if "error" in result:
                return f"Council error: {result['error']}"

            # Format for Telegram
            perspectives = "\n".join(
                f"  <b>{r['name']}</b>: {r['response'][:120]}..."
                for r in result["stage1"]
            )
            rankings = " > ".join(
                a["name"] for a in result["stage2"]["aggregate"]
            )
            return (
                f"🏛 <b>Council Result</b>\n\n"
                f"<b>Question:</b> {question[:200]}\n\n"
                f"<b>Perspectives:</b>\n{perspectives}\n\n"
                f"<b>Ranking:</b> {rankings}\n\n"
                f"<b>Synthesis:</b>\n{result['synthesis'][:800]}\n\n"
                f"Confidence: <b>{result['confidence']}</b>"
            )
        except Exception as e:
            return f"Council failed: {e}"

    elif cmd == "/pause":
        try:
            from comms import set_paused
            set_paused(True)
            return "⏸ Agency PAUSED."
        except Exception:
            return "⏸ Pause flag set (will take effect next cron run)."

    elif cmd == "/resume":
        try:
            from comms import set_paused
            set_paused(False)
            return "▶️ Agency RESUMED."
        except Exception:
            return "▶️ Resume flag set."

    elif cmd.startswith("/wiki"):
        parts = cmd.split(maxsplit=2)
        sub = parts[1] if len(parts) > 1 else "stats"
        try:
            from registry import get, list_projects
            from knowledge_compiler import compile_wiki, query_wiki, lint_wiki, _wiki_path, _count_articles, CATEGORIES
            project = parts[2] if len(parts) > 2 and sub in ("compile", "lint", "stats") else (parts[2].split(maxsplit=1)[0] if len(parts) > 2 else list_projects()[0]["name"])
            ctx = get(project)
            if sub == "compile":
                result = compile_wiki(ctx)
                return f"📚 Compiled {result['articles_created']} articles for {ctx.name} ({result.get('total_articles', 0)} total)"
            elif sub == "stats":
                wiki = _wiki_path(ctx)
                total = _count_articles(wiki)
                lines = [f"📚 <b>{ctx.name} Wiki</b> — {total} articles\n"]
                for cat in CATEGORIES:
                    count = len(list((wiki / cat).glob("*.md")))
                    if count: lines.append(f"  {cat}: {count}")
                return "\n".join(lines) if total > 0 else f"📚 {ctx.name} wiki is empty. Run /wiki compile {ctx.name}"
            elif sub == "lint":
                return f"📚 <b>Wiki Health Check</b>\n\n{lint_wiki(ctx)[:1500]}"
            elif sub == "query":
                question = " ".join(parts[2:]) if len(parts) > 2 else "What are the key patterns?"
                return f"📚 {query_wiki(ctx, question)[:1500]}"
            return "Usage: /wiki [compile|stats|lint|query] [project] [question]"
        except Exception as e:
            return f"Wiki error: {e}"

    elif cmd.startswith("/red"):
        parts = cmd.split()
        sub = parts[1] if len(parts) > 1 else "status"
        try:
            from red_bridge import get_bridge_stats, get_unverified_findings, sync_findings
            if sub == "status":
                s = get_bridge_stats()
                return (f"🔴 <b>Red Team Status</b>\n\n"
                    f"Findings: {s['total_findings']} total, {s['verified']} fixed, {s['pending']} pending\n"
                    f"By severity: {', '.join(f'{k}: {v}' for k, v in s['by_severity'].items())}")
            elif sub == "findings":
                findings = get_unverified_findings()
                if not findings:
                    return "🔴 No pending findings — all clear."
                lines = ["🔴 <b>Pending Red Findings</b>\n"]
                for f in findings[:10]:
                    lines.append(f"  [{f['severity'].upper()}] {f['task_id']} — {f['vuln_type']} ({f['project']})")
                return "\n".join(lines)
            elif sub == "sync":
                from registry import list_projects, get
                total = 0
                for p in list_projects():
                    ctx = get(p["name"])
                    new = sync_findings(ctx)
                    total += len(new)
                return f"🔴 Synced {total} new findings → Build backlogs."
            elif sub == "triage":
                finding_id = parts[2] if len(parts) > 2 else None
                if not finding_id:
                    return "Usage: /red triage <finding_id>"
                from red_bridge import council_triage
                # Build a finding dict from the bridge table
                finding = {"finding_id": finding_id, "vuln_type": "unknown", "severity": "medium", "endpoint": "unknown", "evidence": ""}
                unverified = get_unverified_findings()
                for f in unverified:
                    if str(f.get("finding_id")) == str(finding_id) or f.get("task_id") == f"RED-{finding_id}":
                        finding.update({"vuln_type": f.get("vuln_type", "unknown"), "severity": f.get("severity", "medium"), "endpoint": f.get("target_name", "unknown")})
                        break
                result = council_triage(finding)
                verdict = "SUBMIT" if result["submit"] else "NO-SUBMIT"
                return (
                    f"🔴 <b>Council Triage — Finding #{finding_id}</b>\n\n"
                    f"Verdict: <b>{verdict}</b>\n"
                    f"Recommended severity: <b>{result['recommended_severity']}</b>\n"
                    f"Confidence: <b>{result['confidence']}</b>\n\n"
                    f"<b>Reasoning:</b>\n{result['reasoning'][:600]}"
                )
            return "Usage: /red [status|findings|sync|triage <id>]"
        except Exception as e:
            return f"Red error: {e}"

    return f"Unknown command: {cmd}\nSend /help for options."


# Backward-compatible re-exports from director_ai
from director_ai import ask_claude, _fallback_answer  # noqa: F401
