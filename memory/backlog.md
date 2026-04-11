# Backlog — FODECIJAL Sprint (deadline May 14, 2026)

## TDD Rules
- Write failing tests FIRST, then implement until they pass
- One task per session, no scope creep

## Priority: Features that make FODECIJAL demo compelling + strengthen the grant application

---

### 124. Per-farm executive summary
- NEW endpoint: GET /api/farms/{id}/executive-summary — mirrors /api/intel/executive-summary but scoped to one farm (hectares, avg health, treatments, alerts, CO2e, 30-day activity)
- Tests: unknown farm 404, empty farm returns zeros, populated farm aggregates correctly
- WHY: Farmer-level dashboard for single-farm reviewers.

### 127. Harvest record tracking
- NEW ORM: HarvestRecord (field_id, crop_type, harvest_date, actual_yield_kg, notes)
- NEW endpoints: POST /api/farms/{farm_id}/fields/{field_id}/harvests, GET /api/farms/{farm_id}/fields/{field_id}/harvests
- Add yield_accuracy comparison to existing PredictionSnapshot: if HarvestRecord exists for field+date range, compute predicted_vs_actual delta
- Tests: create harvest record, list by field, unknown field 404, predicted_vs_actual computed correctly
- WHY: Actual yield data closes the prediction accuracy loop — FODECIJAL scientific rigor. Shows AI learns from real outcomes.

### 128. Organic certification readiness check
- NEW endpoint: GET /api/farms/{farm_id}/certification-readiness — returns checklist: synthetic_inputs_free (bool), soc_trend_positive (bool), cover_crop_days >= 90 (bool), treatment_organic_only (bool), overall_pct (0-100)
- Pure service combining TreatmentRecord (check no synthetic), SoilAnalysis (SOC trend), HealthScore trends
- Tests: farm with zero synthetic treatments + positive SOC = 100%, farm with synthetic = fails synthetic check
- WHY: Certification readiness is a concrete grant outcome. FODECIJAL asks "will this lead to certified organic farms?"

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

### BLOCKED
### 20. WhatsApp chatbot MVP (needs WhatsApp Business API token)
### 21. Voice-to-insight pipeline (blocked on WhatsApp)

---

## Notes
- #117 completed: date-range filter on GET /api/alerts/history. 8 tests, 2585 total.
- #120 + #131 completed (session #267 ghost): regen scorecard CSV export + treatment_cost.py cleanup. 6 tests, 2603 total.
- #126 completed (session #268): WhatsApp query simulator at POST /api/demo/farmer-query. 19 tests, 2622 total.
- #125 completed in treatment_cost_effectiveness.py — removed.
- #114, #116, #119 removed — already implemented.
