# Backlog — FODECIJAL Sprint (deadline May 14, 2026)

## TDD Rules
- Write failing tests FIRST, then implement until they pass
- One task per session, no scope creep

## Priority: Features that make FODECIJAL demo compelling + strengthen the grant application

---

### 120. Regenerative scorecard export endpoint
- NEW endpoint: GET /api/farms/{id}/regen-scorecard/export.csv — CSV of per-field regen metrics (SOC, cover crop days, synthetic inputs avoided, biodiversity score) for a given date range
- Uses existing regenerative scorecard service; just adds a CSV export surface
- Tests: CSV headers correct, rows match service output, date filter honored, empty farm returns header-only CSV
- WHY: FODECIJAL reviewers and certification bodies need downloadable evidence — screenshots are not audit-grade.

### 124. Per-farm executive summary
- NEW endpoint: GET /api/farms/{id}/executive-summary — mirrors /api/intel/executive-summary but scoped to one farm (hectares, avg health, treatments, alerts, CO2e, 30-day activity)
- Tests: unknown farm 404, empty farm returns zeros, populated farm aggregates correctly
- WHY: Farmer-level dashboard for single-farm reviewers.

---

### BLOCKED
### 20. WhatsApp chatbot MVP (needs WhatsApp Business API token)
### 21. Voice-to-insight pipeline (blocked on WhatsApp)

---

## Notes (session #263)
- #117 completed: date-range filter on GET /api/alerts/history. 8 tests, 2585 total.
- #125 (per-field treatment cost effectiveness) already implemented in treatment_cost_effectiveness.py — removed from backlog.
- #114 (soil CRUD /suelo), #116 (drone flights /vuelos), #119 (onboarding-status) removed — all already implemented.
- #118 completed as per-field endpoint at /api/farms/{farm_id}/fields/{field_id}/predictions/accuracy.
