# Current Task: #184 Cooperative disease outbreak risk aggregate

Session #326 (WORK) | Baseline: 3128 tests

ARCH DECISION: Compose existing `compute_disease_risk_assessment(field, db)` per-field, aggregate across all member farms — don't rewrite risk logic.
Approach: (A) compose existing per-field service — fewer new functions, reuses proven risk logic.

Steps: 7 total | 7 remaining
- [ ] Write Pydantic model (outbreak_risk.py)
- [ ] Write failing tests (test_outbreak_risk.py) — coop with 2 farms + disease data, no sensor data, 404
- [ ] TDD gate: run tests, confirm red
- [ ] Implement service (outbreak_risk.py) — iterate coop farms → fields → compute_disease_risk_assessment → aggregate
- [ ] Wire GET /api/cooperatives/{coop_id}/outbreak-risk route
- [ ] Run full test suite — all green, count >= 3128
- [ ] Verification gate → commit → push → log
