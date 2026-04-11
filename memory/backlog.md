# Backlog — FODECIJAL Sprint (deadline May 14, 2026) | Impulsora deadline April 30, 2026

## TDD Rules
- Write failing tests FIRST, then implement until they pass
- One task per session, no scope creep

## Priority: Features that make FODECIJAL demo compelling + strengthen the grant application

---

- #159 removed — GET /api/farms/{farm_id}/data-completeness already implemented (api/completeness.py, services/intelligence/completeness.py, tests/test_data_completeness.py).
- #160 completed (session #307): Cooperative member farm ranking at GET /api/cooperatives/{id}/member-ranking. health(40%) + regen(30%) + alert_response(30%). Composes regen_trajectory + alert_effectiveness per farm. 7 tests, 2891→2898 total.

### 159. Farm data completeness score
- NEW: GET /api/farms/{farm_id}/data-completeness
- For each field: compute % of last 30 days with health score, NDVI, soil analysis, weather. Aggregate to farm level.
- Returns: `{farm_id, overall_completeness_pct, fields: [{field_id, health_pct, ndvi_pct, soil_pct, weather_pct, grade}]}`
- Grade: A (>=80%), B (60-79%), C (40-59%), D (<40%)
- Tests: field with all 4 sources → 100%, field with only health → 25%, 404 unknown farm
- WHY: FODECIJAL data quality metric — grant reviewers see how well the farm is monitored. Drives farmer engagement.

### 160. Cooperative member farm ranking
- NEW: GET /api/cooperatives/{cooperative_id}/member-ranking
- Rank all member farms by composite score: health (40%) + regen_score (30%) + alert_response_rate (30%)
- Returns: `{cooperative_id, members: [{farm_id, farm_name, composite_score, rank, health_avg, regen_score, alert_response_rate}]}`
- Tests: cooperative with 3 farms → correct ranking, missing data → graceful 0, 404 unknown cooperative
- WHY: FODECIJAL ecosystem scope — "the entire cooperative is improving." Shows aggregate regenerative impact.

- #161 completed (session #307): TEK seasonal calendar at GET /api/knowledge/tek-calendar?month=&crop_type=. Adds applicable_months + timing_rationale + ecological_benefit to AncestralMethod ORM. 7 tests, 2898→2905 total.

### 161. TEK practice seasonal calendar
- NEW: GET /api/knowledge/tek-calendar?month=&crop_type=
- Filter AncestralMethod entries by applicable_months overlap with requested month, optionally filter by crop_type
- Returns: `[{method_name, description_es, timing_rationale, crop_types}]` sorted by ecological_benefit DESC
- Tests: month=6 → temporal practices, month=12 → secas practices, crop_type filter, empty result, missing month → 400
- WHY: FODECIJAL ancestral knowledge integration — "what traditional practice should this farmer do THIS month?" Links TEK to actionable timing.

- #162 completed (session #307): Field micro-climate summary at GET /api/farms/{farm_id}/fields/{field_id}/microclimate. Last 7 days WeatherRecord aggregation: avg/max/min temp, rainfall, humidity, wind, frost_risk_days. 8 tests, 2905→2913 total.

### 162. Field micro-climate summary
- NEW: GET /api/farms/{farm_id}/fields/{field_id}/microclimate
- Aggregate last 7 days of WeatherRecord: avg_temp, max_temp, min_temp, total_rainfall, avg_humidity, avg_wind_speed, frost_risk (min_temp < 4°C count)
- Returns: `{field_id, period_days, avg_temp_c, max_temp_c, min_temp_c, total_rainfall_mm, avg_humidity_pct, frost_risk_days, summary_es}`
- Tests: 7 days of records → correct aggregates, frost risk detected when min_temp < 4°C, no weather data → graceful empty, 404 unknown field
- WHY: FODECIJAL local intelligence — micro-climate insight for each field rather than regional averages. Precision agriculture evidence.

