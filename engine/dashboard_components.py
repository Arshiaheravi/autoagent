#!/usr/bin/env python3
"""Dashboard component renderers — comparison table, replay timeline, sparkline SVG, health endpoint."""
import json
import time
from datetime import date
from pathlib import Path


def render_replay_html(project_name: str, session_id: int, events: list[dict]) -> str:
    """Render session replay HTML — a timeline of tool calls with timestamps and error highlighting."""
    timeline_items = ""
    for ev in events:
        ts = ev.get("timestamp", "")
        # Extract HH:MM:SS from ISO timestamp
        time_str = ts[11:19] if len(ts) >= 19 else ts
        ev_type = ev.get("type", "unknown")
        action = ev.get("action", "")
        target = ev.get("target", "")
        error = ev.get("error", "")
        summary = ev.get("summary", "")

        # Determine CSS class
        error_class = " replay-error" if error else ""

        # Build description
        if ev_type == "session_start":
            desc = "Session Start"
        elif ev_type == "session_end":
            desc = f"Session End{' — ' + summary if summary else ''}"
        elif ev_type == "tool_use":
            desc = f"{action} {target}".strip()
        else:
            desc = ev_type

        error_html = f'<div class="replay-error-msg">{error}</div>' if error else ""

        timeline_items += f"""
        <div class="replay-event{error_class}">
            <div class="replay-time">{time_str}</div>
            <div class="replay-dot"></div>
            <div class="replay-content">
                <div class="replay-type">{ev_type}</div>
                <div class="replay-desc">{desc}</div>
                {error_html}
            </div>
        </div>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Session #{session_id} Replay — {project_name}</title>
<style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{ background: #0a0a0f; color: #e0e0e0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; padding: 2rem; }}
a {{ color: #7c5cfc; text-decoration: none; }}
a:hover {{ text-decoration: underline; }}
h1 {{ color: #fff; margin-bottom: 0.5rem; font-size: 1.8rem; }}
.subtitle {{ color: #7c5cfc; margin-bottom: 2rem; font-size: 0.9rem; }}
.replay-timeline {{ position: relative; padding-left: 2rem; }}
.replay-timeline::before {{
    content: ''; position: absolute; left: 0.9rem; top: 0; bottom: 0;
    width: 2px; background: #2a2a3a;
}}
.replay-event {{
    display: flex; align-items: flex-start; gap: 1rem; padding: 0.8rem 0;
    position: relative;
}}
.replay-event.replay-error .replay-dot {{ background: #ef4444; box-shadow: 0 0 8px #ef4444; }}
.replay-event.replay-error .replay-content {{ border-color: #ef4444; }}
.replay-time {{ font-family: monospace; font-size: 0.8rem; color: #888; min-width: 70px; }}
.replay-dot {{
    width: 12px; height: 12px; border-radius: 50%; background: #7c5cfc;
    flex-shrink: 0; margin-top: 0.2rem;
}}
.replay-content {{
    background: #14141f; border: 1px solid #2a2a3a; border-radius: 8px;
    padding: 0.8rem 1rem; flex: 1;
}}
.replay-type {{ font-size: 0.7rem; color: #888; text-transform: uppercase; margin-bottom: 0.3rem; }}
.replay-desc {{ font-size: 0.9rem; color: #e0e0e0; }}
.replay-error-msg {{ font-family: monospace; font-size: 0.8rem; color: #ef4444; margin-top: 0.4rem; padding: 0.4rem; background: #1a0a0a; border-radius: 4px; }}
.event-count {{ color: #888; font-size: 0.9rem; margin-bottom: 1.5rem; }}
</style>
</head>
<body>
<p><a href="?project={project_name}">← Back to {project_name}</a></p>
<h1>Session #{session_id} Replay</h1>
<p class="subtitle">{project_name} — Tool-by-Tool Activity</p>
<p class="event-count">{len(events)} events</p>
<div class="replay-timeline">
{timeline_items}
</div>
</body>
</html>"""


def render_comparison_html(projects: list[dict]) -> str:
    """Render a comparison table for 3+ projects — rows per project, columns for key metrics."""
    rows = ""
    for p in projects:
        name = p.get("name", "?")
        m = p.get("metrics", {})
        bl = p.get("backlog", {})
        sessions = m.get("total_sessions", 0)
        tests = m.get("latest_tests", 0)
        quality = m.get("avg_quality")
        quality_str = str(quality) if quality is not None else "—"
        trend = m.get("test_trend", [])
        sparkline = _sparkline_svg(trend) if len(trend) >= 2 else ""
        bl_total = bl.get("total", 0) or 1
        bl_done = bl.get("done", 0)
        progress = int((bl_done / bl_total) * 100)
        rows += f"""
        <tr>
            <td><a href="?project={name}">{name}</a></td>
            <td>{sessions}</td>
            <td>{tests} {sparkline}</td>
            <td>{quality_str}</td>
            <td>{progress}%</td>
        </tr>"""

    return f"""<div class="comparison-section">
<h3 style="color:#888; margin-bottom:0.8rem;">Project Comparison</h3>
<table class="comparison-table">
<tr><th>Project</th><th>Sessions</th><th>Tests</th><th>Quality</th><th>Progress</th></tr>
{rows}
</table>
</div>"""


