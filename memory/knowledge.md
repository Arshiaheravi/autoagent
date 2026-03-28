# Knowledge Base

## Consolidated Rules — Failure Prevention

RULE: [2026-03-28] Before writing frontend code that renders API response data, READ the actual Pydantic response model or curl the endpoint — never guess property names from memory. One grep saves a full debug cycle. (Source: session #129 rotation.seasons→rotation.plan bug)

RULE: [2026-03-28] Before starting a backlog task, check if the widget is already implemented (grep for key IDs/function names in frontend files). Task #28 was fully done — 2 minutes of grep saved a wasted session. (Source: session #126)

RULE: [2026-03-28] When creating ORM test fixtures, grep db/models.py for nullable=False columns BEFORE writing tests. Iterating through IntegrityError failures one-by-one wastes 3+ tool calls. (Source: sessions #114, #44)

RULE: [2026-03-27] In test fixtures that create data via API calls, ALWAYS assert the POST status code — with `raise_server_exceptions=False`, validation errors are silently swallowed and downstream GETs return empty lists. (Source: session #40)

RULE: [2026-03-27] When renaming an ORM column, grep the entire codebase for the old column name before committing — silent references in other test files break at runtime. (Source: session #30)

RULE: [2026-03-28] When adding a new tagged route, check test_openapi_docs.py for tag description enforcement — add the tag to app.py's openapi_tags at the same time. (Source: session #116)

## Consolidated Rules — Architecture Patterns

RULE: [2026-03-29] When resuming a crashed session: (1) read all untracked/modified files FIRST to assess what's done, (2) if all code is written, run tests immediately → audit → commit. Never re-implement. (Consolidated from sessions #108, #110, #132)

RULE: [2026-03-28] Farm dashboard widgets: hidden div in index.html, `loadX(farmId)` in selectFarm Promise.all, hide in closeFarmDetail, fetchJSON with null check. Field detail widgets: HTML section with id, fetchJSON in field page Promise.all, renderX with null guard + placeholder. (Consolidated from sessions #78, #107, #128)

RULE: [2026-03-28] For frontend download buttons (PDF/CSV): use fetch + blob + createObjectURL pattern (not window.location). Disable button during generation, show "Generando..." label. (Source: sessions #90, #140)

RULE: [2026-03-27] **FastAPI route ordering**: Place ALL named routes BEFORE dynamic path parameter routes — otherwise FastAPI matches the string as a path parameter. (Consolidated from sessions #26, #31, #35)

RULE: [2026-03-27] When adding a field-level endpoint to a cross-farm router, create a separate router with its own prefix to avoid path conflicts — register both in app.py. (Source: sessions #36, #39)

RULE: [2026-03-28] cultivOS error envelope format is `{"error": {"code": "...", "message": "..."}}` not `{"detail": "..."}` — all test assertions must use `resp.json()["error"]["message"]`. (Source: session #42)

RULE: [2026-03-26] cultivOS conftest.py uses `lambda: db` for dependency override (not a generator). Follow this pattern for all new route tests. (Source: session #0)

RULE: [2026-03-26] For nested resources, extract `_get_field()` helper (validates both parents). For farm-level resources, use `_get_farm()` helper. (Consolidated from sessions #2, #6)

RULE: [2026-03-29] When testing role-based access control (403), the test must create its own app with AUTH_ENABLED=true and cache_clear settings — default test conftest has auth disabled. (Source: sessions #19, #135)

RULE: [2026-03-27] When adding a new input source to health scoring, redistribute weights proportionally — sum must stay 1.0. Verify existing tests still pass. (Source: session #22)

RULE: [2026-03-28] When extending a pure function with additional input signals, compose by calling the base function first and appending — don't fork or duplicate base logic. (Source: session #56)

RULE: [2026-03-28] When extending an existing service with a richer analysis function, keep the original function intact and add a new one — existing callers shouldn't break. (Source: session #63)

RULE: [2026-03-28] For aggregate endpoints combining two data sources, query the primary entity first, collect IDs, then batch-fetch related records using `.in_()`. (Source: session #65)

RULE: [2026-03-28] For per-entity config tables (alert thresholds), use get_or_create pattern: GET auto-creates with defaults, POST replaces, PUT partial-updates. Unique constraint on FK. (Source: session #66)

RULE: [2026-03-28] Batch endpoints should return null entries for invalid/missing IDs instead of 404. (Source: session #67)

RULE: [2026-03-28] For idempotent seed scripts, use a marker string ("[DEMO]") in a searchable field — simpler than checking record counts. (Source: session #69)

## Consolidated Rules — Domain Knowledge

RULE: [2026-03-26] Jalisco agricultural seasons: temporal (Jun-Oct, rainy, main growing), secas (Nov-May, dry), transicion (transition). Secas spans year boundaries — Jan-May dates use year-1 for start_year. (Source: sessions #15, #36)

RULE: [2026-03-29] CO2e from SOC: use factor 3.67 (CO2/C molecular weight ratio). Formula: total_co2e = soc_tonnes_per_ha * hectares * 3.67. Keep in aggregate service. (Source: session #88)

RULE: [2026-03-27] For anomaly detection in time series, sort ascending and iterate consecutive pairs. Threshold: >15 for health scores, >20% for NDVI relative drops. (Source: session #45)

RULE: [2026-03-27] For NDVI-anomaly risk assessment: high std = patchy = pest; low std + no thermal = nutrient deficiency; low NDVI + high thermal = disease. Interpretable without ML. (Source: session #39)

RULE: [2026-03-27] For yield prediction scaling: linear multiplier with non-zero floor (0.20 + score/100 * 0.80). ±20% uncertainty band as default. (Source: session #34)

RULE: [2026-03-27] For trend computation: use linear regression slope (robust to noise) rather than first/last comparison. Slope threshold 3.0 per observation for health scores. (Source: session #26)

RULE: [2026-03-27] For composite scoring with cost: normalize to 0-1 factor capped at max (5000 MXN/ha), use `max(1.0 - cost/cap, 0.1)` floor. (Source: session #53)

RULE: [2026-03-27] For weather-dependent optimizers: classify forecast days into "good" vs "avoid" first, then pick best among good. Degraded strategy if no good days. (Source: session #58)

RULE: [2026-03-27] Cross-sensor validation: classify each sensor independently (healthy/moderate/stressed), then check contradiction rules between category pairs. (Source: session #57)

RULE: [2026-03-27] For calendar/phenology with year-wrapping month ranges: use `start <= month or month <= end` when `start > end`. Keep as static list of dicts. (Source: session #51)

RULE: [2026-03-27] Phenology growth stages: define per-crop as cumulative day thresholds in static dict. Co-locate water/nutrient multipliers with stage definitions. (Source: session #52)

RULE: [2026-03-27] For matching reference data to recommendations: filter by problem_type first, then crop compatibility (intersection). Keep matching logic pure. (Source: session #47)

RULE: [2026-03-26] Use `np.errstate(divide="ignore", invalid="ignore")` with `np.where` — NumPy evaluates both branches. (Source: session #3)

RULE: [2026-03-26] For multi-source composition: compute raw score first → determine trend → fold trend back into weighted score. Fetch latest ORM records and build typed input dicts. (Source: session #5)

RULE: [2026-03-26] For recommendation engines: check threshold for "no action needed" early return → accumulate from individual checks → catch-all fallback. (Source: session #7)

RULE: [2026-03-27] GPS polygon area: project lon/lat to local meters using cos(avg_latitude) for longitude. At ~20N Jalisco: 1deg lon ≈ 104.5 km, 1deg lat ≈ 110.6 km. (Source: session #30)

## Consolidated Rules — Testing & Quality

RULE: [2026-03-27] For multi-component scoring tests, fixtures must have enough variety to max the diversity score — fix is usually in test data, not scoring logic. (Source: session #75)

RULE: [2026-03-27] For effectiveness/before-after comparison: find closest score BEFORE (<=) and AFTER (>) event date. Threshold ±5 points for effective/neutral/ineffective. (Source: session #35)

RULE: [2026-03-26] For frontend tests: write API-shape tests (page loads, JSON structure, Spanish labels) rather than testing JS rendering. Use textContent-based esc() for innerHTML escaping. (Source: session #10)

RULE: [2026-03-27] For aggregation endpoints that join two tables, use explicit `.join()` with FK relationship — SQLAlchemy returns tuples that must be destructured. (Source: session #48)

## Consolidated Rules — Agent/Meta

RULE: [2026-03-28] When pruning knowledge.md: strip ACCOMPLISHED/FAILED lines first (~45% token reduction), then delete hyper-specific frontend rules frozen in code. Keep: domain formulas, composition patterns, failure recovery, SKILLs, competitor intel. (Source: session #105)

RULE: [2026-03-26] Subagents via Agent tool do NOT have WebSearch/WebFetch — do web research in main thread. (Source: session #9)

RULE: [2026-03-26] The autoagent branch is `V2` (not master). Verify with `git branch --show-current` before pushing. (Source: session #9)

RULE: [2026-03-26] NORTH_STAR.md metrics must be updated after every session that moves a metric. (Source: session #14)

RULE: [2026-03-27] When backlog drops below 5 autonomous tasks, replenish immediately. (Source: session #23)

RULE: [2026-03-27] Post-task logging runs last when context is fullest. Prioritize the RULE line in knowledge.md over full activity log entry. (Source: session #23)

RULE: [2026-03-28] Anthropic skill file limit: 500 lines (hard limit), aim for <150 (quality target). (Source: session #100)

RULE: [2026-03-28] One self-critique cycle captures ~90% of repair value. Don't re-critique after Step 0. (Source: session #125, arxiv 2512.21354)

RULE: [2026-03-28] Simple observation masking (M=10 window) matches LLM summarization for context management at 52.7% lower cost. Don't invest in LLM-based summarization. (Source: session #125, arxiv 2508.21433)

RULE: [2026-03-27] FODECIJAL 2026 requires TRL 4→5/6 maturity and IP/copyright registration. Seb action item: check PROPIN for IP costs. (Source: session #37)

## SKILL Library

SKILL: add-knowledge-base — ORM model + seeds.py + Pydantic schema + API route + autouse fixture. Python-level case-insensitive matching for text filters, list comprehension for JSON columns.
  WHEN: new reference data set with seed records needed
  DONE: GET endpoint returns seeded data, filter params work, 4+ tests pass

SKILL: add-computed-endpoint — pure function + Pydantic schema + API route, no ORM. Use default fallback values for graceful degradation.
  WHEN: new read-only computed/intelligence endpoint needed
  DONE: pure function returns typed dict, API returns Pydantic model, test with all inputs AND each input missing

SKILL: add-auth-rbac — User model + auth.py (hash/verify/JWT/dependencies) + auth routes + require_role dependency factory + admin_headers test fixture

SKILL: brain-research — parallel web searches (5+), fetch most actionable results, extract concrete rules, implement in PROMPT.md/skills, log all sources

SKILL: add-analytics-endpoint — analytics service with DB queries + Pydantic response + API route with require_role("admin", "researcher"), no ORM persistence

SKILL: add-frontend-page — separate HTML + JS files, route in app.py before StaticFiles mount, body class for theme scoping, tests check HTML containers + key text

SKILL: add-error-envelope — exception handlers on app for HTTPException + generic 500, pagination via limit/offset query params with defaults

SKILL: add-classified-record — ORM model with classification column + Pydantic schema with classify function + API route that classifies on create

SKILL: add-history-trend-endpoint — pure trend function (linear regression) + HistoryOut schema + computed trend + API route ordered before dynamic path params

SKILL: add-pdf-report — pure service (data dicts in, bytes out) + API route returning Response(media_type="application/pdf") + pageCompression=0 for testability

SKILL: add-geo-utility — pure function in utils/geo.py (coordinates in, hectares out) + Pydantic field_validator + auto-compute in API route
  WHEN: new spatial/geometric computation needed
  DONE: unit test with known GPS coordinates passes within tolerance

SKILL: add-nested-crud-with-stats — Pydantic schemas + nested API router with /stats before list route + _get_field helper + Counter
  WHEN: new resource needing CRUD + aggregated stats under parent entity
  DONE: POST creates, GET lists, /stats aggregates, 404 on missing parent

SKILL: add-csv-import — pure parser (bytes in, records+errors out) + async route with UploadFile + duplicate detection + row-level error reporting
  WHEN: bulk data import from CSV file needed
  DONE: valid CSV creates records, invalid rows return row-level errors, duplicates skipped

SKILL: add-mission-plan — pure function (boundary coords in, MissionPlan TypedDict out) + Pydantic schema + drone specs lookup
  WHEN: new drone flight planning feature
  DONE: pure function returns typed dict with waypoints, tests verify coverage + edge cases

### Session #156 Reflexion — 2026-03-28
ACCOMPLISHED: Seasonal risk alerts card on field detail page — TEK calendar with season badge, type-coded alert cards, empty state.
RULE: [2026-03-28] When adding a farm-level widget to the field detail page, fetch using `/farms/${farmId}/...` (not `${base}/...`) — the endpoint is farm-scoped, not field-scoped. Also: before starting any backlog widget task, grep for the widget ID/function name in frontend files — multiple tasks (#67, #68, #69, #70) were already implemented. (Source: session #156)

### Session #155 Reflexion — 2026-03-28
ACCOMPLISHED: NDVI history chart on field detail page — dual-axis Chart.js visualization with NDVI mean + stress percentage trends.
RULE: [2026-03-28] For Chart.js dual-axis charts in field detail: use yAxisID 'y' (left, data range) and 'y1' (right, percentage), set grid.drawOnChartArea=false on y1 to avoid visual clutter. Sort data chronologically before charting since API returns newest-first. (Source: session #155)

### Session #154 Reflexion — 2026-03-28
ACCOMPLISHED: Portfolio PDF download button on dashboard — fetch+blob download for multi-farm report.
RULE: [2026-03-28] For dashboard-level download buttons (not scoped to a selected entity), no guard variable needed — the endpoint operates on all data. Only farm-specific buttons need `selectedFarmId` guard. (Source: session #154)

### Session #152 Reflexion — 2026-03-28
ACCOMPLISHED: Field boundary map on field detail page — Leaflet polygon from boundary_coordinates with green fill, auto-fit bounds, null handling placeholder.
RULE: [2026-03-28] For Leaflet maps with GeoJSON-order coordinates ([lon, lat]), always swap to [lat, lng] when creating L.polygon/L.marker — Leaflet uses geographic order. (Source: session #152)

### Session #150 Reflexion — 2026-03-28
ACCOMPLISHED: Notification history page at /notificaciones — cross-farm notification list with severity/type/status filters, acknowledge buttons, summary stats strip.
RULE: [2026-03-28] When recovering a crashed session with untracked files, read them all first, assess completeness, then only implement missing pieces (route registration, nav links, styles). Previous sessions often write core code but miss wiring. (Source: session #150)

### Session #149 Reflexion — 2026-03-28
ACCOMPLISHED: Enhanced Cerebro card with top risk, next action, yield estimate, sensor confidence — 4 new data dimensions in the summary card
RULE: [2026-03-28] When enhancing an existing render function, add new content as a separate section below the existing layout rather than interleaving — keeps existing layout stable and makes the diff reviewable. (Source: session #149)

## Competitor Intelligence — 2026-03-27

**Kilimo** (Argentina, operates in Mexico): AI irrigation via satellite + weather + soil. 2,000+ farmers, 7 LATAM countries. 72B liters water saved.
**Agrosmart** (Brazil): 100,000+ farmers. 60% water reduction, 20% energy savings. Sensor-heavy.
**xFarm Technologies** (Europe→LATAM): €36M Series C. Traceability, regenerative, MRV.
**Ruuts** (LATAM): Regenerative MRV. Holistic management, thousands of farmers.
**Madre Tierra** (Michoacán): 150 strawberry + 600 farmers. 50% carbon reduction, 19.1 ton/ha yield increase.
**RegenCrops** (India): AI pest/disease + regenerative. 33% soil carbon increase, 95% water savings. Mobile-first. Closest competitor but India-focused, no ancestral knowledge, no drones.

**cultivOS differentiation**: Ancestral knowledge (unique), drone-first (vs satellite), organic-only, Jalisco-specific. Gap: SMS irrigation alerts (validated by Kilimo).

**Precision ag criticism**: InsideClimateNews (Feb 2026) — conventional precision ag hasn't proven environmental benefits. cultivOS counter: regenerative-first, ancestral-driven, small-farm-focused. Strong FODECIJAL differentiator.

**Mexico water data**: Bayer 2026 — 25,820 hectares, 18.7M m³ water saved across 15 states. CONAGUA: 115/653 aquifers overexploited. cultivOS: thermal + irrigation addresses CONAGUA's call, accessible via WhatsApp vs Bayer's hardware-heavy approach.

**Local data imperative**: Rest of World (Mar 2026) — Western AI models fail in non-Western agriculture. cultivOS: Jalisco-specific data, ancestral knowledge, local seasonal patterns. Fundamental FODECIJAL differentiator.

**Carbon MRV**: Perennial (VT0014/Verra), EOSDA (satellite ML), Yale (AI soil sensing), Spacenus (10×10m SOC maps). cultivOS: estimate SOC from existing soil organic matter % — zero marginal cost.

## Reference Architectures

**Anthropic Knowledge Graph Cookbook** (Mar 2026): entity/relation extraction → JSON triples → knowledge graph. Could power Cerebro crop-disease-treatment-soil graph. Ref: anthropic-cookbook/capabilities/knowledge_graph

**AgriRegion** (arxiv 2512.10114): Region-aware RAG with geospatial metadata injection + region-prioritized re-ranking. cultivOS: inject region metadata (climate, soil, season) into multi-region recommendation queries.

**AgriGPT** (arxiv 2508.08632): Tri-RAG (dense + sparse + multi-hop knowledge graph). cultivOS: multi-hop reasoning across crops, soil, treatments when knowledge base grows.

### WhatsApp Reference Architecture — Farmer.Chat
**Farmer.Chat** (Digital Green): 1M+ farmers, 8M+ queries, 16 languages. RAG + LLM. Voice: Whisper → translate to English → LLM → translate back → TTS. Key: translate-process-translate-back outperforms direct multilingual generation.
**Low-literacy patterns**: Progressive onboarding (Start → Category → Crop), follow-up suggestions (+45% engagement), voice + photos + text, Flesch-Kincaid 60-80.
**Metrics**: 75% answer rate, 9s response, $0.35/farmer. 66% unanswered due to content gaps not model failure.

## Test Suite History (milestones)

| Date | Tests | Status | Note |
|------|-------|--------|------|
| 2026-03-26 | 22 | PASS | First tests (Farm CRUD) |
| 2026-03-26 | 100 | PASS | DELETE cascade + core services |
| 2026-03-26 | 131 | PASS | JWT auth added |
| 2026-03-27 | 200 | PASS | ~boundary mapping + flights |
| 2026-03-27 | 300 | PASS | ~TEK + feedback + seasonal |
| 2026-03-27 | 400 | PASS | ~heatmap + comparison + intel |
| 2026-03-28 | 500 | PASS | ~notification + dashboard frontend |
| 2026-03-28 | 600 | PASS | ~disease + drone UI + TEK viz |
| 2026-03-28 | 700 | PASS | ~flight logs + treatment timeline |
| 2026-03-28 | 779 | PASS | Platform status endpoint |
| 2026-03-28 | 801 | PASS | Multi-year seasonal comparison |
| 2026-03-28 | 843 | PASS | Data completeness widget |
| 2026-03-28 | 879 | PASS | Crop rotation widget |
| 2026-03-28 | 923 | PASS | Sensor fusion + soil entry + auth flow |
| 2026-03-28 | 972 | PASS | Farm/field creation forms + CSV export |
| 2026-03-28 | 1004 | PASS | Growth stage timeline + weather forecast |
| 2026-03-28 | 1047 | PASS | Field boundary map + demo seeder + notifications |
| 2026-03-28 | 1052 | PASS | Portfolio PDF download button |
| 2026-03-28 | 1059 | PASS | NDVI history chart |
| 2026-03-28 | 1068 | PASS | Seasonal risk alerts card |
| 2026-03-28 | 1083 | PASS | Drone flight log page |
