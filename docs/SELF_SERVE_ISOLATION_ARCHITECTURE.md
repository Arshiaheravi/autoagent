# Self-serve multi-tenant isolation — architecture

Status: **DESIGN / awaiting two decisions** (see "Decisions to lock"). No code yet.

## Why

Today "multi-tenant" = project folders under one `~/.autoagent` on one machine,
all sharing one OS process, one SQLite `agency.db`, one council pgvector, one
filesystem. The concierge fixes make that *safe at small scale when the operator
runs it*. Self-serve (strangers sign up, provision themselves, run their own
agents) needs a real per-tenant boundary, because each session runs
`claude -p …` which executes bash + writes files + runs git in the tenant's
workspace — arbitrary code execution on shared infra is the thing to isolate.

## Current seams (what we build on)

| Concern | Today | Seam we exploit |
|---|---|---|
| FS root | `AGENCY_HOME = ~/.autoagent`, per-project `projects/<name>/` | already `AUTOAGENT_HOME` env-overridable |
| Control DB | single global `~/.autoagent/agency.db` (SQLite, thread-local conn) | `agency_db._DB_PATH` is the one chokepoint |
| Council memory | shared pgvector, now `project`-scoped in SQL | project filter already threaded |
| Session exec | `subprocess.Popen(["claude", …], cwd=project_root)` | one spawn site in `run.py` |
| BYOK keys | per-project `config.json` (gitignored) + env | no vault yet |
| Identity | project = a name in a **global** namespace | needs `(tenant_id, project)` |

## Target architecture (recommended)

```
                       ┌─────────────────────────────┐
   signup / API  ───▶  │  CONTROL PLANE (FastAPI)     │
                       │  auth · tenants · billing    │
                       │  provisioning · job queue    │
                       └───────────┬─────────────────┘
                                   │  enqueues a session job
                    ┌──────────────┼───────────────┐
                    ▼              ▼               ▼
             ┌───────────┐  ┌───────────┐   ┌───────────┐
             │ tenant A  │  │ tenant B  │   │ tenant C  │   ← isolated SANDBOX
             │ engine +  │  │ engine +  │   │ engine +  │     (own volume, own
             │ repos vol │  │ repos vol │   │ repos vol │      AUTOAGENT_HOME,
             └─────┬─────┘  └─────┬─────┘   └─────┬─────┘      BYOK key injected)
                   └──────────────┼───────────────┘
                                  ▼
                     ┌──────────────────────────┐
                     │ Postgres (control plane)  │  every row tenant_id-scoped,
                     │  + pgvector (council mem) │  Row-Level Security enforced
                     └──────────────────────────┘
```

- **Isolation boundary** = the sandbox (Fork A) + RLS on the data plane (Fork B).
- The engine barely changes: it already reads `AUTOAGENT_HOME` and spawns one
  subprocess. The new work is the control plane + the sandbox runtime + moving
  the control DB to Postgres-with-RLS + a BYOK vault.

## Decisions to lock (these fork everything)

### Fork A — the execution sandbox
| Option | Isolation | Ops cost | Notes |
|---|---|---|---|
| **A1 container-per-tenant** (recommended start) | strong (own kernel cgroup, own volume) | medium | one long-lived container per tenant; docker-compose → Fly Machines later |
| A2 container-per-session (ephemeral) | strongest (fresh env each run, like Anthropic Managed Agents) | high | more orchestration; best end-state |
| A3 shared host, per-OS-user + AUTOAGENT_HOME | weak (shared kernel, FS perms only) | low | NOT safe for untrusted signups |

Recommendation: **A1 now, design so A2 is a later swap** (both key off tenant_id
+ AUTOAGENT_HOME + injected key; only the runner differs).

### Fork B — the control-plane data store
| Option | Isolation | Enables | Cost |
|---|---|---|---|
| **B1 Postgres + tenant_id + RLS** (recommended) | strong (DB-enforced row scoping) | billing/usage rollups, one ops surface | migrate agency_db SQLite→Postgres |
| B2 per-tenant SQLite (own agency.db per home) | physical | matches today's file model | no cross-tenant control view; ops sprawl |
| B3 Postgres schema-per-tenant | strong | hard isolation | migration + schema management overhead |

Recommendation: **B1** — RLS is the enforced boundary, and it's the only option
that gives an operator/billing view without cross-tenant queries.

## Build phases (once A + B are locked)

1. **Tenant model + tenant_id everywhere** (decision-independent foundation):
   introduce `Tenant` (tenant_id + data_root), make `AGENCY_HOME`/`_DB_PATH`
   derive from it, add `tenant_id` as a first-class column/scoping key. Additive,
   back-compat (single-tenant = one implicit tenant). Fully tested.
2. **Control-plane DB**: migrate agency_db → Postgres (per Fork B), add RLS
   policies keyed on `tenant_id`, session-set the tenant on every connection.
3. **BYOK vault**: encrypted-at-rest secrets, decrypted + injected as env into
   the sandbox at session start; never on disk in plaintext.
4. **Sandbox runtime** (per Fork A): a runner that launches a tenant's session in
   its container with its volume + injected key; the engine's one spawn site
   calls the runner instead of `subprocess.Popen` directly.
5. **Control-plane API**: auth, `POST /tenants` (provision), `POST /sessions`
   (enqueue), status stream. (Billing/UI can be a separate track.)
6. **Provisioning + teardown**: create/destroy a tenant's volume + DB scope +
   container; safe teardown (the concierge cascade-delete guard generalizes here).

Each phase ships tested, behind the single-tenant default so nothing breaks until
the control plane turns it on.

## Risks / non-negotiables
- The sandbox is the security boundary — a tenant's `claude -p` must never reach
  another tenant's volume, key, or DB rows. Phase 4 gets an adversarial test.
- BYOK keys are the crown jewels — vault or bust; never `config.json` for a
  self-serve tenant.
- RLS must be *default-deny* — a query without a tenant set returns nothing, not
  everything.
- Don't build billing/auth UI before the isolation boundary is proven.
