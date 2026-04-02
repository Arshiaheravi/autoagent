#!/usr/bin/env python3
"""Agency Communication System — Telegram bridge to human-in-the-loop.

Agents can:
  - notify(msg)        → send status update to Seb
  - ask(question)      → send question, wait for reply (with timeout)
  - escalate(issue)    → urgent alert that needs human decision
  - share_insight(msg)  → ideas/observations from agents (round table)

Seb can:
  - Reply to any message → response routed back to waiting agent
  - Send /status         → get agency status across all projects
  - Send /backlog        → see current backlogs
  - Send /pause          → pause autonomous sessions
  - Send /resume         → resume autonomous sessions
"""
import json
import logging
import os
import time
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import requests

logger = logging.getLogger(__name__)

# ── Config ────────────────────────────────────────────────────────

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = int(os.environ.get("TELEGRAM_CHAT_ID", "0"))

if not BOT_TOKEN:
    logger.warning("TELEGRAM_BOT_TOKEN not set — Telegram notifications disabled")
API_BASE = f"https://api.telegram.org/bot{BOT_TOKEN}"
TIMEOUT = 15

# Pause flag — agents check this before running
_PAUSED = False
_pause_lock = threading.Lock()


def is_paused() -> bool:
    with _pause_lock:
        return _PAUSED


def set_paused(paused: bool):
    global _PAUSED
    with _pause_lock:
        _PAUSED = paused


# ── Send Messages ─────────────────────────────────────────────────

def _send(text: str, parse_mode: str = "HTML", reply_markup: dict = None) -> Optional[int]:
    """Send a Telegram message. Returns message_id (int) on success, None on failure."""
    try:
        payload = {
            "chat_id": CHAT_ID,
            "text": text[:4096],
            "parse_mode": parse_mode,
        }
        if reply_markup:
            payload["reply_markup"] = json.dumps(reply_markup)
        resp = requests.post(f"{API_BASE}/sendMessage", json=payload, timeout=TIMEOUT)
        data = resp.json()
        if data.get("ok"):
            return data.get("result", {}).get("message_id")
        return None
    except Exception as e:
        logger.warning("Telegram send failed: %s", e)
        return None


def send_photo(photo_path: str, caption: str = "") -> bool:
    """Send a screenshot/image via Telegram."""
    try:
        with open(photo_path, "rb") as f:
            resp = requests.post(f"{API_BASE}/sendPhoto", data={
                "chat_id": CHAT_ID,
                "caption": caption[:1024],
                "parse_mode": "HTML",
            }, files={"photo": f}, timeout=30)
        return resp.json().get("ok", False)
    except Exception as e:
        logger.warning("Photo send failed: %s", e)
        return False


def send_with_buttons(text: str, buttons: list[list[dict]]) -> bool:
    """Send a message with inline keyboard buttons.

    buttons format: [[{"text": "Label", "callback_data": "action"}], ...]
    """
    return _send(text, reply_markup={"inline_keyboard": buttons}) is not None


def notify(message: str, project: str = "", agent: str = "") -> bool:
    """Send a status notification to Seb."""
    prefix = ""
    if project:
        prefix += f"<b>[{project}]</b> "
    if agent:
        prefix += f"<i>({agent})</i> "
    return _send(f"{prefix}{message}") is not None


def escalate(issue: str, project: str = "", agent: str = "") -> bool:
    """Send an urgent alert that needs human decision."""
    prefix = "🚨 <b>ESCALATION</b>\n"
    if project:
        prefix += f"Project: <b>{project}</b>\n"
    if agent:
        prefix += f"Agent: <i>{agent}</i>\n"
    return _send(f"{prefix}\n{issue}\n\n<i>Reply to this message to respond.</i>") is not None


def share_insight(insight: str, project: str = "", agent: str = "") -> bool:
    """Share an idea or observation (round table contribution)."""
    prefix = "💡 <b>INSIGHT</b>\n"
    if project:
        prefix += f"From: <b>{project}</b>"
    if agent:
        prefix += f" / <i>{agent}</i>"
    return _send(f"{prefix}\n\n{insight}") is not None


