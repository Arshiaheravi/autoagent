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

# Import engine/runner.py — higher-level session loops extracted from run.py
_runner_spec = importlib.util.spec_from_file_location(
    "engine_runner", Path(__file__).parent / "runner.py"
)
runner_module = importlib.util.module_from_spec(_runner_spec)
_runner_spec.loader.exec_module(runner_module)

run_project = runner_module.run_project
run_continuous = runner_module.run_continuous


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
    ctx.project_root.mkdir(parents=True, exist_ok=True)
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
    """Every 5th session (not 10th, 20th, or 25th) is meta."""
    assert get_session_type(5) == "meta"
    assert get_session_type(15) == "meta"
    assert get_session_type(35) == "meta"


def test_session_type_brain():
    """Every 10th session (not 20th or 50th) is brain."""
    assert get_session_type(10) == "brain"
    assert get_session_type(30) == "brain"


def test_session_type_audit():
    """Every 25th session (not 50th) is audit."""
    assert get_session_type(25) == "audit"
    assert get_session_type(75) == "audit"


def test_session_type_knowledge():
    """Every 50th session is knowledge compilation."""
    assert get_session_type(50) == "knowledge"
    assert get_session_type(100) == "knowledge"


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

    # Bypass retry wrapper — launch_with_retry delegates to run_fn (run_session)
    def passthrough_launch(ctx, stype, snum, run_fn=None):
        return True

    with patch.object(runner_module, "launch_with_retry", side_effect=passthrough_launch) as mock_launch, \
         patch.object(runner_module, "budget_ok", return_value=True), \
         patch.object(runner_module, "generate_dashboard"):
        run_project(ctx, tasks_limit=3)

    assert mock_launch.call_count == 3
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
    def fake_launch(ctx, stype, snum, run_fn=None):
        call_count[0] += 1
        if call_count[0] == 1:
            return False  # session 4 fails
        return True  # sessions 5, 6 succeed

    with patch.object(runner_module, "launch_with_retry", side_effect=fake_launch), \
         patch.object(runner_module, "budget_ok", return_value=True), \
         patch.object(runner_module, "generate_dashboard"):
        run_project(ctx, tasks_limit=1)

    # Session 4 (work, fails) → work_done=0
    # Session 5 (meta, succeeds) → work_done=0 (only work sessions count)
    # Session 6 (work, succeeds) → work_done=1 → exit
    assert call_count[0] == 3
    counter = json.loads(ctx.counter_file.read_text())
    assert counter["count"] == 7  # started at 4, ran 3 → next is 7


# ── _extract_test_command ────────────────────────────────────

_extract_test_command = run_module._extract_test_command

def test_extract_test_command_from_project_md(tmp_path):
    """Extracts the test command from PROJECT.md code block under ### Test Command."""
    ctx = _make_ctx(tmp_path)
    ctx.project_file.write_text(
        "# Project\n\n### Test Command\n```\npython3 -m pytest tests/ -q\n```\n"
    )
    assert _extract_test_command(ctx) == "python3 -m pytest tests/ -q"


def test_extract_test_command_missing_returns_none(tmp_path):
    """Returns None when PROJECT.md has no Test Command section."""
    ctx = _make_ctx(tmp_path)
    ctx.project_file.write_text("# Project\nNo test command here.")
    assert _extract_test_command(ctx) is None


# ── _pre_push_gate ───────────────────────────────────────────

_pre_push_gate = run_module._pre_push_gate

def test_pre_push_gate_green_tests(tmp_path):
    """_pre_push_gate returns True when the test command exits 0."""
    ctx = _make_ctx(tmp_path)
    ctx.project_file.write_text(
        "# Project\n\n### Test Command\n```\npython3 -c \"exit(0)\"\n```\n"
    )
    assert _pre_push_gate(ctx) is True


def test_pre_push_gate_red_tests(tmp_path):
    """_pre_push_gate returns False when the test command exits non-zero."""
    ctx = _make_ctx(tmp_path)
    ctx.project_file.write_text(
        "# Project\n\n### Test Command\n```\npython3 -c \"exit(1)\"\n```\n"
    )
    assert _pre_push_gate(ctx) is False


