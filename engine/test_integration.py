#!/usr/bin/env python3
"""Integration tests — full intake → run cycle."""
import json
import os
import shutil
import tempfile
import pytest
from pathlib import Path
from unittest.mock import patch
from io import StringIO

_test_home = tempfile.mkdtemp(prefix="autoagent_integration_test_")
os.environ["AUTOAGENT_HOME"] = _test_home

import registry
registry.AGENCY_HOME = Path(_test_home)


@pytest.fixture(autouse=True)
def setup_agency():
    """Set up a minimal agency structure for each test."""
    home = Path(_test_home)
    registry.AGENCY_HOME = home
    for d in ["projects", "skills", "templates/agents", "templates/meta"]:
        (home / d).mkdir(parents=True, exist_ok=True)
    # Shared skills
    (home / "skills" / "coding.md").write_text("# Coding")
    (home / "skills" / "testing.md").write_text("# Testing")
    # Universal agent templates
    for agent in ["architect", "test-writer", "frontend", "infra", "ux-researcher", "educator"]:
        (home / "templates" / "agents" / f"{agent}.md").write_text(
            f"# {agent.replace('-', ' ').title()}\n\nYou are the {agent} for {{{{project_name}}}}.\n"
        )
    # Shared prompt templates
    (home / "templates" / "PROMPT.md").write_text("# Universal PROMPT\nSession rules here.")
    (home / "templates" / "meta" / "PROMPT.md").write_text("# Meta prompt")
    (home / "templates" / "meta" / "BRAIN_PROMPT.md").write_text("# Brain prompt")
    # Clean agency.json
    agency_file = home / "agency.json"
    if agency_file.exists():
        agency_file.unlink()
    yield
    # Clean projects between tests
    projects = home / "projects"
    if projects.exists():
        shutil.rmtree(projects)
    projects.mkdir()


import intake

# Import engine/run.py explicitly — the V1 root-level run.py shadows it
# when pytest adds rootdir to sys.path
import importlib.util
_run_spec = importlib.util.spec_from_file_location(
    "engine_run", Path(__file__).parent / "run.py"
)
run_module = importlib.util.module_from_spec(_run_spec)
_run_spec.loader.exec_module(run_module)


def _create_test_project(tmp_path):
    """Helper: create a project via setup_project and return the context."""
    project_root = tmp_path / "testproject"
    project_root.mkdir()
    return intake.setup_project(
        name="testproject",
        project_root=project_root,
        project_md="# Project: TestProject\n\nA test project.",
        north_star_md="# North Star\n\nShip fast.",
        backlog_md="# Backlog\n\n- [ ] Build feature A [agent: architect]\n- [ ] Write tests",
        tech_stack="Python",
        test_command="echo 'no tests yet'",
    )


# ── Test 1: setup_project() then run_project(test_mode=True) succeeds ──

def test_intake_then_run_test_mode(tmp_path, capsys):
    """After setup_project(), run_project(test_mode=True) should succeed without error."""
    ctx = _create_test_project(tmp_path)

    # run_project in test_mode doesn't spawn Claude — it just validates the setup
    run_module.run_project(ctx, test_mode=True)

    captured = capsys.readouterr()
    assert "DRY RUN" in captured.out
    assert "Everything looks good" in captured.out
    # Should report prompt length and found skills
    assert "Prompt length" in captured.out
    assert "Skills found" in captured.out
    assert "Memory files" in captured.out


# ── Test 2: after setup_project, all required files exist for run_session ──

def test_intake_creates_runnable_project(tmp_path):
    """After setup_project(), all files needed by run_session/build_prompt must exist."""
    ctx = _create_test_project(tmp_path)

    # Simulate what run_session does: sync templates then build prompt
    run_module._sync_templates(ctx)

    # Core files that build_prompt reads
    assert ctx.project_file.exists(), "PROJECT.md missing"
    assert ctx.north_star_file.exists(), "NORTH_STAR.md missing"

    # PROMPT.md must be accessible (synced from templates)
    assert ctx.prompt_file.exists() or (ctx.project_home / "PROMPT.md").exists(), \
        "PROMPT.md not accessible"

    # Memory files that build_prompt reads via tail()
    assert (ctx.memory_dir / "activity_log.md").exists(), "activity_log.md missing"
    assert (ctx.memory_dir / "backlog.md").exists(), "backlog.md missing"
    assert (ctx.memory_dir / "knowledge.md").exists(), "knowledge.md missing"
    assert (ctx.memory_dir / "current_task.md").exists(), "current_task.md missing"
    assert (ctx.memory_dir / "done.md").exists(), "done.md missing"

    # project.json with config
    pj = ctx.project_home / "project.json"
    assert pj.exists(), "project.json missing"
    data = json.loads(pj.read_text())
    assert "model" in data
    assert "session_max_turns" in data

    # Agents directory populated
    assert ctx.agents_dir.exists()
    assert (ctx.agents_dir / "architect.md").exists(), "architect agent missing"
    assert (ctx.agents_dir / "orchestrator.md").exists(), "orchestrator missing"

    # build_prompt should succeed without errors
    prompt = run_module.build_prompt(ctx, "work")
    assert len(prompt) > 100, "Prompt suspiciously short"
    assert "TestProject" in prompt


# ── Test 3: symlink resolves all paths ──

