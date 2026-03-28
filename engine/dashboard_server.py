#!/usr/bin/env python3
"""Dashboard server — serves project data and live dashboard HTML."""
import json
import re
import time
from pathlib import Path
from typing import Optional

from registry import list_projects, get, AGENCY_HOME
from orchestrator import list_agents

def resolve_sse_events_file(project_name: Optional[str]) -> Optional[Path]:
    """Resolve the events file for a project. Returns None if project is missing or unknown."""
    if not project_name:
        return None
    try:
        ctx = get(project_name)
        return ctx.events_file
    except KeyError:
        return None


# Deprecated — kept for backwards compat with existing tests that set it directly.
# New code should use resolve_sse_events_file() instead.
SSE_EVENTS_FILE: Optional[Path] = None


def get_projects_data() -> list[dict]:
    """Get summary data for all registered projects."""
    return list_projects()


def get_project_detail(name: str) -> Optional[dict]:
    """Get full detail for a single project — sessions, metrics, backlog, agents."""
    try:
        ctx = get(name)
    except KeyError:
        return None

    # Sessions
    sessions = []
    if ctx.sessions_file.exists():
        try:
            sessions = json.loads(ctx.sessions_file.read_text(encoding="utf-8"))
        except Exception:
            pass

    # Metrics
    work_sessions = [s for s in sessions if s.get("type") == "work"]
    test_trend = []
    for s in sessions:
        tests = s.get("tests", {})
        after = tests.get("after")
        if after is not None:
            test_trend.append(after)

    latest_tests = test_trend[-1] if test_trend else 0

    # Quality score average from last 5 scored sessions
    scored = [s for s in sessions if s.get("quality", {}).get("score") is not None]
    avg_quality = None
    if scored:
        last5 = scored[-5:]
        avg_quality = round(sum(s["quality"]["score"] for s in last5) / len(last5))

    metrics = {
        "total_sessions": len(sessions),
        "work_sessions": len(work_sessions),
        "latest_tests": latest_tests,
        "test_trend": test_trend,
        "avg_quality": avg_quality,
    }

    # Backlog
    backlog_stats = {"total": 0, "done": 0, "remaining": 0}
    bl = ctx.memory_dir / "backlog.md"
    if bl.exists():
        content = bl.read_text(encoding="utf-8")
        checked = len(re.findall(r'- \[x\]', content))
        unchecked = len(re.findall(r'- \[ \]', content))
        backlog_stats = {
            "total": checked + unchecked,
            "done": checked,
            "remaining": unchecked,
        }

    # Agents
    agents = list_agents(ctx)

    return {
        "name": name,
        "sessions": sessions,
        "metrics": metrics,
        "backlog": backlog_stats,
        "agents": agents,
    }


def render_dashboard_html(projects: list[dict]) -> str:
    """Render the multi-project overview HTML."""
    project_cards = ""
    for p in projects:
        project_cards += f"""
        <div class="project-card" onclick="window.location='?project={p['name']}'">
            <h2>{p['name']}</h2>
            <div class="stat">Sessions: {p['sessions']}</div>
            <div class="stat path">{p['path']}</div>
        </div>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AutoAgent Agency</title>
<style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{ background: #0a0a0f; color: #e0e0e0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; padding: 2rem; }}
h1 {{ color: #7c5cfc; margin-bottom: 2rem; font-size: 1.8rem; }}
.projects {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 1.5rem; }}
.project-card {{
    background: #14141f; border: 1px solid #2a2a3a; border-radius: 12px;
    padding: 1.5rem; cursor: pointer; transition: border-color 0.2s, transform 0.2s;
}}
.project-card:hover {{ border-color: #7c5cfc; transform: translateY(-2px); }}
.project-card h2 {{ color: #fff; margin-bottom: 0.8rem; font-size: 1.3rem; }}
.stat {{ color: #888; font-size: 0.9rem; margin: 0.3rem 0; }}
.path {{ font-family: monospace; font-size: 0.75rem; color: #555; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
.empty {{ color: #555; font-style: italic; margin-top: 2rem; }}
</style>
</head>
<body>
<h1>AutoAgent Agency</h1>
<div class="projects">
{project_cards if project_cards else '<p class="empty">No projects registered. Run: autoagent intake "your idea"</p>'}
</div>
</body>
</html>"""


