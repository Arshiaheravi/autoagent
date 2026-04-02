"""Command handling + background listener for Telegram comms.

Split from comms.py to keep both files under the 300-line hard rule.
"""
import json
import logging
import threading
import time

import requests

logger = logging.getLogger(__name__)


def _get_comms():
    """Late import to avoid circular dependency (comms ↔ comms_handlers)."""
    import comms
    return comms


# ── Command Handler ───────────────────────────────────────────────

def _handle_command(text: str):
    """Handle slash commands from Seb."""
    c = _get_comms()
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
            lines.append(f"\n🔄 Auto-run: {'PAUSED' if c.is_paused() else 'ACTIVE'}")
            c._send("\n".join(lines))
        except Exception as e:
            c._send(f"Error getting status: {e}")

    elif cmd == "/backlog":
        try:
            from registry import list_projects, get
            for p in list_projects():
                ctx = get(p["name"])
                bf = ctx.memory_dir / "backlog.md"
                if bf.exists():
                    text = bf.read_text(encoding="utf-8")
                    items = [l.strip() for l in text.splitlines()
                             if l.strip().startswith("### ") or l.strip().startswith("- [ ]")][:5]
                    if items:
                        c._send(f"📋 <b>{p['name']}</b> backlog:\n" + "\n".join(f"  {i[:80]}" for i in items))
        except Exception as e:
            c._send(f"Error: {e}")

    elif cmd == "/pause":
        c.set_paused(True)
        c._send("⏸ Agency PAUSED. No autonomous sessions will run. Send /resume to restart.")

    elif cmd == "/resume":
        c.set_paused(False)
        c._send("▶️ Agency RESUMED. Autonomous sessions active.")

    elif cmd == "/help":
        c._send(
            "🤖 <b>AutoAgent Commands</b>\n\n"
            "/status — Agency status across all projects\n"
            "/backlog — Current task backlogs\n"
            "/pause — Pause autonomous sessions\n"
            "/resume — Resume autonomous sessions\n"
            "/help — This message\n\n"
            "<i>Reply to any agent message to respond directly.</i>"
        )

    else:
        c._send(f"Unknown command: {cmd}\nSend /help for options.")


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
    c = _get_comms()
    last_update_id = 0
    try:
        resp = requests.get(f"{c.API_BASE}/getUpdates", params={"limit": 1, "offset": -1}, timeout=c.TIMEOUT)
        data = resp.json()
        if data.get("ok") and data.get("result"):
            last_update_id = data["result"][-1]["update_id"]
    except Exception:
        pass

    while True:
        try:
            resp = requests.get(f"{c.API_BASE}/getUpdates", params={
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

                    if chat_id == c.CHAT_ID and text and text.startswith("/"):
                        _handle_command(text)
                    elif (chat_id == c.CHAT_ID and text and c._pending_question
                          and c._question_message_id is not None):
                        reply_to = msg.get("reply_to_message", {})
                        reply_to_id = reply_to.get("message_id") if reply_to else None
                        if reply_to_id == c._question_message_id:
                            c._reply_text = text
                            c._reply_event.set()
        except Exception:
            time.sleep(5)
