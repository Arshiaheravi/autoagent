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

- #199 completed (session #354): Cooperative crop diversity score at GET /api/cooperatives/{coop_id}/crop-diversity. Standalone router — composes Farm + Field ORM via cooperative_id FK. Shannon index H = -sum(p*ln(p)) over hectare proportions; single crop → 0.0. Top 3 crops DESC by total hectares with pct. Per-farm distinct_crops + sorted crop_types list. Empty coop graceful (all zeros). 6 tests, 3269→3275 total, commit 68a6681.

- #200 completed (session #355): Cooperative annual report aggregate at GET /api/cooperatives/{coop_id}/annual-report?year=. Standalone router composes per-farm compute_annual_report. Coop-level avg_health_change, total CO2e, total treatments, best_farm by health_delta, farms_improved_count. 6 tests, 3275→3281 total, commit 54e1286.

- #201 completed (session #357): Cooperative data completeness aggregate at GET /api/cooperatives/{coop_id}/data-completeness. Composes compute_data_completeness per member farm. overall_completeness_pct (avg farm_score), worst_farm (lowest), farms_by_grade {A>=80, B 60-79, C 40-59, D<40}. Empty coop graceful. 5 tests, 3275→3286 total, commit e4b0319.

- #202 completed (session #359 orphan adoption from concurrent #358): Cooperative WhatsApp digest at GET /api/cooperatives/{coop_id}/whatsapp-digest. Composes compute_active_alerts_summary (#183) + compute_whatsapp_status (#185) per member farm. Top 3 ranked (critical DESC, high DESC, farm_id ASC). Spanish digest_message_es with empty/safe/alerts branches. 5 tests, 3286→3291 total, commit 7f0e432. Sibling session #358 wrote the files via TDD; #359 adopted them as orphans during #358's full-suite run and shipped first (same race pattern as #348/META #349).

- #203 completed (session #360): Farm treatment ROI analysis at GET /api/farms/{farm_id}/treatment-roi?days=90. Standalone router groups TreatmentRecords by tratamiento, computes cost_per_health_point = total_cost / sum_positive_delta via 30-day HealthScore followup. None when cost=0 or delta<=0. best_roi_treatment = lowest positive cost/pt, worst = highest. 4-tier Spanish recommendation (excelente<=50, buena<=150, cuestionable>150, sin mejora for negative). 6 tests, 3291→3297 total, commit 6912836.

- #204 completed (session #363 ghost backfill): Field pest/disease history summary at GET /api/farms/{farm_id}/fields/{field_id}/disease-history?months=12. Standalone router + service composing WeatherRecord/NDVIResult/SoilAnalysis triggers per month → canonical disease names (Tizón tardío, Estrés por calor, Cogollero del maíz, Marchitez por Fusarium). Returns monthly entries, disease_counts, most_common_disease, recurring_diseases (count>=2), recurrence_detected, months_disease_free. 6 tests, 3297→3303 total, commit 35c8dd1. Ghost commit by prior crashed session — backfilled by #363.

- #205 completed (session #365): Cooperative monthly progress snapshot at GET /api/cooperatives/{coop_id}/monthly-progress?months=6. Aggregates HealthScore + TreatmentRecord + FarmerObservation by YYYY-MM across member fields. Per-month avg_health + regen_score_avg (organic_pct*0.6 + avg_health*0.4) + mom_delta; overall_trend ±5.0. 5 tests, 3303→3308 total, commit 7efd0e6.

- #206 completed (session #369 ghost commit 2585605; backfilled by #371): Field intervention effectiveness score at GET /api/farms/{farm_id}/fields/{field_id}/intervention-effectiveness?days=180. Per-treatment HealthScore baseline (±3d) + followup (+27..33d) → classification effective/neutral/counterproductive, effectiveness_rate_pct, best/worst_treatment, recommendation_es. 6 tests, commit 2585605.

- #207 completed (session #391 orphan adoption): Farm ancestral method adoption log at POST/GET /api/farms/{farm_id}/tek-adoptions. New TEKAdoption ORM, standalone router, validates method_name against AncestralMethod seeds + field ownership. 6 tests, commit 3ea4f23.

- #208 completed (session #368 orphan adoption): Cooperative FODECIJAL evidence pack at GET /api/cooperatives/{coop_id}/evidence-pack. Standalone router composing 6 services (fodecijal_readiness + portfolio_health + carbon_summary + outbreak_risk + regen_adoption + coop_crop_diversity). Strength/weakness selected from 3 normalized 0-100 pillars. 5 monkeypatch tests, 3308→3313 total, commit 88f4fde.

