# Backlog — FODECIJAL Sprint (deadline May 14, 2026)

## TDD Rules
- Write failing tests FIRST, then implement until they pass
- One task per session, no scope creep

## Priority: Features that make FODECIJAL demo compelling + strengthen the grant application

---

### 117. Alert audit trail date-range filter
- Extend existing GET /api/alerts/history with `start_date` and `end_date` query params (farm_id filter already exists)
- Add date-range pickers to existing /historial-alertas frontend page
- Tests: date range filter works, invalid dates rejected, empty range returns []
- WHY: FODECIJAL reviewers want time-scoped audit trails — current endpoint lacks date bounds.

### 120. Regenerative scorecard export endpoint
- NEW endpoint: GET /api/farms/{id}/regen-scorecard/export.csv — CSV of per-field regen metrics (SOC, cover crop days, synthetic inputs avoided, biodiversity score) for a given date range
- Uses existing regenerative scorecard service; just adds a CSV export surface
- Tests: CSV headers correct, rows match service output, date filter honored, empty farm returns header-only CSV
- WHY: FODECIJAL reviewers and certification bodies need downloadable evidence — screenshots are not audit-grade.

### 122. Field risk heatmap endpoint
- NEW endpoint: GET /api/farms/{id}/fields/risk-map — returns list of {field_id, name, lat, lon, risk_score, dominant_factor} for every field in farm, where risk_score combines latest health + weather alert severity + disease risk
- Frontend enhancement on existing /mapa page — colour markers red/amber/green by risk_score
- Tests: risk_score bounded 0-100, dominant_factor one of {health, weather, disease, thermal}, fields without data return null risk
- WHY: One screen answers "where do I walk today" — the core FODECIJAL demo moment.

### 123. Ancestral method recommendation by problem
- NEW endpoint: GET /api/knowledge/ancestral?problem=compaction&crop=maiz — filters ancestral_methods knowledge base by problem_type and crop compatibility
- Tests: filter combinations work, unknown problem returns [], maiz-compatible methods only returned for maiz
- WHY: Regenerative-first ethos requires ancestral methods to be SEARCHABLE, not just listed. FODECIJAL narrative: "TEK is queryable intelligence, not a PDF".

### 124. Per-farm executive summary
- NEW endpoint: GET /api/farms/{id}/executive-summary — mirrors /api/intel/executive-summary but scoped to one farm (hectares, avg health, treatments, alerts, CO2e, 30-day activity)
- Tests: unknown farm 404, empty farm returns zeros, populated farm aggregates correctly
- WHY: Farmer-level dashboard for single-farm reviewers.

### 125. Per-field treatment cost effectiveness
- NEW endpoint: GET /api/farms/{id}/fields/{id}/treatment-cost-effectiveness — per treatment, show cost_mxn and health delta (closest score before/after applied_at)
- Tests: no treatments returns empty, mixed costs return cost-delta pairs, unknown field 404
- WHY: Farmers see which treatments gave the best value — FODECIJAL "AI with measurable ROI" angle.

---

### BLOCKED
### 20. WhatsApp chatbot MVP (needs WhatsApp Business API token)
### 21. Voice-to-insight pipeline (blocked on WhatsApp)

---

## Notes (session #256)
- #114 (soil CRUD /suelo), #116 (drone flights /vuelos), #119 (onboarding-status) removed — all three already implemented under existing names: api/soil.py, frontend/flights.html with stats strip, api/completeness.py at /api/farms/{id}/data-completeness.
- #118 completed this session as per-field endpoint at /api/farms/{farm_id}/fields/{field_id}/predictions/accuracy.
