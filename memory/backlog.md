# Backlog — FODECIJAL Sprint (deadline May 14, 2026) | Impulsora deadline April 30, 2026

## TDD Rules
- Write failing tests FIRST, then implement until they pass
- One task per session, no scope creep

## Priority: Features that make FODECIJAL demo compelling + strengthen the grant application

---

### 147. Field intervention timeline — chronological audit trail
- NEW: GET /api/farms/{farm_id}/fields/{field_id}/timeline
- Returns all events for a field in chronological order: health score recordings, NDVI measurements, treatments applied, alerts triggered
- Returns: `{field_id, events: [{event_type, date, summary_es, value}]}` sorted by date ASC
- Tests: field with all 4 event types → correct order, empty field → empty events list, 404 unknown field, date filtering via start_date/end_date params
- WHY: FODECIJAL audit trail — certification bodies and grant reviewers can trace every intervention.

### 152. Per-crop treatment effectiveness summary
- NEW: GET /api/knowledge/treatment-outcomes?crop_type=&start_date=&end_date=
- For each crop type, which treatments led to health improvement (treatment created_at → HealthScore in next 30 days)
- Returns: `[{crop_type, treatment_summary, avg_health_delta, usage_count}]` sorted by avg_health_delta DESC
- Tests: treatment followed by improved health → positive delta, treatment with no followup → excluded or zero delta, filter by crop_type works
- WHY: FODECIJAL "data shows which organic interventions work" — evidence-based agronomy at scale.

### 153. Farm soil carbon audit
- NEW: GET /api/farms/{farm_id}/carbon-audit
- Aggregate current_co2e_t + projected_5yr_co2e_t across all fields (using latest CarbonBaseline per field, 0 for fields with none)
- Returns: `{farm_id, total_current_co2e_t, total_projected_5yr_co2e_t, total_annual_seq_t_per_yr, fields_with_baseline, fields_without_baseline, total_fields}`
- Tests: farm with 2 fields (1 with baseline, 1 without) → correct totals, farm with no baselines → all zeros, 404 unknown farm
- WHY: Impulsora April 30 deadline — single CO2e summary endpoint for grant reviewers.

### 154. Alert response effectiveness
- NEW: GET /api/farms/{farm_id}/alert-effectiveness
- For each alert sent, check if a HealthScore was recorded in the 30 days after sent_at. Compare before vs after.
- Returns: `{farm_id, alerts_analyzed, alerts_with_followup, improvement_rate_pct, avg_improvement_pts}`
- Tests: alert followed by improved health → improvement_rate > 0, alert with no followup health → not counted, 404 unknown farm
- WHY: FODECIJAL "alerts lead to measurable farmer actions and health improvements."

### 155. Multi-field health comparison
- NEW: GET /api/farms/{farm_id}/field-comparison
- Compare latest health score, NDVI, soil_pH side-by-side for all fields in the farm
- Returns: `[{field_id, field_name, latest_health, latest_ndvi, latest_soil_ph, trend}]` sorted by latest_health DESC
- Tests: farm with 2 fields → both returned with latest values, field with no data → nulls, 404 unknown farm
- WHY: Grant demo — "show me which field needs attention vs which is thriving."

### 156. Crop resilience score
- NEW: GET /api/farms/{farm_id}/fields/{field_id}/resilience-score
- Combines: health score (40%) + soil_pH_optimal_score (20%) + water_stress_inverse (20%) + disease_risk_inverse (20%)
- Returns: `{field_id, resilience_score, components: {health, soil_ph, water_stress, disease_risk}, interpretation_es}`
- Tests: all components present → score computed, missing components → graceful degradation, 404 unknown field
- WHY: Holistic FODECIJAL metric — single score for "can this field withstand climate stress?"

### 157. Seasonal performance benchmark
- NEW: GET /api/farms/{farm_id}/seasonal-benchmark
- Compare current Jalisco season avg health vs prior season avg health per field (uses Jalisco season calendar: temporal Jun-Oct, secas Nov-May)
- Returns: `{current_season, prior_season, fields: [{field_id, field_name, current_avg, prior_avg, delta, improved}], overall_trend}`
- Tests: field with 2 seasons of data → correct delta, field with only current season → prior_avg = null, 404 unknown farm
- WHY: FODECIJAL longitudinal — "platform improves performance season over season."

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
- #142 completed (session #289): Farmer daily briefing at GET /api/farms/{id}/daily-briefing. Composes field priority + weather + upcoming treatments. 8 tests, 2749 total.
- #143 completed (session #290): Crop growth health report at GET /api/farms/{id}/fields/{id}/growth-report. Phenology + HealthScore → health_vs_expected ratio, on_track, lag_days, Spanish recommendations. 8 tests, 2757 total.
- #149 completed (session #291): Water stress early warning at GET /api/farms/{id}/fields/{id}/water-stress. Soil moisture + thermal stress + weather → urgency_level (none/low/moderate/severe). 8 tests, 2765 total.
- #146 removed — GET /api/farms/{id}/economic-impact already implemented in economics.py.
- #151 completed (session #292): Predictive risk alert at GET /api/farms/{id}/fields/{id}/forecast-alerts. Composes disease risk + HealthScore + weather → projected_risk_level 3 days ahead. 9 tests, 2774 total.
- #114, #116, #119 removed — already implemented.
- #150 completed (session #294 ghost recovery): Regen score trajectory at GET /api/farms/{id}/regen-trajectory. Monthly organic_pct + health → regen_score, trend improving/stable/declining. 10 tests, 2784 total.
- #148 completed (session #294): Farm health progress report at GET /api/farms/{id}/progress-report. Midpoint split → health/NDVI/soil_pH delta per field, improved flag, farms_improved_pct. 12 tests, 2796 total.
- #145 completed (session #296 ghost recovery): Soil carbon baseline + 5-year CO2e projection. POST /carbon-baseline + GET /carbon-projection. Confidence: dry_combustion=high, LOI=medium, other=low. 13 tests, 2809 total.
- #144 completed (session #297 ghost recovery): Cooperative portfolio health at GET /api/cooperatives/{id}/portfolio-health. Aggregates health, CO2e, economic impact across all member farms. 10 tests, 2819 total.
- #147 completed (session #298): Field intervention timeline at GET /api/farms/{id}/fields/{id}/timeline. All 4 event types (health, NDVI, treatment, alert) sorted ASC, optional date filtering. 11 tests, 2830 total.
