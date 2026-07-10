"""Tenant SSoT — the isolation-unit foundation for multi-tenant deployments."""
import importlib
from pathlib import Path

import tenant as tenant_mod
from tenant import DEFAULT_TENANT_ID, Tenant, current_tenant


def test_default_tenant_is_single_tenant_home(monkeypatch):
    monkeypatch.delenv("AUTOAGENT_HOME", raising=False)
    monkeypatch.delenv("AUTOAGENT_TENANT_ID", raising=False)
    t = Tenant.default()
    assert t.tenant_id == DEFAULT_TENANT_ID
    assert t.data_root == Path.home() / ".autoagent"
    assert t.db_path == Path.home() / ".autoagent" / "agency.db"


def test_current_tenant_defaults_when_env_unset(monkeypatch):
    monkeypatch.delenv("AUTOAGENT_HOME", raising=False)
    monkeypatch.delenv("AUTOAGENT_TENANT_ID", raising=False)
    t = current_tenant()
    assert t.tenant_id == DEFAULT_TENANT_ID
    assert t.data_root == Path.home() / ".autoagent"


def test_env_overrides_id_and_root_together(monkeypatch, tmp_path):
    root = tmp_path / "acme_vol"
    monkeypatch.setenv("AUTOAGENT_TENANT_ID", "acme")
    monkeypatch.setenv("AUTOAGENT_HOME", str(root))
    t = current_tenant()
    assert t.tenant_id == "acme"
    assert t.data_root == root
    # db lives under the tenant's own root — never the shared ~/.autoagent
    assert t.db_path == root / "agency.db"
    assert t.projects_dir == root / "projects"


def test_tenant_is_immutable():
    t = Tenant("x", Path("/tmp/x"))
    try:
        t.tenant_id = "y"  # type: ignore[misc]
    except Exception as e:
        assert "frozen" in str(e).lower() or "cannot assign" in str(e).lower()
    else:
        raise AssertionError("Tenant should be frozen/immutable")


def test_registry_home_derives_from_tenant(monkeypatch, tmp_path):
    """registry.AGENCY_HOME and agency_db._DB_PATH resolve to the same tenant root."""
    root = tmp_path / "tenant_root"
    monkeypatch.setenv("AUTOAGENT_HOME", str(root))
    import registry
    import agency_db
    importlib.reload(registry)
    importlib.reload(agency_db)
    try:
        assert registry.AGENCY_HOME == root
        # The historical bug: agency_db ignored AUTOAGENT_HOME. Now they agree.
        assert agency_db._DB_PATH == root / "agency.db"
        assert agency_db._DB_PATH.parent == registry.AGENCY_HOME
    finally:
        # Restore module state for the rest of the suite (conftest re-patches too).
        monkeypatch.delenv("AUTOAGENT_HOME", raising=False)
        importlib.reload(registry)
        importlib.reload(agency_db)