def render_project_html(detail: dict) -> str:
    """Render the single project deep view HTML."""
    name = detail["name"]
    m = detail["metrics"]
    bl = detail["backlog"]
    agents = detail["agents"]
    sessions = detail["sessions"]

    # Build timeline nodes
    timeline_html = ""
    for s in sessions:
        stype = s.get("type", "work")
        color = {"work": "#3b82f6", "meta": "#f59e0b", "brain": "#a855f7", "deep": "#ec4899"}.get(stype, "#666")
        tests_after = s.get("tests", {}).get("after", "?")
        timeline_html += f"""
        <div class="timeline-node" style="--color: {color}" title="#{s.get('session','')} {stype}: {s.get('summary','')}">
            <div class="node-dot"></div>
            <div class="node-label">#{s.get('session','')}</div>
            <div class="node-tests">{tests_after} tests</div>
        </div>"""

    # Agent badges
    agent_html = "".join(f'<span class="agent-badge">{a["name"]}</span>' for a in agents)

    # Test trend for sparkline (inline SVG)
    trend = m.get("test_trend", [])
    sparkline = _sparkline_svg(trend) if trend else ""

    # Backlog progress
    bl_total = bl["total"] or 1
    bl_pct = int((bl["done"] / bl_total) * 100)

    # Session table
    session_rows = ""
    for s in reversed(sessions[-10:]):
        stype = s.get("type", "work")
        badge_class = f"badge-{stype}"
        tests = s.get("tests", {})
        q_score = s.get("quality", {}).get("score", "—")
        screenshot = s.get("screenshot_path", "")
        screenshot_cell = f'<img src="{screenshot}" class="screenshot-thumb" alt="Screenshot">' if screenshot else ""
        session_rows += f"""
        <tr>
            <td>#{s.get('session','')}</td>
            <td><span class="badge {badge_class}">{stype}</span></td>
            <td>{s.get('summary', '')[:60]}</td>
            <td>{tests.get('before', '?')} → {tests.get('after', '?')}</td>
            <td>{q_score}</td>
            <td>{screenshot_cell}</td>
            <td>{s.get('date', '')}</td>
        </tr>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{name} — AutoAgent Agency</title>
<style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{ background: #0a0a0f; color: #e0e0e0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; padding: 2rem; }}
a {{ color: #7c5cfc; text-decoration: none; }}
a:hover {{ text-decoration: underline; }}
h1 {{ color: #fff; margin-bottom: 0.5rem; font-size: 1.8rem; }}
.subtitle {{ color: #7c5cfc; margin-bottom: 2rem; font-size: 0.9rem; }}

/* Metrics cards */
.metrics {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 1rem; margin-bottom: 2rem; }}
.metric-card {{
    background: #14141f; border: 1px solid #2a2a3a; border-radius: 12px; padding: 1.2rem;
}}
.metric-value {{ font-size: 2rem; font-weight: 700; color: #fff; }}
.metric-label {{ font-size: 0.8rem; color: #888; margin-top: 0.3rem; }}
.metric-trend {{ margin-top: 0.5rem; }}

/* Timeline */
.timeline {{ display: flex; gap: 0.5rem; overflow-x: auto; padding: 1rem 0; margin-bottom: 2rem; }}
.timeline-node {{
    display: flex; flex-direction: column; align-items: center; min-width: 60px; cursor: default;
}}
.node-dot {{ width: 14px; height: 14px; border-radius: 50%; background: var(--color); margin-bottom: 0.3rem; }}
.node-label {{ font-size: 0.7rem; color: #888; }}
.node-tests {{ font-size: 0.65rem; color: #555; }}

/* Agents */
.agents {{ margin-bottom: 2rem; }}
.agent-badge {{
    display: inline-block; background: #1e1e2e; border: 1px solid #333; border-radius: 6px;
    padding: 0.3rem 0.7rem; margin: 0.2rem; font-size: 0.8rem; color: #aaa;
}}

/* Backlog progress */
.progress-bar {{ background: #1e1e2e; border-radius: 8px; height: 24px; overflow: hidden; margin-bottom: 2rem; }}
.progress-fill {{ height: 100%; background: linear-gradient(90deg, #7c5cfc, #3b82f6); border-radius: 8px; transition: width 0.5s; display: flex; align-items: center; padding-left: 0.5rem; font-size: 0.75rem; color: #fff; font-weight: 600; }}

/* Session table */
table {{ width: 100%; border-collapse: collapse; }}
th {{ text-align: left; color: #888; font-size: 0.8rem; padding: 0.5rem; border-bottom: 1px solid #222; }}
td {{ padding: 0.6rem 0.5rem; border-bottom: 1px solid #1a1a2a; font-size: 0.85rem; }}
.badge {{ padding: 0.15rem 0.5rem; border-radius: 4px; font-size: 0.7rem; font-weight: 600; text-transform: uppercase; }}
.badge-work {{ background: #1e3a5f; color: #60a5fa; }}
.badge-meta {{ background: #3d2e0a; color: #fbbf24; }}
.badge-brain {{ background: #2e1065; color: #c084fc; }}
.badge-deep {{ background: #4a0e2e; color: #f472b6; }}

/* Active session panel */
.active-session {{
    background: #14141f; border: 1px solid #2a2a3a; border-radius: 12px;
    padding: 1.2rem; margin-bottom: 2rem;
}}
.active-session-header {{
    display: flex; align-items: center; gap: 0.5rem; font-size: 0.9rem; color: #aaa; margin-bottom: 0.5rem;
}}
.pulse {{
    width: 10px; height: 10px; border-radius: 50%; background: #555;
    display: inline-block;
}}
.active-session.running .pulse {{
    background: #22c55e; box-shadow: 0 0 6px #22c55e;
    animation: pulse-glow 1.5s ease-in-out infinite;
}}
@keyframes pulse-glow {{
    0%, 100% {{ opacity: 1; }}
    50% {{ opacity: 0.4; }}
}}
.active-session-body {{
    font-family: monospace; font-size: 0.8rem; color: #666;
}}

/* Screenshot thumbnails */
.screenshot-thumb {{
    width: 60px; height: auto; border-radius: 4px; border: 1px solid #333;
    cursor: pointer; transition: transform 0.2s;
}}
.screenshot-thumb:hover {{ transform: scale(3); z-index: 10; position: relative; }}

/* Sparkline */
.sparkline svg {{ vertical-align: middle; }}
</style>
</head>
<body>
<p><a href="?">← All Projects</a></p>
<h1>{name}</h1>
<p class="subtitle">AutoAgent Agency — Live Build Progress</p>

<div class="metrics">
    <div class="metric-card">
        <div class="metric-value">{m['total_sessions']}</div>
        <div class="metric-label">Total Sessions</div>
    </div>
    <div class="metric-card">
        <div class="metric-value">{m['work_sessions']}</div>
        <div class="metric-label">Work Sessions</div>
    </div>
    <div class="metric-card">
        <div class="metric-value">{m['latest_tests']}</div>
        <div class="metric-label">Tests Passing</div>
        <div class="metric-trend sparkline">{sparkline}</div>
    </div>
    <div class="metric-card">
        <div class="metric-value">{bl['remaining']}</div>
        <div class="metric-label">Tasks Remaining</div>
    </div>
    <div class="metric-card">
        <div class="metric-value">{m.get('avg_quality') if m.get('avg_quality') is not None else '—'}</div>
        <div class="metric-label">Avg Quality Score</div>
    </div>
</div>

<div id="active-session" class="active-session">
    <div class="active-session-header">
        <span class="pulse"></span>
        <span>Live Session</span>
    </div>
    <div class="active-session-body">Waiting for next session…</div>
</div>

<h3 style="color:#888; margin-bottom:0.5rem;">Build Timeline</h3>
<div class="timeline">{timeline_html}</div>

<h3 style="color:#888; margin-bottom:0.5rem;">Backlog Progress</h3>
<div class="progress-bar">
    <div class="progress-fill" style="width:{bl_pct}%">{bl['done']}/{bl['total']}</div>
</div>

<h3 style="color:#888; margin-bottom:0.5rem;">Agent Team</h3>
<div class="agents">{agent_html if agent_html else '<span style="color:#555">No agents defined</span>'}</div>

<h3 style="color:#888; margin-bottom:0.5rem;">Recent Sessions</h3>
<table>
<tr><th>#</th><th>Type</th><th>Summary</th><th>Tests</th><th>Quality</th><th>Screenshot</th><th>Date</th></tr>
{session_rows}
</table>

<div id="live-events" style="margin-top:2rem;">
<h3 style="color:#888; margin-bottom:0.5rem;">Live Activity</h3>
<div id="event-feed" style="background:#14141f; border:1px solid #2a2a3a; border-radius:12px; padding:1rem; max-height:200px; overflow-y:auto; font-family:monospace; font-size:0.8rem; color:#aaa;"></div>
</div>

<script>
// SSE live event stream
(function() {{
    var feed = document.getElementById('event-feed');
    if (typeof EventSource !== 'undefined') {{
        var es = new EventSource('/events?project={name}');
        var panel = document.getElementById('active-session');
        var panelBody = panel.querySelector('.active-session-body');
        es.onmessage = function(e) {{
            try {{
                var ev = JSON.parse(e.data);
                var line = document.createElement('div');
                line.textContent = (ev.type || 'event') + ': ' + (ev.action || ev.summary || JSON.stringify(ev));
                feed.insertBefore(line, feed.firstChild);
                if (feed.children.length > 50) feed.removeChild(feed.lastChild);
                // Update active session panel
                if (ev.type === 'session_start') {{
                    panel.classList.add('running');
                    panelBody.textContent = 'Session #' + (ev.session || '?') + ' started…';
                }} else if (ev.type === 'session_end') {{
                    panel.classList.remove('running');
                    panelBody.textContent = ev.summary || 'Session completed.';
                }} else if (ev.type === 'tool_use') {{
                    panel.classList.add('running');
                    panelBody.textContent = (ev.action || 'working') + ' ' + (ev.target || '');
                }}
            }} catch(err) {{}}
        }};
        es.onerror = function() {{
            // Fallback: reload on disconnect
            setTimeout(function() {{ location.reload(); }}, 30000);
        }};
    }} else {{
        // Fallback for browsers without SSE
        setTimeout(function() {{ location.reload(); }}, 30000);
    }}
}})();
</script>
</body>
</html>"""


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


