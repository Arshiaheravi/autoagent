"""
AutoAgent Live Monitor
Run: py -X utf8 autoagent/monitor.py
Shows real-time status of the autoagent — sessions, tasks, errors, meta-agent.
Auto-launched by run.py in a new terminal window.
"""

import json
import time
import sys
import io
import re
from pathlib import Path
from datetime import datetime

# Force UTF-8 output on Windows so emoji/unicode never crash the terminal
if sys.stdout.encoding and sys.stdout.encoding.lower() not in ("utf-8", "utf8"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
if sys.stderr.encoding and sys.stderr.encoding.lower() not in ("utf-8", "utf8"):
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

from rich.console import Console
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich import box

AGENT_DIR = Path(__file__).parent
ROOT      = AGENT_DIR.parent

# Force UTF-8 console — prevents cp1252 crash on Windows
console = Console(force_terminal=True, highlight=False)

# ── helpers ───────────────────────────────────────────────────────────────────

def _read(path: Path, default="") -> str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore").strip()
    except Exception:
        return default

def _read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8", errors="ignore"))
    except Exception:
        return {}

def _age(path: Path) -> str:
    try:
        secs = time.time() - path.stat().st_mtime
        if secs < 60:   return f"{int(secs)}s ago"
        if secs < 3600: return f"{int(secs//60)}m ago"
        return f"{int(secs//3600)}h ago"
    except Exception:
        return "?"

def _strip_emoji(text: str) -> str:
    """Replace common emoji with ASCII equivalents so cp1252 never sees them."""
    replacements = {
        "✅": "[OK]", "❌": "[X]", "⚠️": "[!]", "✓": "[OK]",
        "✗": "[X]",  "→": "->",   "←": "<-",  "●": "*",
        "○": "-",    "■": "#",    "▶": ">",    "◆": "*",
    }
    for emoji, ascii_eq in replacements.items():
        text = text.replace(emoji, ascii_eq)
    return text

# ── panels ────────────────────────────────────────────────────────────────────

def build_status_panel() -> Panel:
    metrics  = _read_json(AGENT_DIR / "growth_metrics.json")
    mode_raw = _read_json(AGENT_DIR / "backend_mode.json")
    mode     = mode_raw.get("mode", "unknown").upper()

    total    = metrics.get("total_sessions", 0)
    meta_s   = metrics.get("meta_sessions", 0)
    meta_i   = len(metrics.get("meta_improvements", []))
    # Find last entry that actually has a score (history mixes score + improvement entries)
    _qh = [e for e in metrics.get("quality_score_history", []) if "score" in e]
    quality  = _qh[-1].get("score", "?") if _qh else "?"

    # rate limit check
    rl_file = AGENT_DIR / "rate_limit.json"
    rl_text = ""
    if rl_file.exists():
        rl = _read_json(rl_file)
        retry = rl.get("retry_after", "")
        if retry:
            try:
                rt = datetime.fromisoformat(retry)
                secs = max(0, int((rt - datetime.now()).total_seconds()))
                if secs > 0:
                    rl_text = f"\n[bold red]  RATE LIMITED — resumes in {secs//60}m {secs%60}s[/bold red]"
            except Exception:
                pass

    t = Table.grid(padding=(0, 2))
    t.add_column(style="dim")
    t.add_column()
    t.add_row("Mode",              f"[cyan]{mode}[/cyan]")
    t.add_row("Sessions done",     f"[green]{total}[/green] product  |  [blue]{meta_s}[/blue] meta")
    t.add_row("Meta improvements", f"[yellow]{meta_i}[/yellow]")
    q_color = "green" if isinstance(quality, (int, float)) and quality >= 7 else "yellow"
    t.add_row("Quality score",     f"[{q_color}]{quality}/10[/]")
    if rl_text:
        t.add_row("", rl_text)

    return Panel(t, title="[bold]AutoAgent Status[/bold]", border_style="blue", padding=(0, 1))


def build_current_panel() -> Panel:
    task = _read(AGENT_DIR / "current_task.md")
    if not task:
        body = "[dim]No active task[/dim]"
    else:
        lines = task.splitlines()
        if len(lines) > 20:
            lines = ["[dim]...[/dim]"] + lines[-20:]
        body = "\n".join(_strip_emoji(l) for l in lines)
    return Panel(body, title="[bold]Current Task[/bold]", border_style="green", padding=(0, 1))


def build_activity_panel() -> Panel:
    log   = _read(AGENT_DIR / "activity_log.md")
    lines = log.splitlines()
    out   = []
    for line in lines[-35:]:
        line = _strip_emoji(line)
        if line.startswith("## Session"):
            out.append(f"[bold cyan]{line}[/bold cyan]")
        elif any(k in line.lower() for k in ["error", "timeout", "crashed"]):
            out.append(f"[bold red]{line}[/bold red]")
        elif any(k in line.lower() for k in ["done", "pass", "[ok]"]):
            out.append(f"[green]{line}[/green]")
        elif line.startswith("**"):
            out.append(f"[yellow]{line}[/yellow]")
        else:
            out.append(line)

    age = _age(AGENT_DIR / "activity_log.md")
    return Panel(
        "\n".join(out) if out else "[dim]No activity yet[/dim]",
        title=f"[bold]Activity Log[/bold]  [dim](updated {age})[/dim]",
        border_style="yellow",
        padding=(0, 1),
    )


def build_meta_panel() -> Panel:
    findings = _read(AGENT_DIR / "meta" / "findings.md")
    lines    = findings.splitlines()[-20:]
    age      = _age(AGENT_DIR / "meta" / "findings.md")
    out      = []
    for line in lines:
        line = _strip_emoji(line)
        if "CRITICAL" in line or "ERROR" in line:
            out.append(f"[red]{line}[/red]")
        elif line.startswith("#"):
            out.append(f"[bold magenta]{line}[/bold magenta]")
        else:
            out.append(line)
    return Panel(
        "\n".join(out) if out else "[dim]No meta findings yet[/dim]",
        title=f"[bold]Meta-Agent Findings[/bold]  [dim](updated {age})[/dim]",
        border_style="magenta",
        padding=(0, 1),
    )


def build_errors_panel() -> Panel:
    sources  = [AGENT_DIR / "activity_log.md", AGENT_DIR / "knowledge.md"]
    keywords = ["error", "timeout", "crashed", "failed", "traceback", "rate limit", "quota"]
    errors   = []
    for src in sources:
        for line in _read(src).splitlines():
            if any(k in line.lower() for k in keywords):
                errors.append(f"[dim]{src.name}[/dim]  {_strip_emoji(line.strip())}")

    errors = errors[-15:]
    out    = []
    for e in errors:
        if any(k in e.lower() for k in ["timeout", "crashed", "traceback"]):
            out.append(f"[bold red]{e}[/bold red]")
        elif any(k in e.lower() for k in ["rate limit", "quota"]):
            out.append(f"[yellow]{e}[/yellow]")
        else:
            out.append(f"[red]{e}[/red]")

    return Panel(
        "\n".join(out) if out else "[dim green]No errors detected[/dim green]",
        title="[bold]Errors / Timeouts / Warnings[/bold]",
        border_style="red",
        padding=(0, 1),
    )


def build_live_panel() -> Panel:
    log_file = AGENT_DIR / "claude_live.log"
    if not log_file.exists():
        return Panel(
            "[dim]Waiting for agent to start...[/dim]",
            title="[bold]Live Claude Output[/bold]",
            border_style="bright_green",
            padding=(0, 1),
        )

    lines = _read(log_file).splitlines()
    age   = _age(log_file)

    is_active = bool(lines) and "Session ended" not in lines[-1]
    status    = "[bold green]>> RUNNING[/bold green]" if is_active else "[dim]-- idle[/dim]"

    out = []
    for line in lines[-30:]:
        line = _strip_emoji(line)
        if line.startswith("==="):
            out.append(f"[dim cyan]{line}[/dim cyan]")
        elif any(k in line.lower() for k in ["error", "timeout", "failed", "crash"]):
            out.append(f"[bold red]{line}[/bold red]")
        elif any(k in line.lower() for k in ["done", "complete", "passed", "success"]):
            out.append(f"[green]{line}[/green]")
        elif any(k in line.lower() for k in ["warning", "rate limit", "quota"]):
            out.append(f"[yellow]{line}[/yellow]")
        else:
            out.append(line)

    content = "\n".join(out) if out else "[dim]No output yet[/dim]"
    return Panel(
        content,
        title=f"[bold]Live Claude Output[/bold]  {status}  [dim](updated {age})[/dim]",
        border_style="bright_green",
        padding=(0, 1),
    )


def build_keys_panel() -> Panel:
    content = _read(AGENT_DIR / "KEYS_NEEDED.md")
    lines   = content.splitlines()
    out     = []
    for line in lines:
        line = _strip_emoji(line)
        if "[X]" in line:
            out.append(f"[red]{line}[/red]")
        elif "[OK]" in line:
            out.append(f"[green]{line}[/green]")
        elif "[!]" in line:
            out.append(f"[yellow]{line}[/yellow]")
        else:
            out.append(line)
    return Panel(
        "\n".join(out[-20:]) if out else "[dim]No keys needed yet[/dim]",
        title="[bold]API Keys Needed[/bold]",
        border_style="cyan",
        padding=(0, 1),
    )


# ── layout ────────────────────────────────────────────────────────────────────

def make_layout() -> Layout:
    layout = Layout()
    layout.split_column(
        Layout(name="top",    size=8),
        Layout(name="middle", size=30),
        Layout(name="bottom", size=20),
    )
    layout["top"].split_row(
        Layout(name="status", ratio=1),
        Layout(name="keys",   ratio=2),
    )
    layout["middle"].split_row(
        Layout(name="live",     ratio=3),
        Layout(name="activity", ratio=2),
    )
    layout["bottom"].split_row(
        Layout(name="errors",  ratio=2),
        Layout(name="current", ratio=1),
        Layout(name="meta",    ratio=2),
    )
    return layout


def render(layout: Layout):
    layout["status"].update(build_status_panel())
    layout["keys"].update(build_keys_panel())
    layout["live"].update(build_live_panel())
    layout["activity"].update(build_activity_panel())
    layout["errors"].update(build_errors_panel())
    layout["current"].update(build_current_panel())
    layout["meta"].update(build_meta_panel())


# ── main ──────────────────────────────────────────────────────────────────────

def main():
    layout = make_layout()

    console.print(Panel(
        "[bold cyan]AutoAgent Live Monitor[/bold cyan]  —  refreshes every 5s  |  Ctrl+C to exit",
        border_style="cyan",
    ))

    try:
        with Live(layout, console=console, refresh_per_second=0.2, screen=True) as live:
            while True:
                try:
                    render(layout)
                except Exception:
                    pass  # never crash the monitor
                time.sleep(5)
    except KeyboardInterrupt:
        console.print("\n[dim]Monitor stopped.[/dim]")


if __name__ == "__main__":
    main()