def _sparkline_svg(values: list, width: int = 120, height: int = 30) -> str:
    """Generate an inline SVG sparkline from a list of numbers."""
    if not values or len(values) < 2:
        return ""
    mn, mx = min(values), max(values)
    rng = mx - mn or 1
    step = width / (len(values) - 1)
    points = []
    for i, v in enumerate(values):
        x = round(i * step, 1)
        y = round(height - ((v - mn) / rng) * (height - 4) - 2, 1)
        points.append(f"{x},{y}")
    polyline = " ".join(points)
    return (
        f'<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
        f'<polyline points="{polyline}" fill="none" stroke="#7c5cfc" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
        f'</svg>'
    )


def render_agents_html(agents: list[dict]) -> str:
    """Render /agents page — bar chart of success rates, session counts, quality scores."""
    if not agents:
        return """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Agent Performance</title>
<style>body{background:#0a0a0f;color:#e0e0e0;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;padding:2rem;}
h1{color:#7c5cfc;margin-bottom:1rem;}</style></head>
<body><p><a href="/" style="color:#7c5cfc;">← Back</a></p><h1>Agent Performance</h1>
<p style="color:#555;font-style:italic;">No agent data yet. Run some sessions first.</p></body></html>"""

    max_sessions = max(a.get("total_sessions", 1) for a in agents) or 1
    rows = ""
    for a in agents:
        name = a.get("name", "?")
        project = a.get("project", "")
        total = a.get("total_sessions", 0)
        ok = a.get("successful", 0)
        fail = a.get("failed", 0)
        rate = a.get("success_rate", 0)
        quality = a.get("avg_quality")
        q_str = f"{quality:.0f}" if quality is not None else "—"
        pct = int(rate * 100)
        bar_w = int((total / max_sessions) * 100)
        bar_color = "#22c55e" if pct >= 80 else "#f59e0b" if pct >= 50 else "#ef4444"

        rows += f"""<tr>
<td><strong>{name}</strong><br><span style="color:#555;font-size:0.75rem;">{project}</span></td>
<td>{total}</td><td>{ok}</td><td>{fail}</td>
<td><span style="color:{bar_color};font-weight:600;">{pct}%</span></td>
<td>{q_str}</td>
<td><div style="background:#2a2a3a;border-radius:4px;height:18px;width:120px;">
<div style="background:{bar_color};border-radius:4px;height:18px;width:{bar_w}%;"></div></div></td>
</tr>"""

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Agent Performance — AutoAgent</title>
<style>
*{{margin:0;padding:0;box-sizing:border-box;}}
body{{background:#0a0a0f;color:#e0e0e0;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;padding:2rem;}}
a{{color:#7c5cfc;text-decoration:none;}} a:hover{{text-decoration:underline;}}
h1{{color:#7c5cfc;margin-bottom:0.5rem;font-size:1.8rem;}}
.subtitle{{color:#888;margin-bottom:2rem;font-size:0.9rem;}}
table{{width:100%;border-collapse:collapse;background:#14141f;border:1px solid #2a2a3a;border-radius:12px;}}
th{{text-align:left;color:#888;font-size:0.8rem;padding:0.7rem;border-bottom:1px solid #222;}}
td{{padding:0.7rem;border-bottom:1px solid #1a1a2a;font-size:0.9rem;}}
</style></head>
<body>
<p><a href="/">← Back to Dashboard</a></p>
<h1>Agent Performance</h1>
<p class="subtitle">{len(agents)} agents across all projects</p>
<table>
<tr><th>Agent</th><th>Sessions</th><th>OK</th><th>Fail</th><th>Success</th><th>Quality</th><th>Activity</th></tr>
{rows}
</table>
</body></html>"""


# Module-level start time for uptime calculation
_START_TIME = time.monotonic()


def get_health_data() -> dict:
    """Return system health vitals as a dict — pure function over registry state.

    Keys: uptime_seconds, sessions_today, tests_passing, daily_cost, active_projects.
    """
    from registry import list_projects, get

    projects = list_projects()
    today_str = date.today().isoformat()
    sessions_today = 0
    tests_passing = 0
    daily_cost = 0.0

    for p in projects:
        try:
            ctx = get(p["name"])
        except KeyError:
            continue

        # Count today's sessions
        if ctx.sessions_file.exists():
            try:
                sessions = json.loads(ctx.sessions_file.read_text(encoding="utf-8"))
                for s in sessions:
                    if s.get("date") == today_str:
                        sessions_today += 1
                # Latest test count from most recent session with test data
                for s in reversed(sessions):
                    after = s.get("tests", {}).get("after")
                    if after is not None:
                        tests_passing += after
                        break
            except Exception:
                pass

        # Daily cost from budget file
        if ctx.budget_file.exists():
            try:
                budget = json.loads(ctx.budget_file.read_text(encoding="utf-8"))
                daily_cost += budget.get(today_str, 0.0)
            except Exception:
                pass

    return {
        "uptime_seconds": round(time.monotonic() - _START_TIME, 1),
        "sessions_today": sessions_today,
        "tests_passing": tests_passing,
        "daily_cost": round(daily_cost, 2),
        "active_projects": len(projects),
    }