- #209 completed (session #375): Field weather alert history at GET /api/farms/{farm_id}/fields/{field_id}/weather-alert-history?days=1-365. Standalone router replays existing detect_weather_alerts pure function over WeatherRecord rows in window (no new ORM — alerts are computed on-the-fly across the codebase already). Per-type: count, last_alert_at, dominant_severity (critica vs moderada by majority). Window-level: total_alerts, most_frequent_type, alerts_per_month_avg, trend (rising/falling/stable from first-half vs second-half split). 6 tests, commit 8fad1d5.

- #212 completed (session #378 + #381 orphan follow-up): Field NDVI-health correlation at GET /api/farms/{farm_id}/fields/{field_id}/ndvi-health-correlation?days=90. Pearson r between HealthScore.ndvi_mean and HealthScore.score over window. Strength tiers strong/moderate/weak/none/insufficient_data. Single-table query — HealthScore already stores ndvi_mean inline. Skips null ndvi_mean rows. Spanish interpretation per tier. 9 tests, 3325→3334. Commit 9f2eb3b by PostToolUse hook during #378 work; #381 adopted untracked files, re-committed (no-op due to hook-race), ran non-regression. META #380 had pruned #378's claim as phantom task (#212 was never in backlog), so #381 also retroactively added this done entry to prevent future phantom misflags.

- #210 completed (session #397): Farm regenerative milestone tracker at GET /api/farms/{farm_id}/regen-milestones. 7 ordered milestones (organic/compost/cover_crop/carbon_baseline/score_60/score_80/score_70_sustained_6mo) with ordered progression, next_milestone_es, progress_to_next_pct. Monthly regen_score only counts months with health data (prevents single-organic-treatment instant 60-threshold achievement). 7 tests, 3404→3411 total, commit 31d5032.

---

## Router-disjoint tasks (NO api/__init__.py edit) — added META #380 to break the 4-no-op router-collision cascade

These tasks DO NOT register a new router in api/__init__.py. They build frontend pages, extend existing routers/seeds, or pure services. Pick these when active_claims.md shows another session already touching api/__init__.py.

- #213 completed (session #390): Frontend page /coop-evidencia for cooperative FODECIJAL evidence pack. Standalone FileResponse route in app.py (not api/__init__.py hot file). 5 KPI cards + 3 pillar bars + strength/weakness Spanish + outbreak risk pill, calling /api/cooperatives/{coop_id}/evidence-pack (#208). 14 tests, 3374 total, commit dcf1582.

- #214 completed (session #393): Frontend page /coop-progreso-mensual for cooperative monthly progress (#205). Chart.js line chart (avg_health + regen_score_avg per month), MoM delta table with up/down/flat badges, Spanish improving/stable/declining trend pill. Standalone FileResponse route in app.py — router-disjoint. 14 tests, commit 7c88dc0.

- #215 completed (session #394): Frontend page /historial-enfermedades for field disease history (#204). Farm+field cascade selector, Chart.js bar chart of monthly disease_count (color-graded), recurring diseases list, months_disease_free counter + most_common_disease + recurrence_detected KPIs. Standalone FileResponse route in app.py — router-disjoint. 10 tests + 7 openapi_docs verified, commit cbca31c.

- #216 completed (session #384 orphan adoption from crashed #383): Seed 10 more ancestral TEK methods. ANCESTRAL_METHOD_SEEDS 12→22 with Mesoamerica/Jalisco methods (terrazas mayas, calendario lunar, 4-hermanas, zanjas infiltracion, cobertura paja, Crotalaria, Trichogramma, captura niebla, Bocashi, lombricomposta) + applicable_months/timing_rationale/ecological_benefit/problems wired through seed_ancestral_methods(). 5 tests, commit a62c0b1.

- #217 completed (session #389): Seed 8 Jalisco landrace crop varieties (16→24). Maíz Cónico Norteño, Maíz Tabloncillo, Frijol Garbancillo, Frijol Mayocoba, Chile Manzano, Chile de Árbol Yahualica (DO 2018), Tomate Riñón, Calabaza Pipiana. Router-disjoint. Consumer-regression gate verified (test_crop_variety_search + test_knowledge_*). 7 tests, 3353→3360, commit da3d9b9.

