# Knowledge Base

### Session Reflexion — 2026-03-26

ACCOMPLISHED: Built Farm + Field CRUD API (models, routes, tests) — 22 tests passing.
FAILED: Nothing — clean session.
RULE: [2026-03-26] cultivOS conftest.py uses `lambda: db` for dependency override (not a generator) — works because FastAPI handles both plain returns and generators for Depends. Follow this pattern for all new route tests.

### Session #2 Reflexion — 2026-03-26

ACCOMPLISHED: Built Soil Analysis CRUD API (ORM model, Pydantic schemas with range validation, nested routes under fields, 14 tests).
FAILED: Nothing — clean session.
RULE: [2026-03-26] For nested resources (soil under field under farm), extract a `_get_field()` helper that validates both parent entities exist — avoids duplicating farm+field lookup across every endpoint. Follow this pattern for all future nested resources (flights, health scores, etc.).

### Session #3 Reflexion — 2026-03-26

ACCOMPLISHED: Built NDVI processing service — pure computation (compute_ndvi + compute_ndvi_stats), ORM model with JSON zones column, REST API nested under fields, 22 new tests including golden set guards.
FAILED: NumPy RuntimeWarning on division by zero in np.where — fixed with np.errstate context manager.
RULE: [2026-03-26] Use `np.errstate(divide="ignore", invalid="ignore")` context manager when doing conditional division with `np.where` — NumPy evaluates both branches before selecting, causing spurious warnings.

### Session #4 Reflexion — 2026-03-26 (META)

ACCOMPLISHED: Created project_root.md and tech_debt.md (both referenced by PROMPT.md but missing). Added service composition guidance to PROMPT.md. Added partial-input degradation rules to crop-analysis.md. Refined backlog with dashboard task.
FAILED: Nothing — preventive session, no failures to fix.
RULE: [2026-03-26] The autoagent branch on this machine is `MacOS`, not `master` — always push to `MacOS` when on this device.
RULE: [2026-03-26] When meta sessions find no failures: look for upcoming risks (what will the next 2-3 work sessions need that isn't documented yet?) and add preventive guidance to skill files.

### Session #5 Reflexion — 2026-03-26

ACCOMPLISHED: Built health scoring engine — pure service (compute_health_score) combining NDVI + soil data into 0-100 score, REST API nested under fields, 28 new tests including golden set guards.
FAILED: Nothing — clean session.
RULE: [2026-03-26] For multi-source composition services, compute the raw score from primary inputs first (before trend), then use that raw score to determine trend, then fold trend back into the final weighted score. This avoids circular dependency between score and trend.
RULE: [2026-03-26] When composing existing services (NDVI + soil → health), fetch the latest record of each type from DB and build typed input dicts — don't pass ORM objects into pure functions.

### Test Suite History

| Date | Tests | Status |
|------|-------|--------|
| 2026-03-26 | 22 | PASS |
| 2026-03-26 | 36 | PASS |
| 2026-03-26 | 58 | PASS |
| 2026-03-26 | 86 | PASS |