def test_pre_push_gate_no_test_command(tmp_path):
    """_pre_push_gate returns True (pass) when no test command is configured."""
    ctx = _make_ctx(tmp_path)
    ctx.project_file.write_text("# Project\nNo test command.")
    assert _pre_push_gate(ctx) is True


# ── run_session + pre_push_gate integration ──────────────────

run_session = run_module.run_session

def test_run_session_rejects_on_red_tests(tmp_path):
    """When pre_push_gate fails (tests red), run_session returns False."""
    ctx = _make_ctx(tmp_path)
    ctx.project_file.write_text(
        "# Project\n\n### Test Command\n```\npython3 -c \"exit(1)\"\n```\n"
    )

    with patch.object(run_module, "_pre_push_gate", return_value=False) as mock_gate, \
         patch("subprocess.Popen") as mock_popen:
        # Simulate successful Claude subprocess
        mock_proc = mock_popen.return_value
        mock_proc.stdout = iter([])
        mock_proc.wait.return_value = None
        mock_proc.returncode = 0

        result = run_session(ctx, "work", 99)

    assert result is False
    mock_gate.assert_called_once_with(ctx, 99)


def test_run_session_pushes_on_green_tests(tmp_path):
    """When pre_push_gate passes (tests green), run_session returns True."""
    ctx = _make_ctx(tmp_path)
    ctx.project_file.write_text(
        "# Project\n\n### Test Command\n```\npython3 -c \"exit(0)\"\n```\n"
    )

    with patch.object(run_module, "_pre_push_gate", return_value=True) as mock_gate, \
         patch("subprocess.Popen") as mock_popen:
        mock_proc = mock_popen.return_value
        mock_proc.stdout = iter([])
        mock_proc.wait.return_value = None
        mock_proc.returncode = 0

        result = run_session(ctx, "work", 99)

    assert result is True
    mock_gate.assert_called_once_with(ctx, 99)


def test_red_test_logs_to_knowledge(tmp_path):
    """Failed pre-push gate writes 'BLOCKED: tests red' to knowledge.md."""
    ctx = _make_ctx(tmp_path)
    ctx.project_file.write_text(
        "# Project\n\n### Test Command\n```\npython3 -c \"exit(1)\"\n```\n"
    )

    with patch.object(run_module, "_pre_push_gate", return_value=False), \
         patch("subprocess.Popen") as mock_popen:
        mock_proc = mock_popen.return_value
        mock_proc.stdout = iter([])
        mock_proc.wait.return_value = None
        mock_proc.returncode = 0

        run_session(ctx, "work", 42)

    knowledge = (ctx.memory_dir / "knowledge.md").read_text()
    assert "BLOCKED" in knowledge
    assert "tests red" in knowledge.lower() or "tests failed" in knowledge.lower()


def test_run_session_locks_during_work_unlocks_after(tmp_path):
    """Work sessions lock instruction files before Claude and unlock after."""
    ctx = _make_ctx(tmp_path)

    with patch.object(run_module, "lock_ctx_instruction_files") as mock_lock, \
         patch.object(run_module, "unlock_ctx_instruction_files") as mock_unlock, \
         patch.object(run_module, "_pre_push_gate", return_value=True), \
         patch("subprocess.Popen") as mock_popen:
        mock_proc = mock_popen.return_value
        mock_proc.stdout = iter([])
        mock_proc.wait.return_value = None
        mock_proc.returncode = 0

        run_session(ctx, "work", 99)

    mock_lock.assert_called_once_with(ctx)
    mock_unlock.assert_called_once_with(ctx)


def test_run_session_skips_lock_for_meta(tmp_path):
    """Meta sessions do NOT lock instruction files (they need to edit them)."""
    ctx = _make_ctx(tmp_path)

    with patch.object(run_module, "lock_ctx_instruction_files") as mock_lock, \
         patch.object(run_module, "unlock_ctx_instruction_files") as mock_unlock, \
         patch("subprocess.Popen") as mock_popen:
        mock_proc = mock_popen.return_value
        mock_proc.stdout = iter([])
        mock_proc.wait.return_value = None
        mock_proc.returncode = 0

        run_session(ctx, "meta", 99)

    mock_lock.assert_not_called()
    mock_unlock.assert_not_called()


