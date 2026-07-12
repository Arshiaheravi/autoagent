#!/usr/bin/env python3
"""Tenant provisioning + teardown — the assembly layer (Phase 6).

Ties the isolation primitives into one tenant lifecycle:
  provision   = register the tenant + create its volume (data_root) + seed its
                vault with the BYOK key.
  deprovision = the reverse, with hard guards so teardown can NEVER delete a path
                it doesn't own or a tenant it didn't provision.

The tenant registry is a control-plane JSON file (`AGENCY_HOME/tenants.json`) for
now — control-plane metadata managed by the operator/host. It moves into Postgres
with the control-plane API (Phase 5), which defines the privileged role that can
manage the registry without tripping tenant RLS. Volumes are host directories
under a single managed base; the container runner (sandbox.py) mounts one as the
tenant's workspace.

Teardown is the dangerous path (it removes data), so it is defensive by default:
soft-delete (mark status) unless ``delete_data=True``, refuses tenants not in the
registry, and refuses any data_root that doesn't resolve *inside* the managed
base — a generalization of the concierge cascade-delete guard.
"""
import json
import os
import shutil
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from tenant import require_valid_tenant_id


def _base() -> Path:
    """AGENCY_HOME via the registry SSoT (honours AUTOAGENT_HOME / test isolation)."""
    import registry
    return registry.AGENCY_HOME


def tenants_base() -> Path:
    """Managed root that ALL tenant volumes live under. Teardown never escapes it."""
    return _base() / "tenants"


def _registry_path() -> Path:
    return _base() / "tenants.json"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class TenantRecord:
    tenant_id: str
    data_root: str
    plan: str = "concierge"
    status: str = "active"
    created_at: str = ""

    @property
    def data_root_path(self) -> Path:
        return Path(self.data_root)


# ── registry I/O (control-plane JSON; -> Postgres in Phase 5) ────────────────

def _load_registry() -> dict:
    path = _registry_path()
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _save_registry(data: dict) -> None:
    path = _registry_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, indent=2), encoding="utf-8")
    os.replace(tmp, path)                    # atomic


def get_tenant(tenant_id: str) -> Optional[TenantRecord]:
    rec = _load_registry().get(tenant_id)
    return TenantRecord(**rec) if rec else None


def list_tenants() -> list:
    return [TenantRecord(**r) for r in _load_registry().values()]


def _default_data_root(tenant_id: str) -> Path:
    return tenants_base() / tenant_id


# ── provision ───────────────────────────────────────────────────────────────

def provision_tenant(tenant_id: str, *, byok_key: Optional[str] = None,
                     plan: str = "concierge", data_root: Optional[str] = None) -> TenantRecord:
    """Create (or re-activate) a tenant: registry row + volume dir + vault seed.

    Idempotent: provisioning an existing tenant updates plan/status and re-seeds
    the key if given, but never clobbers its data_root or wipes its volume.
    """
    require_valid_tenant_id(tenant_id)
    # Fail fast BEFORE writing any state: if a BYOK key was given but the vault
    # isn't configured, we'd otherwise register a tenant and then blow up storing
    # the key, leaving a half-provisioned tenant with no key. Refuse up front.
    if byok_key and not os.environ.get("AUTOAGENT_VAULT_KEY"):
        raise RuntimeError(
            "byok_key given but AUTOAGENT_VAULT_KEY is not set — refusing to "
            "provision without a vault to encrypt it (would strand the key)."
        )
    reg = _load_registry()

    existing = reg.get(tenant_id)
    root = Path(existing["data_root"]) if existing else (
        Path(data_root) if data_root else _default_data_root(tenant_id))

    # Volume: the tenant's isolated filesystem root (the container mounts this).
    root.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(root, 0o700)
    except OSError:
        pass
    (root / "projects").mkdir(exist_ok=True)

    rec = TenantRecord(
        tenant_id=tenant_id,
        data_root=str(root),
        plan=plan,
        status="active",
        created_at=existing["created_at"] if existing else _now(),
    )
    reg[tenant_id] = asdict(rec)
    _save_registry(reg)

    if byok_key:
        # Vault is opt-in (needs AUTOAGENT_VAULT_KEY). Surface the misconfig loudly
        # rather than silently storing a stranger's key in plaintext somewhere.
        import vault
        vault.put_secret(tenant_id, "ANTHROPIC_API_KEY", byok_key)

    return rec


# ── deprovision (the dangerous path) ────────────────────────────────────────

def _assert_safe_to_delete(root: Path) -> None:
    """Refuse to delete anything that doesn't resolve INSIDE the managed base."""
    base = tenants_base().resolve()
    resolved = root.resolve()
    if resolved == base or base not in resolved.parents:
        raise RuntimeError(
            f"refusing to delete {resolved}: not inside managed tenants base {base}"
        )


def deprovision_tenant(tenant_id: str, *, delete_data: bool = False) -> bool:
    """Tear a tenant down. Soft by default (status=deleted); delete_data=True also
    removes its volume, vault blob, and Postgres rows.

    Returns False if the tenant was never provisioned (nothing done) — teardown
    never operates on an unknown tenant, so it can't be aimed at an arbitrary path.
    """
    require_valid_tenant_id(tenant_id)
    reg = _load_registry()
    rec = reg.get(tenant_id)
    if not rec:
        return False

    if delete_data:
        root = Path(rec["data_root"])
        _assert_safe_to_delete(root)         # guard BEFORE any removal
        if root.exists():
            shutil.rmtree(root)
        # Vault blob (best-effort; its own path validation applies).
        try:
            import vault
            vp = vault._vault_path(tenant_id)
            if vp.exists():
                vp.unlink()
        except Exception:
            pass
        # Postgres rows for this tenant, when the control DB is Postgres.
        try:
            import control_pg
            if control_pg.is_enabled():
                _purge_pg_rows(tenant_id)
        except Exception:
            pass
        reg.pop(tenant_id, None)
    else:
        rec["status"] = "deleted"
        reg[tenant_id] = rec

    _save_registry(reg)
    return True


def _purge_pg_rows(tenant_id: str) -> None:
    """Delete a tenant's rows from every control table.

    Defense-in-depth: an explicit ``WHERE tenant_id = %s`` scopes the delete even
    if RLS is absent (a misconfigured DB, a BYPASSRLS/superuser role, policies not
    applied) — a WHERE-less DELETE trusting RLS alone would wipe EVERY tenant in
    exactly that failure mode. RLS remains the primary boundary; this is the belt.
    Table names come from the fixed TENANT_TABLES constant, never user input.
    """
    import control_pg
    with control_pg.tenant_conn(tenant_id) as conn:
        for table in control_pg.TENANT_TABLES:
            conn.execute(f"DELETE FROM {table} WHERE tenant_id = %s", (tenant_id,))
