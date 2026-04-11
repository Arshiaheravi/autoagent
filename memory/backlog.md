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

- #164 completed (session #310 DEEP): Yield accuracy summary at GET /api/farms/{farm_id}/yield-accuracy. PredictionSnapshot resolved predictions → per-field accuracy_pct + grade. 12 tests, 2913→2925 total.
- #166b completed (session #311 WORK): Field crop stress composite index at GET /api/farms/{farm_id}/fields/{field_id}/stress-index. water(40%) + disease(35%) + thermal(25%). 8 tests, 2925→2933 total.
- #165b removed — POST/GET /api/farms/{farm_id}/fields/{field_id}/harvests already implemented in harvests.py.

- #167 completed (session #313): Cooperative field health leaderboard at GET /api/cooperatives/{coop_id}/field-leaderboard. Fields ranked by latest_health DESC, nulls last. 2942→2962 total.

- #166 completed (session #314): Crop variety search at GET /api/knowledge/crop-varieties?crop=&region=&altitude_m=. Region contains, altitude ±500m, water_mm ASC sort, empty for unknown crop. 8 tests, 2970 total.

- #167b completed (session #314 WORK): Farmer feedback trend at GET /api/farms/{farm_id}/feedback-trend. Groups FarmerFeedback by month (last 6 months), avg_rating + count per month, overall_trend improving/stable/declining. 10 tests, ~2972 total.

- #168 completed (earlier session): Knowledge search at GET /api/knowledge/search?q=&limit=. Searches ancestral methods, fertilizers, agronomist tips. Exact name matches first. Empty list for unknown terms. 9 tests.

- #165 completed (earlier session): Harvest record tracking at POST/GET /api/farms/{farm_id}/fields/{field_id}/harvests. Closes yield prediction accuracy loop. 9 tests.

- #169 completed (session #314): Farm treatment impact at GET /api/farms/{farm_id}/treatment-impact?days=90. Groups TreatmentRecords by (crop_type, problema), avg health_delta (30-day followup). 12 tests, 2962 total.

- #170 completed (session #312): Field soil health trajectory at GET /api/farms/{farm_id}/fields/{field_id}/soil-trajectory. Monthly avg pH + organic_matter_pct for last 6 months, trend per metric. 9 tests, 2942 total.

- #171 removed — POST/GET /api/farms/{farm_id}/fields/{field_id}/harvests already implemented (harvests.py).
- #165 removed — /api/farms/.../harvests already implemented with prediction resolution.
- #166 removed — stress composite index already committed (session #311, 798af1e).

### 172. TEK-sensor alignment score
- NEW: GET /api/farms/{farm_id}/fields/{field_id}/tek-alignment?month=
- For each AncestralMethod applicable to current month + field crop_type, check whether current sensor data (water stress urgency, disease risk level, thermal stress) supports the TEK prescription. Alignment score = % of practices with sensor_support=True.
- Returns: `{field_id, month, crop_type, alignment_score_pct, sensor_context: {water_stress_level, disease_risk_level, thermal_stress_pct}, practices: [{name, timing_rationale, sensor_support, evidence_es}]}`
- Tests: TEK practice for drought → sensor shows water stress → sensor_support=True; no TEK for month → empty practices; no sensors → alignment_score_pct=0 gracefully; 404 unknown field
- WHY: Core FODECIJAL differentiator — "ancestral knowledge validated by real sensor data." Alignment score proves TEK prescriptions align with measurable field conditions.

### 173. Field weekly action plan
- NEW: GET /api/farms/{farm_id}/fields/{field_id}/action-plan?days=7
- Compose: TEK calendar (current month) + upcoming treatments + stress composite → prioritized weekly to-do list for farmer
- Returns: `{field_id, crop_type, period_days, actions: [{priority (high/medium/low), category (tek/treatment/stress), action_es, source_es}]}`
- Tests: field with high water stress + upcoming treatment + TEK practice → 3+ actions, no data → empty actions gracefully, 404
- WHY: Most farmer-actionable endpoint — "what should I do this week?" Bridges all intelligence sources into one list.

### 174. Knowledge search type filter (additive enhancement)
- ENHANCE: GET /api/knowledge/search — add optional `type` query param (vocab|tips|fertilizers|ancestral) to filter by result category. Also add FarmerVocabulary search (phrase + formal_term_es + recommended_action) to existing loop.
- Backward-compatible: keep flat list `[{type,id,name,summary}]` shape — no existing tests break.
- Tests: type=vocab returns only vocab results, q="agua" finds farmer vocab phrase, type=tips returns only tips, invalid type → empty list
- WHY: Enables WhatsApp query routing by category. Closes gap between spec and existing implementation.

### 175. Sensor data freshness report
- NEW: GET /api/farms/{farm_id}/sensor-freshness
- For each field: days since last NDVI, soil analysis, health score, weather record. Flags stale (>14 days).
- Returns: `{farm_id, checked_at, fields: [{field_id, crop_type, ndvi_days_ago, soil_days_ago, health_days_ago, weather_days_ago, stale_sensors: [str]}]}`
- Tests: field with fresh data → empty stale_sensors; field with 20-day-old NDVI → stale_sensors=["ndvi"]; field with no data → all null days_ago; 404
- WHY: FODECIJAL data quality metric — shows monitoring coverage gaps to grant reviewers.

### 176. Regen practice adoption rate (cooperative)
- NEW: GET /api/cooperatives/{coop_id}/regen-adoption?days=30
- For each member farm: count TreatmentRecords from last N days where problema suggests organic treatment, vs total. Compose with regen_trajectory score per farm.
- Returns: `{cooperative_id, period_days, overall_regen_score_avg, farms: [{farm_id, farm_name, regen_score, treatment_count}]}`
- Tests: coop with 3 farms → correct aggregate, no treatments → graceful defaults, 404
- WHY: FODECIJAL ecosystem regenerative impact — "80% of interventions across the cooperative are organic-first."

### 177. Health score volatility index
- NEW: GET /api/farms/{farm_id}/fields/{field_id}/health-volatility
- Std deviation of HealthScore over last 60 days. Tiers: stable (<5), moderate (5-15), volatile (>15).
- Returns: `{field_id, period_days: 60, score_count, mean_health, std_dev, volatility_tier, interpretation_es}`
- Tests: 10 identical scores → std=0 stable; 10 wildly varying → volatile; <2 scores → insufficient_data; 404
- WHY: Identifies chronically unstable fields that need targeted investigation — FODECIJAL chronic stress indicator.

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