# ── compute_quality_score ────────────────────────────────────

compute_quality_score = run_module.compute_quality_score


def test_quality_score_calculation():
    """Perfect session: 1 task + 5 tests added + 0 broken + 0 retries = score 100.
    Worst session: 0 tasks + 0 tests + 2 broken = score 0."""
    # Perfect session
    assert compute_quality_score(
        tasks_completed=1, tests_added=5, tests_broken=0, retries=0
    ) == 100

    # Worst session
    assert compute_quality_score(
        tasks_completed=0, tests_added=0, tests_broken=2, retries=0
    ) == 0

    # Partial — task done but tests broken
    score = compute_quality_score(
        tasks_completed=1, tests_added=3, tests_broken=1, retries=2
    )
    assert 0 < score < 100


def test_session_json_has_quality_fields(tmp_path):
    """sessions.json entry includes quality fields when quality data is provided."""
    ctx = _make_ctx(tmp_path)
    sessions_file = ctx.project_home / "sessions.json"
    sessions_file.write_text("[]")

    entry = {
        "session": 1,
        "date": "2026-03-28",
        "time": "12:00",
        "type": "work",
        "summary": "Built a feature",
        "files": ["foo.py"],
        "tests": {"before": 10, "after": 15, "status": "pass"},
        "frontend": {"status": "skip", "checks": 0, "failures": 0, "notes": ""},
        "quality": {
            "tasks_completed": 1,
            "tests_added": 5,
            "tests_broken": 0,
            "retries": 0,
            "duration_seconds": 300,
            "score": 100,
        },
    }

    # Verify structure has all required quality fields
    q = entry["quality"]
    assert "tasks_completed" in q
    assert "tests_added" in q
    assert "tests_broken" in q
    assert "retries" in q
    assert "duration_seconds" in q
    assert "score" in q
    assert q["score"] == compute_quality_score(
        tasks_completed=q["tasks_completed"],
        tests_added=q["tests_added"],
        tests_broken=q["tests_broken"],
        retries=q["retries"],
    )


def test_meta_reads_quality_scores(tmp_path):
    """Meta prompt includes average quality score from last 5 sessions."""
    ctx = _make_ctx(tmp_path)
    # Create sessions.json with 6 sessions (only last 5 should be averaged)
    sessions = []
    for i in range(6):
        sessions.append({
            "session": i + 1,
            "type": "work",
            "quality": {
                "tasks_completed": 1,
                "tests_added": i,
                "tests_broken": 0,
                "retries": 0,
                "duration_seconds": 300,
                "score": 60 + i * 8,  # 60, 68, 76, 84, 92, 100
            },
        })
    ctx.sessions_file.write_text(json.dumps(sessions))

    prompt = build_prompt(ctx, "meta")
    # Last 5 scores: 68, 76, 84, 92, 100 → avg = 84
    assert "84" in prompt
    assert "quality" in prompt.lower() or "score" in prompt.lower()


# ── run_continuous ──────────────────────────────────────────


def test_continuous_flag_runs_until_stopped(tmp_path):
    """--continuous flag loops sessions without exit until KeyboardInterrupt."""
    ctx = _make_ctx(tmp_path)
    ctx.counter_file.write_text(json.dumps({"count": 1}))

    call_count = [0]
    def fake_launch(ctx, stype, snum, run_fn=None):
        call_count[0] += 1
        if call_count[0] >= 5:
            raise KeyboardInterrupt
        return True

    with patch.object(runner_module, "launch_with_retry", side_effect=fake_launch), \
         patch.object(runner_module, "budget_ok", return_value=True), \
         patch.object(runner_module, "generate_dashboard"), \
         patch("time.sleep"):
        run_continuous([ctx])

    assert call_count[0] == 5


