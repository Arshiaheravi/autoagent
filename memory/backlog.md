# Backlog — FODECIJAL Sprint (deadline May 14, 2026)

## TDD Rules
- Write failing tests FIRST, then implement until they pass
- One task per session, no scope creep

## Priority: Features that make FODECIJAL demo compelling + strengthen the grant application

---

### 114. Soil analysis CRUD at /suelo — dedicated soil lab endpoints
- NEW endpoints: GET/POST /api/farms/{id}/fields/{id}/soil — dedicated soil analysis CRUD (SoilAnalysis ORM already exists but only used internally)
- Frontend page at /suelo with field selector, soil history table, Chart.js pH/OM trends
- Tests: CRUD works, history ordered by date, chart data shape
- WHY: Soil is the foundation of regenerative agriculture — FODECIJAL reviewers need to see soil data tracked longitudinally.

### 116. Drone flight log history at /vuelos — compliance and maintenance
- NEW page at /vuelos with farm/field selector, flight log table (date, duration, battery, coverage), stats strip (total flights, total hours, total hectares)
- Uses existing FlightLog ORM model
- Tests: page loads, table renders, stats calculated
- WHY: Drone compliance is a regulatory requirement — FODECIJAL reviewers see operational maturity.

### 117. Alert audit trail at /historial-alertas-detalle
- NEW endpoint: GET /api/farms/{id}/alerts/audit — query AlertLog records with filters (type, severity, date range)
- Frontend enhancement on existing /historial-alertas with detailed timeline and severity filter
- Tests: filter by type works, date range works, empty farm returns []
- WHY: Shows FODECIJAL the alert system has an audit trail — accountability and transparency.

### 118. Prediction vs actual comparison — AI accuracy validation
- NEW endpoint: GET /api/farms/{id}/fields/{id}/predictions/accuracy — compare PredictionSnapshot predictions against actual outcomes
- Frontend section on existing /precision-ia page with comparison chart
- Tests: accuracy calc correct, handles missing actuals, chart data shape
- WHY: FODECIJAL scientific rigor — AI that proves its predictions were right.

### 119. Farm onboarding checklist endpoint
- NEW endpoint: GET /api/farms/{id}/onboarding-status — returns checklist of what data has been collected (weather, soil, NDVI, thermal, treatments) with completion %
- Frontend page at /onboarding-granja with progress bar and action items
- Tests: empty farm shows 0%, farm with all data shows 100%, partial data shows correct %
- WHY: Farmer retention — show new farms exactly what data to collect next for maximum AI value.

### 120. Regenerative scorecard export endpoint
- NEW endpoint: GET /api/farms/{id}/regen-scorecard/export.csv — CSV of per-field regen metrics (SOC, cover crop days, synthetic inputs avoided, biodiversity score) for a given date range
- Uses existing regenerative scorecard service; just adds a CSV export surface
- Tests: CSV headers correct, rows match service output, date filter honored, empty farm returns header-only CSV
- WHY: FODECIJAL reviewers and certification bodies need downloadable evidence — screenshots are not audit-grade.

### 121. Per-crop treatment effectiveness comparison
- NEW endpoint: GET /api/intel/treatment-effectiveness-by-crop?crop=maiz — aggregate health delta (after - before) for each treatment type applied to that crop, rank by mean delta + n samples
- Reuses effectiveness before/after logic from analytics service
- Tests: filter by crop works, unknown crop returns empty list, treatments with <2 samples flagged low-confidence
- WHY: Cerebro's core value is "which treatment actually worked for MY crop in MY region" — this is the answer, endpoint form.

### 122. Field risk heatmap endpoint
- NEW endpoint: GET /api/farms/{id}/fields/risk-map — returns list of {field_id, name, lat, lon, risk_score, dominant_factor} for every field in farm, where risk_score combines latest health + weather alert severity + disease risk
- Frontend enhancement on existing /mapa page — colour markers red/amber/green by risk_score
- Tests: risk_score bounded 0-100, dominant_factor one of {health, weather, disease, thermal}, fields without data return null risk
- WHY: One screen answers "where do I walk today" — the core FODECIJAL demo moment.

### 123. Ancestral method recommendation by problem
- NEW endpoint: GET /api/knowledge/ancestral?problem=compaction&crop=maiz — filters ancestral_methods knowledge base by problem_type and crop compatibility
- Tests: filter combinations work, unknown problem returns [], maiz-compatible methods only returned for maiz
- WHY: Regenerative-first ethos requires ancestral methods to be SEARCHABLE, not just listed. FODECIJAL narrative: "TEK is queryable intelligence, not a PDF".

---

### BLOCKED
### 20. WhatsApp chatbot MVP (needs WhatsApp Business API token)
### 21. Voice-to-insight pipeline (blocked on WhatsApp)
