# Backlog — FODECIJAL Sprint (deadline May 14, 2026)

## TDD Rules
- Write failing tests FIRST, then implement until they pass
- One task per session, no scope creep

## Priority: Features that make FODECIJAL demo compelling + strengthen the grant application

---

### 111. Crop photo analysis endpoint (infrastructure)
- NEW endpoint: POST /api/farms/{id}/fields/{id}/photos — accept crop photo upload, store metadata, return placeholder analysis (color histogram, basic classification)
- ORM: FieldPhoto (field_id, filename, uploaded_at, analysis_json)
- Tests: upload works, metadata stored, analysis returns, invalid image rejected
- WHY: Shows FODECIJAL the platform is ready for computer vision — even without full ML, the infrastructure and data pipeline are built.

### 114. Soil analysis CRUD at /suelo — dedicated soil lab endpoints
- NEW endpoints: GET/POST /api/farms/{id}/fields/{id}/soil — dedicated soil analysis CRUD (SoilAnalysis ORM already exists but only used internally)
- Frontend page at /suelo with field selector, soil history table, Chart.js pH/OM trends
- Tests: CRUD works, history ordered by date, chart data shape
- WHY: Soil is the foundation of regenerative agriculture — FODECIJAL reviewers need to see soil data tracked longitudinally.

### 115. Region profile endpoint — location-aware context
- NEW endpoint: GET /api/regions/{region} — surface region-specific data (climate zone, typical crops, soil types, currency, ancestral methods count)
- Uses existing regions.py service that resolves location → agricultural context
- Tests: valid region returns profile, unknown region returns 404, crops list non-empty
- WHY: Proves the platform is context-aware — Jalisco vs Ontario recommendations differ because the system knows each region.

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

---

### BLOCKED
### 20. WhatsApp chatbot MVP (needs WhatsApp Business API token)
### 21. Voice-to-insight pipeline (blocked on WhatsApp)
