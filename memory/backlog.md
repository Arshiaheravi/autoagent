# Backlog — FODECIJAL Sprint (deadline May 14, 2026) | Impulsora deadline April 30, 2026

## TDD Rules
- Write failing tests FIRST, then implement until they pass
- One task per session, no scope creep

## Priority: Features that make FODECIJAL demo compelling + strengthen the grant application

---

### 139. Field stress report — multi-sensor unified stress index
- NEW: GET /api/farms/{farm_id}/fields/{field_id}/stress-report
- Combines NDVI (latest) + thermal (latest) + soil (latest) + health score into a unified stress index
- Returns: `{stress_level: low|medium|high|critical, stress_score: 0-100, contributing_factors: [{source, metric, value, impact}], recommended_priority: 1-5, field_id, field_name}`
- Stress score: (100 - health_score) as base, +15 if thermal_stress detected, +10 if NDVI < 0.4, +10 if soil pH out of range
- Graceful degradation: return partial result when some data sources are missing
- Tests: all sources present → critical score, only health data → partial result, thermal stress factor, NDVI below threshold, empty field → graceful fallback
- WHY: Completes the 5th data pipeline for NORTH_STAR — shows NDVI + thermal + soil + health working together in one endpoint. FODECIJAL "multi-sensor AI" demo story.

### 140. Field prioritization ranking — which field needs attention NOW
- NEW: GET /api/farms/{farm_id}/field-priority
- Rank all fields in a farm by urgency of intervention needed, from most to least critical
- Returns: `{farm_id, fields: [{field_id, name, crop_type, priority_score, top_issue, recommended_action}]}` sorted by priority_score DESC
- Priority score: stress_score from stress-report logic, or fallback to latest health_score inverted (100 - health)
- Tests: multiple fields with different health scores are sorted correctly, farm with no fields returns empty list, 404 on unknown farm
- WHY: Farmers with 3+ fields need to know "which field first." FODECIJAL demo: "AI triage for farm management."

### 141. Disease outbreak risk assessment
- NEW: GET /api/farms/{farm_id}/fields/{field_id}/disease-risk-assessment
- Combines weather trends + NDVI patterns + soil humidity + crop type to assess disease outbreak risk
- Returns: `{risk_level: low|medium|high, risk_score: 0-100, at_risk_diseases: [{name_es, probability, preventive_action}], assessment_date}`
- Risk factors: humidity > 70% → +20, NDVI drop > 20% month-over-month → +25, soil pH < 5.5 → +15, temperature > 35°C → +10
- Tests: high humidity + NDVI drop → high risk, no weather data → low risk default, crop-specific disease list, 404 on unknown field
- WHY: Proactive plant protection advice. FODECIJAL: "AI predicts problems before they become losses."

### 142. Farmer daily briefing — concise action list in Spanish
- NEW: GET /api/farms/{farm_id}/daily-briefing
- Returns a concise daily action list: weather alert for today, top urgent field, recommended action, upcoming treatment reminder
- Returns: `{date, weather_summary_es, urgent_field: {name, issue_es, action_es}, upcoming_treatments: [{field_name, treatment, due_date}], overall_farm_status: ok|attention|urgent}`
- Spanish-first, voice-friendly sentence format for each item
- Tests: farm with urgent field → urgent status, farm all healthy → ok status, weather alert integrated, 404 unknown farm
- WHY: Voice-first loop closer — farmer gets one daily message. FODECIJAL demo centrepiece.

### 143. Crop growth health report — is the crop on track?
- NEW: GET /api/farms/{farm_id}/fields/{field_id}/growth-report
- Returns field health progression mapped against expected phenology stage
- Returns: `{field_id, crop_type, current_stage, expected_stage, on_track: bool, health_vs_expected: float, lag_days: int, recommendations: [str]}`
- Uses planting date + phenology data to determine expected vs actual growth stage
- Tests: crop on track (delta < 0.1), crop behind (lag days), no planting date → graceful fallback, unknown field → 404
- WHY: FODECIJAL "AI monitors crop development against expected timeline" — shows predictive capability.

### 144. Multi-farm cooperative portfolio health
- NEW: GET /api/cooperatives/{cooperative_id}/portfolio-health
- Aggregate health across all member farms in a cooperative
- Returns: `{cooperative_id, name, total_farms, total_fields, total_hectares, avg_health_score, fields_needing_attention, total_co2e_sequestered, economic_impact_mxn}`
- Tests: cooperative with 2 farms, one healthy one critical → correct aggregation, empty cooperative → zeros, 404 unknown cooperative
- WHY: FODECIJAL "ecosystem impact at cooperative scale" — shows platform scalability.

### 145. Soil carbon baseline and projection
- NEW: POST /api/farms/{farm_id}/fields/{field_id}/carbon-baseline — record initial SOC measurement
- GET /api/farms/{farm_id}/fields/{field_id}/carbon-projection — compute 5-year CO2e sequestration potential
- POST input: `{soc_percent: float, measurement_date: str, lab_method: str}`
- GET returns: `{baseline_soc_pct, hectares, current_co2e_t, projected_5yr_co2e_t, sequestration_rate_t_per_yr, confidence: high|medium|low}`
- Tests: baseline stored + retrieved, projection math correct (3.67 CO2/C ratio), multiple baselines → uses latest
- WHY: Carbon finance is Impulsora's key metric. Projects quantify climate impact for grant reviewers.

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
- #129 completed (session #274): Water use efficiency at GET /api/farms/{id}/fields/{id}/water-efficiency. 9 tests, 2655 total.
- #130 completed (session #276 ghost): Agronomist tips knowledge base at GET /api/knowledge/agronomist-tips. 16 tips seeded, 7 tests, 2662 total.
- #132 completed (session #278): Seasonal yield forecast at GET /api/farms/{id}/yield-forecast. 7 tests, 2669 total.
- #135 completed (session #281): Per-field treatment schedule at GET /api/farms/{id}/fields/{id}/upcoming-treatments. 7 tests, 2699 total.
- #136 completed (session #281): Regen scorecard PDF at GET /api/farms/{id}/regen-scorecard/export.pdf. 5 tests, 2704 total.
- #137 completed (session #282): Farmer vocabulary database at GET /api/knowledge/farmer-vocabulary. 40 seeds, 8 tests, 2712 total.
- #138 completed (session #284): Crop problem diagnosis at POST /api/intel/diagnose-problem. 8 tests, 2720 total.
- #114, #116, #119 removed — already implemented.
