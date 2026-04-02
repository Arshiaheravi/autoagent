#!/usr/bin/env python3
"""Unit tests for director.py and director_helpers.py — Telegram bot helpers."""
import sys
import types
import pytest


# --- Stub external dependencies so tests run without requests/agency_db ---

def _stub_modules(monkeypatch):
    """Inject stub modules for agency_db, registry, comms, requests."""
    # requests stub
    req_mod = types.ModuleType("requests")
    req_mod.post = lambda *a, **kw: types.SimpleNamespace(json=lambda: {"ok": True})
    req_mod.get = lambda *a, **kw: types.SimpleNamespace(
        json=lambda: {"ok": True, "result": []}, status_code=200
    )
    req_exc = types.ModuleType("requests.exceptions")
    req_exc.ReadTimeout = type("ReadTimeout", (Exception,), {})
    req_mod.exceptions = req_exc
    monkeypatch.setitem(sys.modules, "requests", req_mod)
    monkeypatch.setitem(sys.modules, "requests.exceptions", req_exc)

    # agency_db stub
    db_mod = types.ModuleType("agency_db")
    db_mod.agency_summary = lambda: {
        "projects": 3, "agents": 10, "total_sessions": 50,
        "knowledge_rules": 20, "tasks_pending": 5, "tasks_done": 30,
        "messages": 100,
    }
    db_mod.get_recent_sessions = lambda **kw: [
        {"session_num": 1, "project": "testproj", "session_type": "work",
         "success": True, "agent": "coder", "summary": "Built feature X"},
    ]
    db_mod.get_top_agents = lambda **kw: [
        {"project": "testproj", "name": "coder", "total_sessions": 10, "success_rate": 0.9},
    ]
    db_mod.get_agents = lambda name: [{"name": "coder"}]
    db_mod.get_knowledge = lambda name: []
    db_mod.get_tasks = lambda name, status: []
    db_mod.get_session_stats = lambda name: {"total": 10, "successes": 8}
    db_mod.log_message = lambda *a: None
    monkeypatch.setitem(sys.modules, "agency_db", db_mod)

    # registry stub
    reg_mod = types.ModuleType("registry")
    reg_mod.list_projects = lambda: [{"name": "testproj"}]
    monkeypatch.setitem(sys.modules, "registry", reg_mod)

    # comms stub
    comms_mod = types.ModuleType("comms")
    comms_mod.set_paused = lambda val: None
    monkeypatch.setitem(sys.modules, "comms", comms_mod)


@pytest.fixture(autouse=True)
def stub_deps(monkeypatch):
    """Stub all external dependencies before importing director modules."""
    _stub_modules(monkeypatch)
    # Clear any cached imports so stubs take effect
    for mod_name in ["director", "director_helpers", "director_ai"]:
        monkeypatch.delitem(sys.modules, mod_name, raising=False)


# ---- Import verification tests ----

def test_director_helpers_importable():
    """director_helpers.py can be imported and exposes expected functions."""
    import director_helpers
    assert callable(director_helpers.get_agency_context)
    assert callable(director_helpers.handle_command)
    assert callable(director_helpers.ask_claude)
    assert callable(director_helpers._fallback_answer)


def test_director_importable():
    """director.py can still be imported and exposes send, handle_message, main."""
    import director
    assert callable(director.send)
    assert callable(director.handle_message)
    assert callable(director.main)


def test_director_reexports_helpers():
    """director.py re-exports helper functions for backward compatibility."""
    import director
    assert callable(director.get_agency_context)
    assert callable(director.handle_command)
    assert callable(director._fallback_answer)


# ---- handle_command tests ----

def test_handle_command_status():
    """handle_command('/status') returns agency overview."""
    import director_helpers
    result = director_helpers.handle_command("/status")
    assert "Agency Status" in result
    assert "Projects:" in result


def test_handle_command_help():
    """handle_command('/help') returns command list."""
    import director_helpers
    result = director_helpers.handle_command("/help")
    assert "/status" in result
    assert "/backlog" in result


def test_handle_command_agents():
    """handle_command('/agents') returns agent list."""
    import director_helpers
    result = director_helpers.handle_command("/agents")
    assert "coder" in result


def test_handle_command_unknown():
    """handle_command with unknown command returns helpful error."""
    import director_helpers
    result = director_helpers.handle_command("/nope")
    assert "Unknown command" in result


# ---- _fallback_answer tests ----

def test_fallback_answer_greeting():
    """_fallback_answer responds to greetings."""
    import director_helpers
    result = director_helpers._fallback_answer("hi")
    assert "Seb" in result or "projects" in result


def test_fallback_answer_session_question():
    """_fallback_answer responds to session questions."""
    import director_helpers
    result = director_helpers._fallback_answer("show me recent sessions")
    assert "session" in result.lower() or "#1" in result


def test_fallback_answer_unknown():
    """_fallback_answer returns guidance for unrecognized questions."""
    import director_helpers
    result = director_helpers._fallback_answer("what is the meaning of life")
    assert "agents" in result.lower() or "sessions" in result.lower() or "status" in result.lower()


# ---- get_agency_context tests ----

def test_get_agency_context_returns_string():
    """get_agency_context returns a non-empty context string."""
    import director_helpers
    ctx = director_helpers.get_agency_context()
    assert isinstance(ctx, str)
    assert "Director" in ctx
    assert "testproj" in ctx


# ---- Line count verification ----

def test_director_under_300_lines():
    """director.py must be under 300 lines after split."""
    from pathlib import Path
    src = Path(__file__).parent / "director.py"
    lines = len(src.read_text(encoding="utf-8").splitlines())
    assert lines <= 300, f"director.py is {lines} lines, must be ≤300"


def test_director_helpers_under_300_lines():
    """director_helpers.py must be under 300 lines."""
    from pathlib import Path
    src = Path(__file__).parent / "director_helpers.py"
    lines = len(src.read_text(encoding="utf-8").splitlines())
    assert lines <= 300, f"director_helpers.py is {lines} lines, must be ≤300"


def test_director_ai_under_300_lines():
    """director_ai.py must be under 300 lines."""
    from pathlib import Path
    src = Path(__file__).parent / "director_ai.py"
    lines = len(src.read_text(encoding="utf-8").splitlines())
    assert lines <= 300, f"director_ai.py is {lines} lines, must be ≤300"


def test_director_ai_importable():
    """director_ai.py can be imported and exposes expected functions."""
    import director_ai
    assert callable(director_ai.ask_claude)
    assert callable(director_ai._fallback_answer)
