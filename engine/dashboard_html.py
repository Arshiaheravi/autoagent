#!/usr/bin/env python3
"""Dashboard HTML renderers — extracted from dashboard_server.py to keep files under 300 lines."""


def render_dashboard_html(projects: list[dict], comparison_html: str = "") -> str:
    """Render the multi-project overview HTML. comparison_html is injected when 3+ projects."""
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
.projects {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 1.5rem; margin-bottom: 2rem; }}
.project-card {{
    background: #14141f; border: 1px solid #2a2a3a; border-radius: 12px;
    padding: 1.5rem; cursor: pointer; transition: border-color 0.2s, transform 0.2s;
}}
.project-card:hover {{ border-color: #7c5cfc; transform: translateY(-2px); }}
.project-card h2 {{ color: #fff; margin-bottom: 0.8rem; font-size: 1.3rem; }}
.stat {{ color: #888; font-size: 0.9rem; margin: 0.3rem 0; }}
.path {{ font-family: monospace; font-size: 0.75rem; color: #555; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
.empty {{ color: #555; font-style: italic; margin-top: 2rem; }}
.comparison-section {{ margin-top: 1rem; }}
.comparison-table {{ width: 100%; border-collapse: collapse; background: #14141f; border: 1px solid #2a2a3a; border-radius: 12px; }}
.comparison-table th {{ text-align: left; color: #888; font-size: 0.8rem; padding: 0.7rem; border-bottom: 1px solid #222; }}
.comparison-table td {{ padding: 0.7rem; border-bottom: 1px solid #1a1a2a; font-size: 0.9rem; }}
.comparison-table a {{ color: #7c5cfc; text-decoration: none; }}
.comparison-table a:hover {{ text-decoration: underline; }}
</style>
</head>
<body>
<h1>AutoAgent Agency</h1>
<div class="projects">
{project_cards if project_cards else '<p class="empty">No projects registered. Run: autoagent intake "your idea"</p>'}
</div>
{comparison_html}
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

    # Features built (from done.md or session summaries)
    features = detail.get("features", [])
    features_html = ""
    for feat in features:
        features_html += f'<li class="feature-item">{feat}</li>'

    # Test trend for sparkline (inline SVG)
    trend = m.get("test_trend", [])
    sparkline = _sparkline_svg(trend) if trend else ""

    # Backlog progress
    bl_total = bl["total"] or 1
    bl_pct = int((bl["done"] / bl_total) * 100)

    # Reliability score — present test count as confidence percentage
    reliability = min(99, m['latest_tests']) if m['latest_tests'] > 0 else 0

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

/* Features list */
.features-list {{ list-style: none; padding: 0; margin-bottom: 2rem; }}
.feature-item {{
    background: #14141f; border: 1px solid #2a2a3a; border-radius: 8px;
    padding: 0.8rem 1rem; margin: 0.4rem 0; font-size: 0.9rem; color: #e0e0e0;
    display: flex; align-items: center; gap: 0.5rem;
}}
.feature-item::before {{ content: "✓"; color: #22c55e; font-weight: 700; }}
</style>
</head>
<body>
<p><a href="?">← All Projects</a></p>
<h1>{name}</h1>
<p class="subtitle">AutoAgent Agency — Live Build Progress</p>

<div class="metrics">
    <div class="metric-card">
        <div class="metric-value">{bl_pct}%</div>
        <div class="metric-label">Overall Progress</div>
    </div>
    <div class="metric-card">
        <div class="metric-value">{bl['done']}</div>
        <div class="metric-label">Features Done</div>
    </div>
    <div class="metric-card">
        <div class="metric-value">{bl['remaining']}</div>
        <div class="metric-label">Features Remaining</div>
    </div>
    <div class="metric-card">
        <div class="metric-value">{reliability}%</div>
        <div class="metric-label">Reliability</div>
        <div class="metric-trend sparkline">{sparkline}</div>
    </div>
    <div class="metric-card">
        <div class="metric-value">{m['total_sessions']}</div>
        <div class="metric-label">Build Sessions</div>
    </div>
</div>

<div id="active-session" class="active-session">
    <div class="active-session-header">
        <span class="pulse"></span>
        <span>Live Session</span>
    </div>
    <div class="active-session-body">Waiting for next session…</div>
</div>

<h3 style="color:#888; margin-bottom:0.5rem;">Overall Progress</h3>
<div class="progress-bar">
    <div class="progress-fill" style="width:{bl_pct}%">{bl_pct}% complete</div>
</div>

{'<h3 style="color:#888; margin-bottom:0.5rem;">Features Built</h3>' if features_html else ''}
{'<ul class="features-list">' + features_html + '</ul>' if features_html else ''}

<h3 style="color:#888; margin-bottom:0.5rem;">Build Timeline</h3>
<div class="timeline">{timeline_html}</div>

<h3 style="color:#888; margin-bottom:0.5rem;">Your Team</h3>
<div class="agents">{agent_html if agent_html else '<span style="color:#555">No agents assigned yet</span>'}</div>

<h3 style="color:#888; margin-bottom:0.5rem;">Recent Activity</h3>
<table>
<tr><th>#</th><th>Type</th><th>What happened</th><th>Reliability</th><th>Quality</th><th>Preview</th><th>Date</th></tr>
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
