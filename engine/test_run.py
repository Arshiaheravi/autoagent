#!/usr/bin/env python3
"""Unit tests for run.py pure functions — session type, budget, cost, prompt building."""
import json
import shutil
import pytest
from pathlib import Path
from unittest.mock import patch

import registry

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
run_project = run_module.run_project


@pytest.fixture(autouse=True)
def setup_agency(isolated_agency_home):
    """Set up minimal agency structure for each test."""
    home = isolated_agency_home
    (home / "templates" / "PROMPT.md").write_text("# Base Prompt\nSession rules.")
    (home / "templates" / "meta" / "PROMPT.md").write_text("# Meta Prompt\nMeta rules.")
    (home / "templates" / "meta" / "BRAIN_PROMPT.md").write_text("# Brain Prompt\nBrain rules.")
    yield


def _make_ctx(tmp_path, name="testproj", config=None):
    """Create a ProjectContext with project dirs set up."""
    ctx = registry.ProjectContext(
        name=name,
        project_root=tmp_path / name,
        agency_home=registry.AGENCY_HOME,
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


# ── run_project ──────────────────────────────────────────────

def test_run_project_multi_session_exits_at_limit(tmp_path):
    """run_project with tasks_limit=3 runs exactly 3 work sessions and updates counter."""
    ctx = _make_ctx(tmp_path)
    ctx.counter_file.write_text(json.dumps({"count": 1}))

    with patch.object(run_module, "run_session", return_value=True) as mock_run, \
         patch.object(run_module, "budget_ok", return_value=True), \
         patch.object(run_module, "generate_dashboard"):
        run_project(ctx, tasks_limit=3)

    # run_session called 3 times (all work sessions since session 1,2,3 are work)
    assert mock_run.call_count == 3
    # Counter file updated after each session
    counter = json.loads(ctx.counter_file.read_text())
    assert counter["count"] == 4  # started at 1, ran 3 sessions → 4


def test_run_project_counter_increments_correctly(tmp_path):
    """run_project increments counter even when run_session returns False (non-work success)."""
    ctx = _make_ctx(tmp_path)
    ctx.counter_file.write_text(json.dumps({"count": 4}))

    # Session 4 is work (non-multiple of 5), return False = failed work session
    # Session 5 is meta, return True
    # Session 6 is work, return True → work_done = 1, done
    call_count = [0]
    def fake_run_session(ctx, stype, snum):
        call_count[0] += 1
        if call_count[0] == 1:
            return False  # session 4 fails
        return True  # sessions 5, 6 succeed

    with patch.object(run_module, "run_session", side_effect=fake_run_session), \
         patch.object(run_module, "budget_ok", return_value=True), \
         patch.object(run_module, "generate_dashboard"):
        run_project(ctx, tasks_limit=1)

    # Session 4 (work, fails) → work_done=0
    # Session 5 (meta, succeeds) → work_done=0 (only work sessions count)
    # Session 6 (work, succeeds) → work_done=1 → exit
    assert call_count[0] == 3
    counter = json.loads(ctx.counter_file.read_text())
    assert counter["count"] == 7  # started at 4, ran 3 → next is 7
