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
import logging
import os
import time

import requests

from director_helpers import (
    get_agency_context,
    handle_command,
    ask_claude,
    _fallback_answer,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(name)s | %(levelname)s | %(message)s"
)
logger = logging.getLogger("director")

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = int(os.environ.get("TELEGRAM_CHAT_ID", "0"))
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


def handle_message(text: str) -> str:
    """Process a message from Seb and return a response.

    Uses Claude CLI for complex questions, built-in handlers for commands.
    """
    text_lower = text.strip().lower()

    # Check if intake is active — route answers to intake flow
    try:
        from telegram_intake import is_intake_active, process_intake_answer, cancel_intake
        if is_intake_active(CHAT_ID):
            if text_lower in ("/cancel", "cancel"):
                return cancel_intake(CHAT_ID)
            return process_intake_answer(CHAT_ID, text.strip())
    except Exception:
        pass

    # Quick commands (no Claude needed)
    if text_lower.startswith("/"):
        return handle_command(text_lower)

    # Answer from DB + built-in intelligence (no Claude CLI — it conflicts with active sessions)
    return _fallback_answer(text)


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
