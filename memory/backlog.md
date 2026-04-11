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

### 124. Per-farm executive summary
- NEW endpoint: GET /api/farms/{id}/executive-summary — mirrors /api/intel/executive-summary but scoped to one farm (hectares, avg health, treatments, alerts, CO2e, 30-day activity)
- Tests: unknown farm 404, empty farm returns zeros, populated farm aggregates correctly
- WHY: Farmer-level dashboard for single-farm reviewers.

### 125. Per-field treatment cost effectiveness
- NEW endpoint: GET /api/farms/{id}/fields/{id}/treatment-cost-effectiveness — per treatment, show cost_mxn and health delta (closest score before/after applied_at)
- Tests: no treatments returns empty, mixed costs return cost-delta pairs, unknown field 404
- WHY: Farmers see which treatments gave the best value — FODECIJAL "AI with measurable ROI" angle.

---

### 126. Jalisco-specific crop variety knowledge base
- NEW endpoint: GET /api/knowledge/crops/{crop_name}/varieties — returns local Jalisco/LATAM varieties for a given crop with adaptation notes
- Seed with 3-5 local varieties each for: maiz (blue corn, criollo), agave (blue agave, tobaziche), frijol (negro de Jamapa, bayo), chile (chiltepín, poblano), tomate (jitomate bola, cherry)
- Tests: known crop returns varieties, unknown crop 404, variety fields present (name, region, altitude_m, water_mm, diseases)
- WHY: Western AI models fail because they don't know local varieties (Rest of World 2026). FODECIJAL differentiator: cultivOS knows Jalisco crops specifically, not just generic Western varieties.

---

### BLOCKED
### 20. WhatsApp chatbot MVP (needs WhatsApp Business API token)
### 21. Voice-to-insight pipeline (blocked on WhatsApp)

---

## Notes (session #256)
- #114 (soil CRUD /suelo), #116 (drone flights /vuelos), #119 (onboarding-status) removed — all three already implemented under existing names: api/soil.py, frontend/flights.html with stats strip, api/completeness.py at /api/farms/{id}/data-completeness.
- #118 completed this session as per-field endpoint at /api/farms/{farm_id}/fields/{field_id}/predictions/accuracy.
