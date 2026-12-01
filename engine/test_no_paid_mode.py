"""AUTOAGENT_NO_PAID=1 must remove paid-provider keys even after .env refills them."""
import self_improve


def test_strip_removes_every_paid_key(monkeypatch):
    for k in self_improve.PAID_KEYS:
        monkeypatch.setenv(k, "sk-test")
    removed = self_improve._strip_paid_keys()
    assert set(removed) == set(self_improve.PAID_KEYS)
    import os
    assert not any(os.environ.get(k) for k in self_improve.PAID_KEYS)


def test_strip_leaves_unrelated_env(monkeypatch):
    monkeypatch.setenv("PATH_SENTINEL_X", "keep")
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    self_improve._strip_paid_keys()
    import os
    assert os.environ["PATH_SENTINEL_X"] == "keep"


def test_no_paid_mode_flag(monkeypatch):
    monkeypatch.delenv("AUTOAGENT_NO_PAID", raising=False)
    assert not self_improve.no_paid_mode()
    monkeypatch.setenv("AUTOAGENT_NO_PAID", "1")
    assert self_improve.no_paid_mode()


def test_preflight_does_not_fail_on_missing_keys_in_no_paid_mode(monkeypatch):
    monkeypatch.setenv("AUTOAGENT_NO_PAID", "1")
    for k in self_improve.REQUIRED_KEYS:
        monkeypatch.delenv(k, raising=False)
    assert self_improve._preflight_keys() == []


def test_preflight_still_reports_missing_keys_normally(monkeypatch):
    monkeypatch.delenv("AUTOAGENT_NO_PAID", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    assert "OPENAI_API_KEY" in self_improve._preflight_keys()