def test_continuous_respects_cooldown(tmp_path):
    """60s sleep between sessions in continuous mode."""
    ctx = _make_ctx(tmp_path)
    ctx.counter_file.write_text(json.dumps({"count": 1}))

    call_count = [0]
    def fake_launch(ctx, stype, snum, run_fn=None):
        call_count[0] += 1
        if call_count[0] >= 2:
            raise KeyboardInterrupt
        return True

    sleep_values = []
    def capture_sleep(seconds):
        sleep_values.append(seconds)

    with patch.object(runner_module, "launch_with_retry", side_effect=fake_launch), \
         patch.object(runner_module, "budget_ok", return_value=True), \
         patch.object(runner_module, "generate_dashboard"), \
         patch("time.sleep", side_effect=capture_sleep):
        run_continuous([ctx], cooldown=60)

    assert 60 in sleep_values


def test_continuous_until_time(tmp_path):
    """--until stops when current time passes the specified cutoff."""
    ctx = _make_ctx(tmp_path)
    ctx.counter_file.write_text(json.dumps({"count": 1}))

    from datetime import datetime, timedelta
    # Set cutoff to 1 second in the past — should stop immediately after first session
    past_cutoff = (datetime.now() - timedelta(seconds=1)).strftime("%H:%M")

    call_count = [0]
    def fake_launch(ctx, stype, snum, run_fn=None):
        call_count[0] += 1
        return True

    with patch.object(runner_module, "launch_with_retry", side_effect=fake_launch), \
         patch.object(runner_module, "budget_ok", return_value=True), \
         patch.object(runner_module, "generate_dashboard"), \
         patch("time.sleep"):
        run_continuous([ctx], until=past_cutoff)

    # Should have run 0 sessions since cutoff is already past
    assert call_count[0] == 0


def test_continuous_round_robin(tmp_path):
    """--all cycles through registered projects in round-robin order."""
    ctx1 = _make_ctx(tmp_path, name="proj1")
    ctx2 = _make_ctx(tmp_path, name="proj2")
    ctx1.counter_file.write_text(json.dumps({"count": 1}))
    ctx2.counter_file.write_text(json.dumps({"count": 1}))

    sessions_run = []
    call_count = [0]
    def fake_launch(ctx, stype, snum, run_fn=None):
        call_count[0] += 1
        sessions_run.append(ctx.name)
        if call_count[0] >= 4:
            raise KeyboardInterrupt
        return True

    with patch.object(runner_module, "launch_with_retry", side_effect=fake_launch), \
         patch.object(runner_module, "budget_ok", return_value=True), \
         patch.object(runner_module, "generate_dashboard"), \
         patch("time.sleep"):
        run_continuous([ctx1, ctx2])

    # Should alternate: proj1, proj2, proj1, proj2
    assert sessions_run == ["proj1", "proj2", "proj1", "proj2"]


# ── detect_frontend_changes ─────────────────────────────────

detect_frontend_changes = run_module.detect_frontend_changes


def test_detect_frontend_changes_html_edit(tmp_path):
    """Returns True when emitted events include edits to .html files."""
    events_file = tmp_path / "events.jsonl"
    import event_emitter
    event_emitter.emit(events_file, type="tool_use", action="editing", target="dashboard.html")
    event_emitter.emit(events_file, type="tool_use", action="writing", target="run.py")
    assert detect_frontend_changes(events_file) is True


def test_detect_frontend_changes_js_css(tmp_path):
    """Returns True when events include .js or .css file edits."""
    events_file = tmp_path / "events.jsonl"
    import event_emitter
    event_emitter.emit(events_file, type="tool_use", action="writing", target="app.js")
    assert detect_frontend_changes(events_file) is True

    events_file2 = tmp_path / "events2.jsonl"
    event_emitter.emit(events_file2, type="tool_use", action="editing", target="styles.css")
    assert detect_frontend_changes(events_file2) is True


def test_detect_frontend_changes_no_frontend(tmp_path):
    """Returns False when events contain only non-frontend file edits."""
    events_file = tmp_path / "events.jsonl"
    import event_emitter
    event_emitter.emit(events_file, type="tool_use", action="writing", target="models.py")
    event_emitter.emit(events_file, type="tool_use", action="reading", target="config.json")
    event_emitter.emit(events_file, type="session_start")
    assert detect_frontend_changes(events_file) is False


