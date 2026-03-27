#!/usr/bin/env python3
"""Unit tests for run.py pure functions — session type, budget, cost, prompt building."""
import json
import os
import shutil
import tempfile
import pytest
from pathlib import Path

# Override AGENCY_HOME before importing registry
_test_home = tempfile.mkdtemp(prefix="autoagent_run_test_")
os.environ["AUTOAGENT_HOME"] = _test_home

import registry
registry.AGENCY_HOME = Path(_test_home)

# Import engine/run.py explicitly — V1 root-level run.py shadows it
import importlib.util
_run_spec = importlib.util.spec_from_file_location(
    "engine_run", Path(__file__).parent / "run.py"
)
run_module = importlib.util.module_from_spec(_run_spec)
_run_spec.loader.exec_module(run_module)

get_session_type = run_module.get_session_type
budget_ok = run_module.budget_ok
log_cost = run_module.log_cost
build_prompt = run_module.build_prompt


@pytest.fixture(autouse=True)
def setup_agency():
    """Set up minimal agency structure for each test."""
    home = Path(_test_home)
    registry.AGENCY_HOME = home
    for d in ["projects", "skills", "templates/meta"]:
        (home / d).mkdir(parents=True, exist_ok=True)
    (home / "templates" / "PROMPT.md").write_text("# Base Prompt\nSession rules.")
    (home / "templates" / "meta" / "PROMPT.md").write_text("# Meta Prompt\nMeta rules.")
    (home / "templates" / "meta" / "BRAIN_PROMPT.md").write_text("# Brain Prompt\nBrain rules.")
    yield
    # Clean up projects between tests
    projects = home / "projects"
    if projects.exists():
        shutil.rmtree(projects)
    projects.mkdir()


def _make_ctx(tmp_path, name="testproj", config=None):
    """Create a ProjectContext with project dirs set up."""
    ctx = registry.ProjectContext(
        name=name,
        project_root=tmp_path / name,
        agency_home=Path(_test_home),
        config=config or {},
    )
    ctx.project_home.mkdir(parents=True, exist_ok=True)
    ctx.memory_dir.mkdir(parents=True, exist_ok=True)
    ctx.project_file.write_text("# Project\nTest project.")
    (ctx.memory_dir / "activity_log.md").write_text("# Log")
    (ctx.memory_dir / "backlog.md").write_text("# Backlog")
    (ctx.memory_dir / "knowledge.md").write_text("# Knowledge")
    return ctx


# ── get_session_type ──────────────────────────────────────────

def test_session_type_work():
    """Regular sessions (not multiples of 5) are work."""
    assert get_session_type(1) == "work"
    assert get_session_type(3) == "work"
    assert get_session_type(7) == "work"
    assert get_session_type(13) == "work"


def test_session_type_meta():
    """Every 5th session (not 10th or 20th) is meta."""
    assert get_session_type(5) == "meta"
    assert get_session_type(15) == "meta"
    assert get_session_type(25) == "meta"


def test_session_type_brain():
    """Every 10th session (not 20th) is brain."""
    assert get_session_type(10) == "brain"
    assert get_session_type(30) == "brain"
    assert get_session_type(50) == "brain"


def test_session_type_deep():
    """Every 20th session is deep."""
    assert get_session_type(20) == "deep"
    assert get_session_type(40) == "deep"
    assert get_session_type(60) == "deep"


# ── budget_ok ─────────────────────────────────────────────────

def test_budget_ok_no_file(tmp_path):
    """No budget file means budget is always OK."""
    ctx = _make_ctx(tmp_path)
    assert budget_ok(ctx) is True


def test_budget_ok_under_limit(tmp_path):
    """Spending under the daily limit returns True."""
    ctx = _make_ctx(tmp_path, config={"daily_limit_usd": 10.0})
    from datetime import date
    today = str(date.today())
    ctx.budget_file.write_text(json.dumps({today: 5.0}))
    assert budget_ok(ctx) is True


def test_budget_ok_over_limit(tmp_path):
    """Spending at or over the daily limit returns False."""
    ctx = _make_ctx(tmp_path, config={"daily_limit_usd": 10.0})
    from datetime import date
    today = str(date.today())
    ctx.budget_file.write_text(json.dumps({today: 10.0}))
    assert budget_ok(ctx) is False


# ── log_cost ──────────────────────────────────────────────────

def test_log_cost_new_file(tmp_path):
    """log_cost creates the budget file if it doesn't exist."""
    ctx = _make_ctx(tmp_path)
    log_cost(ctx, 2.5)
    assert ctx.budget_file.exists()
    data = json.loads(ctx.budget_file.read_text())
    from datetime import date
    today = str(date.today())
    assert data[today] == 2.5


def test_log_cost_accumulates(tmp_path):
    """log_cost adds to existing spend for today."""
    ctx = _make_ctx(tmp_path)
    log_cost(ctx, 1.0)
    log_cost(ctx, 2.5)
    data = json.loads(ctx.budget_file.read_text())
    from datetime import date
    today = str(date.today())
    assert data[today] == 3.5


def test_log_cost_malformed_file(tmp_path):
    """log_cost handles a malformed budget file gracefully."""
    ctx = _make_ctx(tmp_path)
    ctx.budget_file.write_text("not json")
    log_cost(ctx, 1.0)
    data = json.loads(ctx.budget_file.read_text())
    from datetime import date
    today = str(date.today())
    assert data[today] == 1.0


# ── build_prompt ──────────────────────────────────────────────

def test_build_prompt_work(tmp_path):
    """Work session includes project file, base prompt, and memory."""
    ctx = _make_ctx(tmp_path)
    result = build_prompt(ctx, "work")
    assert "# Project" in result
    assert "# Base Prompt" in result
    assert "## RECENT SESSIONS" in result
    assert "## BACKLOG" in result
    assert "## KNOWLEDGE" in result


def test_build_prompt_meta(tmp_path):
    """Meta session uses meta prompt + memory, NOT the base prompt."""
    ctx = _make_ctx(tmp_path)
    result = build_prompt(ctx, "meta")
    assert "# Meta Prompt" in result
    assert "## RECENT SESSIONS" in result
    assert "# Base Prompt" not in result
    assert "# Project" not in result


def test_build_prompt_deep(tmp_path):
    """Deep session combines brain + meta prompts + memory."""
    ctx = _make_ctx(tmp_path)
    result = build_prompt(ctx, "deep")
    assert "# Brain Prompt" in result
    assert "# Meta Prompt" in result
    assert "## RECENT SESSIONS" in result
    assert "# Project" not in result
