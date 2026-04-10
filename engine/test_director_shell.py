#!/usr/bin/env python3
"""Tests for the terminal director shell."""
import sys
import types


def _stub_director_helpers(monkeypatch):
    helpers = types.ModuleType("director_helpers")
    helpers.handle_command = lambda cmd: "<b>Agency Status</b>\nReady"
    helpers._fallback_answer = lambda text: f"<b>Echo</b>: {text}"
    monkeypatch.setitem(sys.modules, "director_helpers", helpers)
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
    assert "hello" in director_shell.route_input("hello")


def test_route_input_quit(monkeypatch):
    _stub_director_helpers(monkeypatch)
    import director_shell
    assert director_shell.route_input("/quit") is None
