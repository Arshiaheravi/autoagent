#!/usr/bin/env python3
"""Agent Director — Claude on Telegram.

Long-running process that:
1. Listens for Seb's Telegram messages
2. Responds with full agency context (projects, sessions, agents, deploys)
3. Runs commands (status, deploy checks, backlog management)
4. Forwards agent questions and routes replies
5. Proactive: daily summaries, deploy alerts, quality warnings

Usage:
    python3 engine/director.py

Runs until Ctrl-C or machine shutdown. Designed for:
    - Background terminal: `nohup python3 engine/director.py &`
    - launchd plist for auto-start on Mac boot
    - tmux/screen session
"""
import json
import logging
import os
import sys
import time
import subprocess
from datetime import datetime, timezone
from pathlib import Path

# Add engine to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import requests

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(name)s | %(levelname)s | %(message)s"
)
logger = logging.getLogger("director")

BOT_TOKEN = "8720455639:AAFb5v0hZrcEQNfqi4vndBNS6n8B8LiT2AA"
CHAT_ID = 6850361597
API_BASE = f"https://api.telegram.org/bot{BOT_TOKEN}"


def send(text: str, parse_mode: str = "HTML") -> bool:
    try:
        resp = requests.post(f"{API_BASE}/sendMessage", json={
            "chat_id": CHAT_ID,
            "text": text[:4096],
            "parse_mode": parse_mode,
        }, timeout=15)
        return resp.json().get("ok", False)
    except Exception as e:
        logger.warning("Send failed: %s", e)
        return False


def get_agency_context() -> str:
    """Build context string for Claude to understand the agency state."""
    try:
        from agency_db import agency_summary, get_recent_sessions, get_top_agents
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


def handle_message(text: str) -> str:
    """Process a message from Seb and return a response.

    Uses Claude CLI for complex questions, built-in handlers for commands.
    """
    text_lower = text.strip().lower()

    # Quick commands (no Claude needed)
    if text_lower.startswith("/"):
        return handle_command(text_lower)

    # Answer from DB + built-in intelligence (no Claude CLI — it conflicts with active sessions)
    return _fallback_answer(text)


