"""Tests for red_bridge.py — time-to-fix metrics for Red findings."""
import pytest
import agency_db
import red_bridge


@pytest.fixture(autouse=True)
def _fresh_db(tmp_path, monkeypatch):
    """Each test gets a fresh SQLite database."""
    monkeypatch.setattr(agency_db, "_DB_PATH", tmp_path / "test.db")
    agency_db._local.conn = None
    yield
    agency_db._local.conn = None


def _insert_mapping(finding_id, severity="high", created_at="2026-04-01 10:00:00",
                     verified_at=None, vuln_type="sqli"):
    """Helper: insert a red_to_build_mappings row with known timestamps."""
    red_bridge._ensure_bridge_table()
    conn = red_bridge._get_agency_db()
    conn.execute("""
        INSERT INTO red_to_build_mappings
            (finding_id, target_name, vuln_type, severity, task_id, project, created_at, verified_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (finding_id, "test-target", vuln_type, severity, f"RED-{finding_id}",
          "test-project", created_at, verified_at))
    conn.commit()


# ── compute_red_metrics ──────────────────────────────────────────


def test_red_metrics_time_to_fix():
    """Core test: avg fix time per severity is computed correctly."""
    # Fixed in 2 hours
    _insert_mapping(1, severity="critical",
                    created_at="2026-04-01 10:00:00",
                    verified_at="2026-04-01 12:00:00")
    # Fixed in 4 hours
    _insert_mapping(2, severity="critical",
                    created_at="2026-04-01 10:00:00",
                    verified_at="2026-04-01 14:00:00")
    # Fixed in 24 hours
    _insert_mapping(3, severity="high",
                    created_at="2026-04-01 10:00:00",
                    verified_at="2026-04-02 10:00:00")
    # Unfixed — should appear in oldest_unfixed
    _insert_mapping(4, severity="medium",
                    created_at="2026-04-01 08:00:00")

    metrics = red_bridge.compute_red_metrics()

    # Avg fix time for critical = (2+4)/2 = 3.0 hours
    assert metrics["avg_fix_hours"]["critical"] == pytest.approx(3.0)
    # Avg fix time for high = 24.0 hours
    assert metrics["avg_fix_hours"]["high"] == pytest.approx(24.0)
    # Medium has no fixes — should not appear in avg_fix_hours
    assert "medium" not in metrics["avg_fix_hours"]

    # Oldest unfixed is finding 4
    assert metrics["oldest_unfixed"]["finding_id"] == 4
    assert metrics["oldest_unfixed"]["severity"] == "medium"

    # Total counts
    assert metrics["total"] == 4
    assert metrics["fixed"] == 3
    assert metrics["pending"] == 1


def test_red_metrics_empty_table():
    """No findings at all → sensible defaults."""
    metrics = red_bridge.compute_red_metrics()
    assert metrics["total"] == 0
    assert metrics["fixed"] == 0
    assert metrics["pending"] == 0
    assert metrics["avg_fix_hours"] == {}
    assert metrics["oldest_unfixed"] is None


def test_red_metrics_all_fixed():
    """All findings verified → no oldest_unfixed."""
    _insert_mapping(1, severity="low",
                    created_at="2026-04-01 10:00:00",
                    verified_at="2026-04-01 11:00:00")
    metrics = red_bridge.compute_red_metrics()
    assert metrics["pending"] == 0
    assert metrics["oldest_unfixed"] is None
    assert metrics["avg_fix_hours"]["low"] == pytest.approx(1.0)


def test_red_metrics_all_pending():
    """No fixes yet → avg_fix_hours empty, oldest_unfixed populated."""
    _insert_mapping(1, severity="high", created_at="2026-04-01 10:00:00")
    _insert_mapping(2, severity="high", created_at="2026-04-02 10:00:00")
    metrics = red_bridge.compute_red_metrics()
    assert metrics["avg_fix_hours"] == {}
    assert metrics["oldest_unfixed"]["finding_id"] == 1


def test_recommend_agent():
    """Existing function — sanity check."""
    assert red_bridge.recommend_agent("sqli") == "security-auditor"
    assert red_bridge.recommend_agent("rate_limiting") == "reliability-engineer"
    assert red_bridge.recommend_agent("unknown_type") == "security-auditor"


def test_severity_to_priority():
    """Existing function — sanity check."""
    assert red_bridge.severity_to_priority("critical") == "critical"
    assert red_bridge.severity_to_priority("info") == "low"
    assert red_bridge.severity_to_priority("") == "medium"
