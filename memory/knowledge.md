# Knowledge Base

### Session Reflexion — 2026-03-26

ACCOMPLISHED: Built Farm + Field CRUD API (models, routes, tests) — 22 tests passing.
FAILED: Nothing — clean session.
RULE: [2026-03-26] cultivOS conftest.py uses `lambda: db` for dependency override (not a generator) — works because FastAPI handles both plain returns and generators for Depends. Follow this pattern for all new route tests.

### Session #2 Reflexion — 2026-03-26

ACCOMPLISHED: Built Soil Analysis CRUD API (ORM model, Pydantic schemas with range validation, nested routes under fields, 14 tests).
FAILED: Nothing — clean session.
RULE: [2026-03-26] For nested resources (soil under field under farm), extract a `_get_field()` helper that validates both parent entities exist — avoids duplicating farm+field lookup across every endpoint. Follow this pattern for all future nested resources (flights, health scores, etc.).

### Test Suite History

| Date | Tests | Status |
|------|-------|--------|
| 2026-03-26 | 22 | PASS |
| 2026-03-26 | 36 | PASS |