def handle_sse(handler, _shutdown_event=None, events_file=None):
    """Handle an SSE connection — stream new events from the JSONL file.

    Args:
        handler: BaseHTTPRequestHandler instance
        _shutdown_event: optional threading.Event for clean test shutdown
        events_file: Path to the JSONL events file. Falls back to SSE_EVENTS_FILE global.
    """
    handler.send_response(200)
    handler.send_header("Content-Type", "text/event-stream")
    handler.send_header("Cache-Control", "no-cache")
    handler.send_header("Connection", "keep-alive")
    handler.send_header("Access-Control-Allow-Origin", "*")
    handler.end_headers()

    if events_file is None:
        events_file = SSE_EVENTS_FILE
    last_pos = 0
    if events_file and events_file.exists():
        last_pos = events_file.stat().st_size

    try:
        while not (_shutdown_event and _shutdown_event.is_set()):
            if events_file and events_file.exists():
                size = events_file.stat().st_size
                if size > last_pos:
                    with open(events_file, "r", encoding="utf-8") as f:
                        f.seek(last_pos)
                        new_data = f.read()
                        last_pos = f.tell()
                    for line in new_data.strip().split("\n"):
                        if line.strip():
                            handler.wfile.write(f"data: {line}\n\n".encode("utf-8"))
                            handler.wfile.flush()
            time.sleep(0.3)
    except (BrokenPipeError, ConnectionResetError, OSError):
        pass


