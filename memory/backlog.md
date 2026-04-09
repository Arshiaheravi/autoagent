# Backlog — FODECIJAL Sprint (deadline May 14, 2026)

## TDD Rules
- Write failing tests FIRST, then implement until they pass
- One task per session, no scope creep

## Priority: Features that make FODECIJAL demo compelling + strengthen the grant application

---

### 107. Prediction accuracy tracker — compare forecasts vs actuals
- NEW endpoint: GET /api/intel/prediction-accuracy — compare past yield predictions, health score projections, and treatment effectiveness estimates against actual outcomes
- Store prediction snapshots, compare when new data arrives, compute MAPE/R2
- Tests: accuracy computation with known data, endpoint returns metrics, empty state graceful
- WHY: Scientific rigor for FODECIJAL — AI that measures its own accuracy and improves. No competitor shows prediction validation.

### 108. Farmer impact summary at /impacto-agricultor
- NEW endpoint: GET /api/farms/{id}/farmer-impact — aggregate farmer journey metrics (days since onboard, recommendations received, treatments applied, health improvement %, estimated savings MXN)
- Frontend page showing per-farmer impact cards with before/after health scores
- Tests: impact computation, page renders, multiple farms
- WHY: FODECIJAL wants evidence of farmer-level impact. "Farmer X improved field health by 23% and saved $15K MXN after following 8 AI recommendations."

### 109. Multi-farm executive dashboard at /ejecutivo
- NEW endpoint: GET /api/intel/executive-summary — platform-wide KPIs (total farms, fields, hectares, avg health, total CO2e sequestered, total treatments applied, active alerts)
- Frontend page with big number cards, trend sparklines, and 30-day activity chart
- Tests: summary aggregation, page loads, sparkline containers render
- WHY: Grant reviewers and investors see platform scale at a glance — one-page proof of deployment readiness.

### 110. Cooperative management — farmer groups at /cooperativa
- NEW ORM: Cooperative (name, state, contact), farm belongs_to cooperative
- Endpoints: CRUD /api/cooperatives, GET /api/cooperatives/{id}/dashboard (aggregate stats across member farms)
- Frontend page showing cooperative list with health/carbon/economic rollups
- Tests: CRUD, dashboard aggregation, page renders
- WHY: FODECIJAL and Impulsora both evaluate scalability — cooperatives show the platform serves organized farmer groups, not just individuals.

### 111. Crop photo analysis endpoint (infrastructure)
- NEW endpoint: POST /api/farms/{id}/fields/{id}/photos — accept crop photo upload, store metadata, return placeholder analysis (color histogram, basic classification)
- ORM: FieldPhoto (field_id, filename, uploaded_at, analysis_json)
- Tests: upload works, metadata stored, analysis returns, invalid image rejected
- WHY: Shows FODECIJAL the platform is ready for computer vision — even without full ML, the infrastructure and data pipeline are built.

### 112. Soil amendment calculator at /calculadora-suelo
- NEW endpoint: POST /api/intel/soil-amendment — given current soil pH/NPK/OM and target values, calculate required organic amendments (compost, lime, bone meal) with quantities per hectare
- Frontend page with input form + results display showing amendment prescriptions
- Tests: calculation accuracy with known inputs, endpoint returns prescriptions, page renders
- WHY: Precision agriculture tool that farmers can use TODAY — concrete value delivery beyond monitoring.

### 113. Weather alert integration — severe weather warnings
- NEW endpoint: GET /api/farms/{id}/weather-alerts — check forecast for frost, hail, extreme heat, heavy rain thresholds → generate warnings with protective action recommendations
- Frontend section on existing /clima page showing active warnings
- Tests: threshold detection, alert generation, page renders warnings
- WHY: Immediate practical value — farmers protect crops from weather damage with timely AI warnings.

---

### BLOCKED
### 20. WhatsApp chatbot MVP (needs WhatsApp Business API token)
### 21. Voice-to-insight pipeline (blocked on WhatsApp)
