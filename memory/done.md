# Done

## 2026-04-12
- **[SESSION #354] Cooperative crop diversity score (#199)** — GET /api/cooperatives/{coop_id}/crop-diversity. Standalone router composing Farm + Field via cooperative_id FK. Shannon diversity index H = -sum(p*ln(p)) on hectare-weighted crop proportions (single crop → 0.0). Top 3 crops DESC by total hectares with pct. Per-farm distinct_crops + sorted crop_types list. Zero/None-hectare fields still count for distinct_crops but excluded from Shannon/top_crops. 404 on unknown coop. Empty coop graceful (all zeros, empty lists). 6 TDD tests (single crop, multiple farms, Shannon ln(2), top3 truncation with 5 crops, empty coop, 404). 3269 → 3275 total (+6). Commit 68a6681.
- **[SESSION #348 concurrent race] Field crop calendar event log (#198)** — GET /api/farms/{farm_id}/fields/{field_id}/calendar?year=. Standalone router + service + Pydantic model. Composes HealthScore (scored_at) + TreatmentRecord (applied_at) + FarmerObservation (created_at) + AncestralMethod (applicable_months overlap AND field.crop_type in method.crops) into a 12-month timeline. Per-month counts of each event type + total_events + busiest_month (first month with max total, None if all zero). Returns 12 entries with month_name_es, year defaults to current. 404 farm/404 field-not-in-farm guards. year Query(ge=1900, le=3000). Service uses `extract("year"|"month", col)` for SQLAlchemy month bucketing. 11 tests (404 farm, 404 field, 404 other-farm field, empty 12-zero, year filter, health count, treatment count, observation count, TEK crop+month filter, busiest_month, year default). I wrote the files and ran isolated tests green (11/11); while my full-suite re-run was in flight, a concurrent session committed the same files verbatim as commit fe07968 ("orphan adoption"). Work landed either way. 3258 → 3269 total (+11). Commit fe07968.

## 2026-04-11
- **[SESSION #346 orphan adoption] FODECIJAL dynamic platform stats** — `api/fodecijal_report.py` + `test_fodecijal_report.py` orphan. Replaces hardcoded api_endpoints=100/frontend_pages=53/passing_tests=2221/route_files=40 with AST-based computation (walks api/, frontend/, tests/ directories). 6 new TestComputePlatformStats minimum-threshold tests guard against future regression to stale literals. Grant reviewers now see honest numbers instead of a January snapshot. 3248 → 3254 total. Commit 173bebc.
- **[SESSION #345 orphan adoption] Farm alert escalation backlog (#197)** — GET /api/farms/{farm_id}/alert-escalations?days=30 composes Alert + TreatmentRecord across a farm's fields. Alert included when sent_at within `days` window AND days_pending>=3 AND no TreatmentRecord.applied_at > alert.sent_at on the same field. Severity by alert_type (low_health/anomaly_health_drop→critical, pest/disease/anomaly_ndvi_drop→high, irrigation/weather→medium). recommended_action_es Spanish per type. Sorted days_pending DESC / alert_id ASC. Standalone router. Orphan adoption (4 new files + api/__init__.py diff) from prior crashed #345 attempt; read→isolated-test (9/9)→commit→push path. 3239 → 3248 total. Commit 62f33d6.
- **[SESSION #344 ghost backfill] Farm irrigation efficiency aggregate (#200)** — GET /api/farms/{farm_id}/irrigation-efficiency composes compute_water_efficiency across every field of the farm. efficiency_pct = (1 - water_stress_index) * 100. Returns avg_water_efficiency_pct, fields_below_70pct count, worst_field (lowest efficiency, ties → lowest field_id), per-field breakdown with optimal_irrigation_mm. Loads latest ThermalResult per field + latest WeatherRecord per farm (same pattern as per-field /water-efficiency). Standalone router api/irrigation_efficiency.py (avoids hot farms.py). Graceful fallback when no weather/thermal. Ghost commit by prior session (8752513) — backfilled by #344; all 6 new tests green + 3239 total. Spec matches current_task.md exactly.
- **[SESSION #340] Cooperative 30-day health prediction (#195)** — GET /api/cooperatives/{coop_id}/health-prediction composes compute_health_prediction per field across all member farms. Per-farm avg_current_health, avg_predicted_30d, fields_at_risk, majority trend. Coop-level projected_delta, trend_distribution counts, top_declining_farm (only when delta < 0). Unaffiliated farms excluded via coop.farms. Ghost orphan adoption (model + service + 9 tests); route wired in api/cooperatives.py. 9 tests, 3225 total. Commit 500a0d0.
- **[SESSION #339] Cooperative regen trajectory aggregate (#194)** — GET /api/cooperatives/{coop_id}/regen-trajectory composes compute_regen_trajectory per member farm, merges monthly regen scores into cooperative-wide longitudinal series. Ghost orphan adoption. 9 tests, 3216 total. Commit 37e5599.
- **[SESSION #338] Cooperative TEK practice adoption rate (#193)** — GET /api/cooperatives/{coop_id}/tek-adoption?month= composes compute_tek_alignment per field across member farms. overall_adoption_pct, per-farm avg_alignment_pct, top_practice_es by support count. 9 tests, 3207 total. Commit 4d98fa0.
- **[SESSION #337] Cooperative weekly action plan (#192)** — GET /api/cooperatives/{coop_id}/action-plan composes compose_action_plan across all member farm fields, flattens + enriches with farm/field context, sorts high→medium→low, caps at limit. Ghost orphan adoption from prior crashed session. FODECIJAL cooperative-scale actionability. 10 tests, 3198 total. Commit e2d3cd8.
- **[SESSION #332] Farmer observation insights (#190)** — GET /api/farms/{farm_id}/observation-insights?days=30 aggregates FarmerObservation by type (problem/success/neutral), returns counts + pct + last_observed_at. FODECIJAL farmer-engagement evidence. 9 tests, 3170 total. Commit 9f39a64.
- **[SESSION #312] Field soil health trajectory (#170)** — GET /api/farms/{farm_id}/fields/{field_id}/soil-trajectory: monthly avg pH + organic_matter_pct for last 6 months, trend per metric. 9 tests, 2942 total.
- **[SESSION #306] Alert frequency analysis (#158)** — GET /api/farms/{farm_id}/alert-frequency: per-field monthly_avg, dominant_type, trend (last 2 vs prior 2 months) over 6-month window. 9 tests, 2891 total.
- **[SESSION #305] Seasonal performance benchmark (#157)** — GET /api/farms/{farm_id}/seasonal-benchmark compares current vs prior Jalisco season avg HealthScore per field. Per-field delta, improved flag, overall_trend (improving/stable/declining). 7 tests, 2882 total.
- **[SESSION #304] Crop resilience score (#156)** — GET /api/farms/{farm_id}/fields/{field_id}/resilience-score combines health (40%) + soil pH (20%) + water stress inverse (20%) + disease risk inverse (20%) into a 0-100 resilience score with Spanish interpretation_es. 10 tests, 2875 total.
- **[SESSION #302] Multi-field health comparison (#155)** — GET /api/farms/{farm_id}/field-comparison returns latest health/NDVI/soil_pH per field, sorted by health DESC, nulls last. 8 tests, 2865 total.
- **[SESSION #301] Alert response effectiveness (#154)** — GET /api/farms/{farm_id}/alert-effectiveness checks HealthScore 30 days after each alert, reports improvement_rate_pct and avg_improvement_pts. 9 tests, 2857 total.
- **[SESSION #300] Per-crop treatment effectiveness (#152)** — GET /api/knowledge/treatment-outcomes groups by (crop_type, problema), avg_health_delta within 30 days, sorted DESC. Only treatments with followup included. 9 tests, 2848 total.
- **[SESSION #299] Farm soil carbon audit (#153)** — GET /api/farms/{id}/carbon-audit aggregates current_co2e_t + projected_5yr_co2e_t + annual_seq_t across all fields using latest CarbonBaseline per field. fields_with_baseline / fields_without_baseline counters. 9 tests, 2839 total (estimated).
- **[SESSION #291] Water stress early warning (#149)** — GET /api/farms/{id}/fields/{id}/water-stress combines soil moisture + thermal + weather into urgency_level (none|low|moderate|severe) with Spanish recommended_action. Graceful when soil missing. 8 tests, 2765 total.
- **[SESSION #290] Crop growth health report (#143)** — GET /api/farms/{id}/fields/{id}/growth-report composes phenology + HealthScore into health_vs_expected ratio, on_track flag, lag_days, Spanish recommendations. Graceful for no planted_at / no health data. 8 tests, 2757 total.
- **[SESSION #287] Disease outbreak risk assessment (#141)** — GET /api/farms/{id}/fields/{id}/disease-risk-assessment combines humidity, NDVI drop, soil pH, and temperature into 0-100 risk score with Spanish disease-specific preventive actions. 10 tests, 2741 total.
- **[SESSION #286] Field prioritization ranking (#140)** — GET /api/farms/{id}/field-priority ranks all fields by urgency using multi-sensor stress scores, returns sorted list with top_issue + recommended_action in Spanish. 5 tests, 2731 total.
- **[SESSION #284] Crop problem diagnosis endpoint (#138)** — POST /api/intel/diagnose-problem maps farmer phrase to FarmerVocabulary (exact > word-overlap > keyword fallback), returns formal_term_es + organic treatments. field_id adds health context. 8 tests, 2720 total.
- **[SESSION #282] Farmer vocabulary database (#137)** — GET /api/knowledge/farmer-vocabulary?crop=&symptom= maps 40 Jalisco colloquial phrases (se está petateando, le falta agua, tiene plaga, etc.) to formal terms + organic-first actions. FarmerVocabulary ORM + 40 seeds + case-insensitive filters. 8 tests, 2712 total.
- **[SESSION #279] Farm comparison endpoint (#133)** — GET /api/intel/farms/compare?farm_ids=1,2 side-by-side KPIs (avg health, hectares, treatments, CO2e, organic %, certification readiness). Unknown IDs return null rows. 8 tests.
- **[SESSION #279] Knowledge unified search (#134)** — GET /api/knowledge/search?q=erosion&limit=20 cross-searches ancestral methods, fertilizers, agronomist tips. Case-insensitive, exact name matches first, empty query returns all. 9 tests. 2692 total.
- **[SESSION #281] Regen scorecard PDF export (#136)** — GET /api/farms/{id}/regen-scorecard/export.pdf returns reportlab-generated PDF with per-field regenerative metrics and overall readiness %. 5 tests, 2704 total.
- **[SESSION #281] Per-field treatment schedule (#135)** — GET /api/farms/{id}/fields/{id}/upcoming-treatments returns 3 windows (treatment_type, recommended_date, reason_es) adapting to Spanish phenology stages. 7 tests, 2699 total.
- **[SESSION #278] Seasonal yield forecast (#132)** — GET /api/farms/{id}/yield-forecast returns per-field projected_yield_kg + confidence tier (high/medium/low) from health score + PredictionSnapshot. 7 tests, 2669 total.
- **[SESSION #277] Agronomist tips knowledge base (#130)** — GET /api/knowledge/agronomist-tips with crop+problem filters, 16 Jalisco tips (INIFAP/CIMMYT/CIATEJ sources), AgronomistTip ORM. 7 tests, 2662 total.
- **[SESSION #273] Harvest record tracking fix** — Removed duplicate harvest routes from farms.py (were registered in both farms.py and harvests.py causing OpenAPI operation ID collision). All 2646 tests pass.
- **[SESSION #271] Harvest record tracking (#127)** — POST/GET /api/farms/{id}/fields/{id}/harvests records actual yield, auto-resolves open yield PredictionSnapshot (actual_value + resolved_at), returns predicted_vs_actual_kg delta. 9 tests, 2646 total.
- **[SESSION #270] Per-farm executive summary (#124)** — GET /api/farms/{id}/executive-summary returns fields, hectares, avg health, treatments, alerts, CO2e, 30-day activity scoped to one farm. Ghost session recovery: all code was pre-written. 5 tests, 2637 total.
- **[SESSION #269] Organic certification readiness check (#128)** — GET /api/farms/{id}/certification-readiness returns 4-check scorecard: synthetic_inputs_free, treatment_organic_only, soc_trend_positive, cover_crop_days_gte_90, overall_pct. Pure service from existing data. 10 tests, 2632 total.

## 2026-04-10
- **[SESSION #268] WhatsApp query simulator (#126)** — POST /api/demo/farmer-query detects crop issues in Spanish messages, recommends organic treatment, returns confidence score. 9 issue types, 15 crops. 19 tests, 2622 total.
- **[SESSION #267] Regenerative scorecard CSV export (#120) + orphaned stub cleanup (#131)** — GET /api/farms/{id}/regen-scorecard/export.csv returns per-field regen metrics (organic %, SOC, synthetic inputs avoided, biodiversity score) filterable by date range. FODECIJAL reviewers and certification bodies can download audit-grade evidence. 6 tests, 2603 total.
- **[SESSION #265] Fix per-field treatment cost effectiveness tests (#125 recovery)** — Recovered ghost session #264: fixed `delta`→`health_delta` key mismatch in analytics.py service + route path typo in treatment_cost.py + duplicate router conflict. 2597 tests pass.
- **[SESSION #264] Per-field treatment cost effectiveness (#125)** — GET /api/farms/{id}/fields/{id}/treatment-cost-effectiveness returns cost_mxn + health_delta per organic treatment. Ghost session that committed with test failures.
- **[SESSION #263] Alert audit trail date-range filter (#117)** — Added start_date + end_date query params (ISO date, FastAPI-validated to 422 on bad format) to GET /api/alerts/history. Filters both Alert (SMS) and AlertLog (system) tables by created_at. Combines with existing farm_id/type/severity filters. Frontend historial-alertas already had date pickers — now backed by server-side filtering. 8 tests, 2585 total.
- **[SESSION #261] Ancestral method recommendation by problem (#123)** — Added `problem` and `crop` query params to GET /api/knowledge/ancestral; `problems` JSON column on AncestralMethod ORM; case-insensitive Python-side filtering stacks with existing region/type params. TEK knowledge base is now fully searchable by agricultural problem. 9 tests, 2569 total.
- **[SESSION #261] Jalisco/LATAM crop variety knowledge base (#126)** — CropVariety ORM + Pydantic schema + seeds for criollo maiz, blue agave, negro de Jamapa frijol, chiltepín chile, jitomate bola. GET /api/knowledge/crops/{crop}/varieties returns region/altitude/water/disease profile. cultivOS now knows local Jalisco varieties, not just generic Western crops. 8 tests, 2577 total.

## 2026-04-09
- **[SESSION #258] Per-field prediction accuracy at /api/farms/{id}/fields/{id}/predictions/accuracy** — MAPE + resolved/pending counts + per-type breakdown + recent snapshot list scoped to one field. Mirrors global /api/intel/prediction-accuracy but filtered to a single field so reviewers audit per-farm AI validation. 7 tests, 2539 total. Also removed 3 already-implemented backlog duplicates (114/116/119) and replenished with 5 new tasks.
- **[SESSION #257] Per-crop treatment effectiveness at /api/intel/treatment-effectiveness-by-crop** — Cerebro ranks treatments by mean post-treatment health delta for a given crop, flags low-confidence entries with <2 samples. Reuses the existing "next HealthScore after created_at" delta lookup pattern. 6 tests, 2532 total.
- **[SESSION #255] Region profile endpoint at /api/regions** — Location-aware GET /api/regions/{region} surfaces Jalisco and Ontario agricultural profiles (climate, soil, season, crops, currency, seasonal notes). Listing endpoint + case-insensitive lookup + 404 on unknown. 5 tests.
- **[SESSION #253] Crop photo analysis at /fotos** — Upload field photos for instant visual classification (healthy vegetation, stressed, bare soil, mixed). Pure PIL service with color histogram + green ratio + dominant colors. CRUD endpoints + frontend gallery. 21 tests. Recovered crashed session that wrote all backend+frontend code but no tests.
- **[SESSION #252] Weather alert integration on /clima** — Severe weather detection (frost, heat, rain, wind, hail) with protective action recommendations in Spanish. 30 tests.
- **[SESSION #251] Soil amendment calculator at /calculadora-suelo** — Pure calculation engine for organic amendments (lime, sulfur, compost, blood meal, bone meal, wood ash) with quantities per hectare and cost in MXN. 18 tests.
- **[SESSION #250] Cooperative management at /cooperativa** — CRUD endpoints, dashboard aggregation (health/hectares/fields across member farms), frontend page with stats cards and farm detail cards. 16 tests.
- **[SESSION #249] Ontario Canada expansion** — 3 demo farms, 3 organic fertilizers, 4 ancestral methods, full Ontario phenology calendar with frost warnings. Ghost session recovery.

## 2026-04-08
- **[SESSION #248] Multi-farm executive dashboard at /ejecutivo** — Platform-wide KPIs: total farms/fields/hectares, avg health, treatments, CO2e, 30-day activity chart, farms table. 15 tests.
- **[SESSION #247] Farmer impact summary at /impacto-agricultor** — Per-farm journey metrics endpoint + frontend page with stats strip and per-field health delta cards. 17 tests.
- **[SESSION #246] Prediction accuracy tracker at /precision-ia** — PredictionSnapshot ORM, MAPE computation, per-type breakdowns, accuracy status, frontend with chart + table. 24 tests.
- **[SESSION #243] Cerebro AI analytics page at /cerebro-analytics** — AI decision log with daily chart, accuracy tracking, decision type breakdown, farm coverage stats. 20 tests.
- **[SESSION #242] Health trajectory page at /trayectoria** — Chart with health timeline + treatment markers, stats strip, treatment correlation cards with before/after deltas. 25 tests.
- **[SESSION #241] META — Ghost commit backfill + backlog replenish** — Backfilled 22 ghost sessions (#219-#240), updated test count (2305), replenished backlog

## 2026-04-07
- **[SESSION #240] Data export center** — CSV/PDF downloads at /exportar with category/format selectors
- **[SESSION #239] Alert history timeline** — Chronological alert view at /historial-alertas with filters
- **[SESSION #238] Security headers middleware** — X-Content-Type-Options, X-Frame-Options, HSTS, CSP on all responses
- **[SESSION #237] Drone fleet status page** — 3 drone cards at /flota with battery, flight hours, maintenance
- **[SESSION #236] WhatsApp demo simulator** — Mock farmer-AI chat at /whatsapp-demo for FODECIJAL demo
- **[SESSION #235] Page tests for /clima, /comparar, /resumen** — 60 new tests closing ghost commit test debt
- **[SESSION #234] Extended farm comparison metrics** — Added soil OM, carbon CO2e, alerts, completeness to /comparar page
- **[SESSION #233] API health dashboard** — System status page at /api-status with GET /api/system/health-detailed

## 2026-04-06
- **[SESSION #232] Guided FODECIJAL demo flow** — 8-step walkthrough at /demo-fodecijal with progress tracker
- **[SESSION #231] FODECIJAL grant narrative PDF** — Auto-generated technical report at /reporte-fodecijal
- **[SESSION #230] Demo seed data expansion** — 5 Jalisco farms with full data pipeline for FODECIJAL demo

## 2026-04-05
- **[SESSION #229] 3-year rotation planner** — Multi-year crop rotation with soil OM projections and milpa system
- **[SESSION #228] Treatment trust scores** — Farmer feedback aggregation at /confianza-tratamientos

## 2026-04-03
- **[SESSION #227] Alert analytics endpoint** — Delivery metrics and engagement KPIs at /api/alerts/analytics
- **[SESSION #226] ROI and payback analysis** — Economic cost-benefit per treatment in MXN/ha on intervention scoring
- **[SESSION #225] Platform overview page** — Categorized grid of all 50 pages at /plataforma with search
- **[SESSION #224] Interactive field map** — Leaflet.js map at /mapa with farm markers, health-coded field polygons, farm filter
- **[SESSION #223] Crop phenology calendar** — Gantt-like growth stage timelines per crop at /calendario
- **[SESSION #222] Global data completeness dashboard** — Cross-farm data gap table at /completitud-global with state filter
- **[SESSION #221] Knowledge discovery enhancement** — Category filter, stats strip, unified search on /conocimiento
- **[SESSION #220] Global treatment effectiveness dashboard** — Chart.js bar chart at /efectividad-global with crop/region filters
- **[SESSION #219] Portfolio report generation page** — Farm multi-select PDF download at /reportes

## 2026-03-29
- **[SESSION #167] Meta session** — Fixed meta push branch (master→V2), fixed test history ordering, pruned knowledge.md, added 4 backlog tasks (#90-93)
- **[SESSION #166] Treatment effectiveness cards** — Before/after health comparison per applied treatment on field page, with delta display and status badges (10 new tests, 1178 total)
- **[SESSION #165] Soil CSV import page** — /importar-suelo with farm/field selector, CSV preview, bulk import with results display (17 new tests, 1168 total)

## 2026-03-28
- **[SESSION #164] Farm/field management CRUD page** — Added /gestion page with farm create/edit/delete, field create/edit/delete under selected farm, confirmation dialogs, inline edit modals, validation (22 new tests, 1151 total)
- **[SESSION #163] Farm recommendations page** — Added /recomendaciones page with Cerebro treatment cards showing urgency/organic/ancestral badges, MXN cost estimates, regional context, and farm stats strip (20 new tests, 1129 total)
- **[SESSION #162] Deep brain+meta session** — Trimmed activity_log 107KB→7KB, pruned knowledge.md 21.7KB→13.8KB, added crash-resilient session digest pattern, replenished backlog to 8 tasks
- **[SESSION #161] Enhanced registration form** — Added confirm password field, farm association dropdown (fetched from API), password match/length validation, and farm_id in register payload (10 new tests, 1109 total)
- **[SESSION #160] Batch health portfolio grid on intel page** — Added color-coded field health cards to intel dashboard showing scores, trends, and data sources for all fields across farms (8 new tests, 1099 total)
- **[SESSION #159] Seasonal performance chart on field detail** — Added Chart.js grouped bar chart showing avg health score by season (temporal/secas) across years (8 new tests, 1091 total) [backfilled — session crashed before logging]
- **[SESSION #157] Drone flight log page** — Added /vuelos page with cross-farm sortable flight table, drone/mission filters, fleet stats strip (total flights, hours, hectares, images, drones), and nav integration across all pages (15 new tests, 1083 total)
- **[SESSION #156] Seasonal risk alerts card on field detail page** — Added TEK calendar card showing current season, crop-specific alerts with type color coding (preparacion/siembra/cosecha/mantenimiento), and month ranges (9 new tests, 1068 total)
- **[SESSION #155] NDVI history chart on field detail page** — Added Chart.js line+area chart with dual Y-axes showing NDVI mean trend and stress percentage over time, with chronological sorting and empty-state hiding (7 new tests, 1059 total)
- **[SESSION #154] Portfolio PDF download button on dashboard** — Added "Descargar Reporte de Portafolio" button with fetch+blob download pattern, generates multi-farm PDF with health, carbon, and economic summary (5 new tests, 1052 total)
- **[SESSION #152] Field boundary map on field detail** — Added Leaflet map with polygon visualization from boundary_coordinates, green fill, auto-fit bounds, and graceful null handling (10 new tests, 1047 total)
- **[SESSION #151] Demo data seeding from dashboard** — Added POST /api/demo/seed endpoint + "Cargar datos de ejemplo" button that seeds 3 Jalisco farms with 6 months of time-series data for instant FODECIJAL demos (6 new tests, 1037 total)
- **[SESSION #150] Notification history page** — Added /notificaciones page with cross-farm alert list, severity/type/status filters, acknowledge buttons, and summary stats strip (17 new tests, 1031 total)
- **[SESSION #149] Enhanced Cerebro intelligence summary card** — Added top risk indicator, next recommended action, yield estimate range, and sensor confidence to the Cerebro card on field detail page (10 new tests, 1014 total)
- **[SESSION #145] Growth stage timeline on field detail** — Added horizontal proportional timeline showing all phenology stages with current stage highlighted, day ranges, water/nutrient needs, and progress needle (9 new tests, 1004 total) [backfilled — session crashed before logging]
- **[SESSION #144] Weather forecast card on field detail** — Added current conditions + 3-day forecast visualization with temperature bars, rain indicators, and humidity on field detail page (6 new tests, 995 total)
- **[SESSION #143] Platform status dashboard page** — Added /estado page showing API version, uptime, farm/field counts, data freshness, DB health, and endpoint checks with nav links on all pages (8 new tests, 989 total)

## 2026-03-29
- **[SESSION #142] Treatment application form on field detail page** — Added "Marcar como aplicado" button with date/notes form on each pending treatment, applied badge on completed treatments, auto-refreshes list and history (9 new tests, 981 total)
- **[SESSION #140] CSV export button on intel dashboard** — Added "Exportar CSV" button to intel dashboard that downloads cross-farm field data (health, NDVI, soil, treatments) via new GET /api/intel/export endpoint (7 new tests, 972 total)
- **[SESSION #139] Farm and field creation forms** — Added "Nueva Granja" and "Nuevo Campo" buttons + forms to dashboard so users can create farms and fields from the UI with JWT auth (16 new tests, 965 total)
- **[SESSION #138] Auth guard on all protected pages** — Added auth-guard.js to redirect unauthenticated users to /login, with username display and logout button in nav bar (14 new tests, 949 total)
- **[SESSION #137] Login page + auth flow** — Added login.html + login.js with login/register forms, JWT storage, and redirect to dashboard (12 new tests, 935 total)
- **[SESSION #135] Sensor fusion validation card on intel dashboard** — Added cross-sensor confidence scores, active sensor badges, and contradiction flags per field with aggregated overview stats (8 new tests, 923 total)
- **[SESSION #134] Soil analysis data entry form on field detail page** — Added collapsible form below soil history for recording pH, NPK, organic matter, texture, moisture, conductivity with immediate list refresh (9 new tests, 915 total)
- **[SESSION #132] Farm-level carbon sequestration summary on dashboard** — Added "Secuestro de Carbono" card to farm dashboard showing total CO2e, per-hectare rate, average SOC, and per-field breakdown with trend indicators (5 new tests, 900 total)

## 2026-03-28
- **[SESSION #131] Treatment timing card on field detail page** — Added "Momento Optimo de Aplicacion" card showing best application day/time per treatment type based on 3-day forecast, with rain warnings and avoid-day guidance (8 new tests, 887 total)
- **[SESSION #129] Crop rotation widget on field detail page** — Fixed rotation.seasons→rotation.plan property name bug, enhanced widget with current crop display, rotation purpose, season timing, and months per entry (11 new tests, 879 total)
- **[SESSION #128] Soil carbon widget on field detail page** — Added SOC estimate, CO2e equivalent, trend direction, organic matter %, and regenerative recommendations card to field detail page with color-coded classification badge (11 new tests, 868 total)
- **[SESSION #127] Farm-level PDF report download button on dashboard** — Added "Descargar Reporte PDF" button to farm dashboard next to CSV export, triggers POST /api/farms/{id}/report and downloads PDF via blob URL (6 new tests, 857 total)
- **[SESSION #126] Regional recommendations card on field detail page** — Added Jalisco-specific context card to field detail showing climate zone, soil type, growing season, key crops, and field-filtered treatment recommendations with urgency badges (8 new tests, 851 total)
- **[SESSION #125] Data completeness widget on field detail page** — Added per-sensor progress indicator (soil/NDVI/thermal/treatments/weather) with color-coded score badge to field detail page, showing data collection gaps for FODECIJAL data readiness guidance (8 new tests, 843 total)
- **[SESSION #124] Economic impact card on farm dashboard** — Added MXN savings breakdown card (water, fertilizer, yield, total annual) to farm dashboard, shown when a farm is selected, with responsive grid layout and monospace currency formatting (8 new tests, 835 total)
- **[SESSION #123] Multi-farm portfolio PDF report** — Added POST /api/reports/portfolio generating executive summary PDF with per-farm health scores, treatment counts, carbon sequestration aggregate, and economic impact across all farms (10 new tests, 827 total)
- **[SESSION #122] Guided tour for FODECIJAL reviewers** — Added tooltip-based guided tour that walks reviewers through dashboard, field detail, intel, and knowledge pages with cross-page sessionStorage state, overlay highlights, and step navigation (16 new tests, 817 total)
- **[SESSION #120] Multi-year seasonal comparison** — Added year selector to field detail seasonal comparison section, backend returns available_years and filters by year, enabling longitudinal regenerative impact tracking across multiple growing seasons (4 new tests, 801 total)
- **[SESSION #119] Demo data time-series enrichment** — Extended demo seeder from 3-month/6-point snapshots to 6-month rich time-series: weekly NDVI/health (26/field), bi-weekly thermal (13/field), monthly soil (6/field), every-other-day weather (91/farm), 4 organic treatments per field with clear before/after regenerative improvement arc and Jalisco seasonal modulation (3 new tests, 797 total)
- **[SESSION #118] Region-aware recommendation context** — Added GET /api/farms/{id}/recommendations with Jalisco/Ontario region profiles injecting climate zone, soil type, growing season, and CAD cost estimates into treatment recommendations (15 new tests, 794 total)
- **[SESSION #104] NDVI/thermal/health drill-down on field detail page** — Added clickable historical records with expandable detail for all three sensor types, showing pixel data, zone breakdowns, and component scores (0 new tests, 779 total)
- **[SESSION #116] Platform status/health check endpoint** — Added GET /api/status returning uptime, farm/field counts, and latest data timestamps per sensor type (soil/NDVI/thermal/weather) for FODECIJAL demo monitoring (7 new tests, 779 total)
- **[SESSION #115] End-to-end farmer journey integration test** — Two tests walking the full Cerebro pipeline (farm → field → soil → NDVI → thermal → microbiome → health score → treatments → applied → effectiveness) proving integrated system operation for FODECIJAL TRL 4→5 (2 new tests, 772 total)
- **[SESSION #114] Data completeness scoring per farm** — Added GET /api/farms/{id}/data-completeness endpoint with per-field breakdown (soil/NDVI/thermal/treatments/weather) and farm aggregate 0-100% score (7 new tests, 770 total)
- **[SESSION #112] Soil history timeline on field detail page** — Added Historial de Suelo with chronological soil analyses, expandable detail per sample showing full nutrients, and color-coded pH badges (13 new tests, 759 total)
- **[SESSION #111] Farm CSV export button on dashboard** — Added "Exportar Datos" button to farm dashboard that downloads all field metrics as CSV via existing export endpoint (0 new tests — tests already existed, 740 total)
- **[SESSION #110] Sensor fusion quality widget on field detail page** — Added Validacion Multi-Sensor section with confidence bar, 4 sensor badges, and contradiction cards showing sensor disagreements (7 new tests, 740 total)
- **[SESSION #109] DEEP BRAIN+META: Agent harness upgrades** — Added ERR early-step recovery law, PALADIN failure taxonomy expansion (partial execution + re-entrant failures), GCC milestone checkpointing, RegenCrops competitor intel, backlog replenished to 8 tasks
- **[SESSION #108] Anomaly detection widget on field detail page** — Added anomaly detection section with health drop and NDVI anomaly cards showing severity badges, score changes, and Spanish-language recommendations (6 new tests, 733 total)
- **[SESSION #107] Seasonal TEK calendar on farm dashboard** — Added Calendario Agricola TEK widget with season badge (Temporal/Secas), alerts grouped by type (preparacion/siembra/cosecha/mantenimiento), color-coded dots, and legend (6 new tests, 727 total)
- **[SESSION #106] Disease encyclopedia + identify form on knowledge page** — Added Enfermedades section with searchable disease cards (severity badge, symptoms, organic treatments) and symptom-matching identification form to the knowledge page (9 new tests, 721 total)
- **[SESSION #104] Flight log history on field detail page** — Added Historial de Vuelos section with flight stats summary (total flights, hours, coverage, drone breakdown) and chronological flight log entries with drone type, mission type, duration, altitude, coverage, and status badge (13 new tests, 712 total)
- **[SESSION #103] Treatment history timeline on field detail page** — Added chronological timeline of applied treatments with date, urgency badge, organic badge, and farmer notes (12 new tests, 699 total)
- **[SESSION #102] Soil analysis panel enhancement** — Enhanced soil panel with nutrient color coding (N, P, K, organic matter thresholds) and recommendations display (11 new tests, 687 total)
- **[SESSION #101] Farmer feedback UI on field detail page** — Added Retroalimentacion section with submission form (treatment dropdown, rating 1-5, worked checkbox, notes) and feedback history list with star ratings and dates (11 new tests, 676 total)
- **[SESSION #99] Growth stage tracker on field detail page** — Added phenology progress bar with 5-stage timeline, days since planting, water multiplier, and nutrient focus (10 new tests, 665 total)
- **[SESSION #98] Ancestral knowledge reference page** — Added /conocimiento page with searchable cards for ancestral methods, crop types, and natural fertilizers from existing knowledge base APIs (13 new tests, 655 total)
- **[SESSION #97] Microbiome health panel on field detail page** — Added soil microbiome card showing classification badge, respiration rate, microbial biomass carbon, fungi:bacteria ratio, and sample history (10 new tests, 642 total)
- **[SESSION #96] Alert configuration UI on farm dashboard** — Added gear icon + threshold form (health/NDVI/temp) to notification panel with load/save via alert-config API (8 new tests, 632 total)
- **[SESSION #95] Intervention scores panel on field detail page** — Added ranked treatment cards with priority scores, success probability, expected health delta, and cost/ha to field detail page (9 new tests, 624 total)
- **[SESSION #94] Disease risk identification panel on field detail page** — Expanded disease section to show individual risk items with tipo, urgencia badges, organic labels, treatment recommendations, and weather context (9 new tests, 615 total)
- **[SESSION #93] Drone mission planning UI on field detail page** — Added Plan de Vuelo section showing flight duration, batteries, altitude, photos, coverage, and waypoint summary from mission-plan API (8 new tests, 606 total)
- **[SESSION #92] TEK validation visualization on intel page** — Added ranked method cards showing trust scores, feedback counts, and ratings for ancestral farming methods validated by farmer feedback (8 new tests, 598 total)

## 2026-03-27
- **[SESSION #76] CSV export — treatment columns** — Extended farm CSV export with treatment count and last treatment date per field (5 new tests, 501 total)
- **[SESSION #75] Regenerative practice verification endpoint** — GET /api/farms/{id}/fields/{id}/regenerative-score scores field management 0-100 across 5 components (organic treatments, ancestral methods, soil trend, microbiome, diversity) with Spanish recommendations
- **[SESSION #74] Frontend health trend sparkline** — Inline SVG sparkline on dashboard field cards showing last 5 health scores, color-coded by trend (green=improving, yellow=stable, red=declining)

## 2026-03-28
- **[SESSION #90] PDF report download button on field detail page** — "Descargar Reporte" button in campo-header triggers PDF generation and blob download with loading/error UX, 8 new tests (582→590)

## 2026-03-29
- **[SESSION #89] Farm comparison UI on intel page** — Multi-select farm picker with side-by-side comparison table (health, yield, hectares, treatments) surfacing existing backend, 7 new tests (575→582)

## 2026-03-28
- **[SESSION #87] Economic impact card on intel page** — Aggregate savings (water, fertilizer, yield) across all farms with per-farm breakdown, MXN currency bars, and 7 new tests (560→567)
- **[SESSION #82] Brain session** — Researched 11 sources, implemented 3 techniques: atomic action criteria, red-flag output detection, DRV function-level security focus
- **[SESSION #81] Frontend regenerative score card** — Score number + 5 component bars + Spanish recommendations on field detail page for FODECIJAL demo
- **[SESSION #85] Treatment effectiveness dashboard** — Ranked treatment list with composite score bars, success rate, health delta, and crop type filter on intel page
- **[SESSION #83] Frontend seasonal comparison chart** — Side-by-side temporal vs secas bars (health, NDVI, treatments) on field detail page with 7 new tests
- **[SESSION #84] API documentation auto-generation** — Added OpenAPI descriptions to all 37 routes, tag grouping with descriptions, and contact info so FODECIJAL reviewers can browse /docs interactively (7 new tests, 545 total)
- **[SESSION #80] Frontend notification panel** — "Notificaciones" panel on farm dashboard with scrollable severity-colored alerts and one-click acknowledge (6 new tests, 525 total)
- **[SESSION #79] Frontend health heatmap map** — SVG "Mapa de Salud" on farm dashboard with colored field dots (green/yellow/red by score), click-to-detail navigation, legend (5 new tests, 519 total)
- **[SESSION #78] Frontend Cerebro intelligence summary card** — "Resumen Cerebro" card on field detail page showing health score + trend, NDVI badge, soil pH/organic matter, weather, growth stage, disease risk, treatment count (7 new tests, 514 total)
- **[SESSION #77] Notification history endpoint** — AlertLog ORM + GET/POST notifications with severity filter and acknowledge workflow (6 new tests, 507 total)
- **[SESSION #72] Frontend action timeline widget** — Added "Acciones de la Semana" section to field detail page showing prioritized weekly actions with priority badges, weather notes, and treatment metadata
- **[SESSION #71] Seasonal comparison endpoint** — GET /api/farms/{id}/fields/{id}/seasonal-comparison returns temporal vs secas side-by-side metrics (avg health, avg NDVI, treatment count) for FODECIJAL narrative
- **[SESSION #70] Demo data seeder script** — idempotent script creates 3 Jalisco farms with 8 fields and 3 months of historical improvement data for FODECIJAL demos
- **[SESSION #68] Weather-integrated action timeline** — GET /api/farms/{id}/fields/{id}/action-timeline combines seasonal TEK calendar + growth stage + weather forecast + pending treatments into a unified prioritized 7-day action list
- **[SESSION #67] Batch field health assessment** — POST /api/intel/batch-health returns health score + trend for multiple fields in one call, with null entries for invalid/missing IDs
- **[SESSION #66] Alert configuration API** — POST/GET/PUT /api/farms/{id}/alert-config with custom thresholds (health floor, NDVI min, temp max), validation, auto-defaults, and alert check wiring
- **[SESSION #64] Treatment effectiveness report** — GET /api/intel/treatment-effectiveness-report returns aggregate treatment stats ranked by composite score (feedback success + health delta), with optional crop_type filter

## 2026-03-27
- **[SESSION #63] Historical health trend analysis** — GET /api/farms/{id}/fields/{id}/health/trend returns trend direction, rate of change, and projected next health score with 14 tests
- **[SESSION #62] Comprehensive field intelligence endpoint** — GET /api/farms/{id}/fields/{id}/intelligence returns all Cerebro data (health, NDVI, thermal, soil, microbiome, weather, growth stage, disease risk, yield, treatments, carbon, fusion) in one call with graceful degradation
- **[SESSION #61] Field health heatmap API** — GET /api/farms/{id}/heatmap returns all fields with centroid lat/lon + latest health score/trend for color-coded map rendering
- **[SESSION #60] Farm comparison dashboard API** — GET /api/intel/compare returns side-by-side health scores, yield predictions, and treatment counts across selected farms for FODECIJAL demo
- **[SESSION #58] Treatment timing optimizer** — Pure function that recommends optimal day and time to apply treatments based on 3-day weather forecast, exposed via POST /api/intel/treatment-timing
- **[SESSION #57] Multi-sensor fusion validation** — Cross-checks NDVI + thermal + soil + weather for contradictions, computes confidence scores, returns Spanish assessments via POST /api/analysis/fusion

## 2026-03-26
- **[SESSION #10] Farm dashboard frontend** — Built working farm dashboard with API-wired farm cards, color-coded health badges, and field drill-down replacing the landing page
- **[SESSION #11] Dashboard API** — Added GET /api/farms/{id}/dashboard that aggregates fields with latest health, NDVI, soil, weather in a single call
- **[SESSION #12] Thermal stress detection** — Pure function from thermal drone arrays to stress map with irrigation deficit flag, REST API, 5 new tests (114 total)
- **[SESSION #13] Natural fertilizer knowledge base** — 10 organic methods (compost, bocashi, biochar, etc.) queryable by crop type via GET /api/knowledge/fertilizers, seed data auto-loaded on startup (118 total)
- **[SESSION #15] Crop rotation planner** — 3-season rotation plan API based on last crop, Jalisco seasons, and soil health with legume/cover crop logic and 4 new tests (122 total)
- **[SESSION #16] Irrigation optimization** — 7-day water schedule from weather + soil + thermal with soil texture multipliers, rainfall offset, drought urgency, and 4 new tests (126 total)
- **[SESSION #17] Role-based access control** — JWT auth with admin/researcher/farmer roles, protected farm endpoints, all existing tests updated (131 total)

## 2026-03-27
- **[SESSION #19] Intelligence dashboard API** — Cross-farm analytics with 4 endpoints (summary, soil trends, treatment effectiveness, anomalies) for admin/researcher roles, auth test fix, 6 new tests (137 total)
- **[SESSION #20] Intelligence dashboard frontend** — Dark-theme /intel page with anomaly cards, soil trend chart (Chart.js), treatment effectiveness, farm map placeholder, role-based admin/researcher UI, 5 new tests (142 total)
- **[SESSION #21] API response standardization** — Error envelope for all 4xx/5xx, generic 500 handler, paginated GET /api/farms, 6 new tests (148 total)
- **[SESSION #22] Soil microbiome indicators** — POST/GET microbiome records with auto-classification (healthy/moderate/degraded), health score integration (15% weight), degraded microbiome triggers compost tea + cover crop recommendations, 10 new tests (158 total)
- **[SESSION #24] Ancestral farming methods knowledge base** — 8 traditional Mexican/LATAM practices (milpa, chinampa, terrazas, etc.) queryable by region and practice type via GET /api/knowledge/ancestral, 4 new tests (162 total)
- **[SESSION #25] Crop type database** — 11 Jalisco crops with growing seasons, companions, and region filtering via GET /api/knowledge/crops, 4 new tests (170 total)
- **[SESSION #26] Health score history + trend API** — GET /health/history returns chronological scores with linear regression trend (improving/declining/stable/insufficient_data), 10 new tests (180 total)
- **[SESSION #28] Farm report PDF export** — POST /api/farms/{id}/report generates Spanish-language PDF with farm info, field health scores, and organic treatment recommendations for FIRA loan applications, 5 new tests (185 total)
- **[SESSION #29] SMS alert service** — Alert ORM model, Spanish SMS formatting, 24h deduplication, POST /check scans fields for low health, GET /alerts returns history, 7 new tests (192 total)
- **[SESSION #30] Field boundary mapping** — GPS polygon storage with Shoelace area calculation in hectares, Pydantic validation (min 3 points), auto-compute on create/update, 6 new tests (198 total)
- **[SESSION #31] Drone flight logging API** — POST/GET flights per field with stats endpoint (total hours, drone breakdown), NDVI linkage via FK, 5 new tests (203 total)
- **[SESSION #33] Thermal stress integration into health scoring** — Thermal data (stress_pct, temp_mean, irrigation_deficit) now contributes ~15% weight to composite health score, 4 new tests (207 total)
- **[SESSION #34] Yield prediction model** — Pure service with Jalisco SIAP baseline yields for 11 crops, health-scaled prediction with ±20% ranges, REST API at GET /fields/{id}/yield, 6 new tests (213 total)
- **[SESSION #35] Treatment history tracking** — Log when treatments were applied, measure effectiveness via before/after health score delta, chronological treatment timeline, 4 new tests (217 total)
- **[SESSION #36] Seasonal performance comparison** — GET /api/farms/{id}/fields/{id}/seasonal groups health scores by Jalisco season (temporal/secas) with year filtering and insufficient data detection, 4 new tests (221 total)
- **[SESSION #38] Bulk soil CSV import** — POST /import-csv endpoint with Pydantic validation, row-level errors, duplicate date detection, and pure CSV parser in services/pipeline/ingest.py, 6 new tests (227 total)
- **[SESSION #39] Disease/pest risk from NDVI anomalies** — Pure decision tree classifies disease vs pest vs nutrient deficiency from NDVI+thermal patterns, GET /disease-risk endpoint, 8 new tests (239 total)
- **[SESSION #40] Field detail frontend** — Full Cerebro intelligence drill-down page at /campo with NDVI, thermal, soil, disease, irrigation, yield, treatments, rotation, and health history chart, 5 new tests (244 total)
- **[SESSION #41] Dashboard weather widget** — Current conditions (temp, humidity, wind) + 3-day forecast cards shown when selecting a farm, Spanish labels, mobile responsive, 3 new tests (247 total)
- **[SESSION #42] Drone mission planning** — Boustrophedon waypoint generation from field boundary polygons with altitude/speed/battery estimates per drone type, GET /mission-plan endpoint, 8 new tests (255 total)
- **[SESSION #44] Irrigation SMS alerts** — POST /alerts/check-irrigation scans fields for thermal/weather stress, creates farmer-friendly Spanish SMS alerts with field name and liters/ha when urgency is alta, 24h deduplication, 6 new tests (261 total)
- **[SESSION #45] Anomaly detection alerts** — POST /check-anomalies scans fields for health score drops >15pts and NDVI drops >20% below historical avg, creates Spanish SMS alerts with action recommendations, 24h dedup, 7 new tests (268 total)
- **[SESSION #46] Soil carbon tracking (MRV-lite)** — Pure SOC estimation from organic matter data (Van Bemmelen factor), carbon sequestration trend detection from 3+ soil records, Spanish-language carbon reports with regenerative recommendations, GET /fields/{id}/carbon endpoint, 16 new tests (284 total)
- **[SESSION #47] TEK-enhanced treatment recommendations** — Treatment recommendations now include matching ancestral methods with scientific validation, crop-filtered matching by problem type (soil_management, intercropping, water_management), 8 new tests (292 total)
- **[SESSION #48] Farmer feedback loop** — POST /feedback for treatment ratings (1-5) with alternative method suggestions, GET /intel/tek-validation aggregates feedback by ancestral method with trust scoring, 7 new tests (299 total)

## 2026-03-27
- **[SESSION #50] Weather-aware treatment recommendations** — Treatments now include timing advice based on 3-day forecast (delay sprays before rain, apply amendments pre-rain, drought resilience, extreme heat protection), 8 new tests (307 total)
- **[SESSION #51] Seasonal TEK calendar alerts** — Jalisco phenology calendar with ancestral planting windows for 11 crops + milpa system, GET /api/farms/{id}/seasonal-alerts endpoint, 12 new tests (319 total)
- **[SESSION #52] Crop growth stage tracking** — Pure phenology service with 5 growth stages for 11 crops, stage-aware irrigation multipliers (1.3x flowering, 0.5x harvest), stage guidance in recommendations, GET /growth-stage endpoint, 17 new tests (336 total)
- **[SESSION #53] Predictive intervention scoring** — Pure scoring engine ranks treatments by expected health delta, feedback-backed success probability, and cost efficiency (MXN/ha). GET /intervention-scores endpoint. 9 new tests (345 total)
- **[SESSION #54] DEEP BRAIN+META** — Implemented 3 context management techniques (sawtooth compression, goal-hint reading, verification completeness scoring) from 12 new research sources. Updated NORTH_STAR metrics (345 tests, 67 endpoints). All reliability dimensions PASS.
- **[SESSION #55] Rainfall tracking in weather records** — Added rainfall_mm to WeatherRecord ORM + Pydantic schemas, weather client captures OpenWeather rain data, irrigation and alerts use real rainfall instead of hardcoded 0.0, 5 new tests (350 total)
- **[SESSION #56] Disease-weather risk assessment** — Pure function assess_disease_weather_risk() detects fungal risk from humidity >80% + rainfall + warm temps, API endpoint now includes weather context, 8 new tests (358 total)
- **[SESSION #88] Carbon sequestration dashboard on intel page** — Aggregate carbon card showing total CO2e, SOC avg, per-field breakdown with trend/classification, 8 new tests (575 total)

- **[SESSION #274] Water use efficiency report (#129)** — GET /api/farms/{id}/fields/{id}/water-efficiency computes water_stress_index (0-1), optimal irrigation mm, and liters wasted per day from thermal + weather data. 9 tests, 2655 total.
- **[SESSION #276] Agronomist tips knowledge base (#130)** — GET /api/knowledge/agronomist-tips?crop=&problem= returns 16 Jalisco-specific tips (maiz/agave/frijol/chile) covering drought/disease/nutrient/water-stress. 7 tests, 2662 total.
- **[SESSION #285] Field stress report (#139)** — GET /api/farms/{id}/fields/{id}/stress-report combines health + NDVI + thermal + soil into composite stress_score (0-100) with stress_level and contributing_factors. 6 tests, 2726 total.

- **[SESSION #289] Farmer daily briefing (#142)** — GET /api/farms/{id}/daily-briefing composes field priority + weather + upcoming treatments into a voice-friendly Spanish daily action summary. 8 tests, 2749 total.
- **[SESSION #295] Regen score trajectory ghost recovery (#150)** — GET /api/farms/{id}/regen-trajectory monthly organic_pct + health → regen_score, trend improving/stable/declining over 12 months. 10 tests, 2784 total.
- **[SESSION #295] Farm health progress report (#148)** — GET /api/farms/{id}/progress-report?start_date=&end_date= splits period at midpoint, computes health/NDVI/soil_pH delta per field with improved flag and farms_improved_pct. FODECIJAL before/after longitudinal evidence. 12 tests, 2796 total.
- **[SESSION #296] Soil carbon baseline + projection ghost recovery (#145)** — POST /carbon-baseline stores SOC lab measurement; GET /carbon-projection computes 5-yr CO2e using 3.67 CO2:C ratio + regen seq rate. Confidence tiers by lab method. 13 tests, 2809 total.
- **[SESSION #296] Soil carbon baseline + projection (#145)** — POST records SOC lab measurement, GET projects 5-year CO2e sequestration using 3.67 CO2:C ratio + 0.5 t C/ha/yr. Confidence tier from lab method. 13 tests.
- **[SESSION #297] Cooperative portfolio health ghost recovery (#144)** — GET /api/cooperatives/{id}/portfolio-health aggregates health score, CO2e, economic impact across all member farms for FODECIJAL ecosystem-scale demo. 10 tests, 2819 total.
- **[SESSION #297] Cooperative portfolio health (#144)** — GET /api/cooperatives/{id}/portfolio-health aggregates health, CO2e, and economic impact across all member farms. 10 tests.
- **[SESSION #297] Field intervention timeline (#147)** — GET /api/farms/{id}/fields/{id}/timeline returns all events (health, NDVI, treatment, alert) sorted chronologically with date filtering. 11 tests.
- **[SESSION #298] Field intervention timeline (#147)** — GET /api/farms/{id}/fields/{id}/timeline — all 4 event types (health, NDVI, treatment, alert) sorted ASC, optional date filter, Spanish summaries. FODECIJAL audit trail. 11 tests, 2830 total.
- **[SESSION #303] Crop resilience score (#156)** — GET /api/farms/{farm_id}/fields/{field_id}/resilience-score combines health (40%) + soil pH (20%) + water stress inverse (20%) + disease risk inverse (20%) into single 0-100 FODECIJAL field stress metric. 10 tests, 2875 total.
- **[SESSION #305] Seasonal performance benchmark (#157)** — GET /api/farms/{farm_id}/seasonal-benchmark compares avg health across Jalisco temporal/secas seasons per field, overall_trend improving/stable/declining. 7 tests, 2882 total.
- **[SESSION #327] Cooperative disease outbreak risk (#184)** — GET /api/cooperatives/{coop_id}/outbreak-risk composes compute_disease_risk_assessment per field across member farms, aggregates total_high/medium/low counts + top_risk_crop + affected_farms_count + overall_risk_level. FODECIJAL ecosystem monitoring. 9 tests, 3137 total.
- **[SESSION #329] Organic treatment success rate by crop type (#189)** — GET /api/knowledge/treatment-success-rates?crop_type= aggregates TreatmentRecord + 30-day HealthScore followup per (crop_type, problema). success_rate_pct = % strictly positive deltas, avg_health_delta, treatment_count. Sorted DESC. FODECIJAL evidence base. 9 tests, 3146 total.
- **[SESSION #330] Annual farm performance summary (#188)** — GET /api/farms/{farm_id}/annual-report?year= per-field avg/min/max health + ndvi_trend + soil_ph_delta + treatments_applied + regen_score; farm-level best_field + most_improved_field + total_co2e + treatments_total. FODECIJAL longitudinal evidence. 15 tests, 3161 total.
- **[SESSION #347] #198 Field crop calendar event log** — GET /api/farms/{farm_id}/fields/{field_id}/calendar composes health+treatment+observation+TEK into 12-month timeline. Orphan adoption, commit fe07968.
