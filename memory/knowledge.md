# Knowledge Base

## Consolidated Rules — Failure Prevention

RULE: [2026-03-28] When enhancing existing frontend forms, check the ORM model columns with grep BEFORE writing test fixtures — Farm uses `state`/`total_hectares`, not `location`/`size_hectares`. (Source: session #161)

RULE: [2026-03-28] When writing tests for health-related endpoints, seed the actual data sources (NDVIResult, SoilAnalysis, ThermalResult) — NOT HealthScore records. The compute_batch_health and similar endpoints recompute scores from raw data, they don't read pre-computed HealthScore rows. (Source: session #160 test fix)

RULE: [2026-03-28] Before writing frontend code that renders API response data, READ the actual Pydantic response model or curl the endpoint — never guess property names from memory. One grep saves a full debug cycle. (Source: session #129)

RULE: [2026-03-28] Before starting a backlog task, check if the widget is already implemented (grep for key IDs/function names in frontend files). (Source: session #126)

RULE: [2026-03-28] When creating ORM test fixtures, grep db/models.py for nullable=False columns BEFORE writing tests. (Source: sessions #114, #44)

RULE: [2026-03-27] In test fixtures that create data via API calls, ALWAYS assert the POST status code — with `raise_server_exceptions=False`, validation errors are silently swallowed. (Source: session #40)

RULE: [2026-03-27] When renaming an ORM column, grep the entire codebase for the old column name before committing. (Source: session #30)

RULE: [2026-03-28] When adding a new tagged route, check test_openapi_docs.py for tag description enforcement — add the tag to app.py's openapi_tags at the same time. (Source: session #116)

## Consolidated Rules — Architecture Patterns

RULE: [2026-03-29] When resuming a crashed session: (1) check git diff + untracked files FIRST, (2) read existing files to assess what's done, (3) for frontend JS: grep all getElementById/querySelector targets and verify each exists in HTML, (4) if all code is written, run tests immediately → audit → commit. Never re-implement. (Consolidated from sessions #108, #110, #132, #171, #172, #176)

RULE: [2026-03-28] Farm dashboard widgets: hidden div in index.html, `loadX(farmId)` in selectFarm Promise.all, hide in closeFarmDetail, fetchJSON with null check. Field detail widgets: HTML section with id, fetchJSON in field page Promise.all, renderX with null guard + placeholder. (Consolidated)

RULE: [2026-03-28] For frontend download buttons (PDF/CSV): use fetch + blob + createObjectURL pattern (not window.location). Disable during generation, show "Generando...". (Consolidated)

RULE: [2026-03-27] **FastAPI route ordering**: Place ALL named routes BEFORE dynamic path parameter routes. (Consolidated)

RULE: [2026-03-27] When adding a field-level endpoint to a cross-farm router, create a separate router with its own prefix — register both in app.py. (Source: sessions #36, #39)

RULE: [2026-03-28] cultivOS error envelope: `{"error": {"code": "...", "message": "..."}}` not `{"detail": "..."}`. (Source: session #42)

RULE: [2026-03-26] cultivOS conftest.py uses `lambda: db` for dependency override (not a generator). (Source: session #0)

RULE: [2026-03-26] For nested resources, extract `_get_field()` helper (validates both parents). For farm-level, use `_get_farm()` helper. (Consolidated)

RULE: [2026-03-29] When testing role-based access (403), create own app with AUTH_ENABLED=true and cache_clear settings — default conftest has auth disabled. (Source: sessions #19, #135)

RULE: [2026-03-27] When adding a new input source to health scoring, redistribute weights proportionally — sum must stay 1.0. (Source: session #22)

RULE: [2026-03-28] When extending a pure function with additional input signals, compose by calling the base function first and appending. (Source: session #56)

RULE: [2026-03-28] For aggregate endpoints combining two data sources, query primary entity first, collect IDs, then batch-fetch with `.in_()`. (Source: session #65)

RULE: [2026-03-28] Batch endpoints should return null entries for invalid/missing IDs instead of 404. (Source: session #67)

RULE: [2026-03-28] For idempotent seed scripts, use a marker string ("[DEMO]") in a searchable field. (Source: session #69)

RULE: [2026-03-28] When enhancing an existing render function, add new content below the existing layout — don't interleave. (Source: session #149)

## Consolidated Rules — Domain Knowledge

RULE: [2026-03-26] Jalisco agricultural seasons: temporal (Jun-Oct, rainy), secas (Nov-May, dry), transicion. Secas spans year boundaries — Jan-May dates use year-1 for start_year. (Source: sessions #15, #36)

RULE: [2026-03-29] CO2e from SOC: factor 3.67 (CO2/C molecular weight ratio). Formula: total_co2e = soc_tonnes_per_ha * hectares * 3.67. (Source: session #88)

RULE: [2026-03-27] Anomaly detection in time series: sort ascending, iterate consecutive pairs. Threshold: >15 for health scores, >20% for NDVI. (Source: session #45)

RULE: [2026-03-27] NDVI-anomaly risk: high std = patchy = pest; low std + no thermal = nutrient deficiency; low NDVI + high thermal = disease. (Source: session #39)

RULE: [2026-03-27] Yield prediction: linear multiplier with non-zero floor (0.20 + score/100 * 0.80). ±20% uncertainty band. (Source: session #34)

RULE: [2026-03-27] Trend computation: linear regression slope (robust to noise). Slope threshold 3.0 per observation for health scores. (Source: session #26)

RULE: [2026-03-27] Composite scoring with cost: normalize to 0-1 factor capped at max (5000 MXN/ha), floor `max(1.0 - cost/cap, 0.1)`. (Source: session #53)

RULE: [2026-03-27] Weather-dependent optimizers: classify forecast days "good" vs "avoid" first, then pick best among good. (Source: session #58)

RULE: [2026-03-27] Cross-sensor validation: classify each sensor independently, then check contradiction rules between category pairs. (Source: session #57)

RULE: [2026-03-27] Calendar/phenology year-wrapping: use `start <= month or month <= end` when `start > end`. (Source: session #51)

RULE: [2026-03-27] Phenology growth stages: per-crop cumulative day thresholds in static dict. Co-locate water/nutrient multipliers. (Source: session #52)

RULE: [2026-03-27] Matching reference data to recommendations: filter by problem_type first, then crop compatibility (intersection). (Source: session #47)

RULE: [2026-03-26] NumPy: `np.errstate(divide="ignore", invalid="ignore")` with `np.where` — evaluates both branches. (Source: session #3)

RULE: [2026-03-26] Multi-source composition: raw score → trend → fold trend into weighted score. (Source: session #5)

RULE: [2026-03-26] Recommendation engines: threshold early return → accumulate from checks → catch-all fallback. (Source: session #7)

RULE: [2026-03-27] GPS polygon area: project lon/lat to local meters using cos(avg_latitude). At ~20N: 1deg lon ≈ 104.5km, 1deg lat ≈ 110.6km. (Source: session #30)

## Consolidated Rules — Testing & Quality

RULE: [2026-03-27] Multi-component scoring tests: fixtures must have enough variety to max the diversity score. (Source: session #75)

RULE: [2026-03-27] Effectiveness before/after comparison: find closest score BEFORE (<=) and AFTER (>) event date. ±5 points threshold. (Source: session #35)

RULE: [2026-03-26] Frontend tests: API-shape tests (page loads, JSON structure, Spanish labels). Use textContent-based esc() for innerHTML escaping. (Source: session #10)

RULE: [2026-03-27] Aggregation endpoints joining two tables: explicit `.join()` — SQLAlchemy returns tuples. (Source: session #48)

## Consolidated Rules — Agent/Meta

RULE: [2026-03-28] Knowledge.md pruning: strip ACCOMPLISHED/FAILED lines first, delete hyper-specific frontend rules frozen in code. Keep: domain formulas, composition patterns, failure recovery, SKILLs, competitor intel. (Source: session #105)

RULE: [2026-03-26] Subagents do NOT have WebSearch/WebFetch — do web research in main thread. (Source: session #9)

RULE: [2026-03-26] The autoagent branch is `V2` (not master). (Source: session #9)

RULE: [2026-03-26] NORTH_STAR.md metrics must be updated after every session that moves a metric. (Source: session #14)

RULE: [2026-03-27] When backlog drops below 5 autonomous tasks, replenish immediately. (Source: session #23)

RULE: [2026-03-27] Post-task logging runs last when context is fullest. Prioritize the RULE line in knowledge.md over full activity log entry. (Source: session #23)

RULE: [2026-03-28] Anthropic skill file limit: 500 lines (hard), aim for <150 (quality target). (Source: session #100)

RULE: [2026-03-28] One self-critique cycle captures ~90% of repair value. Don't re-critique after Step 0. (Source: session #125)

RULE: [2026-03-28] Simple observation masking (M=10 window) matches LLM summarization at 52.7% lower cost. (Source: session #125)

RULE: [2026-03-27] FODECIJAL 2026 requires TRL 4→5/6 maturity and IP/copyright registration. (Source: session #37)

RULE: [2026-03-28] Activity log trimming: keep last 20 sessions, archive older ones with summary header. Activity_log.md was 107KB — #1 context drain at startup. (Source: session #162)

## SKILL Library

SKILL: add-knowledge-base — ORM model + seeds.py + Pydantic schema + API route + autouse fixture.
  WHEN: new reference data set with seed records needed
  DONE: GET endpoint returns seeded data, filter params work, 4+ tests pass

SKILL: add-computed-endpoint — pure function + Pydantic schema + API route, no ORM. Default fallback values for graceful degradation.
  WHEN: new read-only computed/intelligence endpoint needed
  DONE: pure function returns typed dict, API returns Pydantic model, test with all inputs AND each missing

SKILL: add-auth-rbac — User model + auth.py (hash/verify/JWT/dependencies) + auth routes + require_role dependency factory

SKILL: brain-research — parallel web searches (5+), fetch most actionable results, extract concrete rules, implement in PROMPT.md/skills, log all sources

SKILL: add-analytics-endpoint — analytics service with DB queries + Pydantic response + API route with require_role

SKILL: add-frontend-page — separate HTML + JS files, route in app.py before StaticFiles mount, body class for theme scoping, tests check HTML containers + key text

SKILL: add-error-envelope — exception handlers on app for HTTPException + generic 500, pagination via limit/offset with defaults

SKILL: add-classified-record — ORM model with classification column + Pydantic schema with classify function

SKILL: add-history-trend-endpoint — pure trend function (linear regression) + HistoryOut schema + API route ordered before dynamic path params

SKILL: add-pdf-report — pure service (data dicts in, bytes out) + API route Response(media_type="application/pdf") + pageCompression=0 for testability

SKILL: add-geo-utility — pure function in utils/geo.py (coordinates in, hectares out) + Pydantic field_validator
  WHEN: new spatial/geometric computation needed
  DONE: unit test with known GPS coordinates passes within tolerance

SKILL: add-nested-crud-with-stats — Pydantic schemas + nested API router with /stats before list route + _get_field helper
  WHEN: new resource needing CRUD + aggregated stats under parent entity
  DONE: POST creates, GET lists, /stats aggregates, 404 on missing parent

SKILL: add-csv-import — pure parser (bytes in, records+errors out) + async route with UploadFile + duplicate detection
  WHEN: bulk data import from CSV file needed
  DONE: valid CSV creates records, invalid rows return errors, duplicates skipped

SKILL: add-mission-plan — pure function (boundary coords in, MissionPlan TypedDict out) + Pydantic schema
  WHEN: new drone flight planning feature
  DONE: pure function returns typed dict with waypoints, tests verify coverage

## Competitor Intelligence — 2026-03-27

**Kilimo** (Argentina→Mexico): AI irrigation via satellite. 2,000+ farmers, 72B liters saved.
**Agrosmart** (Brazil): 100K+ farmers. 60% water reduction. Sensor-heavy.
**xFarm Technologies** (Europe→LATAM): €36M Series C. Traceability, regenerative, MRV.
**Madre Tierra** (Michoacán): 150 strawberry + 600 farmers. 50% carbon reduction.
**RegenCrops** (India): AI pest/disease + regenerative. Closest competitor but India-focused, no ancestral knowledge.

**cultivOS differentiation**: Ancestral knowledge (unique), drone-first (vs satellite), organic-only, Jalisco-specific.

**Precision ag criticism**: InsideClimateNews (Feb 2026) — conventional precision ag hasn't proven environmental benefits. cultivOS counter: regenerative-first.

**Mexico water data**: CONAGUA: 115/653 aquifers overexploited. cultivOS: thermal + irrigation via WhatsApp vs hardware-heavy.

**Local data imperative**: Rest of World (Mar 2026) — Western AI models fail in non-Western agriculture. cultivOS: Jalisco-specific.

**Carbon MRV**: cultivOS estimates SOC from existing soil organic matter % — zero marginal cost vs competitors charging $10-50k.

**Regenerative ag market** (2026): 15.97% CAGR, projected $5.77B by 2034. Carbon farming as revenue stream. Biofertilizers reducing chemical dependency 40%. (Source: StartUs Insights)

**LATAM agtech funding ecosystem** (2026): Mexico surpassed Brazil in VC deployment Q2 2025 ($437M, +85% YoY). Guadalajara becoming agtech hub alongside Mexico City. Key investors: Yield Lab LATAM ($50M Opportunity Fund + $20M Ignition Fund for early-stage), Regenera Ventures (Mexico-focused, redeemable equity in agriculture/forestry/food systems). Puna Bio (Series A, Corteva + Gates Foundation) using extremophile microorganisms for soil regeneration, 20K acres in LATAM. cultivOS positioning: early-stage fit for Yield Lab Ignition Fund or Regenera. (Sources: AgFunder News, The Yield Lab LATAM, GrowthList)

**Wikifarmer** (Europe): €7.1M raised March 2026, positioning as "OS for agricultural trade." Validates cultivOS "OS for farming" framing. (Source: EU-Startups)

## Reference Architectures

**AgriRegion** (arxiv 2512.10114): Region-aware RAG with geospatial metadata injection + region-prioritized re-ranking.

**AgriGPT** (arxiv 2508.08632): Tri-RAG (dense + sparse + multi-hop knowledge graph).

**Farmer.Chat** (Digital Green): 1M+ farmers, 16 languages. Voice: Whisper → translate → LLM → translate back → TTS. Key: translate-process-translate-back outperforms direct multilingual generation. Progressive onboarding. $0.35/farmer.

### Session #165 Reflexion — 2026-03-29
RULE: [2026-03-29] When building a file upload page, use FormData + fetch (not JSON body) — FastAPI UploadFile requires multipart/form-data.

### Session #166 Reflexion — 2026-03-29
RULE: [2026-03-29] When fetching per-item detail data (e.g. effectiveness per treatment), filter to only relevant items first (applied treatments), then use Promise.all for parallel fetches — avoids unnecessary API calls.


### Session #173 Reflexion — 2026-03-28 (BRAIN)
RULE: [2026-03-28] Most arxiv papers on agent techniques are already covered by existing harness rules after 170+ sessions. Diminishing returns on pure research — prioritize failure-driven improvements over exploratory searches.


## Test Suite History

| Date | Tests | Note |
|------|-------|------|
| 2026-03-26 | 22 | First tests |
| 2026-03-27 | 400 | Heatmap + comparison + intel |
| 2026-03-28 | 923 | Sensor fusion + auth flow |
| 2026-03-28 | 1109 | Enhanced registration form |
| 2026-03-29 | 1250 | Onboarding wizard (#172) |
| 2026-03-28 | 1316 | Thermal stress dashboard (#178) |

### Session #177 Reflexion — 2026-03-28
RULE: [2026-03-28] When building a config/settings page, wire sliders bidirectionally: API response → slider values on load, slider values → PUT body on save. Test both load and save directions.

### Session #178 Reflexion — 2026-03-28
RULE: [2026-03-28] The soil-history page pattern (IIFE, farm/field selectors, Chart.js, stats strip, data table) is fully reusable for any field-level time-series dashboard. Copy structure, change variable names and API endpoint.

### Session #174 Reflexion — 2026-03-29
RULE: [2026-03-29] Active token generation (re-stating task scope in 1-2 sentences) refreshes attention to instructions more effectively than passively re-reading prompt files. Use at milestone checkpoints. Cost: ~30 tokens. (Source: Agent Drift ASI arxiv 2601.04170)
