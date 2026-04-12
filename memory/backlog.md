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

- #172 completed (session #316 WORK): TEK-sensor alignment score (ghost recovery) at GET /api/farms/{farm_id}/fields/{field_id}/tek-alignment?month=. Matches AncestralMethod practices for crop+month to live sensor data (water stress, disease risk, thermal). alignment_score_pct + per-practice sensor_support + Spanish evidence. 11 tests, 2970+11=2981 total.

- #168 completed (session #316 WORK): Knowledge search enhancements at GET /api/knowledge/search?q=&type=. Added type filter (vocab|tips|fertilizers|ancestral) + FarmerVocabulary search (phrase + formal_term_es). Invalid type → 422. 8 new tests, 17 total, 2981+8=2989 total.

- #177 completed (session #317 WORK): Health score volatility index (ghost recovery) at GET /api/farms/{farm_id}/fields/{field_id}/health-volatility. Std dev of last 60 HealthScores → stable/moderate/volatile/insufficient_data. 11 tests.

- #173 completed (session #317 WORK): Field weekly action plan at GET /api/farms/{farm_id}/fields/{field_id}/action-plan?days=7. Composes TEK calendar + upcoming treatments + stress signals (water/disease/thermal) into prioritized to-do list. 12 tests, 2991+11+12=3014 total.

- #174 duplicate — covered by #168 completion (session #317).

- #175 completed (session #319/320): Sensor data freshness at GET /api/farms/{farm_id}/sensor-freshness. 11 tests, commit 88723d3.

- #176 completed (session #319): Regen practice adoption rate at GET /api/cooperatives/{coop_id}/regen-adoption?days=30. Per-farm regen_score (latest month from trajectory) + treatment_count in period. overall_regen_score_avg across cooperative. 9 tests, commit a4d3e3c.


- #178 completed (session #320): Farm regional benchmark at GET /api/farms/{farm_id}/regional-benchmark. own_avg_health vs state peers, percentile_rank, better_than_pct. Graceful single farm. 10 tests, 3034→3044 total.

- #179 completed (session #319): Cooperative carbon sequestration summary at GET /api/cooperatives/{coop_id}/carbon-summary. Aggregates CarbonBaseline across all member farms. avg_confidence majority-vote. 10 tests, commit 07dfd17.

- #180 completed (session #321): Risk-weighted field priority list at GET /api/farms/{farm_id}/risk-priority. stress_composite × days_since_treatment (cap 90, None→90). Sorted DESC. 9 tests, commit dd574ee.

- #181 completed (session #319): Fertilizer recommendation for field stress at POST /api/intel/fertilizer-for-stress. Stress composite → top 3 organic fertilizers with why_now_es + application_es. Returns message_es when stress=none/low. 9 tests, commit e63de51.

- #182 completed (session #323): Farmer observation log at POST/GET /api/farms/.../fields/.../observations. FarmerObservation ORM. Type filter + newest-first pagination. 10 tests, commit 0c12051.

- #183 completed (session #322): Active alert summary at GET /api/farms/{farm_id}/active-alerts-summary. Composes weather alerts + disease risk + water stress per field. critical_count, high_count, top_action_es, next_check_date, safe. 9 tests, commit f8e2f0a.

---

## New Tasks — FODECIJAL Sprint Continuation (deadline May 14, 2026)

- #184 completed (session #327): Cooperative disease outbreak risk aggregate at GET /api/cooperatives/{coop_id}/outbreak-risk. Composes compute_disease_risk_assessment per field across member farms. total_high/medium/low counts, top_risk_crop, affected_farms_count, overall_risk_level. 9 tests, commit 8aeb07f.

- #185 completed (session #323): WhatsApp-ready farm status at GET /api/farms/{farm_id}/whatsapp-status. 3-line Spanish message composing active alerts. 9 tests, commit 6bfae9a.

- #186 completed (session #324): Cooperative FODECIJAL readiness score at GET /api/cooperatives/{coop_id}/fodecijal-readiness. Composes 5 intelligence services: data_completeness (20%) + regen_score (20%) + tek_alignment (25%) + sensor_freshness (15%) + treatment_effectiveness (20%). 10 tests, commit 718b9c3.

- #187 completed (session #325): Field 30-day health prediction at GET /api/farms/{farm_id}/fields/{field_id}/health-prediction. Linear trend on last 60 days HealthScore → project +30 days. Confidence tiers, risk_flag. 10 tests, commit f01ed0a.