def serve(host: str = "127.0.0.1", port: int = 8080):
    """Start the dashboard HTTP server."""
    from http.server import HTTPServer, BaseHTTPRequestHandler
    from urllib.parse import urlparse, parse_qs

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            parsed = urlparse(self.path)
            params = parse_qs(parsed.query)

            if parsed.path == "/events":
                project_name = params.get("project", [None])[0]
                ef = resolve_sse_events_file(project_name)
                if ef is None:
                    self.send_response(400)
                    self.end_headers()
                    return
                handle_sse(self, events_file=ef)
                return

            if parsed.path == "/" or parsed.path == "":
                project = params.get("project", [None])[0]
                if project:
                    detail = get_project_detail(project)
                    if detail:
                        html = render_project_html(detail)
                    else:
                        html = f"<h1>Project '{project}' not found</h1>"
                else:
                    projects = get_projects_data()
                    html = render_dashboard_html(projects)
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(html.encode("utf-8"))

            elif parsed.path == "/api/projects":
                data = get_projects_data()
                self._json_response(data)

            elif parsed.path.startswith("/api/projects/"):
                name = parsed.path.split("/")[3]
                detail = get_project_detail(name)
                if detail:
                    self._json_response(detail)
                else:
                    self.send_response(404)
                    self.end_headers()
            else:
                self.send_response(404)
                self.end_headers()

        def _json_response(self, data):
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(json.dumps(data).encode("utf-8"))

        def log_message(self, format, *args):
            pass  # quiet

    server = HTTPServer((host, port), Handler)
    print(f"\n  [AutoAgent] Dashboard → http://{host}:{port}")
    print(f"  Press Ctrl+C to stop.\n")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n  [Dashboard] Stopped.")
        server.server_close()
