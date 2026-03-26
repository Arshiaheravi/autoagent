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

### Test Suite History

| Date | Tests | Status |
|------|-------|--------|
| 2026-03-26 | 22 | PASS |
| 2026-03-26 | 36 | PASS |
| 2026-03-26 | 58 | PASS |
