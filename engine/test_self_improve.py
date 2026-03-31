#!/usr/bin/env python3
"""Unit tests for self_improve_analyzers.py — pure analysis functions."""
import json
import pytest
from pathlib import Path

import registry


@pytest.fixture(autouse=True)
def isolated_agency_home(tmp_path, monkeypatch):
    """Isolate AGENCY_HOME so tests don't touch real data."""
    home = tmp_path / "agency"
    home.mkdir()
    (home / "templates").mkdir(parents=True)
    (home / "templates" / "agents").mkdir(parents=True)
    monkeypatch.setattr(registry, "AGENCY_HOME", home)
    (home / "agency.json").write_text(json.dumps({"projects": {}, "defaults": {}}))
    return home


def _make_ctx(tmp_path, name="testproj", config=None):
    """Create a ProjectContext with project dirs set up."""
    ctx = registry.ProjectContext(
        name=name,
        project_root=tmp_path / name,
        agency_home=registry.AGENCY_HOME,
        config=config or {},
    )
    ctx.project_root.mkdir(parents=True, exist_ok=True)
    ctx.project_home.mkdir(parents=True, exist_ok=True)
    ctx.memory_dir.mkdir(parents=True, exist_ok=True)
    (ctx.project_home / "skills").mkdir(parents=True, exist_ok=True)
    ctx.sessions_file.parent.mkdir(parents=True, exist_ok=True)
    return ctx


# ── share_knowledge_across_projects ─────────────────────────────

def test_share_knowledge_needs_two_projects(tmp_path):
    """Returns 0 when fewer than 2 projects exist."""
    from self_improve_analyzers import share_knowledge_across_projects
    # Register only 1 project
    ctx = _make_ctx(tmp_path, "solo")
    registry.register(ctx.name, str(ctx.project_root))
    assert share_knowledge_across_projects() == 0


def test_share_knowledge_copies_universal_rules(tmp_path):
    """Universal-keyword rules from one project are shared to another."""
    from self_improve_analyzers import share_knowledge_across_projects
    ctx1 = _make_ctx(tmp_path, "proj1")
    ctx2 = _make_ctx(tmp_path, "proj2")
    registry.register(ctx1.name, str(ctx1.project_root))
    registry.register(ctx2.name, str(ctx2.project_root))
    # Write a universal rule in proj1
    (ctx1.memory_dir / "knowledge.md").write_text("RULE: always run tests pass before commit\n")
    (ctx2.memory_dir / "knowledge.md").write_text("# Knowledge\n")
    shared = share_knowledge_across_projects()
    assert shared >= 1
    content = (ctx2.memory_dir / "knowledge.md").read_text()
    assert "always run tests pass" in content.lower()


# ── inject_production_metrics ───────────────────────────────────

def test_inject_metrics_no_sessions(tmp_path):
    """Returns empty string when no sessions.json exists."""
    from self_improve_analyzers import inject_production_metrics
    ctx = _make_ctx(tmp_path, "empty")
    assert inject_production_metrics(ctx) == ""


def test_inject_metrics_writes_to_knowledge(tmp_path):
    """Writes METRIC line to knowledge.md from session data."""
    from self_improve_analyzers import inject_production_metrics
    ctx = _make_ctx(tmp_path, "metriced")
    sessions = [{"quality": {"tests_after": 50, "score": 80}} for _ in range(3)]
    ctx.sessions_file.write_text(json.dumps(sessions))
    (ctx.memory_dir / "knowledge.md").write_text("# Knowledge\n")
    result = inject_production_metrics(ctx)
    assert result.startswith("METRIC:")
    content = (ctx.memory_dir / "knowledge.md").read_text()
    assert "METRIC:" in content


# ── generate_skill_from_knowledge ───────────────────────────────

def test_generate_skill_no_rules(tmp_path):
    """Returns None when knowledge.md has fewer than 5 rules."""
    from self_improve_analyzers import generate_skill_from_knowledge
    ctx = _make_ctx(tmp_path, "norules")
    (ctx.memory_dir / "knowledge.md").write_text("RULE: one\nRULE: two\n")
    assert generate_skill_from_knowledge(ctx) is None


def test_generate_skill_creates_file(tmp_path):
    """Creates a skill .md file when 3+ rules match a topic."""
    from self_improve_analyzers import generate_skill_from_knowledge
    ctx = _make_ctx(tmp_path, "skillgen")
    rules = "\n".join([
        "RULE: always run test_foo before committing",
        "RULE: use pytest fixtures for test_ setup",
        "RULE: assert test_ output matches expected",
        "RULE: conftest.py defines shared fixtures",
        "RULE: pytest -x stops on first failure",
    ])
    (ctx.memory_dir / "knowledge.md").write_text(rules)
    result = generate_skill_from_knowledge(ctx)
    assert result == "testing"
    skill_file = ctx.project_home / "skills" / "testing.md"
    assert skill_file.exists()


# ── quality_gate_check ──────────────────────────────────────────

def test_quality_gate_no_sessions(tmp_path):
    """Returns ok=True when no sessions exist."""
    from self_improve_analyzers import quality_gate_check
    ctx = _make_ctx(tmp_path, "nogate")
    result = quality_gate_check(ctx)
    assert result["ok"] is True


def test_quality_gate_detects_drop(tmp_path):
    """Flags ok=False when test count drops between sessions."""
    from self_improve_analyzers import quality_gate_check
    ctx = _make_ctx(tmp_path, "dropped")
    sessions = [
        {"session": 1, "quality": {"tests_after": 100}},
        {"session": 2, "quality": {"tests_after": 90}},
    ]
    ctx.sessions_file.write_text(json.dumps(sessions))
    (ctx.memory_dir / "knowledge.md").write_text("# Knowledge\n")
    result = quality_gate_check(ctx)
    assert result["ok"] is False
    assert result["delta"] == -10


def test_quality_gate_passes_on_increase(tmp_path):
    """Returns ok=True when test count increases."""
    from self_improve_analyzers import quality_gate_check
    ctx = _make_ctx(tmp_path, "grew")
    sessions = [
        {"session": 1, "quality": {"tests_after": 50}},
        {"session": 2, "quality": {"tests_after": 60}},
    ]
    ctx.sessions_file.write_text(json.dumps(sessions))
    result = quality_gate_check(ctx)
    assert result["ok"] is True
    assert result["delta"] == 10


# ── backward-compatible re-export from self_improve ─────────────

def test_self_improve_reexports_analyzers():
    """All 4 analyzer functions are importable from self_improve."""
    from self_improve import (
        share_knowledge_across_projects,
        inject_production_metrics,
        generate_skill_from_knowledge,
        quality_gate_check,
    )
    assert callable(share_knowledge_across_projects)
    assert callable(inject_production_metrics)
    assert callable(generate_skill_from_knowledge)
    assert callable(quality_gate_check)