def session_complete(project: str, session_num: int, session_type: str,
                     success: bool, agent: str = "", summary: str = "",
                     screenshot_path: str = "") -> bool:
    """Notify that a session finished. Optionally attach screenshot."""
    icon = "✅" if success else "❌"
    agent_str = f" [{agent}]" if agent else ""
    text = (
        f"{icon} <b>{project}</b> — Session #{session_num} ({session_type}){agent_str}\n"
        f"{summary[:200] if summary else 'Completed.'}"
    )
    _send(text)
    # Send screenshot if available
    if screenshot_path:
        send_photo(screenshot_path, f"Visual: {project} after session #{session_num}")
    return True


def deploy_status(project: str, status: str, url: str = "") -> bool:
    """Notify deploy status."""
    icon = "🚀" if status == "SUCCESS" else "💥" if status == "FAILED" else "🔄"
    text = f"{icon} <b>{project}</b> deploy: {status}"
    if url:
        text += f"\n{url}"
    return _send(text) is not None


# ── Ask & Wait for Reply ──────────────────────────────────────────

_pending_question: Optional[dict] = None
_question_message_id: Optional[int] = None
_reply_event = threading.Event()
_reply_text: str = ""


def ask(question: str, project: str = "", agent: str = "",
        timeout_seconds: int = 300) -> Optional[str]:
    """Send a question and wait for Seb's reply (up to timeout).

    Returns the reply text, or None if timeout.
    Only accepts replies that are threaded to the specific question message
    (reply_to_message_id must match), preventing wrong-message routing.
    """
    global _pending_question, _question_message_id, _reply_text

    prefix = "❓ <b>QUESTION</b>\n"
    if project:
        prefix += f"Project: <b>{project}</b>\n"
    if agent:
        prefix += f"Agent: <i>{agent}</i>\n"

    msg_id = _send(f"{prefix}\n{question}\n\n<i>Reply within {timeout_seconds // 60}min...</i>")

    _pending_question = {"question": question, "project": project, "agent": agent}
    _question_message_id = msg_id
    _reply_event.clear()
    _reply_text = ""

    # Start polling for reply in background
    poll_thread = threading.Thread(target=_poll_for_reply, daemon=True)
    poll_thread.start()

    # Wait for reply or timeout
    got_reply = _reply_event.wait(timeout=timeout_seconds)
    _pending_question = None
    _question_message_id = None

    if got_reply and _reply_text:
        return _reply_text
    return None


def _poll_for_reply():
    """Poll Telegram for new messages (replies to questions).

    Only accepts messages that are threaded replies to the specific question
    (reply_to_message.message_id == _question_message_id). This prevents
    unrelated messages from being routed as answers to the wrong question.
    """
    global _reply_text
    last_update_id = 0

    # Get current update_id to skip old messages
    try:
        resp = requests.get(f"{API_BASE}/getUpdates", params={"limit": 1, "offset": -1}, timeout=TIMEOUT)
        data = resp.json()
        if data.get("ok") and data.get("result"):
            last_update_id = data["result"][-1]["update_id"]
    except Exception:
        pass

    for _ in range(60):  # Poll for up to 5 min (60 × 5s)
        if _pending_question is None:
            break
        try:
            resp = requests.get(f"{API_BASE}/getUpdates", params={
                "offset": last_update_id + 1,
                "timeout": 5,
            }, timeout=10)
            data = resp.json()
            if data.get("ok"):
                for update in data.get("result", []):
                    last_update_id = update["update_id"]
                    msg = update.get("message", {})
                    text = msg.get("text", "")
                    chat_id = msg.get("chat", {}).get("id")

                    # Only accept replies threaded to the question message
                    reply_to = msg.get("reply_to_message", {})
                    reply_to_id = reply_to.get("message_id") if reply_to else None

                    if (chat_id == CHAT_ID and text and not text.startswith("/")
                            and reply_to_id == _question_message_id
                            and _question_message_id is not None):
                        _reply_text = text
                        _reply_event.set()
                        _send("✅ Got it. Passing your reply back to the agent.")
                        return

                    # Handle commands
                    if chat_id == CHAT_ID and text and text.startswith("/"):
                        _handle_command(text)
        except Exception:
            pass
        time.sleep(1)


