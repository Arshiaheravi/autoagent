#!/usr/bin/env python3
"""Tests for dashboard_html.py — extracted HTML rendering functions."""
import pytest


@pytest.fixture(autouse=True)
def setup_agency(isolated_agency_home):
    yield


# ── Render project detail ──

def test_dashboard_html_renders_project():
    """render_project_html returns valid HTML with the project name."""
    import dashboard_html

    detail = {
        "name": "myproject",
        "sessions": [{"session": 1, "type": "work", "summary": "Built API",
                       "tests": {"after": 22}, "date": "2026-03-26"}],
        "metrics": {"total_sessions": 1, "work_sessions": 1, "latest_tests": 22,
                    "test_trend": [22]},
        "backlog": {"total": 5, "done": 1, "remaining": 4},
        "agents": [{"name": "architect", "description": "Builds systems"}],
    }
    html = dashboard_html.render_project_html(detail)
    assert "<!DOCTYPE html>" in html
    assert "myproject" in html
    assert "22" in html  # test count visible
    assert "architect" in html  # agent badge rendered


# ── Render overview ──

def test_dashboard_html_renders_overview():
    """render_dashboard_html includes all registered projects."""
    import dashboard_html

    projects = [
        {"name": "alpha", "sessions": 3, "path": "/tmp/a", "created": "2026-01-01"},
        {"name": "beta", "sessions": 7, "path": "/tmp/b", "created": "2026-02-01"},
    ]
    html = dashboard_html.render_dashboard_html(projects)
    assert "<!DOCTYPE html>" in html
    assert "alpha" in html
    assert "beta" in html
    assert html.count("project-card") >= 2


# ── Sparkline SVG ──

def test_sparkline_svg_values():
    """_sparkline_svg returns valid SVG with correct polyline point count."""
    import dashboard_html

    result = dashboard_html._sparkline_svg([10, 20, 30, 25, 40])
    assert result.startswith("<svg")
    assert "polyline" in result
    assert 'points="' in result
    # Should have 5 coordinate pairs
    points_str = result.split('points="')[1].split('"')[0]
    pairs = points_str.strip().split(" ")
    assert len(pairs) == 5
