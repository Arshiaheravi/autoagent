#!/usr/bin/env python3
"""Terminal director shell — chat with the agency from a dedicated terminal."""
import html
import re

from director_brain import ask_brain
from director_helpers import handle_command


_TAG_RE = re.compile(r"</?[^>]+>")


def _normalize_command(text: str) -> str:
    """Lowercase the slash command token but preserve the rest of the input."""
    parts = text.strip().split(maxsplit=1)
    head = parts[0].lower()
    return head if len(parts) == 1 else f"{head} {parts[1]}"


def render_terminal(text: str) -> str:
    """Convert Telegram-style HTML output into terminal-friendly plain text."""
    clean = html.unescape(text or "")
    for tag in ("<b>", "</b>", "<i>", "</i>", "<code>", "</code>"):
        clean = clean.replace(tag, "")
    clean = clean.replace("<pre>", "\n").replace("</pre>", "\n")
    clean = clean.replace("<br>", "\n").replace("<br/>", "\n").replace("<br />", "\n")
    clean = _TAG_RE.sub("", clean)
    return clean.strip()


def route_input(text: str) -> str | None:
    """Route one terminal input line to the agency and return a printable reply."""
    stripped = text.strip()
    if not stripped:
        return ""
    if stripped.lower() in ("quit", "exit", "/quit", "/exit", ":q"):
        return None
    if stripped.startswith("/"):
        return handle_command(_normalize_command(stripped))
    return ask_brain(stripped)


def status_text(text: str) -> str:
    """Return the transient status label for a user input."""
    stripped = text.strip()
    if not stripped or stripped.lower() in ("quit", "exit", "/quit", "/exit", ":q"):
        return ""
    return "processing..." if stripped.startswith("/") else "thinking..."


def main():
    print("AutoAgent Director Shell")
    print("Free text goes to the multi-model brain. Type /help for commands. Type /quit to leave.\n")
    while True:
        try:
            user_input = input("agency> ")
        except (EOFError, KeyboardInterrupt):
            print("\nDirector offline.")
            break

        label = status_text(user_input)
        if label:
            print(label, flush=True)

        response = route_input(user_input)
        if response is None:
            print("Director offline.")
            break
        if response:
            print(render_terminal(response))
            print()


if __name__ == "__main__":
    main()
