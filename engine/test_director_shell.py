#!/usr/bin/env python3
"""Tests for the terminal director shell."""
import sys
import types


def _stub_director_helpers(monkeypatch):
    helpers = types.ModuleType("director_helpers")
    helpers.handle_command = lambda cmd: "<b>Agency Status</b>\nReady"
    brain = types.ModuleType("director_brain")
    brain.ask_brain = lambda text: f"<b>Brain</b>: {text}"
    monkeypatch.setitem(sys.modules, "director_helpers", helpers)
    monkeypatch.setitem(sys.modules, "director_brain", brain)
    monkeypatch.delitem(sys.modules, "director_shell", raising=False)


def test_render_terminal_strips_html(monkeypatch):
    _stub_director_helpers(monkeypatch)
    import director_shell
    rendered = director_shell.render_terminal("<b>Agency</b><br/>Ready")
    assert rendered == "Agency\nReady"


def test_route_input_command(monkeypatch):
    _stub_director_helpers(monkeypatch)
    import director_shell
    assert "Agency Status" in director_shell.route_input("/HELP")


def test_route_input_freetext(monkeypatch):
    _stub_director_helpers(monkeypatch)
    import director_shell
    assert "Brain" in director_shell.route_input("hello")


def test_route_input_quit(monkeypatch):
    _stub_director_helpers(monkeypatch)
    import director_shell
    assert director_shell.route_input("/quit") is None


def test_status_text_for_command(monkeypatch):
    _stub_director_helpers(monkeypatch)
    import director_shell
    assert director_shell.status_text("/status") == "processing..."


def test_status_text_for_freetext(monkeypatch):
    _stub_director_helpers(monkeypatch)
    import director_shell
    assert director_shell.status_text("hello") == "thinking..."


def test_status_text_for_quit(monkeypatch):
    _stub_director_helpers(monkeypatch)
    import director_shell
    assert director_shell.status_text("/quit") == ""
