# Backlog — FODECIJAL Sprint (deadline May 14, 2026)

## TDD Rules
- Write failing tests FIRST, then implement until they pass
- One task per session, no scope creep

## Priority: Features that make FODECIJAL demo compelling + strengthen the grant application

---

### 85. Interactive API docs page at /docs-api
- OpenAPI already served by FastAPI at /docs — create a branded cultivOS API reference page
- Clean landing page linking to /docs (Swagger) and /redoc with cultivOS branding, Spanish descriptions, example payloads
- Tests: page loads, links to /docs and /redoc present, cultivOS branding visible
- WHY: FODECIJAL reviewers evaluating TRL 5-6 want to see developer-ready APIs — shows platform maturity

### 86. Farm overview summary card on dashboard
- APIs exist: GET /api/farms/{farm_id}/fields, GET /api/farms/{farm_id}/economic-impact, GET /api/farms/{farm_id}/heatmap
- Add an expanded summary card when farm is selected: field count, total hectares, latest health summary, treatment count, top risk
- Tests: card renders with seeded farm, shows field count and hectares, shows health summary
- WHY: Single-glance farm health overview — replaces needing to click into each field individually

### 87. Multi-farm comparison table on intel page
- API exists: GET /api/intel/farm-comparison — side-by-side farm metrics
- Existing intel.js already has some comparison — enhance with sortable columns, sparkline trends, export CSV button
- Tests: comparison table renders, sorting works, CSV export button present
- WHY: Portfolio-level decision support — FODECIJAL reviewers see intelligence at scale

### 88. Onboarding wizard for new farms
- APIs exist: POST /api/farms, POST /api/farms/{id}/fields
- Multi-step wizard: name farm → add fields → set crop types → optional soil data → done
- Tests: wizard steps render, step navigation works, farm created on completion
- WHY: FODECIJAL demo flow — reviewer creates a farm in 60 seconds vs navigating CRUD forms

### 89. Field health history timeline page
- APIs exist: GET /api/farms/{farm_id}/fields/{field_id}/health/history, GET /api/farms/{farm_id}/fields/{field_id}/treatments
- Dedicated timeline view combining health scores + treatments + alerts on a single chronological axis
- Tests: timeline renders, events sorted by date, treatment events show outcomes
- WHY: Longitudinal intelligence — proves platform tracks farm health over time

### 90. Soil analysis history page at /suelo
- APIs exist: GET /api/farms/{farm_id}/fields/{field_id}/soil (list), GET /api/intel/soil-trends
- Dedicated page: field selector → soil analysis timeline with pH, organic matter, NPK trends as Chart.js line charts
- Tests: page loads, chart containers render, soil data displayed for selected field
- WHY: Proves data pipeline depth — FODECIJAL reviewers see historical soil tracking, not just snapshots

### 91. Alert configuration page at /alertas-config
- APIs exist: GET/POST/PUT /api/farms/{farm_id}/alert-config
- Farm selector → threshold sliders for health score, NDVI, thermal, soil moisture → save config
- Tests: page loads, config form renders, save button sends PUT, current config loads on select
- WHY: Shows operational maturity — farmers configure their own alert thresholds instead of one-size-fits-all

### 92. Crop rotation planner page at /rotacion
- API exists: GET /api/farms/{farm_id}/fields/{field_id}/rotation
- Field selector → visual rotation calendar showing suggested crops per season with soil benefit notes
- Tests: page loads, rotation plan renders, season cards show crop + benefit, empty state for no data
- WHY: Regenerative agriculture showcase — rotation is core to soil health, directly supports FODECIJAL regenerative narrative

### 93. Farm economic impact report page at /impacto-economico
- APIs exist: GET /api/farms/{farm_id}/economic-impact, GET /api/intel/economics
- Farm selector → savings breakdown (water, fertilizer, yield), MXN amounts, before/after comparison
- Tests: page loads, economic cards render with MXN values, chart shows savings categories
- WHY: $414K MXN/farm/year is the business case — a dedicated page makes the ROI undeniable for grant reviewers

---

### BLOCKED
### 20. WhatsApp chatbot MVP (needs WhatsApp Business API token)
- Reference architecture: Farmer.Chat (830K users, $0.35/farmer) — see knowledge.md "WhatsApp Reference Architecture"
- Pattern: Whisper ASR → translate to English → Claude API RAG → translate to Spanish → TTS
### 21. Voice-to-insight pipeline (blocked on WhatsApp)
