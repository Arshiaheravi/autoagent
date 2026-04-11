# Backlog — FODECIJAL Sprint (deadline May 14, 2026) | Impulsora deadline April 30, 2026

## TDD Rules
- Write failing tests FIRST, then implement until they pass
- One task per session, no scope creep

## Priority: Features that make FODECIJAL demo compelling + strengthen the grant application

---

### 127. Harvest record tracking
- NEW ORM: HarvestRecord (field_id, crop_type, harvest_date, actual_yield_kg, notes)
- NEW endpoints: POST /api/farms/{farm_id}/fields/{field_id}/harvests, GET /api/farms/{farm_id}/fields/{field_id}/harvests
- Add yield_accuracy comparison to existing PredictionSnapshot: if HarvestRecord exists for field+date range, compute predicted_vs_actual delta
- Tests: create harvest record, list by field, unknown field 404, predicted_vs_actual computed correctly
- WHY: Actual yield data closes the prediction accuracy loop — FODECIJAL scientific rigor. Shows AI learns from real outcomes.

### 129. Water use efficiency report
- NEW endpoint: GET /api/farms/{farm_id}/fields/{field_id}/water-efficiency — combines weather forecast + ThermalResult + field hectares → estimates liters_wasted, optimal_irrigation_mm, water_stress_index (0-1), recommendation (Spanish)
- Pure service, no new ORM needed
- Tests: high thermal + low rain = high stress, cooler conditions = lower waste estimate
- WHY: 57% water wasted by inefficiency in Jalisco (CONAGUA data). Water use efficiency is a core FODECIJAL metric for regenerative agriculture.

### 130. Agronomist tips knowledge base
- NEW ORM: AgronomistTip (crop, problem, tip_text_es, source, region, season)
- Seed 15+ tips for Jalisco (maiz, agave, frijol, chile) covering drought, disease, nutrient deficiency, water stress
- NEW endpoint: GET /api/knowledge/agronomist-tips?crop=maiz&problem=drought — returns matching tips
- Tests: filter by crop, filter by problem, filter by both, unknown combo returns empty not 404
- WHY: Localised agronomist knowledge is the hardest thing to replicate. FODECIJAL differentiator.

---

### 132. Seasonal yield forecast summary
- NEW endpoint: GET /api/farms/{farm_id}/yield-forecast — per-field projected yield_kg + confidence based on current health score + seasonal calendar + PredictionSnapshot (if any)
- Pure service, no new ORM. Degrade gracefully if health or season data missing.
- Tests: high health field → higher yield projection, unknown farm → 404, missing health data → fallback estimate, confidence low when no PredictionSnapshot exists
- WHY: Closes the loop between Cerebro AI + real outcomes. FODECIJAL key deliverable: "AI predicts yield, farm records confirm it."

### 133. Farm comparison endpoint
- NEW endpoint: GET /api/intel/farms/compare?farm_ids=1,2,3 — return side-by-side comparison of farms on: avg_health, total_hectares, treatment_count, co2e_sequestered, organic_pct, certification_readiness score
- Batch fetch, no new ORM. Returns list ordered by farm_id input order. Unknown farm IDs return null rows (not 404).
- Tests: two farms compared, unknown ID returns null row, empty farm_ids returns empty list, co2e from SOC formula matches executive-summary
- WHY: Grant reviewers want to compare enrolled farms. FODECIJAL panel: "show me farm A vs B performance."

### 134. Knowledge base unified search
- NEW endpoint: GET /api/knowledge/search?q=erosion&limit=20 — full-text search across ancestral methods, organic fertilizers, agronomist tips (once #130 is done). Case-insensitive substring match on name + description + tags.
- Pure DB query. No new ORM. Returns list of {type, id, name, summary} sorted by relevance (exact name match first).
- Tests: query matches ancestral method, query matches fertilizer, empty query returns all (limited), unknown term returns empty not 404
- WHY: FODECIJAL demo: "the AI can retrieve any piece of agricultural knowledge in one query." Consolidates 3 fragmented knowledge endpoints.

### 135. Per-field treatment schedule suggestion
- NEW endpoint: GET /api/farms/{farm_id}/fields/{field_id}/upcoming-treatments — combines last TreatmentRecord date + crop phenology stage + weather forecast → suggests next 3 treatment windows with treatment_type, recommended_date, reason_es
- Pure service. Degrade if no forecast or phenology data.
- Tests: recent treatment → next window is far, critical growth stage → window sooner, missing phenology → generic schedule, unknown field → 404
- WHY: Actionable daily intelligence. Farmer wakes up and sees "apply compost Friday, weather clear, maize at flowering stage."

### 136. Regen scorecard PDF report
- NEW endpoint: GET /api/farms/{farm_id}/regen-scorecard/export.pdf — PDF version of the regenerative scorecard with farm name, date, per-field metrics (organic_pct, SOC trend, synthetic inputs avoided, biodiversity score), overall readiness percentage
- Uses FPDF2 (already in requirements). Pure service wrapping existing regen_scorecard service.
- Tests: returns bytes with content-type application/pdf, unknown farm → 404, empty farm → PDF with zero-value rows
- WHY: FODECIJAL certification bodies need printable audit evidence, not just CSV. PDF is expected format for grant submissions.

---

### BLOCKED
### 20. WhatsApp chatbot MVP (needs WhatsApp Business API token)
### 21. Voice-to-insight pipeline (blocked on WhatsApp)

---

## Notes
- #117 completed: date-range filter on GET /api/alerts/history. 8 tests, 2585 total.
- #120 + #131 completed (session #267 ghost): regen scorecard CSV export + treatment_cost.py cleanup. 6 tests, 2603 total.
- #126 completed (session #268): WhatsApp query simulator at POST /api/demo/farmer-query. 19 tests, 2622 total.
- #128 completed (session #269): Organic certification readiness check at GET /api/farms/{id}/certification-readiness. 10 tests, 2632 total.
- #124 completed (session #270): Per-farm executive summary at GET /api/farms/{id}/executive-summary. 5 tests, 2637 total.
- #125 completed in treatment_cost_effectiveness.py — removed.
- #114, #116, #119 removed — already implemented.
