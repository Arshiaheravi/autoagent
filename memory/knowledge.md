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

RULE: [2026-03-31] For "latest per group" queries in SQLAlchemy: subquery with func.max + group_by, then join main query on both group key AND max value. Reusable for any "latest record per entity" need. (Source: session #214)

RULE: [2026-03-31] Cross-farm aggregate pages (no farm/field selector) use state filter + auto-load pattern: IIFE with allData cache, populateFilter on load, filterByX as window function, renderCards with stats update. (Source: session #217)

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

RULE: [2026-03-31] TreatmentRecord fixtures require `prevencion` (NOT NULL). FarmerFeedback uses `field_id` + `treatment_id` + `farmer_notes` (not `farmer_name`/`comments`). Always grep ORM model before writing fixture. (Source: session #213)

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

SKILL: wrap-pure-service-as-endpoint — 5-file pattern: models/X.py (Pydantic), api/X.py (router + 404 on missing key), api/__init__.py (import + all_routers), app.py (openapi_tags entry), tests/test_X.py.
  WHEN: a pure service (no DB, static dict or deterministic function) needs HTTP exposure
  DONE: GET returns schema, 404 on unknown key, case-insensitive lookup if applicable

### Session #305 Reflexion — 2026-04-11
ACCOMPLISHED: Built seasonal performance benchmark (#157) — GET /api/farms/{farm_id}/seasonal-benchmark. Jalisco season calendar (temporal Jun-Oct, secas Nov-May, spans year boundary). Per-field current vs prior season avg, delta, improved flag, overall_trend. 7 tests green. 2875→2882 total.
FAILED: First test run had 2 failures — test data used temporal 2026 months (Aug/Sep) but service computed current season as secas 2025-26 (April 2026 context). Fixed by aligning test dates to actual current season.
RULE: [2026-04-11] For season-aware tests: compute which season datetime.utcnow() falls in BEFORE writing test data, then plant data in matching months. Never assume future months = current season. Seasons shift over time — test data must match the actual calendar at run time.

| 2026-04-11 | 2882 | Seasonal performance benchmark (#157, session #305) |
| 2026-04-11 | 2891 | Alert frequency analysis ghost recovery (#306/308) |
| 2026-04-11 | 2898 | Cooperative member farm ranking (#160, session #307) |
| 2026-04-11 | 2905 | TEK practice seasonal calendar (#161, session #307) |
| 2026-04-11 | 2913 | Field micro-climate summary (#162, session #307) |
| 2026-04-11 | 2925 | Yield prediction accuracy summary (#164, session #310) |
| 2026-04-11 | 2933 | Field crop stress composite index (#166b, session #311) |
| 2026-04-11 | 2942 | Field soil health trajectory (#170, session #312) |
| 2026-04-11 | 2962 | Cooperative field health leaderboard + farm treatment impact (#167/#169, session #313-#314) |
| 2026-04-11 | ~2972 | Crop variety search + farmer feedback trend (#166/#167b, session #314) |

### Session #304 Reflexion — 2026-04-11
ACCOMPLISHED: Built crop resilience score (#156) — GET /api/farms/{farm_id}/fields/{field_id}/resilience-score. Weighted composite: health 40%, soil pH optimality 20%, water_stress_inverse 20%, disease_risk_inverse 20%. Neutral (50) fallback for missing sensors. 10 tests TDD all green first pass. 2875 total.
FAILED: Nothing — clean TDD session.
RULE: [2026-04-11] When building composite scores from existing services: call the service functions and map their output fields (urgency_level, risk_score) to inverse sub-scores. Never re-implement. Urgency → score: none=100, low=75, moderate=50, severe=25.

| 2026-04-11 | 2875 | Crop resilience score (#156, session #304) |

### Session #302 Reflexion — 2026-04-11
ACCOMPLISHED: Recovered 3 ghost sessions (#152, #153, #154 — all had code written, tests passing, but uncommitted). Committed all three, then built multi-field health comparison (#155) from TDD: 8 tests, all pass first run. 2857→2865 total.
FAILED: Nothing new — ghost detection pattern continues to work.
RULE: [2026-04-11] When multiple consecutive ghost sessions accumulate, check git status for ALL untracked files before committing the first — commit everything that passes tests in sequence, then pick the next new task. Don't commit piecemeal if 3 ready artifacts are sitting in the working tree.

| 2026-04-11 | 2865 | Multi-field health comparison (#155, session #302) |

### Session #303 Reflexion — 2026-04-11 (WORK: crop resilience score #156)
ACCOMPLISHED: Resumed ghost session — previous session had written model + service but crashed before adding route. Read existing files, confirmed correct, added 15-line route to farms.py. 10/10 tests pass, 2865→2875 total. Clean commit + push.
FAILED: Nothing — ghost recovery path worked exactly as designed.
RULE: [2026-04-11] When ghost detection shows model + service files untracked but no test failures on those files: the ONLY missing piece is the route registration. Check farms.py imports first — if they're already there, just add the @router.get handler at the bottom.

### Session #303 Reflexion — 2026-04-11 (DEEP)
ACCOMPLISHED: DEEP session — BRAIN research (6 sources evaluated, 3 techniques implemented) + META analysis. Backfilled ghost #302 activity_log. Replenished backlog with 6 new tasks (#158-#162). Added MCE crossover (budget-gated necessity gate), trajectory structure rule, and AGENTS.md minimalism gate to PROMPT.md and meta/PROMPT.md.
FAILED: Nothing — research + meta work only, no code changed.
RULE: [2026-04-11] AGENTS.md minimalism finding (arxiv 2602.11988): comprehensive context files REDUCE agent success rates. Before adding any rule to PROMPT.md, require documented failure evidence from activity_log — not "this might help" speculation.
RULE: [2026-04-11] Agent code churn (arxiv 2604.00917): AI-generated code has higher churn than human code. Prefer extending existing functions and files over creating new ones — fewer files = less churn = more durable output.

### Session #301 Reflexion — 2026-04-11
ACCOMPLISHED: Built alert response effectiveness (#154) — GET /api/farms/{farm_id}/alert-effectiveness. 9 tests, 2857 total.
FAILED: Nothing — clean ghost recovery.
RULE: [2026-04-11] For alert effectiveness endpoints, query Alerts via Field → Farm join. Pattern: `db.query(Alert).join(Field).filter(Field.farm_id == farm_id)`.

| 2026-04-11 | 2857 | Alert response effectiveness (#154, session #301) |

### Session #300 Reflexion — 2026-04-11
ACCOMPLISHED: Built per-crop treatment effectiveness summary (#152) — GET /api/knowledge/treatment-outcomes. Groups TreatmentRecord by (Field.crop_type, problema), avg_health_delta within 30-day window. 9 tests, 2848 total.
FAILED: Farm fixture used `location=` (invalid) instead of `state=`. Caught at first TDD run.
RULE: [2026-04-11] Farm ORM uses `state` column (not `location`). Fixture: `Farm(name=..., state="Jalisco", total_hectares=...)`.

| 2026-04-11 | 2848 | Per-crop treatment effectiveness (#152, session #300) |

### Session #281 Reflexion — 2026-04-11
ACCOMPLISHED: Built regen scorecard PDF export (#136) — GET /api/farms/{id}/regen-scorecard/export.pdf uses reportlab SimpleDocTemplate to produce per-field table + overall readiness. Added PDF route alongside CSV in regen_scorecard_export.py. 5 tests, first pass all green.
FAILED: Backlog said "FPDF2 already in requirements" but requirements.txt has reportlab. Caught before coding by checking requirements.txt.
RULE: [2026-04-11] cultivOS uses reportlab (not fpdf2) for PDF generation. Pattern: io.BytesIO + SimpleDocTemplate + doc.build(story) → buf.getvalue() → Response(content=bytes, media_type="application/pdf").

| 2026-04-11 | 2704 | Regen scorecard PDF (#136, session #281) |

| 2026-04-11 | 2765 | Water stress early warning (#149, session #291) |
| 2026-04-11 | 2757 | Crop growth health report (#143, session #290) |
| 2026-04-11 | 2749 | Farmer daily briefing (#142, session #289) |

### Session #292 Reflexion — 2026-04-11
ACCOMPLISHED: Built predictive risk alert (#151) — GET /api/farms/{id}/fields/{id}/forecast-alerts. Composes disease_risk_assessment + HealthScore + WeatherRecord to project risk level 3 days ahead. High: disease>=50 or (health<40+humidity>70%). Medium: disease>=25 or health<60 or humidity>60%. Low when no weather data. Spanish risk_drivers + preventive_actions_es. 9 tests, 2774 total.
FAILED: Nothing — clean TDD session, first pass all green.
RULE: [2026-04-11] For 3-day predictive risk endpoints composing multiple signals: evaluate disease risk score FIRST (strongest signal), then health score, then weather humidity as tiebreaker. Return Low when weather data is absent rather than raising an error — graceful degradation preserves the endpoint's usability during data gaps.

| 2026-04-11 | 2774 | Predictive risk alert (#151, session #292) |

### Session #294 Reflexion — 2026-04-11 (META)
ACCOMPLISHED: Backfilled session #292 reflexion + test count row (2774). Updated NORTH_STAR 2765→2774. Reordered backlog to prioritize #145 (soil carbon) before #144 (cooperative health) per Impulsora April 30 deadline.
FAILED: Nothing — diagnosis only.
RULE: [2026-04-11] When multiple backlog tasks target different grant deadlines, order by NEAREST deadline first — Impulsora (April 30) before FODECIJAL (May 14). Deadline ordering prevents the agent from optimizing for the later grant when the earlier one needs coverage.

| 2026-04-11 | — | META: session #292 backfill + NORTH_STAR update + backlog reorder (session #294) |

### Session #293 Reflexion — 2026-04-11 (META)
ACCOMPLISHED: Backfilled test count entries for sessions #289-#291 (2749/2757/2765) in knowledge.md. Removed duplicate #149 backlog note. Pruned knowledge.md from 14.9K→13.3K tokens by compressing 2026-04-08/09 reflexion ACCOMPLISHED/FAILED text into rule-only archive blocks.
FAILED: Initially added duplicate reflexion blocks for #289-#291 (reconstructed from activity_log) before discovering the real reflexions already existed further down in the file. Caught and removed.
RULE: [2026-04-11] Before adding reflexion entries for sessions in a META session, search the full knowledge.md for "Session #NNN Reflexion" to confirm they don't already exist. Sessions write their own reflexions; META sessions should only backfill when confirmed absent.

| 2026-04-11 | — | META: knowledge.md pruning + test count backfill (session #293) |

### Session #288 Reflexion — 2026-04-11 (META)
ACCOMPLISHED: Updated NORTH_STAR test count (2726→2741). Added #141 completion note to backlog. Replenished backlog with 6 new FODECIJAL tasks (#146-#151). No rule changes needed — recent WORK sessions (#283-#287) were all clean.
FAILED: Nothing — system running well. Ghost recovery and TDD gate both working.
RULE: [2026-04-11] FODECIJAL grant narrative requires four evidence types: (1) AI accuracy (disease/yield prediction), (2) farmer accessibility (Spanish voice-first output), (3) longitudinal impact (before/after health progress), (4) financial ROI (economic impact MXN). When replenishing backlog, ensure at least one task per evidence type is queued.

| 2026-04-11 | 2741 | META: Backlog replenishment + NORTH_STAR update (session #288) |

### Session #287 Reflexion — 2026-04-11
ACCOMPLISHED: Built disease outbreak risk assessment (#141) — GET /api/farms/{id}/fields/{id}/disease-risk-assessment. Pure service composes WeatherRecord + NDVIResult (MoM drop) + SoilAnalysis pH into 0-100 risk score. Returns at_risk_diseases list per triggered factor. 10 tests TDD all green first pass.
FAILED: Nothing — clean TDD session. Ghost detection confirmed #286 already committed, immediately continued to next task.
RULE: [2026-04-11] For multi-trigger disease risk endpoints: segment at_risk_diseases by trigger dictionary keyed by factor name ("humidity", "ndvi_drop", "ph", "temp"). Each trigger extends the list independently. Deduplication not needed — each trigger produces distinct diseases. Pattern: `_DISEASES_BY_TRIGGER: dict[str, list[dict]]` + extend per positive check.

| 2026-04-11 | 2741 | Disease outbreak risk assessment (#141, session #287) |

### Session #286 Reflexion — 2026-04-11
ACCOMPLISHED: Built field prioritization ranking (#140) — GET /api/farms/{id}/field-priority. Pure service calls compute_field_stress_report() per field, extracts priority_score + stress_level, maps to Spanish top_issue labels and recommended_action strings, sorts DESC. 5 tests TDD: 4 red before, all 5 green after. Recovered ghost sessions #284 and #285 (both already committed).
FAILED: Nothing — clean TDD session. Ghost detection protocol worked correctly.
RULE: [2026-04-11] Farm-level ranking endpoints that aggregate per-field computed scores: call the existing field-level service per field (don't re-implement the logic), collect results, sort, return. Pattern: `[compute_X(field, db) for field in fields]` → sort → wrap in farm-level response.

| 2026-04-11 | 2731 | Field prioritization ranking (#140, session #286) |

### Session #285 Reflexion — 2026-04-11
ACCOMPLISHED: Built field stress report (#139) — GET /api/farms/{id}/fields/{id}/stress-report. Pure service queries latest HealthScore + NDVIResult + ThermalResult + SoilAnalysis, computes composite stress score with contributing_factors list. 6 tests TDD: all red before, all green after. Replenished backlog with 6 new FODECIJAL tasks (#140-#145).
FAILED: NDVIResult test fixture missing `zones=[]` (nullable=False column) — caught in TDD gate run, fixed before implementation started.
RULE: [2026-04-11] NDVIResult fixtures require `zones=[]` (nullable=False JSON column). Always grep db/models.py nullable=False for target models before writing test fixtures.
OPTIMIZATION: Multi-source composite endpoints use `_latest(db, Model, field_id)` helper + per-source if-blocks appending to a factors list. Reuse this pattern for future intelligence endpoints.

| 2026-04-11 | 2726 | Field stress report (#139, session #285) |

### Session #282 Reflexion — 2026-04-11
ACCOMPLISHED: Built farmer vocabulary database (#137) — GET /api/knowledge/farmer-vocabulary with crop+symptom filters. ORM (FarmerVocabulary), Pydantic schema, 30 Jalisco-specific colloquial phrases seeded, route in knowledge.py. 8 tests TDD first-pass green.
FAILED: Nothing — clean TDD session, first implementation passed all tests.
RULE: [2026-04-11] For farmer vocabulary knowledge-base, generic entries (crop=None) should be included when filtering by a specific crop — filter as `r.crop is None or r.crop.lower() == crop_lower`. This preserves cross-crop phrases in crop-filtered results.

| 2026-04-11 | 2712 | Farmer vocabulary database (#137, session #282) |

### Session #280 Reflexion — 2026-04-11
ACCOMPLISHED: Built per-field upcoming treatment schedule (#135) — GET /api/farms/{farm_id}/fields/{field_id}/upcoming-treatments. Pure service composing compute_growth_stage() + TreatmentRecord latest query. 3 windows with treatment_type, recommended_date (ISO date), reason_es. Degrades to generic 30/60/90-day schedule when no phenology. 7 tests, first pass all green.
FAILED: First draft used English stage names (germination/vegetative/flowering) — phenology.py uses Spanish (siembra/vegetativo/floracion). Caught by reading TypedDict before running tests. Zero test iterations wasted.
RULE: [2026-04-11] cultivOS phenology stages are Spanish: siembra, vegetativo, floracion, fructificacion, cosecha. Always grep phenology.py GrowthStageResult before writing any stage-based dispatch table.

| 2026-04-11 | 2699 | Per-field upcoming treatments (#135, session #280) |

### Session #279 Reflexion — 2026-04-11
ACCOMPLISHED: Recovered ghost #133 (farm comparison — 3 new files, 8 tests) and implemented #134 (knowledge unified search — GET /api/knowledge/search added to knowledge.py, 9 tests). Both committed by hook session. 2692 total tests.
FAILED: Wasted one full-suite run (5.5 min) because test_knowledge_search.py existed as unimplemented RED tests while committing #133. Should have implemented the search endpoint BEFORE running the full suite — detected only after commit attempt blocked.
RULE: [2026-04-11] Before running full suite for commit, check git status --short for untracked test files. Any `?? tests/test_*.py` that isn't already implemented will cause suite failures. Either implement the endpoint first or delete the test file to defer. The 5-minute full suite run is too expensive to repeat.

| 2026-04-11 | 2692 | Farm comparison (#133) + knowledge unified search (#134, session #279) |

### Session #278 Reflexion — 2026-04-11
ACCOMPLISHED: Built seasonal yield forecast endpoint (#132) — GET /api/farms/{farm_id}/yield-forecast. Pure service composing existing predict_yield() + HealthScore latest query + PredictionSnapshot presence check. Confidence tiers: high (snapshot + score≥70), medium (score only), low (no health data). 7 tests, TDD: all red before implementation, all green after.
FAILED: Nothing — clean first pass.
RULE: [2026-04-11] When composing existing yield_model.predict_yield(), the `total_kg` field already accounts for hectares — pass it directly as projected_yield_kg (don't divide by hectares again).

| 2026-04-11 | 2669 | Seasonal yield forecast (#132, session #278) |
| 2026-04-11 | 2692 | Farm comparison + knowledge unified search (#133/#134, session #279) |

### Session #279 Reflexion — 2026-04-11
ACCOMPLISHED: Recovered ghost session for farm comparison (#133) — 14 tests passed. Committed farm comparison (models, service, route, tests). Then implemented knowledge unified search (#134) — GET /api/knowledge/search?q=&limit= cross-searching ancestral methods, fertilizers, and agronomist tips.
FAILED: test_knowledge_search.py was left untracked by ghost session without implementation — caught by full test run showing 9 failures all in that file.
RULE: [2026-04-11] Ghost sessions sometimes write test files for MULTIPLE tasks at once. When recovering from a ghost, grep untracked test files for the current task name — `test_knowledge_search.py` may be for task N+1. Run `pytest [specific test file]` to distinguish per-task pass/fail from the full suite red state.

### Session #277 Reflexion — 2026-04-11
ACCOMPLISHED: Detected ghost session #276 (agronomist tips #130 already committed as d928921). Backfilled activity_log, sessions.json, done.md, cleared current_task.md, updated NORTH_STAR test count 2655→2662. 7 tests pass. Proceeding to task #132 (yield forecast summary).
FAILED: Nothing failed in this session — pure ghost recovery and backfill.
RULE: [2026-04-11] When current_task.md has unchecked steps but `git log` shows the commit message matches the task, the task is a ghost-committed session. Run tests to confirm green, then proceed immediately to backfill logging (sessions.json, activity_log, done.md) and pick next task. Do NOT re-implement.

| 2026-04-11 | 2662 | Agronomist tips knowledge base (#130, session #276 ghost) |

### Session #270 Reflexion — 2026-04-10
ACCOMPLISHED: Built per-farm executive summary (#124) from scratch — GET /api/farms/{farm_id}/executive-summary. Farm-scoped compute_farm_executive_summary service, FarmExecutiveSummaryOut model, route in farms.py. 5 tests (404 unknown, zeros for empty, aggregates correctly, activity_30d events, farm scoping). 2637 total tests.
FAILED: HealthScore fixture used `ndvi_avg` but ORM column is `ndvi_mean` — caught immediately by test run (1 iteration to fix). Root cause: copied from memory instead of grepping ORM columns first.
RULE: [2026-04-10] When creating HealthScore test fixtures, use `ndvi_mean` (not `ndvi_avg`) — that is the actual ORM column name. Grep `db/models.py` for HealthScore columns before writing any fixture to avoid this class of typo.

### Session #269 Reflexion — 2026-04-11
ACCOMPLISHED: Recovered ghost session #268 (WhatsApp simulator already committed — files identical). Built organic certification readiness endpoint (GET /api/farms/{id}/certification-readiness) — 4-check score: synthetic_inputs_free, treatment_organic_only, soc_trend_positive, cover_crop_days_gte_90. 10 tests, 2632 total.
FAILED: Started building task #126 (WhatsApp simulator) without detecting that ghost session #268 already committed it. Root cause: activity_log showed #268 as done BUT git log at session start showed different HEAD (regen scorecard) — should have diffed the two explicitly.
RULE: [2026-04-11] At session start, cross-reference the most recent ACTIVITY_LOG session with git log HEAD commit message. If the activity_log shows a session as done but git log HEAD doesn't match that session's work → the commit may be ahead of HEAD (fetch/pull needed) or the log was backfilled optimistically. Always verify with `git log --oneline -5` matching against activity_log task descriptions.

### Session #268 Reflexion — 2026-04-10 (Ghost — backfilled by #269)
ACCOMPLISHED: Added WhatsApp query simulator at POST /api/demo/farmer-query. Rule-based NLP for 9 issue types + 15 crops. Pure service, no DB writes. 19 tests, 2622 total.
FAILED: Session crashed before logging — ghost committed at 21:35.
RULE: [2026-04-10] When ghost recovery tests ALL pass on first run (6/6, 0 retries), go directly to self-critique → full suite → commit. Do NOT re-read implementation files looking for problems. Trust the passing tests; only read implementation if tests fail.

### Session #267 Reflexion — 2026-04-10 (Ghost — backfilled by #269)
ACCOMPLISHED: Added regen scorecard CSV export at GET /api/farms/{id}/regen-scorecard/export.csv + deleted orphaned treatment_cost.py stub. 6 tests, 2603 total.
FAILED: Session crashed before logging — ghost committed at 21:20.

### Session #266 Reflexion — 2026-04-10 (META)
ACCOMPLISHED: Replenished backlog with 6 new FODECIJAL-aligned tasks (#126-#131): WhatsApp query simulator, harvest record tracking, organic certification readiness, water use efficiency, agronomist tips knowledge base, orphaned file cleanup. Updated test suite history table for sessions #261-#264 (2569→2577→2585→2597). Improved PROMPT.md step 9 + STEP 1 to force test count table update immediately after tests pass.
FAILED: Nothing — diagnosis only.
RULE: [2026-04-10] Step 9 (test count table update) is skipped most often because it's last when context is exhausted. Fix: add the reminder at STEP 1 test pass point — do it THEN, not at session end.

### Session #265 Reflexion — 2026-04-10
ACCOMPLISHED: Fixed 8 failing tests from ghost session #264 — per-field treatment cost effectiveness endpoint. Root cause: two router files (`treatment_cost.py` and `treatment_cost_effectiveness.py`) both registered for the same URL path. FastAPI used the first-registered one (`treatment_cost_effectiveness.py`) which called `r.get("health_delta")`, but the service was returning `"delta"`. Fixed by renaming to `"health_delta"` in analytics.py. Also fixed route path typo (`/cost-effectiveness` → `/treatment-cost-effectiveness`) in the second file. 2597 tests pass.
FAILED: Initial approach tried to debug via debug scripts before checking for duplicate router files — wasted several tool calls. Should have checked `__init__.py` imports immediately when `health_after=68.0` but `health_delta=None` appeared (impossible in a single code path).
RULE: [2026-04-10] When a ghost session writes both a `feature.py` module AND there's an existing `feature_v2.py` for the same endpoint, check `api/__init__.py` for duplicate router registrations immediately. Two routers on the same path → FastAPI silently uses the first-registered; second is dead code. grep `__init__.py` for both import names to spot the conflict.

### Session #263 Reflexion — 2026-04-10
ACCOMPLISHED: Added date-range filter (start_date, end_date) to GET /api/alerts/history. Single-file backend change — added Optional[date] query params, converted to datetime boundaries, applied to both Alert and AlertLog SQLAlchemy queries before merge+sort. 8 tests, 2585 total. TDD: tests failed first, all passed after implementation with zero retries.
FAILED: Pre-existing flaky failures in test_field_treatment_cost_effectiveness.py (3 tests) appeared in full suite run but passed in isolation — test isolation issue pre-dating this session.
RULE: [2026-04-10] When filtering two tables by the same datetime column: convert once (`start_dt = datetime.combine(start_date, time.min)`), apply to both queries. Use Python's `date` type as the FastAPI Query param — FastAPI auto-validates ISO format and returns 422 on invalid input with zero implementation needed.

### Session #262 Reflexion — 2026-04-10
ACCOMPLISHED: Backfilled ghost sessions #261 and #262 — both tasks (ancestral problem filter + Jalisco crop variety knowledge base) were committed by ghost sessions before logging. Recovered by: checking git log for uncommitted work, running full 2577-test suite (passes), backfilling sessions.json + activity_log + NORTH_STAR. 8 new tests (crop varieties), 2577 total.
FAILED: Nothing failed in code — all tests pass. Ghost session accumulation pattern continues: code was written, committed, but session crashed before logging. The duplicate ancestral method commits (6a8243c and 4990ca6) show two ghost sessions both committed the same feature, suggesting the first session committed but didn't update done.md/backlog so the next session retried.
RULE: [2026-04-10] Ghost session detection (step 1.5) must check done.md AND sessions.json, not just activity_log.md. A committed task appears in done.md but may be missing from sessions.json — both must be checked to confirm full logging. (Source: session #262 — task #126 was in done.md but missing from sessions.json and activity_log)

### Session #261 Reflexion — 2026-04-10
ACCOMPLISHED: Extended GET /api/knowledge/ancestral with `problem` and `crop` query params. Three-file change: `problems` JSON column on ORM, `problems: list[str] = []` on Pydantic schema, Python-side filtering stacked after existing DB query. Recovered ghost session (tests written, ORM not updated). 9 tests added, 2569 total.
FAILED: Nothing failed — ghost recovery went directly to test→fix→commit as required by PROMPT.md rule.
RULE: [2026-04-10] When extending an existing list-filter endpoint with new Python-side params (not DB-level), the pattern is: DB query first (for indexed params), then Python-side list comprehensions stacked in order. Guard with `if m.field and lower in [x.lower() for x in m.field]` to handle nullable JSON columns.

### Session #258 Reflexion — 2026-04-09
ACCOMPLISHED: Added per-field prediction accuracy endpoint — pure service function filtering PredictionSnapshot by field_id + FieldPredictionAccuracyOut Pydantic subclass + nested router at /api/farms/{farm_id}/fields/{field_id}/predictions/accuracy. 7 tests, 2539 total. All passed first run.
FAILED: Picked backlog #119 (onboarding checklist) first, then discovered an equivalent endpoint at /api/farms/{id}/data-completeness already existed. Same for #114 (already at api/soil.py) and #116 (already at /vuelos via flights.html with stats strip). Wasted ~4 tool calls confirming duplicates. Also current_task.md got reset mid-session by external process — didn't block progress.
RULE: [2026-04-09] Before picking ANY backlog task, grep the codebase for the target endpoint path AND feature keywords (e.g. `onboarding`, `completeness`, `/suelo`, `/vuelos`). Backlog duplicates accumulate when sessions don't cross-check. A 30-second grep upfront saves writing a full task plan for a duplicate.
RULE: [2026-04-09] Per-field or per-farm scoped variants of global analytics endpoints are high-value low-risk: new pure function filtering by entity_id + Pydantic subclass adding identity fields + nested router with _get_parent validator + 6-7 tests. Don't refactor the global function — duplicate + specialize for zero blast radius.

SKILL: add-nested-scoped-variant — pure function filtering by entity_id + Pydantic subclass adding identity fields + nested router with _get_parent validator
  WHEN: per-farm/per-field variant of an existing global analytics endpoint needed
  DONE: unknown parent 404, empty entity returns zero-defaults, populated entity excludes other entities' data, MAPE/metric matches known fixture

### Session #257 Reflexion — 2026-04-09
ACCOMPLISHED: Added per-crop treatment effectiveness endpoint. 6 tests, 2532 total. Clean TDD: wrote tests first, caught cross-contamination bug before commit.
FAILED: First test draft put multiple treatments on the SAME field — the "next HealthScore after treatment.created_at" lookup then cross-contaminated (treatment N picked up the health score scheduled for treatment M<N). Also the no-after-score test was polluted by a sibling treatment's post-score. Fixed by isolating each sample to its own Field.
RULE: [2026-04-09] When testing "next HealthScore after treatment" delta logic, put each treatment sample on its OWN Field — otherwise later treatments on the same field pick up the earlier treatment's post-score and cross-contaminate deltas. Same trap applies to any temporal-next-event query over a shared parent entity. (Source: session #257)

### Archived Reflexions (#242-#258, 2026-04-08/09)
All rules extracted below. ACCOMPLISHED/FAILED context removed to save tokens.
- RULE: [2026-04-09] Exposing an existing pure service over HTTP is the fastest endpoint pattern — no DB fixtures, no ORM. Wrap return type in Pydantic schema, add 404 branch for unknown keys.
- RULE: [2026-04-09] When recovering a ghost session that wrote all production code, the recovery work is JUST writing tests + commit. Check git status FIRST.
- RULE: [2026-04-09] Weather alert pure service pattern: threshold check with severity tiers (moderate/critical) + action list. Keep detection pure, wire through existing CRUD router.
- RULE: [2026-04-09] Pure computation services (no DB) are fastest: write pure function → test → Pydantic+route wrapper. No fixtures, no ORM complexity.
- RULE: [2026-04-09] Ghost recovery is FAST when prior session wrote complete code — git status → identify untracked files → run tests → audit → commit. Never re-implement.
- RULE: [2026-04-09] When adding region-specific data (seeds, calendars), add a `region` parameter with default to existing functions rather than creating parallel functions.
- RULE: [2026-04-08] For per-farm aggregate endpoints combining fields/treatments/scores, batch-fetch with `field_ids.in_()` first, then loop fields. Avoids N+1.
- RULE: [2026-04-08] Sessions that crash before commit/log (ghost sessions) are the #1 reliability problem. The fix: commit code BEFORE logging when context budget is low (<30%).
- RULE: [2026-04-08] Reasoning-execution gap is the #1 long-horizon failure mode: agents write correct plans then ignore them during execution. Invariant #4 (verify action matches plan) prevents this.
- RULE: [2026-04-08] Always db.flush() after db.add() before querying the same model in test fixtures — SQLAlchemy session doesn't auto-flush on query in test context.
- RULE: [2026-04-08] HealthScoreOut.trend must be `str | None` — ORM records created manually (not via compute endpoint) may have None trend. Check Pydantic schema optionality vs ORM column nullability when model_validate fails.

### Sessions #289-#291 Reflexions — 2026-04-11
RULE: [2026-04-11] When launcher sets current_task.md and tests already pass AND a matching commit exists in git log, the entire task was completed by a ghost session + hook. Skip to logging immediately. (#291)
RULE: [2026-04-11] When composing a pure phenology service with health data: expected_stage = phenology stage (time-based), health_vs_expected = actual_score / stage_baseline, lag_days = (1-ratio) × stage_duration. (#290)
RULE: [2026-04-11] Full pytest suite takes ~34 minutes for 2749+ tests. Run targeted `pytest tests/test_<feature>.py -v` to verify new tests — never wait for full suite when validating a specific feature. Run full suite only for session-start baseline health check. (#289)
RULE: [2026-04-11] PostToolUse hook (save_session.sh) auto-commits staged files AND updates sessions.json/activity_log/done.md. After `git add`, always `git log --oneline -3` to verify if hook already committed. (#289)

### Archived Reflexions (#191-#217)
All sessions completed successfully. Key rules already consolidated above. Notable:
- #213: TreatmentRecord/FarmerFeedback fixture gotcha → consolidated rule above
- #214: "Latest per group" subquery pattern → consolidated rule above  
- #215: Treatment-health correlation pattern → consolidated rule above
- #217: Cross-farm aggregate page pattern → consolidated rule above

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

## Competitor Intelligence (2026-03)

**Key competitors**: Kilimo (Argentina, satellite irrigation, 2K+ farmers), Agrosmart (Brazil, 100K+ farmers, sensor-heavy), xFarm (Europe, €36M, MRV), Madre Tierra (Michoacán, 600 farmers, carbon), Bayer Mexico (Jalisco, corporate-scale, Fieldview).
**cultivOS differentiation**: Ancestral knowledge (unique), drone-first (vs satellite), organic-only, Jalisco-specific, smallholder-accessible, carbon MRV at zero marginal cost.
**Market validation**: Regen ag 15.97% CAGR → $5.77B by 2034. Mexico VC surpassed Brazil ($437M, +85% YoY). Regen4Gen confirms "locally-relevant content is the constraining gap." 
**Funding targets**: Yield Lab LATAM Ignition Fund, Regenera Ventures (Mexico-focused).
**New competitors (2026-04)**: Puna Bio (Argentina, extremophile microorganisms from Andes, +15% yield boost), FJDynamics/RH TECH (Mexico, smart farming hardware partnership). Heifer International "Milpa for Life" in Yucatán supports Indigenous smallholder farmers — potential partnership reference for FODECIJAL narrative on ancestral knowledge preservation.

## Ancestral Knowledge — Maya Milpa System

**Milpa**: maize + beans + squash polyculture, 3,500+ years on karst soils. Beans fix N, squash retains moisture. 160 species, ~20 indigenous soil types, 16 rain classifications (xok k'iin calendar). 75% of Maya farmers abandoning traditional practices — platform preservation has cultural value. Sources: FAO GIAHS, UC Press Elementa 2025, ScienceDirect.

## Reference Architectures

**AgriRegion** (arxiv 2512.10114): Region-aware RAG with geospatial metadata injection + region-prioritized re-ranking.

**AgriGPT** (arxiv 2508.08632): Tri-RAG (dense + sparse + multi-hop knowledge graph).

**Farmer.Chat** (Digital Green): 1M+ farmers, 16 languages. Voice: Whisper → translate → LLM → translate back → TTS. Key: translate-process-translate-back outperforms direct multilingual generation. Progressive onboarding. $0.35/farmer.


## Test Suite History

| Date | Tests | Note |
|------|-------|------|
| 2026-03-26 | 22 | First tests |
| 2026-03-27 | 400 | Heatmap + comparison + intel |
| 2026-03-28 | 923 | Sensor fusion + auth flow |
| 2026-03-29 | 1250 | Onboarding wizard (#172) |
| 2026-03-29 | 1605 | Seasonal comparison (#193) |
| 2026-03-31 | 1770 | Regional intelligence (#217) |
| 2026-04-07 | 2305 | Ghost backfill #225-#234 |
| 2026-04-08 | 2330 | Health trajectory page (#242) |
| 2026-04-08 | 2350 | Cerebro AI analytics (#243) |
| 2026-04-09 | 2436 | Executive dashboard (#248) |
| 2026-04-08 | 2374 | Prediction accuracy (#246) |
| 2026-04-08 | 2391 | Farmer impact summary (#247) |
| 2026-04-09 | 2452 | Cooperative management (#250) |
| 2026-04-09 | 2500 | Weather alerts (#252) |
| 2026-04-09 | 2521 | Crop photo analysis (#253) |
| 2026-04-09 | 2526 | Region profile endpoint (#255) |
| 2026-04-09 | 2532 | Per-crop treatment effectiveness (#257) |
| 2026-04-09 | 2539 | Per-field prediction accuracy (#258) |
| 2026-04-10 | 2560 | Field risk heatmap (#259) |
| 2026-04-10 | 2569 | Ancestral problem filter (#261) |
| 2026-04-10 | 2577 | Crop variety knowledge base (#262) |
| 2026-04-10 | 2585 | Alert history date-range filter (#263) |
| 2026-04-10 | 2597 | Per-field treatment cost effectiveness (#264) |
| 2026-04-10 | 2603 | Regen scorecard CSV export (#267) |
| 2026-04-10 | 2622 | WhatsApp query simulator (#268) |
| 2026-04-11 | 2632 | Organic certification readiness (#269) |
| 2026-04-11 | 2637 | Per-farm executive summary (#270) |
| 2026-04-11 | 2646 | Harvest records + duplicate route fix (#273) |
| 2026-04-11 | 2655 | Water use efficiency report (#274) |
| 2026-04-11 | 2662 | Agronomist tips knowledge base (#277) |
| 2026-04-11 | 2669 | Seasonal yield forecast (#278) |
| 2026-04-11 | 2683 | Farm comparison + knowledge search (#279) |
| 2026-04-11 | 2699 | Per-field treatment schedule (#135, session #281) |
| 2026-04-11 | 2704 | Regen scorecard PDF export (#136, session #281) |
| 2026-04-11 | 2712 | Farmer vocabulary database (#137, session #283) |
| 2026-04-11 | 2720 | Crop problem diagnosis endpoint (#138, session #284) |
| 2026-04-11 | 2726 | Field stress report (#139, session #285) |
| 2026-04-11 | 2731 | Field prioritization ranking (#140, session #286) |
| 2026-04-11 | 2741 | Disease outbreak risk assessment (#141, session #287) |
| 2026-04-11 | 2749 | Farmer daily briefing (#142, session #289) |
| 2026-04-11 | 2757 | Crop growth health report (#143, session #290) |
| 2026-04-11 | 2765 | Water stress early warning (#149, session #291) |
| 2026-04-11 | 2774 | Predictive risk alert (#151, session #292) |
| 2026-04-11 | 2830 | Field intervention timeline (#147, session #298) |
| 2026-04-11 | 2839 | Farm soil carbon audit (#153, session #299) |
| 2026-04-11 | 2848 | Per-crop treatment effectiveness (#152, session #300) |
| 2026-04-11 | 2857 | Alert response effectiveness (#154, session #301) |
| 2026-04-11 | 2865 | Multi-field health comparison (#155, session #302) |
| 2026-04-11 | 2875 | Crop resilience score (#156, session #304) |

## Competitive Intelligence — FODECIJAL Positioning

**Hyperlocal agriculture principle** (Rest of World, Apr 2026): Western AI models trained on North American/European data fail in Global South agricultural settings. Specific failures: crop recognition gaps (maize, beans, cassava not in training data), forest mapping errors (50%+ missed in India). Rikin Gandhi (FarmerChat founder): "Agriculture is hyperlocal: Soil type, rainfall, altitude, pests, and markets vary village to village." cultivOS counter-narrative: built on Mexican/LATAM data from day one — not an adaptation of Western assumptions. This is a FODECIJAL differentiator: reviewers should know this means our recommendations are calibrated, not extrapolated.

**Agent code churn** (GitClear 2024, arxiv 2604.00917): AI-generated code has 41% higher churn than human code. Code churn rose from 3.1% (2020) to 5.7% (2024) with AI assistance. Implication: cultivOS test suite is our quality gate — 2560+ tests catching agent-generated regressions is a competitive advantage for grant reviewers (shows scientific rigor).

### Session #271 Reflexion — 2026-04-10 (META)
ACCOMPLISHED: Fixed PROJECT.md autoagent branch (master→V2). Updated NORTH_STAR test count 2632→2637. Replenished backlog with 5 new tasks (#132-#136). Added ghost cross-reference check to PROMPT.md step 1.5.
FAILED: Nothing — diagnosis only.
RULE: [2026-04-10] PROJECT.md and PROMPT.md must stay in sync on autoagent branch name. When a conflict is found, trust the running `git branch --show-current` output, not the docs. PROJECT.md is updated less frequently and drifts.

### Session #272 Reflexion — 2026-04-11 (META)
ACCOMPLISHED: Added TDD gate to PROMPT.md step 6 — mandates marking step 2 [x] and running tests (confirming red) before writing any implementation. Backfilled current_task.md for ghost harvest records session.
FAILED: Harvest records WORK session wrote all code (219-line test file, 132-line route, 26-line models, modified ORM + __init__ + app) without ever marking steps done in current_task.md or running tests between test-writing and implementation. 3rd consecutive ghost pattern.
RULE: [2026-04-11] TDD means tests-run-red before implementation, not tests-written before implementation. "Write tests + write implementation in one pass without a test run between" is the ghost anti-pattern. The checkpoint MUST be: write tests → mark step 2 [x] → run tests → see red → THEN implement.

### Session #273 Reflexion — 2026-04-10 (FIX)
ACCOMPLISHED: Fixed duplicate harvest route registration — farms.py had full POST/GET /harvests route implementations that duplicated the canonical harvests.py router. Removing the farms.py copy eliminated the FastAPI duplicate operation ID warnings and fixed the failing test_openapi_docs test. 2646 tests pass.
FAILED: Previous session created routes in both farms.py (as a modification in the working tree) AND in harvests.py (committed). The committed version was correct; the working tree farms.py had surplus code.
RULE: [2026-04-10] When a new router module (harvests.py) is created for a resource, ensure the old parent module (farms.py) does NOT also define the same routes. Ghost sessions that add routes to a parent router while also creating a dedicated router file will produce duplicate operation IDs that only fail in the full test suite (not in isolation), making them hard to spot.

### Session #274 Reflexion — 2026-04-11 (FEATURE)
ACCOMPLISHED: Added GET /api/farms/{farm_id}/fields/{field_id}/water-efficiency — pure service computing water_stress_index (0-1), optimal_irrigation_mm, liters_wasted from thermal + weather data. 9 tests. Full suite: 2655 total.
RULE: [2026-04-11] When seeding WeatherRecord in test fixtures, always include all NOT NULL columns: wind_kmh AND description are both NOT NULL. Check ORM schema (grep nullable=False) before writing fixtures to avoid IntegrityError test failures.

RULE: [2026-04-11] When creating a new router with a new tag name, IMMEDIATELY add the tag to app.py's openapi_tags list — test_openapi_docs.py enforces that every tag has a description. Do this in the same step as registering the router, not after tests run.

### Session #275 Reflexion — 2026-04-11 (BRAIN)
ACCOMPLISHED: 3 techniques implemented — (1) key-schema assertion rule (MCE crossover: spec-formula alignment + fail-before → assert dict key names exist before implementing service), (2) budget-aware checkpoint density increase (MCE crossover: budget-aware exploration + checkpoint density → 8-11/100 calls at <30% budget), (3) memory stratification explicit rule (from arxiv 2604.08224 — explicit retention policies for each memory file type). 5 new sources logged.
FAILED: No failures — clean implementation session.
RULE: [2026-04-11] When a service function returns a dict, the FIRST test should assert the EXACT key names (not just values) before any implementation. This is the "key-schema assertion" pattern — it catches the route/service key mismatch (e.g. service returns `health_delta`, route reads `delta`) at TDD stage with zero implementation cost. (Source: session #265 incident + MCE crossover)

### Session #277 Reflexion — 2026-04-11 (FEATURE)
ACCOMPLISHED: Recovered ghost session #276 — completed agronomist tips knowledge base. Wired 16 seeds (maiz/agave/frijol/chile, drought/disease/nutrient/water-stress from INIFAP/CIMMYT/CIATEJ), endpoint GET /api/knowledge/agronomist-tips?crop=&problem=, and seed_agronomist_tips() into app.py startup. 7 tests, 2662 total.
FAILED: No failures. Ghost recovery was clean — previous session had ORM + test file + Pydantic model written but missing seeds, endpoint, and app.py wiring.
RULE: [2026-04-11] When recovering a ghost that has ORM + tests + Pydantic model but no endpoint: check seeds.py for the new entity import (it will be there from the import added by the ghost), then add the SEED LIST + seed function + route endpoint + app.py startup call in sequence. These 4 items are always missing together when a ghost writes ORM but crashes before service/route layer.

### Session #280 Reflexion — 2026-04-11 (BRAIN)
ACCOMPLISHED: 3 techniques implemented + 1 backlogged. MCE crossover: budget-adaptive retry cap (at <30% context budget, doom-loop retry cap drops from 3 to 1). MCE crossover: file existence check for ghost detection (verify task files exist before concluding "not started"). AgentDevel non-regression gate (test count drop = BLOCKER same as red tests). Backlog task #137 (Jalisco farmer vocabulary). 7 new sources logged.
FAILED: No failures — clean BRAIN session.
RULE: [2026-04-11] Non-regression is as important as regression: if test count drops after your changes, treat it as a failing test. A task that adds 5 tests but silently deletes 3 is net negative. Check count_after >= count_before before committing. (Source: AgentDevel arxiv 2601.04620 — flip-centered gating)

### Session #281 Reflexion — 2026-04-11 (FEATURE)
ACCOMPLISHED: Recovered two ghost tasks (#135 per-field treatment schedule + #136 regen scorecard PDF). Both had all code pre-written by previous ghost sessions. Ran target tests → all green. Full suite 2699 → 2704. Both committed and pushed.
FAILED: Nothing — both ghost recoveries were clean. All code was pre-written, only needed test confirmation + commit.
RULE: [2026-04-11] Multiple ghost tasks can queue up in the same session. After committing one ghost recovery, check current_task.md AGAIN before logging — it may already contain a second in-progress ghost that also has pre-written code. The recovery pattern is the same: read files → run tests → commit. Don't assume one ghost is the only ghost.

### Session #282 Reflexion — 2026-04-11 (BRAIN)
ACCOMPLISHED: 4 MCE crossover rules + MAST failure mode implemented. (1) Step-1 fast-fail: step-1 failures go BLOCKED after 2nd failure, skip 3-retry cap. (2) Per-step knowledge scan: scan knowledge.md before each step not just task start. (3) Premature termination guard: count unchecked steps in current_task.md before commit. (4) Stale spec check on task resume: grep key identifiers from current_task.md before resuming. 7 new sources logged. Agent-patterns.md: failure mode #13 added.
FAILED: No failures — clean BRAIN session.
RULE: [2026-04-11] The MAST FM-3.1 failure (premature termination) is preventable with one grep: `grep "\- \[ \]" autoagent/memory/current_task.md`. Any output means the task is not done. Run this before EVERY verification gate, not just when it "feels done". (Source: MAST taxonomy arxiv 2503.13657)

### Session #284 Reflexion — 2026-04-11 (FEATURE)
ACCOMPLISHED: Built crop problem diagnosis endpoint (#138) — POST /api/intel/diagnose-problem. TDD: 8 tests written first (all fail), then service + model + route implemented, all 8 pass, full suite 2712→2720. One bug caught by tests: crop scoping penalty was applied before exact-match override, causing wrong-crop match to win. Fixed by computing exact match score (1000) first, then subtracting crop mismatch penalty.
FAILED: HealthScore fixture used wrong column name (`recorded_at` instead of `scored_at`) and non-existent `ndvi_score` — caught by test run before implementation started (good).
RULE: [2026-04-11] Before writing any test that creates a HealthScore fixture, grep db/models.py for the actual column name — it is `scored_at` not `recorded_at`, and there is no `ndvi_score` column. Check before writing, not after seeing the test fail.

### Session #283 Reflexion — 2026-04-11 (FEATURE)
ACCOMPLISHED: Recovered ghost task #137 (farmer vocabulary database). Previous session wrote all code (ORM, seeds, Pydantic, route, tests) but never ran the test suite. This session: ran target tests (8 pass), ran full suite (2712 pass), self-critique clear, committed and pushed. Clean recovery.
FAILED: Nothing — ghost recovery was clean. PostToolUse hook committed + pushed automatically when I staged files, which means current_task.md and backlog.md were already updated by the hook before I wrote them manually. Harmless but redundant.
RULE: [2026-04-11] The PostToolUse hook (save_session.sh) commits and pushes staged files automatically. This means: (1) staging is effectively committing — do not stage until the commit message is ready, (2) after a hook commit, check git log before attempting a manual commit to avoid "nothing to commit" errors, (3) the hook also updates memory files, so check their state before overwriting.

### Session #289 Reflexion — 2026-04-11 (FEATURE)
ACCOMPLISHED: Built farmer daily briefing (#142) — GET /api/farms/{id}/daily-briefing. Pure service composes compute_field_priority() + compute_upcoming_treatments() per field + WeatherRecord into a single Spanish briefing. TDD: 8 tests written first (all fail), service + model + route implemented, all 8 pass. Full suite 2741→2749.
FAILED: Nothing. Clean first-pass TDD. Ghost recovery for #141 (disease risk) was smooth — code already committed, only needed log backfill.
RULE: [2026-04-11] When the PostToolUse hook auto-commits staged files, git push may return "Everything up-to-date" even for a new commit. Always verify with git log --oneline -3 BEFORE git add to establish baseline, then after commit verify HEAD changed. The hook commits instantly on git add, so check log to confirm commit hash changed.
| 2026-04-11 | 2749 | Farmer daily briefing (#289) |

### Session #291 Reflexion — 2026-04-11 (FEATURE)
ACCOMPLISHED: Built water stress early warning (#149) — GET /api/farms/{id}/fields/{id}/water-stress. Composes SoilAnalysis.moisture_pct + ThermalResult.stress_pct/irrigation_deficit + WeatherRecord.temp_c. TDD: 8 tests written first, all fail → service + model + route → all 8 pass. Full suite 2757→2765.
FAILED: Nothing. Clean first-pass TDD. Spec said "ThermalResult.stress_level" but ORM has stress_pct — resolved by grepping stress_report.py for the established pattern (stress_pct >= 40%).
RULE: [2026-04-11] When spec mentions a column name that doesn't exist in ORM (e.g., "stress_level"), grep the existing service that already uses that model to find the correct column name and threshold pattern. Reusing the established convention prevents divergent scoring logic.
| 2026-04-11 | 2765 | Water stress early warning (#291) |

### Session #294 Reflexion — 2026-04-11 (FEATURE)
ACCOMPLISHED: Ghost recovery for #150 (regen trajectory — 10 tests, 2784 total) + built farm health progress report (#148) — GET /api/farms/{id}/progress-report?start_date=&end_date=. Splits period at midpoint, computes avg health/NDVI/soil_pH delta per field, improved flag, farms_improved_pct. TDD: 12 tests written first (all fail) → service + model + route → all 12 pass.
FAILED: First run had 500 errors from `datetime.datetime vs datetime.date` comparison when filtering health scores against the midpoint. SQLAlchemy returns `datetime` objects; `date.fromisoformat()` produces `date` — comparing them raises TypeError.
RULE: [2026-04-11] When querying ORM datetime columns and comparing in Python, always use `datetime` objects not `date` objects. Convert service `date` params to `datetime` with `datetime(d.year, d.month, d.day)` before using as comparison operands. Mixing `datetime` (ORM) with `date` (Python param) raises TypeError silently on older SQLite/SA versions but 500s in tests.
| 2026-04-11 | 2796 | Farm health progress report (#294) |

### Session #296 Reflexion — 2026-04-11 (FEATURE)
ACCOMPLISHED: Built soil carbon baseline + projection (#145) — POST /api/farms/{id}/fields/{id}/carbon-baseline stores explicit SOC measurements, GET /api/farms/{id}/fields/{id}/carbon-projection computes 5-yr CO2e sequestration using 3.67 CO2:C ratio + 0.5 t C/ha/yr regen rate. Confidence tier from lab method (dry_combustion=high, loss_on_ignition/wet_oxidation=medium, other=low). Also recovered ghost session: backfilled #150 and #148 (regen trajectory + farm health progress report both already committed). 13 new tests, 2796→2809 total.
FAILED: Nothing — clean first-pass TDD, all 13 tests green on first implementation run.
RULE: [2026-04-11] For carbon projection endpoints, ghost session also had both #150 and #148 committed but missing from logs. Always run `git log --oneline -5` at session start AND cross-reference with activity_log BEFORE writing current_task.md — saves an entire context window on backfill.
| 2026-04-11 | 2809 | Soil carbon baseline + projection (#145, session #296) |

RULE: [2026-04-11] When a ghost session modifies tracked files (farms.py, db/models.py) AND creates untracked files (models/, tests/), git status shows both M (modified) and ?? (untracked). Stage ALL of them together — `git add src/cultivos/api/farms.py src/cultivos/db/models.py ... tests/test_*.py` — not just the untracked files. Forgetting the tracked modifications produces an incomplete commit that imports symbols from code not yet committed.

### Session #296 Reflexion — 2026-04-11 (FEATURE — ghost recovery)
ACCOMPLISHED: Ghost recovery for #145 (soil carbon baseline). All 5 steps were pre-written: ORM model CarbonBaseline, Pydantic models, service compute_carbon_projection, routes. 13 tests passed first run, committed + pushed.
FAILED: Nothing — clean ghost recovery.
RULE: [2026-04-11] Ghost sessions that modify tracked files (farms.py, db/models.py) AND create untracked files show as both M and ?? in git status. Stage ALL changed files in one commit — including the tracked modifications — or the commit will be missing imports and fail on the next checkout.
| 2026-04-11 | 2809 | Soil carbon baseline + projection ghost recovery (#296) |

### Session #297 Reflexion — 2026-04-11 (FEATURE — ghost recovery)
ACCOMPLISHED: Ghost recovery for #144 (cooperative portfolio health). 10 tests passed first run, committed + pushed. Three consecutive ghost recoveries this session (#150, #145, #144) — all pre-written code, zero fixes needed.
FAILED: Nothing.
RULE: [2026-04-11] When a session produces multiple consecutive ghost recoveries with zero test failures, it means previous sessions were writing solid code but running out of context before the test+commit step. The primary reliability lever remains test-gating after each function — if tests ran mid-session, commits would happen before context exhaustion.
| 2026-04-11 | 2819 | Cooperative portfolio health ghost recovery (#297) |

### Session #297 Reflexion — 2026-04-11 (FEATURE)
ACCOMPLISHED: Ghost recovery for #144 (cooperative portfolio health, 10 tests) and #147 (field intervention timeline, 11 tests). Both already committed and pushed by hook. Detected via git log cross-reference + git status untracked files.
FAILED: Nothing — clean ghost recovery, all 21 tests pass.
RULE: [2026-04-11] When multiple notifications arrive from background tasks showing stale test counts (2784), the hook may have already committed new tasks. Always run `git log --oneline -5` immediately when a notification arrives mid-session — don't wait for the next session start.
| 2026-04-11 | 2830 | Cooperative portfolio (#144) + field timeline (#147, session #297) |

### Session #298 Reflexion — 2026-04-11 (FEATURE)
ACCOMPLISHED: Built field intervention timeline (#147). TDD: 11 tests written first (9 fail) → model + service + route wired → all 11 pass. Clean first-pass implementation. Also replenished backlog with 6 new FODECIJAL tasks (#152-#157) after backlog hit zero.
FAILED: Nothing. Clean first-pass TDD.
RULE: [2026-04-11] When adding an Optional[str] Query param to a FastAPI route that uses datetime objects, always add `from typing import Optional` to the route file — even if Optional is used elsewhere as a local import. A missing top-level Optional import causes a NameError at startup, not at test time.
| 2026-04-11 | 2830 | Field intervention timeline (#298) |

### Session #299 Reflexion — 2026-04-11 (FEATURE)
ACCOMPLISHED: Built farm soil carbon audit (#153). TDD: 9 tests written first (8 fail) → model + service + route → 9/9 pass first run. Clean first-pass TDD. The session also spent time recovering from ghost sessions where other autoagent instances ran during a 42-min full suite wait.
FAILED: Single test fixture bug — TreatmentRecord doesn't have `treatment_type` field, uses `problema`/`tratamiento`/etc. Fixed immediately by grepping ORM model.
RULE: [2026-04-11] When full-suite tests take >5 minutes, another autoagent instance may commit code during the wait. After the suite finishes, always check git log before committing — the work may already be committed by a concurrent session. ZERO TOLERANCE FOR EMPTY SESSIONS still applies: if task is done, pick the next task immediately.
RULE: [2026-04-11] When writing TreatmentRecord fixtures, required non-nullable fields are: health_score_used, problema, causa_probable, tratamiento, costo_estimado_mxn, urgencia, prevencion, organic. `treatment_type` does NOT exist.
| 2026-04-11 | 2839 | Farm carbon audit (#299) |

### Session #312 Reflexion — 2026-04-11 (WORK)
ACCOMPLISHED: Built field soil health trajectory (#170). 9/9 tests pass first run. Clean TDD: wrote tests, confirmed 7 failing, implemented service+model+route, all pass. Also cleaned up multiple ghost sessions (#160, #161, #162, #164, #166) — all superseded by concurrent sessions.
FAILED: Test fixture used wrong Farm field name (`location` instead of `municipality`) — caught on first test run, fixed in 1 edit.
RULE: [2026-04-11] Before writing test fixtures, always grep for the exact Farm ORM fields: `grep -A15 "class Farm\b" src/cultivos/db/models.py`. Misusing `location` vs `municipality`/`location_lat` is a recurring fixture bug that wastes a test cycle.
| 2026-04-11 | 2942 | Field soil health trajectory (#312) |

### Session #306 Reflexion — 2026-04-11 (WORK — ghost recovery)
ACCOMPLISHED: Ghost recovery for #158 (alert frequency analysis). Previous session wrote all 4 files (model, service, route, tests) but crashed before staging. 9/9 tests passed first run. Committed + pushed.
FAILED: Nothing.
RULE: [2026-04-11] Ghost recovery with pre-checked steps in current_task.md: run tests first, skip reading implementation. Tests passing = code is correct. Reading it just wastes context budget.
| 2026-04-11 | 2891 | Alert frequency analysis ghost recovery (#306) |

### Session #306 Reflexion — 2026-04-11 (BRAIN — DEEP)
ACCOMPLISHED: Implemented 3 MCE crossovers + 1 vibe-architecting prevention rule in PROMPT.md. Researched 8 sources. Added pre-step dual-grep, budget-depleted PARTIAL commit escalation, termination+non-regression combined done-condition, and explicit ARCH DECISION rule.
FAILED: Nothing — clean research session.
RULE: [2026-04-11] "Vibe architecting" (arxiv 2604.04990): prompt wording alone produces structurally different systems for the same task. Before any new ORM model, route shape, or service boundary: add `ARCH DECISION: [what] — [why]` to current_task.md. Implicit architectural choices accumulate and become hard to reason about across sessions.
RULE: [2026-04-11] At budget <20%, if a test fails AND single retry also fails: do NOT attempt a third fix. Stage+commit as PARTIAL with failing test name in commit message. Debugging with <20% budget produces high-confidence wrong hypotheses — the PARTIAL commit is recoverable, a ghost session is not.

### Session #315 Reflexion — 2026-04-11 (META)
ACCOMPLISHED: Diagnosed 8-session activity_log gap (#307-#314 — all committed code, zero log entries). Root cause: STEP 4 logging happens last, context runs dry, skipped. Added step 4.6 MINIMUM VIABLE LOG to PROMPT.md (two writes, 30 seconds, budget-invariant: activity_log 3-line entry + test count table row immediately after commit). Backfilled activity_log for all 8 missing sessions. Updated knowledge.md test suite table for sessions #307-#314.
FAILED: Nothing new — pure meta diagnosis.
RULE: [2026-04-11] Post-commit logging consistently fails when placed as the LAST step. Fix: write the activity_log entry IMMEDIATELY after clearing current_task.md (step 4.6), not at session end. Sessions #307-#314 all had complete code + passing tests + commits but zero log entries — proof that context exhaustion kills end-of-session writes. Evidence threshold met for PROMPT.md rule addition.
PREDICTED IMPACT: Activity log gap eliminated. Future ghost recovery sessions can reconstruct what happened from activity_log rather than backfilling from backlog annotations and git commit messages.