- #218 completed (session #398): Regen_score formula extracted to src/cultivos/services/intelligence/regen_score_util.py as compute_regen_score(organic_pct, avg_health). 3 call sites wired (regen_trajectory.py:78, farm_regen_milestones.py:214, coop_monthly_progress.py:120). 4 golden-value tests (all-organic-high-health, no-organic-low-health, mixed, 0/0 edge). 3411→3415 total, commit e454435.
- #220 completed (session #402): Field soil nutrient trajectory at GET /api/farms/{farm_id}/fields/{field_id}/soil-nutrients?months=1-24 (default 12). Monthly N/P/K + organic_matter averages with independent trend per nutrient. Mirrors #170 soil_trajectory pattern. 10 tests, commit cab1bb5.

- #221 completed (session #404): Frontend page /nutrientes-suelo for field N/P/K/OM trajectory (#220). Standalone FileResponse route in app.py — router-disjoint. Chart.js multi-line (N/P/K ppm dual-axis with OM%) + farm/field cascade + 4 Spanish trend pills. 10 tests, 3429→3439 total. Commit aa5a0fe.

---

## Router-disjoint replenishment — added session #403 DEEP (REPLENISHMENT-CHECKED 2026-04-12)

All 6 tasks below are router-disjoint: frontend FileResponse routes in app.py (not api/__init__.py), seed extensions in db/seeds.py, or extensions of existing routers. Meets META #382 quota (≥2 of top-5).

- #222 completed (session #405 ghost backfill): Frontend page /roi-tratamientos for treatment ROI (#203). Standalone FileResponse route in app.py — router-disjoint. Farm selector → KPI strip (best/worst ROI + recommendation pill) → treatments table with cost_per_health_point + 4-tier Spanish recommendation pill (excelente/buena/cuestionable/sin-mejora). 10 tests, 3439→3449, commit 3aea817.

- #223 completed (session #406 orphan adoption): Frontend page /hitos-regenerativos for farm regen milestones (#210). Standalone FileResponse route in app.py — router-disjoint. Farm selector → progress bar → 7 milestone cards (achieved/locked). 10 tests, 3449→3459 expected, commit c59571f.

- #224 completed (session #407 orphan adoption): Frontend page /correlacion-ndvi for field NDVI-health correlation (#212). Standalone FileResponse route in app.py — router-disjoint. Farm+field cascade → r value big number + strength pill + Spanish interpretation + scatter plot (Chart.js scatter). 10 tests, 3459→3469, commit 03525bc.

- #225 completed (session #410): Frontend page /efectividad-intervenciones for field intervention effectiveness (#206). Standalone FileResponse route in app.py — router-disjoint. Farm+field cascade → effectiveness_rate_pct KPI + Chart.js doughnut (effective/neutral/counterproductive) + best/worst treatment cards + Spanish recommendation. 10 tests, 3469→3479 expected, commit 8316230.

- #226 completed (session #411): Seed 6 more Jalisco agronomist tips (17→23). AGRONOMIST_TIP_SEEDS extended with temporal planting (maiz), nopal drought + intercropping, agave penca amendment, aguacate frost mitigation, cafe shade microclimate. 8 tests, commit 4feed30.