# ── Command Handler ───────────────────────────────────────────────

def _handle_command(text: str):
    """Handle slash commands from Seb."""
    cmd = text.strip().lower().split()[0]

    if cmd == "/status":
        try:
            from registry import list_projects, get
            lines = ["📊 <b>Agency Status</b>\n"]
            for p in list_projects():
                ctx = get(p["name"])
                sessions = 0
                if ctx.sessions_file.exists():
                    try:
                        sessions = len(json.loads(ctx.sessions_file.read_text()))
                    except Exception:
                        pass
                lines.append(f"  <b>{p['name']}</b>: {sessions} sessions")
            lines.append(f"\n🔄 Auto-run: {'PAUSED' if is_paused() else 'ACTIVE'}")
            _send("\n".join(lines))
        except Exception as e:
            _send(f"Error getting status: {e}")

    elif cmd == "/backlog":
        try:
            from registry import list_projects, get
            for p in list_projects():
                ctx = get(p["name"])
                bf = ctx.memory_dir / "backlog.md"
                if bf.exists():
                    text = bf.read_text(encoding="utf-8")
                    # Get first 5 unchecked items
                    items = [l.strip() for l in text.splitlines()
                             if l.strip().startswith("### ") or l.strip().startswith("- [ ]")][:5]
                    if items:
                        _send(f"📋 <b>{p['name']}</b> backlog:\n" + "\n".join(f"  {i[:80]}" for i in items))
        except Exception as e:
            _send(f"Error: {e}")

    elif cmd == "/pause":
        set_paused(True)
        _send("⏸ Agency PAUSED. No autonomous sessions will run. Send /resume to restart.")

    elif cmd == "/resume":
        set_paused(False)
        _send("▶️ Agency RESUMED. Autonomous sessions active.")

    elif cmd == "/help":
        _send(
            "🤖 <b>AutoAgent Commands</b>\n\n"
            "/status — Agency status across all projects\n"
            "/backlog — Current task backlogs\n"
            "/pause — Pause autonomous sessions\n"
            "/resume — Resume autonomous sessions\n"
            "/help — This message\n\n"
            "<i>Reply to any agent message to respond directly.</i>"
        )

    else:
        _send(f"Unknown command: {cmd}\nSend /help for options.")


# ── Background Listener ──────────────────────────────────────────

_listener_running = False


def start_listener():
    """Start background thread that listens for Telegram commands."""
    global _listener_running
    if _listener_running:
        return
    _listener_running = True
    thread = threading.Thread(target=_background_listener, daemon=True, name="telegram-listener")
    thread.start()
    logger.info("Telegram command listener started")


def _background_listener():
    """Long-poll Telegram for commands (runs in background thread)."""
    last_update_id = 0
    try:
        resp = requests.get(f"{API_BASE}/getUpdates", params={"limit": 1, "offset": -1}, timeout=TIMEOUT)
        data = resp.json()
        if data.get("ok") and data.get("result"):
            last_update_id = data["result"][-1]["update_id"]
    except Exception:
        pass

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

                    if chat_id == CHAT_ID and text and text.startswith("/"):
                        _handle_command(text)
                    elif (chat_id == CHAT_ID and text and _pending_question
                          and _question_message_id is not None):
                        # Only route replies threaded to the question
                        reply_to = msg.get("reply_to_message", {})
                        reply_to_id = reply_to.get("message_id") if reply_to else None
                        if reply_to_id == _question_message_id:
                            global _reply_text
                            _reply_text = text
                            _reply_event.set()
        except Exception:
            time.sleep(5)


# ── Quick test ────────────────────────────────────────────────────

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        print("Sending test message...")
        ok = notify("Agency communication test — all systems operational.", project="AutoAgent")
        print(f"Sent: {ok}")

        print("Sending session complete notification...")
        session_complete("cultivOS", 200, "WORK", True, agent="agronomist",
                         summary="Built irrigation scheduling page with farm/field selectors")
        print("Done.")
    elif len(sys.argv) > 1 and sys.argv[1] == "listen":
        print("Starting Telegram listener (Ctrl-C to stop)...")
        _send("🤖 Agency listener started. Send /help for commands.")
        start_listener()
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("Stopped.")