- #188 completed (session #330): Annual farm performance summary at GET /api/farms/{farm_id}/annual-report?year=. Per-field avg/min/max health + ndvi_trend + soil_ph_delta + treatments_applied + regen_score. Farm-level best_field + most_improved_field + total_co2e_sequestered_t + treatments_applied_total. 15 tests, commit 640dca8.

- #190 completed (session #332): Farmer observation insights at GET /api/farms/{farm_id}/observation-insights?days=30. Aggregates FarmerObservation via Field→Farm join, counts by type (problem/success/neutral), pct, last_observed_at. 9 tests, 3161→3170 total, commit 9f39a64.

- #195 completed (session #340): Cooperative 30-day health prediction aggregate at GET /api/cooperatives/{coop_id}/health-prediction. Composes compute_health_prediction per field across member farms. Per-farm avg_current/predicted_30d + fields_at_risk + majority trend. Coop-level projected_delta, trend_distribution, top_declining_farm (only when delta<0). Ghost orphan adoption. 9 tests, 3216→3225 total, commit 500a0d0.

- #196 completed (session #342): Cooperative sensor freshness rollup at GET /api/cooperatives/{coop_id}/sensor-freshness. Composes compute_sensor_freshness per member farm. fields_with_stale_sensors count, avg_days_since_last_signal per sensor type (ndvi/soil/health/weather) computed from non-null values only, worst_farm by stale_fields_pct. Orphan adoption (model+service+tests+unstaged api diff present, matched spec exactly). 8 tests, 3225→3233 total, commit 0b5885d.

- #197 completed (session #345): Farm alert escalation backlog at GET /api/farms/{farm_id}/alert-escalations?days=30. Orphan adoption — files (model+service+route+tests+api/__init__.py diff) sat untracked from prior crashed #345 attempt, matched spec exactly. Read-verify-test-commit path. Composes Alert + TreatmentRecord; days_pending>=3 and no treatment after sent_at. severity_by_type map (low_health/anomaly_health_drop→critical, pest/disease/anomaly_ndvi_drop→high, irrigation/weather→medium). recommended_action_es Spanish static per type. Sorted days_pending DESC tiebreak alert_id ASC. 9 tests, 3239→3248 total, commit 62f33d6.

- #198 completed (session #348 concurrent race): Field crop calendar event log at GET /api/farms/{farm_id}/fields/{field_id}/calendar?year=. Standalone router + service composing HealthScore + TreatmentRecord + FarmerObservation + AncestralMethod (applicable_months overlap + field.crop_type in method.crops) into 12-month timeline with per-month counts, total_events, busiest_month. year defaults to current, 404 farm/field guards. 11 tests, 3258→3269 total, commit fe07968.

### 199. Cooperative crop diversity score
- NEW: GET /api/cooperatives/{coop_id}/crop-diversity
- When: Grant reviewers ask "how diverse is this cooperative's agriculture?"
- Counts distinct crop_types per farm and across the coop. Shannon diversity index on crop distribution. Top 3 crops by hectares.
- Tests: `test_crop_diversity_single_crop`, `test_crop_diversity_multiple`, `test_crop_diversity_shannon_index`, `test_crop_diversity_top3`, `test_crop_diversity_empty_coop`, `test_crop_diversity_404`
- Files: models/coop_crop_diversity.py, services/intelligence/coop_crop_diversity.py, api/crop_diversity.py, tests/test_coop_crop_diversity.py (≤4 files + api/__init__.py wiring)
- WHY: FODECIJAL regenerative scope — higher crop diversity = stronger ecosystem. Easy metric, clear narrative.

