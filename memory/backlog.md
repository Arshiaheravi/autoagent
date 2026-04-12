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

### 207. Farm ancestral method adoption log
- NEW: POST/GET /api/farms/{farm_id}/tek-adoptions
- POST body: `{method_name, adopted_at, fields_applied: [field_id], farmer_notes_es}`. Service validates method_name exists in AncestralMethod seeds.
- GET returns: `{farm_id, adoptions: [{id, method_name, adopted_at, fields_count, farmer_notes_es, ecological_benefit}], adoption_count, most_recent_adoption_at}`
- Standalone router (do NOT edit hot farms.py). New ORM model TEKAdoption.
- Tests: `test_tek_adoption_post_basic`, `test_tek_adoption_post_invalid_method`, `test_tek_adoption_get_empty`, `test_tek_adoption_get_sorted`, `test_tek_adoption_404_farm`, `test_tek_adoption_post_404_field`
- Files: models/tek_adoption.py (+ ORM in db/models.py), services/intelligence/tek_adoption.py, api/tek_adoption.py, tests/test_tek_adoption.py
- WHY: FODECIJAL TEK pillar — currently TEK data flows FROM AncestralMethod seeds TO fields but there's no record of which farmers have actually adopted which practices. Closes the feedback loop.

- #208 completed (session #368 orphan adoption): Cooperative FODECIJAL evidence pack at GET /api/cooperatives/{coop_id}/evidence-pack. Standalone router composing 6 services (fodecijal_readiness + portfolio_health + carbon_summary + outbreak_risk + regen_adoption + coop_crop_diversity). Strength/weakness selected from 3 normalized 0-100 pillars. 5 monkeypatch tests, 3308→3313 total, commit 88f4fde.

- #209 completed (session #375): Field weather alert history at GET /api/farms/{farm_id}/fields/{field_id}/weather-alert-history?days=1-365. Standalone router replays existing detect_weather_alerts pure function over WeatherRecord rows in window (no new ORM — alerts are computed on-the-fly across the codebase already). Per-type: count, last_alert_at, dominant_severity (critica vs moderada by majority). Window-level: total_alerts, most_frequent_type, alerts_per_month_avg, trend (rising/falling/stable from first-half vs second-half split). 6 tests, commit 8fad1d5.

- #212 completed (session #378 + #381 orphan follow-up): Field NDVI-health correlation at GET /api/farms/{farm_id}/fields/{field_id}/ndvi-health-correlation?days=90. Pearson r between HealthScore.ndvi_mean and HealthScore.score over window. Strength tiers strong/moderate/weak/none/insufficient_data. Single-table query — HealthScore already stores ndvi_mean inline. Skips null ndvi_mean rows. Spanish interpretation per tier. 9 tests, 3325→3334. Commit 9f2eb3b by PostToolUse hook during #378 work; #381 adopted untracked files, re-committed (no-op due to hook-race), ran non-regression. META #380 had pruned #378's claim as phantom task (#212 was never in backlog), so #381 also retroactively added this done entry to prevent future phantom misflags.

### 210. Farm regenerative milestone tracker
- NEW: GET /api/farms/{farm_id}/regen-milestones
- Computes milestones achieved over farm history: first_organic_treatment, first_compost_application, first_cover_crop (via TEKAdoption), first_carbon_baseline, reached_regen_score_60, reached_regen_score_80, maintained_regen_score_70_for_6_months.
- Returns: `{farm_id, milestones: [{name, achieved, achieved_at, description_es}], milestones_achieved_count, next_milestone_es, progress_to_next_pct}`
- Tests: `test_regen_milestones_basic`, `test_regen_milestones_none_achieved`, `test_regen_milestones_next_suggested`, `test_regen_milestones_score_threshold`, `test_regen_milestones_404`
- Files: models/farm_regen_milestones.py, services/intelligence/farm_regen_milestones.py, api/farm_regen_milestones.py, tests/test_farm_regen_milestones.py
- WHY: FODECIJAL farmer motivation + grant narrative — gamifies regen progress. Grant reviewers see "Finca Miguel: 5/8 milestones, last achieved 2026-03-15, next: reach 80 regen score (currently 72)." Turns abstract metrics into a concrete ladder.

---

## URGENT BUGS — fix before next feature task