### 164. Yield accuracy summary
- NEW: GET /api/farms/{farm_id}/yield-accuracy
- Query all resolved PredictionSnapshots (prediction_type="yield", actual_value not null) for all fields in farm.
- Per field: count predictions, avg_accuracy_pct = avg(100 - abs(predicted - actual) / actual * 100), grade (green >70%, yellow 60-70%, red <60%)
- Farm-wide: overall_accuracy_pct = mean of field avg_accuracy_pct values
- Returns: `{farm_id, overall_accuracy_pct, accuracy_grade, fields: [{field_id, crop_type, predictions_count, avg_accuracy_pct, accuracy_grade}]}`
- Tests: farm with 2 predictions → correct accuracy calc, zero predictions → graceful empty fields list, 404 unknown farm
- WHY: FODECIJAL AI proof — "our AI predicted yield within X% accuracy." Uses PredictionSnapshot already populated by harvest recording.

### 165. Cooperative field health leaderboard
- NEW: GET /api/cooperatives/{coop_id}/field-leaderboard
- Flatten all fields across all member farms, get latest HealthScore per field, rank DESC by latest_health
- Returns: `{cooperative_id, total_fields, fields: [{rank, farm_name, field_id, crop_type, latest_health, hectares}]}`
- Tests: coop with 3 farms, 2 fields each → 6 fields ranked, no health scores → nulls last, 404 unknown coop
- WHY: FODECIJAL ecosystem scope — "here are the best and worst performing fields across the entire cooperative"

### 166. Crop variety recommendation
- NEW: GET /api/knowledge/crop-varieties?crop=&region=&altitude_m=
- Filter CropVariety by crop (exact), optionally region (case-insensitive contains), optionally altitude within ±500m of requested
- Returns sorted by water_mm ASC (most drought-efficient first)
- Tests: crop filter → list, altitude filter → narrower subset, both filters → intersection, unknown crop → empty
- WHY: FODECIJAL ancestral seed knowledge — "which native maiz variety works best at 1800m in Altos de Jalisco?"

### 167. Farmer feedback trend
- NEW: GET /api/farms/{farm_id}/feedback-trend
- Groups FarmerFeedback by month for last 6 months, returns avg rating + count per month, overall trend direction
- Returns: `{farm_id, months: [{month_label, avg_rating, entry_count}], overall_trend}`
- Tests: 6 months of feedback → correct monthly averages, no feedback → empty months list gracefully, 404
- WHY: FODECIJAL farmer adoption evidence — demonstrates platform usage and farmer satisfaction over time

### 168. Knowledge search endpoint
- NEW: GET /api/knowledge/search?q=&type=
- Unified text search across farmer_vocabulary (phrase + formal_term_es), agronomist_tips (tip_text_es), fertilizers (name_es + description_es), ancestral_methods (name_es + description_es)
- type filter: vocab | tips | fertilizers | ancestral | (all if omitted)
- Returns: `{query, results: [{type, id, title, snippet_es, relevance_order}]}`
- Tests: q="agua" → results from multiple categories, type=tips → only tips, unknown q → empty results
- WHY: FODECIJAL knowledge engine demo — pre-cursor for WhatsApp query handling pipeline

### 169. Farm treatment impact summary
- NEW: GET /api/farms/{farm_id}/treatment-impact?days=90
- All TreatmentRecords in past N days, group by (crop_type, problema), compute avg health_delta using existing treatment_outcomes logic (30-day followup HealthScore diff)
- Returns: `{farm_id, period_days, treatments: [{crop_type, problema, count, avg_health_delta, interpretation_es}]}`
- Tests: farm with treatments and followup health → correct deltas, no treatments → empty gracefully, 404
- WHY: FODECIJAL organic intervention proof — "these specific treatments improved field health by X points on average"

### 170. Field soil health trajectory
- NEW: GET /api/farms/{farm_id}/fields/{field_id}/soil-trajectory
- Group SoilAnalysis by month for last 6 months, avg pH + organic_matter_pct per month, trend direction per metric
- Returns: `{field_id, months: [{month_label, avg_ph, avg_organic_matter_pct}], ph_trend, organic_matter_trend}`
- Tests: 3 months of soil data → correct trajectory, single month → stable trend, no data → graceful empty, 404
- WHY: FODECIJAL longitudinal soil improvement — "soil health is measurably improving under regenerative management"