### 200. Cooperative annual report aggregate
- NEW: GET /api/cooperatives/{coop_id}/annual-report?year=
- When: Grant reviewers need a single-page overview of an entire cooperative's year
- Composes per-farm annual-report (existing #188) across all member farms. Coop-level: total_fields, avg_health_change, total_co2e_sequestered_t, total_treatments_applied, best_farm (by health delta), farms_improved_count/total.
- Tests: `test_coop_annual_report_basic`, `test_coop_annual_report_year_param`, `test_coop_annual_report_empty_coop`, `test_coop_annual_report_no_data`, `test_coop_annual_report_best_farm`, `test_coop_annual_report_404`
- Files: models/coop_annual_report.py, services/intelligence/coop_annual_report.py, api/coop_annual_report.py, tests/test_coop_annual_report.py
- WHY: FODECIJAL narrative — "the entire cooperative improved by X% this year." Aggregates existing per-farm data, no new models needed.

### 201. Cooperative data completeness aggregate
- NEW: GET /api/cooperatives/{coop_id}/data-completeness
- When: Grant reviewers ask "is the monitoring data reliable across the cooperative?"
- Rolls up per-farm data-completeness (existing #159) to coop level. Coop-level overall_completeness_pct, worst_farm, farms_by_grade (A/B/C/D counts).
- Tests: `test_coop_completeness_basic`, `test_coop_completeness_all_grades`, `test_coop_completeness_worst_farm`, `test_coop_completeness_empty`, `test_coop_completeness_404`
- Files: models/coop_data_completeness.py, services/intelligence/coop_data_completeness.py, api/coop_data_completeness.py, tests/test_coop_data_completeness.py
- WHY: FODECIJAL data quality at ecosystem scale — "92% of farms have grade A or B monitoring coverage."

### 202. Cooperative WhatsApp digest
- NEW: GET /api/cooperatives/{coop_id}/whatsapp-digest
- When: Cooperative managers need a single WhatsApp-ready summary for their group chat
- Composes per-farm whatsapp-status (existing #185) into a cooperative digest. Top 3 farms needing attention, overall alert count, one-line health summary in Spanish.
- Tests: `test_coop_whatsapp_digest_basic`, `test_coop_whatsapp_digest_no_alerts`, `test_coop_whatsapp_digest_spanish`, `test_coop_whatsapp_digest_top3_ordering`, `test_coop_whatsapp_digest_404`
- Files: models/coop_whatsapp_digest.py, services/intelligence/coop_whatsapp_digest.py, api/coop_whatsapp_digest.py, tests/test_coop_whatsapp_digest.py
- WHY: FODECIJAL farmer accessibility — cooperative managers get actionable alerts for their entire group in one message.

### 203. Farm treatment ROI analysis
- NEW: GET /api/farms/{farm_id}/treatment-roi?days=90
- When: Grant reviewers ask "are treatments cost-effective?"
- Groups TreatmentRecords by treatment_type, links to health_delta 30-day followup. Computes cost_per_health_point (treatment_cost / health_delta). Best/worst ROI treatment types. Spanish recommendation per treatment.
- Tests: `test_treatment_roi_basic`, `test_treatment_roi_no_cost_data`, `test_treatment_roi_negative_delta`, `test_treatment_roi_best_worst`, `test_treatment_roi_empty`, `test_treatment_roi_404`
- Files: models/treatment_roi.py, services/intelligence/treatment_roi.py, api/treatment_roi.py, tests/test_treatment_roi.py
- WHY: FODECIJAL economic evidence — links spending to outcomes. "Composting delivers 3.2 health points per $100 invested."

### 204. Field pest/disease history summary
- NEW: GET /api/farms/{farm_id}/fields/{field_id}/disease-history?months=12
- When: Agronomists need a field's disease track record for diagnosis
- Aggregates disease-risk-assessment entries by month. Counts per disease type, recurrence flag (same disease 2+ months), most_common_disease, months_disease_free.
- Tests: `test_disease_history_basic`, `test_disease_history_recurrence`, `test_disease_history_clean_field`, `test_disease_history_months_param`, `test_disease_history_404`
- Files: models/field_disease_history.py, services/intelligence/field_disease_history.py, api/field_disease_history.py, tests/test_field_disease_history.py
- WHY: FODECIJAL evidence — "this field had recurring rust in temporal season but zero incidents after composting." Historical patterns inform future treatment plans.

### 205. Cooperative monthly progress snapshot
- NEW: GET /api/cooperatives/{coop_id}/monthly-progress?months=6
- When: Grant progress reports need month-over-month cooperative improvement data
- Per-month: avg_health across all fields, total_treatments, new_observations, regen_score_avg. Month-over-month delta. Overall trend (improving/stable/declining).
- Tests: `test_monthly_progress_basic`, `test_monthly_progress_trend_improving`, `test_monthly_progress_trend_declining`, `test_monthly_progress_empty_months`, `test_monthly_progress_404`
- Files: models/coop_monthly_progress.py, services/intelligence/coop_monthly_progress.py, api/coop_monthly_progress.py, tests/test_coop_monthly_progress.py
- WHY: FODECIJAL grant reporting — "the cooperative has improved 12% month-over-month for 4 consecutive months."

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