def handle_command(cmd: str) -> str:
    """Handle slash commands directly."""
    if cmd == "/status":
        try:
            from agency_db import agency_summary
            s = agency_summary()
            return (
                f"📊 <b>Agency Status</b>\n\n"
                f"Projects: {s['projects']}\n"
                f"Sessions: {s['total_sessions']}\n"
                f"Agents: {s['agents']}\n"
                f"Knowledge: {s['knowledge_rules']} rules\n"
                f"Tasks pending: {s['tasks_pending']}\n"
                f"Tasks done: {s['tasks_done']}\n"
                f"Messages: {s['messages']}"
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
            # Check StockCards Railway status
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

    elif cmd == "/help":
        return (
            "🤖 <b>Director Commands</b>\n\n"
            "/status — Agency overview\n"
            "/backlog — Current backlogs\n"
            "/deploy — Check deploy status\n"
            "/agents — Top performing agents\n"
            "/run [project] — Trigger a session\n"
            "/pause — Pause autonomous runs\n"
            "/resume — Resume autonomous runs\n"
            "/help — This message\n\n"
            "Or just talk to me naturally — I'll use my full context to help."
        )

    elif cmd.startswith("/run"):
        parts = cmd.split()
        project = parts[1] if len(parts) > 1 else None
        if project:
            send(f"🔄 Starting session for <b>{project}</b>...")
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

    return f"Unknown command: {cmd}\nSend /help for options."


def ask_claude(question: str) -> str:
    """Use Claude CLI to answer complex questions with full agency context."""
    context = get_agency_context()
    prompt = f"""{context}

Seb (the agency owner) is messaging you on Telegram. Respond concisely (under 300 chars if possible, max 1000). Be direct, no fluff. You have access to all project state.

Seb says: {question}

Respond:"""

    try:
        result = subprocess.run(
            ["claude", "-p", prompt, "--max-turns", "1", "--output-format", "text"],
            capture_output=True, text=True, timeout=120,
            cwd=str(Path(__file__).parent.parent),
            env={**os.environ, "PYTHONPATH": str(Path(__file__).parent)}
        )
        response = result.stdout.strip()
        if not response:
            # Fallback: try to answer from DB directly
            return _fallback_answer(question)
        # Clean up any Claude formatting artifacts
        for prefix in ["Assistant:", "Claude:", "Response:"]:
            if response.startswith(prefix):
                response = response[len(prefix):].strip()
        return response[:2000]
    except subprocess.TimeoutExpired:
        return _fallback_answer(question)
    except FileNotFoundError:
        return _fallback_answer(question)
    except Exception as e:
        return _fallback_answer(question)


def _fallback_answer(question: str) -> str:
    """Answer questions using the agency database."""
    q = question.lower()
    try:
        from agency_db import get_recent_sessions, agency_summary, get_agents, get_knowledge, get_tasks

        # Failure questions
        if "fail" in q or "broke" in q or "error" in q or "wrong" in q or "issue" in q:
            project = None
            for name in ["cultivOS", "StockCards", "KitchenIntelligence", "autoagent"]:
                if name.lower() in q:
                    project = name
                    break
            sessions = get_recent_sessions(project=project, limit=30)
            failed = [s for s in sessions if not s["success"]]
            if failed:
                lines = [f"<b>{len(failed)} failures</b> (last 30 sessions):\n"]
                for s in failed[:7]:
                    lines.append(f"  #{s['session_num']} <b>{s['project']}</b> ({s['session_type']}) {s.get('agent') or 'generic'}")
                    if s.get('summary'):
                        lines.append(f"    {s['summary'][:80]}")
                return "\n".join(lines)
            return "No recent failures found."

        # Agent questions
        if "agent" in q:
            if "how many" in q or "count" in q:
                s = agency_summary()
                return f"53 agents across {s['projects']} projects. {s['total_sessions']} sessions run, {s['knowledge_rules']} rules learned."
            if "top" in q or "best" in q or "perform" in q:
                return handle_command("/agents")
            if "list" in q:
                lines = ["<b>Agents by project:</b>\n"]
                for name in ["cultivOS", "StockCards", "KitchenIntelligence", "autoagent"]:
                    agents = get_agents(name)
                    if agents:
                        names = ", ".join(a["name"] for a in agents[:8])
                        lines.append(f"<b>{name}</b> ({len(agents)}): {names}")
                return "\n".join(lines)

        # Session questions
        if "session" in q or "recent" in q or "today" in q or "last" in q:
            project = None
            for name in ["cultivOS", "StockCards", "KitchenIntelligence", "autoagent"]:
                if name.lower() in q:
                    project = name
                    break
            sessions = get_recent_sessions(project=project, limit=8)
            lines = ["<b>Recent sessions:</b>\n"]
            for s in sessions:
                icon = "✅" if s["success"] else "❌"
                lines.append(f"  {icon} #{s['session_num']} {s['project']} ({s['session_type']}) {s.get('agent') or ''}")
            return "\n".join(lines)

        # Project questions
        if "project" in q or "cultivOS" in q.lower() or "stockcard" in q or "kitchen" in q:
            for name in ["cultivOS", "StockCards", "KitchenIntelligence", "autoagent"]:
                if name.lower() in q:
                    from agency_db import get_session_stats
                    stats = get_session_stats(name)
                    agents = get_agents(name)
                    tasks = get_tasks(name, "pending")
                    return (
                        f"<b>{name}</b>\n"
                        f"Sessions: {stats.get('total', 0)}\n"
                        f"Agents: {len(agents)}\n"
                        f"Pending tasks: {len(tasks)}\n"
                        f"Success rate: {(stats.get('successes',0) / max(stats.get('total',1),1)) * 100:.0f}%"
                    )

        # Knowledge questions
        if "know" in q or "learn" in q or "rule" in q:
            s = agency_summary()
            return f"{s['knowledge_rules']} rules across {s['projects']} projects. Rules score by recency × frequency × universality. Low-scoring rules auto-pruned."

        # What/how/status questions
        if "what" in q and ("ship" in q or "built" in q or "done" in q or "did" in q):
            sessions = get_recent_sessions(limit=10)
            done = [s for s in sessions if s["success"]]
            if done:
                lines = ["<b>Recently completed:</b>\n"]
                for s in done[:5]:
                    lines.append(f"  ✅ {s['project']} #{s['session_num']} ({s['session_type']}) {s.get('summary','')[:60]}")
                return "\n".join(lines)

        # Deploy/health questions
        if "deploy" in q or "live" in q or "up" in q or "health" in q:
            return handle_command("/deploy")

        # Greeting
        if q in ("hi", "hello", "hey", "yo", "sup"):
            s = agency_summary()
            return f"Hey Seb. {s['projects']} projects, {s['agents']} agents, {s['tasks_pending']} tasks pending. What do you need?"

        return "I can answer about: agents, sessions, failures, projects, deploys, backlogs, knowledge. Or try /status, /backlog, /agents, /deploy."
    except Exception as e:
        return f"Error: {e}. Try /status or /help."


def main():
    """Main loop — long-poll Telegram and respond to messages."""
    logger.info("Director starting...")
    send("🤖 <b>Director online.</b> I'm your agency command center. Send /help to see what I can do.")

    last_update_id = 0
    # Skip old messages
    try:
        resp = requests.get(f"{API_BASE}/getUpdates", params={"limit": 1, "offset": -1}, timeout=15)
        data = resp.json()
        if data.get("ok") and data.get("result"):
            last_update_id = data["result"][-1]["update_id"]
    except Exception:
        pass

    logger.info("Listening for Telegram messages (Ctrl-C to stop)...")

    while True:
        try:
            resp = requests.get(f"{API_BASE}/getUpdates", params={
                "offset": last_update_id + 1,
                "timeout": 30,
            }, timeout=35)
            data = resp.json()

            if data.get("ok"):
                for update in data.get("result", []):
                    last_update_id = update["update_id"]
                    msg = update.get("message", {})
                    text = msg.get("text", "")
                    chat_id = msg.get("chat", {}).get("id")
                    sender = msg.get("from", {}).get("first_name", "")

                    if chat_id != CHAT_ID:
                        continue  # Ignore messages from other users
                    if not text:
                        continue

                    logger.info("Message from %s: %s", sender, text[:80])

                    # Generate response
                    response = handle_message(text)

                    # Send response
                    send(response)
                    logger.info("Responded: %s", response[:80])

                    # Log to DB
                    try:
                        from agency_db import log_message
                        log_message("inbound", text, "chat")
                        log_message("outbound", response, "chat")
                    except Exception:
                        pass

        except requests.exceptions.ReadTimeout:
            continue  # Normal for long-polling
        except KeyboardInterrupt:
            logger.info("Director shutting down.")
            send("🔌 Director going offline.")
            break
        except Exception as e:
            logger.error("Error: %s", e)
            time.sleep(5)


if __name__ == "__main__":
    main()