### 171. Harvest CRUD API (field-level)
- NEW: POST/GET /api/farms/{farm_id}/fields/{field_id}/harvests already exists (harvests.py)
- SKIP — already implemented. Check if it's registered in app.py.
- Note: verify GET /api/farms/{farm_id}/fields/{field_id}/harvests is accessible and add to data-completeness tracking

### 165. Harvest recording endpoint
- NEW: POST /api/farms/{farm_id}/fields/{field_id}/harvest
- Store actual yield at harvest time: crop_type, harvested_kg, harvested_at, quality_grade (A/B/C)
- Auto-resolves open PredictionSnapshots for the field (sets actual_value, resolved_at)
- Returns: `{field_id, harvested_kg, predictions_resolved: int, yield_accuracy_pct}`
- Tests: harvest with open prediction → resolves it, harvest with no open predictions → resolves 0, 404 unknown field
- WHY: Closes the prediction accuracy loop — without harvest data, /yield-accuracy has no resolved predictions to analyze. FODECIJAL proof point: "AI predicted 850kg, farmer harvested 900kg = 94% accuracy"

### 166. Field crop stress composite index
- NEW: GET /api/farms/{farm_id}/fields/{field_id}/stress-index
- Compose water stress + disease risk + thermal stress into a single stress score (0-100)
- Weights: water_stress (40%), disease_risk (35%), thermal_stress (25%). Each normalized to 0-100 before weighting.
- Returns: `{field_id, stress_index, stress_level (none/low/moderate/high/critical), components: {water, disease, thermal}, recommendation_es}`
- Tests: all high → critical, all zero → none, missing water stress → graceful neutral (50) for that component
- WHY: Single number for grant demo — "field X is under 72% composite stress, here's why." Simpler than three separate endpoints for reviewers.

### BLOCKED
### 20. WhatsApp chatbot MVP (needs WhatsApp Business API token)
### Implementation note: Use ARQ (asyncio task queue) for background voice transcription processing — simpler FastAPI integration than Celery, no sync/async bridging. pip install arq + redis.
### 21. Voice-to-insight pipeline (blocked on WhatsApp)
### Implementation note: SMS fallback tier — WhatsApp primary, SMS ($0.02/msg) as fallback for poor connectivity zones. 8% yield improvement documented for SMS agricultural reminders (Opportunity International 2026).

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
- #153 completed (session #299): Farm soil carbon audit at GET /api/farms/{id}/carbon-audit. Aggregates CO2e and 5-year projections across all fields. 9 tests, 2839 total.
- #152 completed (session #300): Per-crop treatment effectiveness at GET /api/knowledge/treatment-outcomes. Groups by (crop_type, problema), avg_health_delta within 30-day window. 9 tests, 2848 total.
- #154 completed (session #301): Alert response effectiveness at GET /api/farms/{farm_id}/alert-effectiveness. Alerts → 30-day HealthScore followup → improvement_rate_pct. 9 tests, 2857 total.
- #155 completed (session #302): Multi-field health comparison at GET /api/farms/{farm_id}/field-comparison. Latest health/NDVI/soil_pH per field, sorted by health DESC, nulls last. 8 tests, 2865 total.
- #156 completed (session #304): Crop resilience score at GET /api/farms/{farm_id}/fields/{field_id}/resilience-score. health (40%) + soil pH (20%) + water stress inv (20%) + disease risk inv (20%). Graceful neutral fallback. 10 tests, 2875 total.
- #157 completed (session #305): Seasonal performance benchmark at GET /api/farms/{farm_id}/seasonal-benchmark. Jalisco temporal/secas seasons, per-field delta, overall_trend. 7 tests, 2882 total.

### 163. Real-time alert WebSocket endpoint (post-FODECIJAL)
- NEW: GET /ws/farms/{farm_id}/alerts — WebSocket connection that pushes new WeatherAlert + DiseaseRisk events to connected clients in real-time
- Pattern: FastAPI WebSocket + PostgreSQL LISTEN/NOTIFY (or polling fallback)
- WHY: Farmers and reviewers see alerts appear instantly without page refresh. Post-FODECIJAL enhancement — existing REST polling is sufficient for grant demo.
- DEFER UNTIL: After May 14 FODECIJAL deadline
