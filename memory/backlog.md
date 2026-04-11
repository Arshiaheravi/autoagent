# Backlog — FODECIJAL Sprint (deadline May 14, 2026) | Impulsora deadline April 30, 2026

## TDD Rules
- Write failing tests FIRST, then implement until they pass
- One task per session, no scope creep

## Priority: Features that make FODECIJAL demo compelling + strengthen the grant application

---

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

### 146. Economic impact calculator — farm-level MXN savings and revenue
- NEW: GET /api/farms/{farm_id}/economic-impact
- Estimates total economic value: avoided synthetic inputs (MXN saved based on organic treatment count × avg input cost), yield improvement value (projected_yield × crop price), carbon credit potential (CO2e × VERRA spot price ~$20/t → MXN at 17:1)
- Returns: `{savings_synthetic_inputs_mxn, yield_improvement_mxn, carbon_credit_mxn, total_impact_mxn, methodology_note}`
- Tests: farm with treatments → non-zero savings, farm with yield data → yield_improvement > 0, farm with no data → zeros not 404, 404 unknown farm
- WHY: FODECIJAL financial ROI metric — "cultivOS generates measurable economic value for farmers."

### 147. Field intervention timeline — chronological audit trail
- NEW: GET /api/farms/{farm_id}/fields/{field_id}/timeline
- Returns all events for a field in chronological order: health score recordings, NDVI measurements, treatments applied, alerts triggered
- Returns: `{field_id, events: [{event_type, date, summary_es, value}]}` sorted by date ASC
- Tests: field with all 4 event types → correct order, empty field → empty events list, 404 unknown field, date filtering via start_date/end_date params
- WHY: FODECIJAL audit trail — certification bodies and grant reviewers can trace every intervention.

### 148. Farm health progress report — before/after period comparison
- NEW: GET /api/farms/{farm_id}/progress-report?start_date=&end_date=
- Compares avg health score, NDVI, and soil pH at start vs end of date range for each field
- Returns: `{period_start, period_end, fields: [{field_id, field_name, health_delta, ndvi_delta, soil_ph_delta, improved: bool}], farms_improved_pct}`
- Tests: field with rising health → positive health_delta, no data in period → graceful empty, 404 unknown farm
- WHY: Longitudinal evidence of platform impact — "after 3 months of cultivOS, health scores improved 15 points across all fields."

### 149. Water stress early warning — irrigation urgency
- NEW: GET /api/farms/{farm_id}/fields/{field_id}/water-stress
- Combines soil moisture (from SoilAnalysis), thermal stress (ThermalResult), and weather temp to produce urgency_level: none/low/moderate/severe
- Returns: `{urgency_level, contributing_factors: [str], recommended_action_es, next_check_hours: int}`
- Tests: all dry signals → severe, all normal → none, missing soil → degrades gracefully, 404 unknown field
- WHY: Closes the irrigation intelligence loop — existing irrigation scheduler page now has a live urgency signal.

### 150. Regenerative score improvement trajectory — monthly trend data
- NEW: GET /api/farms/{farm_id}/regen-trajectory
- Returns monthly aggregate regen score (organic_pct, soc_trend, treatment_count) over the last 12 months
- Returns: `{farm_id, months: [{month, organic_treatment_pct, avg_health_score, treatment_count, regen_score}], trend: improving|stable|declining}`
- Tests: farm with 3+ months of data → trend computed, single month → stable, empty → empty months list
- WHY: FODECIJAL "we can show 6-month improvement curves" — time-series evidence is the strongest grant argument.

### 151. Predictive risk alert — 3-day weather-driven forecast
- NEW: GET /api/farms/{farm_id}/fields/{field_id}/forecast-alerts
- Uses last WeatherRecord + disease risk score + current health score to project risk level 3 days ahead
- Returns: `{field_id, forecast_date, projected_risk_level: low|medium|high, risk_drivers: [str], preventive_actions_es: [str]}`
- Tests: high disease risk today → high projected, low current risk + normal weather → low projected, no weather data → low default, 404 unknown field
- WHY: Predictive capability is FODECIJAL's AI differentiation claim — "system warns 3 days before a problem manifests."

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
- #139 completed (session #285): Field stress report at GET /api/farms/{id}/fields/{id}/stress-report. 6 tests, 2726 total.
- #140 completed (session #286): Field prioritization ranking at GET /api/farms/{id}/field-priority. 5 tests, 2731 total.
- #141 completed (session #287): Disease outbreak risk assessment at GET /api/farms/{id}/fields/{id}/disease-risk-assessment. 10 tests, 2741 total.
- #114, #116, #119 removed — already implemented.