def test_symlink_resolves_all_paths(tmp_path):
    """The .autoagent symlink should make PROJECT.md, memory/*, and PROMPT.md readable."""
    ctx = _create_test_project(tmp_path)

    # Sync templates so PROMPT.md is in project_home
    run_module._sync_templates(ctx)

    project_root = tmp_path / "testproject"
    symlink = project_root / ".autoagent"

    # Symlink must exist and point to project_home
    assert symlink.is_symlink(), ".autoagent symlink not created"
    assert symlink.resolve() == ctx.project_home.resolve(), \
        f"Symlink target mismatch: {symlink.resolve()} != {ctx.project_home.resolve()}"

    # PROJECT.md readable via symlink
    project_md_via_symlink = symlink / "PROJECT.md"
    assert project_md_via_symlink.exists(), "PROJECT.md not readable via symlink"
    assert "TestProject" in project_md_via_symlink.read_text()

    # PROMPT.md readable via symlink (synced from templates)
    prompt_via_symlink = symlink / "PROMPT.md"
    assert prompt_via_symlink.exists(), "PROMPT.md not readable via symlink"

    # Memory files readable via symlink
    for mem_file in ["backlog.md", "current_task.md", "activity_log.md", "knowledge.md", "done.md"]:
        mem_path = symlink / "memory" / mem_file
        assert mem_path.exists(), f"memory/{mem_file} not readable via symlink"
        # Verify content is actually readable (not just the path existing)
        content = mem_path.read_text()
        assert isinstance(content, str) and len(content) > 0, \
            f"memory/{mem_file} is empty or unreadable via symlink"

    # NORTH_STAR.md readable via symlink
    ns_via_symlink = symlink / "NORTH_STAR.md"
    assert ns_via_symlink.exists(), "NORTH_STAR.md not readable via symlink"


# ── Tests 4-6: run_session emits events to live_events.jsonl ──

import event_emitter


def _fake_popen_events(events):
    """Create a mock Popen that yields stream-json lines."""
    from unittest.mock import MagicMock
    proc = MagicMock()
    proc.stdout = iter([json.dumps(e) + "\n" for e in events])
    proc.wait.return_value = None
    proc.returncode = 0
    return proc


def test_run_session_emits_start_event(tmp_path):
    """After run_session, live_events.jsonl should have a session_start event."""
    ctx = _create_test_project(tmp_path)
    run_module._sync_templates(ctx)
    # Clean any leftover events from prior tests (shared project_home)
    if ctx.events_file.exists():
        ctx.events_file.unlink()

    # Fake Claude CLI that returns a simple result
    fake_events = [
        {"type": "assistant", "message": {"content": [{"type": "text", "text": "done"}]}},
        {"type": "result", "cost_usd": 0.01},
    ]
    with patch("subprocess.Popen", return_value=_fake_popen_events(fake_events)):
        run_module.run_session(ctx, "work", 1)

    events_file = ctx.events_file
    assert events_file.exists(), "live_events.jsonl not created"
    events = event_emitter.read_events(events_file)
    start_events = [e for e in events if e.get("type") == "session_start"]
    assert len(start_events) >= 1, f"No session_start event found. Events: {events}"
    assert start_events[0]["session"] == 1
    assert start_events[0]["project"] == "testproject"


def test_run_session_emits_tool_events(tmp_path):
    """tool_use events from Claude CLI should be logged to live_events.jsonl."""
    ctx = _create_test_project(tmp_path)
    run_module._sync_templates(ctx)
    if ctx.events_file.exists():
        ctx.events_file.unlink()

    fake_events = [
        {"type": "assistant", "message": {"content": [
            {"type": "tool_use", "name": "Write", "input": {"file_path": "src/app.py"}},
        ]}},
        {"type": "assistant", "message": {"content": [
            {"type": "tool_use", "name": "Bash", "input": {"command": "pytest"}},
        ]}},
        {"type": "result", "cost_usd": 0.02},
    ]
    with patch("subprocess.Popen", return_value=_fake_popen_events(fake_events)):
        run_module.run_session(ctx, "work", 2)

    events = event_emitter.read_events(ctx.events_file)
    tool_events = [e for e in events if e.get("type") == "tool_use"]
    assert len(tool_events) >= 2, f"Expected 2+ tool_use events, got {len(tool_events)}: {tool_events}"
    # Check first tool event has expected fields
    assert tool_events[0]["action"] == "writing"
    assert tool_events[0]["target"] == "src/app.py"


def test_run_session_emits_end_event(tmp_path):
    """After run_session completes, live_events.jsonl should have a session_end event."""
    ctx = _create_test_project(tmp_path)
    run_module._sync_templates(ctx)
    if ctx.events_file.exists():
        ctx.events_file.unlink()

    fake_events = [
        {"type": "assistant", "message": {"content": [{"type": "text", "text": "done"}]}},
        {"type": "result", "cost_usd": 0.01},
    ]
    with patch("subprocess.Popen", return_value=_fake_popen_events(fake_events)):
        run_module.run_session(ctx, "work", 3)

    events = event_emitter.read_events(ctx.events_file)
    end_events = [e for e in events if e.get("type") == "session_end"]
    assert len(end_events) >= 1, f"No session_end event found. Events: {events}"
    assert end_events[0]["session"] == 3
    assert end_events[0]["project"] == "testproject"