### BUG-A1. /api/knowledge/ancestral returns 500 after #216 seed expansion
- 4 tests in tests/test_ancestral.py failing as of commit a62c0b1 (#216 — seeded 10 more methods, 12→22): test_list_ancestral_methods, test_filter_by_region, test_filter_by_practice_type, test_seed_data_loads. All return 500 instead of 200.
- Root cause hypothesis: #216 added new fields (applicable_months, timing_rationale, ecological_benefit) to AncestralMethod ORM and seed_ancestral_methods(). The /api/knowledge/ancestral endpoint's Pydantic response model probably doesn't include these new fields, causing serialization to fail. OR the new seed entries have field shapes (list vs str, None vs default) that fail validation.
- Fix path: (1) reproduce with `pytest tests/test_ancestral.py -q`, (2) capture the actual exception by either disabling raise_server_exceptions=False in the test fixture or running uvicorn manually + curl, (3) compare AncestralMethod ORM model fields to the Pydantic response schema in api/knowledge*.py — add missing fields to the schema OR drop them from seed shape mismatch, (4) re-run test_ancestral.py + test_ancestral_seeds_extended.py BOTH green before commit.
- Files (likely): src/cultivos/api/knowledge*.py (response schema), src/cultivos/db/seeds.py (seed shape), src/cultivos/db/models.py (ORM definition)
- WHY URGENT: 4 tests red on main blocks every WORK session's baseline health check (Step 1 of PROMPT.md says "if tests are red, fix them before starting anything new"). Until this is fixed, every session has to either skip the check or fix this as their first action — multiplying the cost across N sessions. (Source: session #385 full-suite non-regression run discovered the regression after committing the unrelated fodecijal cooperative section orphan)

## Router-disjoint tasks (NO api/__init__.py edit) — added META #380 to break the 4-no-op router-collision cascade

These tasks DO NOT register a new router in api/__init__.py. They build frontend pages, extend existing routers/seeds, or pure services. Pick these when active_claims.md shows another session already touching api/__init__.py.

### 213. Frontend page for /api/cooperatives/{id}/evidence-pack (#208)
- NEW: frontend/coop-evidencia.html + frontend/coop-evidencia.js — single page, cooperative selector, calls existing /api/cooperatives/{coop_id}/evidence-pack
- Renders 5 KPI cards (overall_readiness_pct, portfolio_health_avg, regen_adoption_pct, total_co2e_t, alert_count), strength + weakness Spanish text, 3 normalized pillar bars
- Test: tests/test_coop_evidence_page.py — assert HTML contains key element ids, assert JS file exists, assert page returns 200 from /coop-evidencia route handler ALREADY in app.py static-file mounting (no Python edit needed if existing static mount handles it; otherwise add a single route to app.py — NOT api/__init__.py)
- Files: frontend/coop-evidencia.html, frontend/coop-evidencia.js, tests/test_coop_evidence_page.py
- WHY: FODECIJAL grant reviewers click ONE link and see the strongest endpoint visualized. No new router. Disjoint from all current claims.

### 214. Frontend page for /api/cooperatives/{id}/monthly-progress (#205)
- NEW: frontend/coop-progreso-mensual.html + .js — Chart.js line chart (avg_health + regen_score_avg per month), MoM delta badges, overall_trend pill
- Calls existing /api/cooperatives/{coop_id}/monthly-progress?months=12
- Test: tests/test_coop_monthly_progress_page.py — HTML element checks
- Files: frontend/coop-progreso-mensual.html, frontend/coop-progreso-mensual.js, tests/test_coop_monthly_progress_page.py
- WHY: Visualizes the longitudinal cooperative-progress endpoint that grant reviewers need for "the entire cooperative is improving" narrative.

### 215. Frontend page for /api/farms/{id}/fields/{id}/disease-history (#204)
- NEW: frontend/historial-enfermedades.html + .js — farm + field selector, 12-month disease bar chart (Chart.js), recurring_diseases list, months_disease_free counter
- Calls existing /api/farms/{farm_id}/fields/{field_id}/disease-history?months=12
- Test: tests/test_disease_history_page.py
- Files: frontend/historial-enfermedades.html, frontend/historial-enfermedades.js, tests/test_disease_history_page.py
- WHY: Closes the visual loop on the disease-history endpoint. Shows agronomists which fields recur with which diseases.

- #216 completed (session #384 orphan adoption from crashed #383): Seed 10 more ancestral TEK methods. ANCESTRAL_METHOD_SEEDS 12→22 with Mesoamerica/Jalisco methods (terrazas mayas, calendario lunar, 4-hermanas, zanjas infiltracion, cobertura paja, Crotalaria, Trichogramma, captura niebla, Bocashi, lombricomposta) + applicable_months/timing_rationale/ecological_benefit/problems wired through seed_ancestral_methods(). 5 tests, commit a62c0b1.

### 217. Seed 8 more crop varieties to CropVariety ORM
- EXTEND: src/cultivos/db/seeds.py seed_crop_varieties() — append 8 Jalisco-specific landrace varieties: Maíz Cónico Norteño, Maíz Tabloncillo, Frijol Garbancillo, Frijol Mayocoba, Chile Manzano, Chile de Árbol Yahualica, Tomate Riñón, Calabaza Pipiana
- Each: variety_name, region, altitude_range_m (tuple), water_needs_mm, days_to_maturity, key_diseases (list), notes_es
- Test: tests/test_crop_variety_seeds_extended.py — count for each crop, schema fields present, altitude tuple valid
- Files: src/cultivos/db/seeds.py, tests/test_crop_variety_seeds_extended.py
- WHY: Hyperlocal crop knowledge that generic AI models lack. FODECIJAL differentiator. ZERO router edits.

### 218. Pure service refactor: extract regen_score formula to shared util
- REFACTOR: regen_score formula `organic_pct * 0.6 + avg_health * 0.4` is duplicated across regen_trajectory.py, coop_monthly_progress.py, and at least 2 others. Extract to src/cultivos/services/intelligence/regen_score_util.py as `compute_regen_score(organic_pct: float, avg_health: float) -> float`.
- Update all 3+ call sites to import + use the util.
- Test: tests/test_regen_score_util.py — golden values for 4 cases (all_organic_high_health, no_organic_low_health, mixed, edge case 0/0)
- Files: src/cultivos/services/intelligence/regen_score_util.py, src/cultivos/services/intelligence/regen_trajectory.py, src/cultivos/services/intelligence/coop_monthly_progress.py, (grep for additional call sites), tests/test_regen_score_util.py
- WHY: Single source of truth for the FODECIJAL headline metric. Prevents drift between endpoints. ZERO router/api/__init__.py edits — pure service work.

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
