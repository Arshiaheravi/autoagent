"""Unit tests for council_usage.check_provider_budget — the hard spend gate."""

import council_usage as cu


# ── check_provider_budget ──────────────────────────────────────────

def test_under_budget_allowed(monkeypatch):
    monkeypatch.setattr(cu, "get_budgets", lambda: {"openai": 50.0})
    monkeypatch.setattr(cu, "get_provider_spending",
                        lambda period="month": {"openai": {"cost_usd": 12.0}})
    ok, reason = cu.check_provider_budget("openai")
    assert ok is True
    assert "12.00" in reason and "50.00" in reason


def test_over_budget_blocked(monkeypatch):
    monkeypatch.setattr(cu, "get_budgets", lambda: {"openai": 50.0})
    monkeypatch.setattr(cu, "get_provider_spending",
                        lambda period="month": {"openai": {"cost_usd": 50.0}})
    ok, reason = cu.check_provider_budget("openai")
    assert ok is False
    assert "over budget" in reason


def test_no_spend_recorded_allowed(monkeypatch):
    monkeypatch.setattr(cu, "get_budgets", lambda: {"gemini": 20.0})
    monkeypatch.setattr(cu, "get_provider_spending", lambda period="month": {})
    ok, _ = cu.check_provider_budget("gemini")
    assert ok is True


def test_unknown_provider_fails_open(monkeypatch):
    monkeypatch.setattr(cu, "get_budgets", lambda: {"openai": 50.0})
    ok, reason = cu.check_provider_budget("bogus")
    assert ok is True
    assert "no budget defined" in reason


def test_gate_error_fails_open(monkeypatch):
    def boom():
        raise RuntimeError("config corrupt")
    monkeypatch.setattr(cu, "get_budgets", boom)
    ok, reason = cu.check_provider_budget("openai")
    assert ok is True
    assert "gate error" in reason