### 227. Extend stress-index with trend_vs_prior_week
- EXTEND: existing GET /api/farms/{farm_id}/fields/{field_id}/stress-index — add optional `days` query param (default 7) + returns `trend_vs_prior_week` field ("rising" / "falling" / "stable" / "insufficient_data") computed from comparing the current window composite to the prior window of the same length.
- EXTEND: src/cultivos/services/intelligence/stress_index.py + route in existing api/farms.py (touches farms.py — hot file — check active_claims.md before starting; if concurrent claim on farms.py, skip to #222-#226 instead).
- Tests: 5 new (rising case, falling case, stable case, insufficient_data case, backward compat: old call without days still works)
- WHY: Adds temporal dimension to stress — "worse than last week" is more actionable than absolute. Touches farms.py (hot file), so this is the LEAST disjoint of the batch — pick only if #222-#226 are all claimed.

---

## Router-disjoint replenishment — META #408 (REPLENISHMENT-CHECKED 2026-04-14)

All 5 tasks below are router-disjoint: frontend FileResponse routes in app.py (not api/__init__.py). Each consumes an existing backend endpoint. Meets META #382 quota (≥2 of top-5).

- #228 completed (session #412): Frontend page /prioridad-riesgo. 10 tests, commit 2982462.
- #229 completed (session #414): Frontend page /frescura-sensores. 10 tests, commit ef3a17d.
- #230 completed (session #415): Frontend page /escalaciones-alertas. 10 tests, commit 7eed43b.
- #231 completed (session #416): Frontend page /diversidad-cultivos. 10 tests, commit 1df7453.

- #232 completed (session #421): Frontend page /reporte-anual. 10 tests, commit ca659cb.

---

## Router-disjoint replenishment — META #409 (REPLENISHMENT-CHECKED 2026-04-14)

All 4 tasks below are router-disjoint: frontend FileResponse routes in app.py (not api/__init__.py). Each consumes an existing backend endpoint. Meets META #382 quota (≥2 of top-5).

- #233 completed (session #413): Frontend page /indice-estres. 10 tests, commit 336717a.

- #234 completed (session #423): Frontend page /resiliencia. 10 tests, commit ba6b2d7.

- #235 completed (session #425): Frontend page /benchmark-regional. 10 tests, commit f87d2d9.

### 236. Frontend /ranking-miembros for cooperative member ranking (#160)
- NEW: frontend/ranking-miembros.html + .js + FileResponse route in src/cultivos/app.py
- Consumes existing GET /api/cooperatives/{coop_id}/member-ranking
- Display: cooperative selector → ranked farm cards (1st/2nd/3rd highlighted) showing composite_score, health_avg, regen_score, alert_response_rate per farm. Top 3 get medal badges. Spanish labels.
- Tests: 10 (route 200, Spanish labels, coop selector, farm card container, composite_score display, medal badges for top 3, calls /member-ranking, empty-coop branch, JS file served, title)
- WHY: FODECIJAL cooperative engagement — leaderboard drives healthy competition among member farms. Grant reviewers see cooperative-level adoption dynamics.

---

## Router-disjoint replenishment — META #417 (REPLENISHMENT-CHECKED 2026-04-15)

All 8 tasks below are router-disjoint: frontend FileResponse routes in app.py (not api/__init__.py). Each consumes an existing backend endpoint. Meets META #382 quota (≥2 of top-5).

- #237 completed (session #418): Frontend page /preparacion-fodecijal. 10 tests, commit 4779a33.

- #238 completed (session #419): Frontend page /prediccion-salud. 10 tests, commit 069be6d.

- #239 completed (session #420): Frontend page /plan-accion. 10 tests, commit b40fc0d.

- #240 completed (session #424): Frontend page /alineacion-tek. 10 tests, commit 9680b33.

### 241. Frontend /alertas-clima for field weather alert history (#209)
- NEW: frontend/alertas-clima.html + .js + FileResponse route in src/cultivos/app.py
- Consumes existing GET /api/farms/{farm_id}/fields/{field_id}/weather-alert-history?days=90
- Display: farm+field cascade + days slider (30/60/90/180/365) → total_alerts KPI + most_frequent_type badge + trend pill (rising/falling/stable) → Chart.js bar chart of alerts per type (helada/sequia/lluvia/viento/calor) with severity color (red=critica, amber=moderada). Spanish labels.
- Tests: 10 (route 200, Spanish labels, farm+field cascade, days selector, total_alerts KPI, trend pill, alert type chart canvas, calls /weather-alert-history, empty-data branch, JS file served)
- WHY: FODECIJAL climate resilience evidence — "this field faced X weather events in the last Y days" with trend analysis. Proves monitoring depth.

### 242. Frontend /calendario-campo for field crop calendar (#198)
- NEW: frontend/calendario-campo.html + .js + FileResponse route in src/cultivos/app.py
- Consumes existing GET /api/farms/{farm_id}/fields/{field_id}/calendar?year=
- Display: farm+field cascade + year picker → 12-month grid (Jan-Dec), each cell shows event_count with color intensity (0=white, 1-2=light green, 3-5=medium, >5=dark). Click month → expand to show events by type (health/treatment/observation/tek). busiest_month highlighted. total_events KPI. Spanish month names.
- Tests: 10 (route 200, Spanish labels, farm+field cascade, year picker, 12 month cells, event count display, busiest month highlight, total events KPI, calls /calendar, JS file served)
- WHY: FODECIJAL temporal narrative — "this is what happened on this field all year" in a calendar view. Visual proof of continuous monitoring.

### 243. Frontend /prediccion-cooperativa for cooperative health prediction (#195)
- NEW: frontend/prediccion-cooperativa.html + .js + FileResponse route in src/cultivos/app.py
- Consumes existing GET /api/cooperatives/{coop_id}/health-prediction
- Display: cooperative selector → projected_delta big number (green positive, red negative) + trend_distribution donut (improving/stable/declining segments) → per-farm table: farm_name, avg_current, predicted_30d, delta, trend pill. top_declining_farm warning card if delta<0. Spanish labels.
- Tests: 10 (route 200, Spanish labels, coop selector, projected_delta display, trend donut canvas, per-farm table, delta column, top_declining warning, calls /health-prediction, JS file served)
- WHY: FODECIJAL cooperative forward-looking view — "the cooperative is heading here in 30 days" with per-farm breakdown. Identifies farms needing intervention.

### 244. Frontend /volatilidad-salud for field health volatility (#177)
- NEW: frontend/volatilidad-salud.html + .js + FileResponse route in src/cultivos/app.py
- Consumes existing GET /api/farms/{farm_id}/fields/{field_id}/health-volatility
- Display: farm+field cascade → volatility_index big number + classification pill (stable/moderate/volatile/insufficient_data, green/amber/red/gray) → std_dev value + sample_size + Spanish interpretation. Simple single-metric page.
- Tests: 10 (route 200, Spanish labels, farm+field cascade, volatility display, classification pill, std_dev value, sample size, calls /health-volatility, empty-data branch, JS file served)
- WHY: FODECIJAL stability indicator — "is this field's health consistent or erratic?" Volatile fields need more attention. Simple complementary metric to health prediction.

---

## Router-disjoint replenishment — META #426 (REPLENISHMENT-CHECKED 2026-04-16)

All 8 tasks below are router-disjoint: frontend FileResponse routes in app.py (not api/__init__.py). Each consumes an existing backend endpoint. Meets META #382 quota (≥2 of top-5).

### 246. Frontend /observaciones-campo for farm observation insights (#190)
- NEW: frontend/observaciones-campo.html + .js + FileResponse route in src/cultivos/app.py
- Consumes existing GET /api/farms/{farm_id}/observation-insights?days=30
- Display: farm selector + days slider (7/30/60/90) → total_observations KPI → Chart.js doughnut (problem/success/neutral counts, red/green/gray) → type breakdown table: type, count, pct, last_observed_at. Spanish labels (Problema/Éxito/Neutral).
- Tests: 10 (route 200, Spanish labels, farm selector, days selector, total observations KPI, doughnut canvas, type table, calls /observation-insights, empty-data branch, JS file served)
- WHY: FODECIJAL farmer engagement evidence — "farmers are actively reporting observations" with breakdown of what they see. Proves ground-level monitoring.

### 247. Frontend /completitud-cooperativa for cooperative data completeness (#201)
- NEW: frontend/completitud-cooperativa.html + .js + FileResponse route in src/cultivos/app.py
- Consumes existing GET /api/cooperatives/{coop_id}/data-completeness
- Display: coop selector → overall_completeness_pct big number with color ring (green ≥80, amber 60-79, red <60) → farms_by_grade horizontal bar chart (A/B/C/D counts, green/blue/amber/red) → worst_farm warning card with name + score. Spanish labels.
- Tests: 10 (route 200, Spanish labels, coop selector, completeness display, grade chart canvas, worst farm card, calls /data-completeness, empty-coop branch, JS file served, title)
- WHY: FODECIJAL data quality at cooperative level — grant reviewers see which farms are well-monitored and which need attention.

### 248. Frontend /reporte-anual-coop for cooperative annual report (#200)
- NEW: frontend/reporte-anual-coop.html + .js + FileResponse route in src/cultivos/app.py
- Consumes existing GET /api/cooperatives/{coop_id}/annual-report?year=
- Display: coop selector + year picker → KPI strip (avg_health_change, total_co2e_sequestered_t, total_treatments, farms_improved_count) → best_farm highlight card → per-farm table: farm_name, health_delta, co2e, treatments_applied. Spanish labels.
- Tests: 10 (route 200, Spanish labels, coop selector, year picker, KPI strip, best farm card, per-farm table, calls /annual-report, empty-year branch, JS file served)
- WHY: FODECIJAL cooperative longitudinal narrative — "the whole cooperative improved this year" with per-farm breakdown.

### 249. Frontend /impacto-tratamiento for farm treatment impact (#169)
- NEW: frontend/impacto-tratamiento.html + .js + FileResponse route in src/cultivos/app.py
- Consumes existing GET /api/farms/{farm_id}/treatment-impact?days=90
- Display: farm selector + days slider (30/60/90/180) → treatment impact table: crop_type, problema, treatment_count, avg_health_delta (green positive, red negative), best_treatment badge. Spanish labels (Cultivo/Problema/Tratamientos/Impacto).
- Tests: 10 (route 200, Spanish labels, farm selector, days selector, impact table, health delta column, calls /treatment-impact, empty-data branch, JS file served, title)
- WHY: FODECIJAL treatment validation — "which treatments actually worked for which crop problems" in one table.

### 250. Frontend /adopcion-regenerativa for cooperative regen adoption (#176)
- NEW: frontend/adopcion-regenerativa.html + .js + FileResponse route in src/cultivos/app.py
- Consumes existing GET /api/cooperatives/{coop_id}/regen-adoption?days=30
- Display: coop selector + days slider (7/30/60/90) → overall_regen_score_avg big number with color ring (green ≥60, amber 40-59, red <40) → per-farm table: farm_name, regen_score, treatment_count, sorted by regen_score DESC. Spanish labels.
- Tests: 10 (route 200, Spanish labels, coop selector, days selector, regen score display, per-farm table, regen column, calls /regen-adoption, empty-coop branch, JS file served)
- WHY: FODECIJAL regenerative adoption at cooperative level — "X% of farms are adopting regenerative practices."

### 251. Frontend /carbono-cooperativa for cooperative carbon summary (#179)
- NEW: frontend/carbono-cooperativa.html + .js + FileResponse route in src/cultivos/app.py
- Consumes existing GET /api/cooperatives/{coop_id}/carbon-summary
- Display: coop selector → KPI strip (total_sequestration_tonnes, total_fields, total_hectares, avg_soc_tonnes_per_ha) → avg_confidence pill (alta/media/baja, green/amber/red) → per-farm table if available. Spanish labels.
- Tests: 10 (route 200, Spanish labels, coop selector, KPI strip ids, confidence pill, calls /carbon-summary, empty-coop branch, JS file served, title, total_sequestration display)
- WHY: FODECIJAL carbon sequestration at cooperative level — "the cooperative has sequestered X tonnes CO2e across Y hectares."

### 252. Frontend /precision-rendimiento for farm yield accuracy (#164)
- NEW: frontend/precision-rendimiento.html + .js + FileResponse route in src/cultivos/app.py
- Consumes existing GET /api/farms/{farm_id}/yield-accuracy
- Display: farm selector → overall accuracy KPI → per-field table: field_name, predicted_yield, actual_yield, accuracy_pct, grade pill (A/B/C/D, green/blue/amber/red). Spanish labels (Parcela/Predicción/Real/Precisión/Grado).
- Tests: 10 (route 200, Spanish labels, farm selector, accuracy display, per-field table, grade pills, calls /yield-accuracy, empty-data branch, JS file served, title)
- WHY: FODECIJAL prediction credibility — "our yield predictions are X% accurate" builds trust in the intelligence layer.

### 253. Frontend /microclima for field microclimate (#162)
- NEW: frontend/microclima.html + .js + FileResponse route in src/cultivos/app.py
- Consumes existing GET /api/farms/{farm_id}/fields/{field_id}/microclimate
- Display: farm+field cascade → KPI strip (avg_temp_c, total_rainfall_mm, avg_humidity_pct, frost_risk_days) → frost_risk warning card (red if >0) → summary_es text block. Spanish labels (Temperatura/Lluvia/Humedad/Heladas).
- Tests: 10 (route 200, Spanish labels, farm+field cascade, KPI ids, frost warning, summary text, calls /microclimate, empty-data branch, JS file served, title)
- WHY: FODECIJAL precision agriculture — "this field's micro-climate over the last 7 days" with frost risk detection.

---

### 245. Enable 1-hour prompt caching in launcher.py
- CHANGE: Set `ENABLE_PROMPT_CACHING_1H=true` env var before spawning `claude -p` in run.py. Claude Code v2.1.108 (Apr 14, 2026) added this flag — extends prompt cache TTL from 5min to 1hr on API key/Bedrock/Vertex/Foundry.
- WHY: Our sessions run every 2 hours. With 1-hour cache, the boot prompt (PROMPT.md, skills, PROJECT.md) stays cached across concurrent session spawns and close-together reruns. Reduces input token cost for the large bootstrap prompt (~30K tokens).
- SCOPE: One line in run.py where subprocess.Popen env is built. Test: verify `ENABLE_PROMPT_CACHING_1H` appears in the child process env.
- BLOCKED ON: Verify Claude Code version >= 2.1.108 is installed on the machine.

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