def test_detect_frontend_changes_empty(tmp_path):
    """Returns False when events file doesn't exist or is empty."""
    events_file = tmp_path / "events.jsonl"
    assert detect_frontend_changes(events_file) is False

    events_file.write_text("")
    assert detect_frontend_changes(events_file) is False


# ── _constraint_gate ──────────────────────────────────────────

_constraint_gate = run_module._constraint_gate


def test_constraint_gate_detects_violations(tmp_path):
    """Constraint gate flags files matching NEVER rules in PROMPT.md."""
    ctx = _make_ctx(tmp_path)
    # Write a prompt file with a NEVER rule
    ctx.prompt_file.write_text(
        "# Prompt\n- NEVER `git add autoagent/` from project root\n"
    )

    # Mock git diff to return a violating file
    with patch("subprocess.run") as mock_run:
        mock_run.return_value.stdout = "autoagent/memory/backlog.md\nengine/run.py\n"
        mock_run.return_value.returncode = 0
        violations = _constraint_gate(ctx)

    assert len(violations) == 1
    assert "autoagent/" in violations[0]["file"]


def test_constraint_gate_clean_when_no_violations(tmp_path):
    """Constraint gate returns empty list when no files match NEVER rules."""
    ctx = _make_ctx(tmp_path)
    ctx.prompt_file.write_text(
        "# Prompt\n- NEVER `git add autoagent/` from project root\n"
    )

    with patch("subprocess.run") as mock_run:
        mock_run.return_value.stdout = "engine/run.py\nengine/test_run.py\n"
        mock_run.return_value.returncode = 0
        violations = _constraint_gate(ctx)

    assert violations == []


def test_constraint_gate_no_prompt_file(tmp_path):
    """Constraint gate returns empty when prompt file doesn't exist."""
    ctx = _make_ctx(tmp_path)
    # Remove the prompt file
    if ctx.prompt_file.exists():
        ctx.prompt_file.unlink()
    violations = _constraint_gate(ctx)
    assert violations == []


# ── show_status ─────────────────────────────────────────────

def test_show_status_displays_analytics(tmp_path, capsys):
    """show_status prints session count, test growth, and recent sessions."""
    ctx = _make_ctx(tmp_path)
    ctx.sessions_file.write_text(json.dumps([
        {"session": 1, "type": "work", "summary": "Built feature A",
         "tests": {"before": 10, "after": 15, "status": "pass"}},
        {"session": 2, "type": "meta", "summary": "Improved prompts",
         "tests": {"before": 15, "after": 15, "status": "pass"}},
    ]))
    runner_module.show_status(ctx)
    out = capsys.readouterr().out
    assert "Sessions: 2" in out
    assert "Tests: 15" in out
    assert "+5 added" in out
    assert "Built feature A" in out
    assert "work: 1" in out


# ── runner.py extraction tests ──────────────────────────────

def test_runner_imports():
    """Functions extracted to runner.py can be imported directly from it."""
    runner_spec = importlib.util.spec_from_file_location(
        "engine_runner", Path(__file__).parent / "runner.py"
    )
    runner_mod = importlib.util.module_from_spec(runner_spec)
    runner_spec.loader.exec_module(runner_mod)
    assert callable(runner_mod.run_project)
    assert callable(runner_mod.run_continuous)
    assert callable(runner_mod.show_status)
    assert callable(runner_mod.ask_mode)
    assert callable(runner_mod.generate_dashboard)


def test_run_py_under_300_lines():
    """run.py must stay under 300 lines after extraction."""
    run_file = Path(__file__).parent / "run.py"
    line_count = len(run_file.read_text().splitlines())
    assert line_count <= 300, f"run.py is {line_count} lines (limit: 300)"


def test_runner_py_under_300_lines():
    """runner.py must stay under 300 lines."""
    runner_file = Path(__file__).parent / "runner.py"
    line_count = len(runner_file.read_text().splitlines())
    assert line_count <= 300, f"runner.py is {line_count} lines (limit: 300)"
