# Knowledge Base

BASELINE: [2026-04-14 META #408] Code churn monitor on HEAD~20..HEAD: 54 files changed, 3772 insertions / 10 deletions = **0.3% churn** (down from 0.7% at META #336). Backlog spec rigor is EXCELLENT — agent-committed files are not being re-modified. No need to tighten backlog template. Re-run churn monitor in next META; flag only if >10% or trending up.

## Consolidated Rules — Failure Prevention

RULE: [2026-04-12] Frontend FileResponse routes (`@app.get("/coop-X")`) do NOT register as openapi operations — NOT subject to test_openapi_docs.py enforcement. Only api/__init__.py-mounted routers need tag + description= treatment. (Source: #393)

RULE: [2026-04-12] ORM schema > backlog spec — when spec field names don't match ORM, always follow ORM. Grep the ORM class at task-start for column names BEFORE writing any seed row. (Source: #389)

RULE: [2026-04-12] Orphan adoption includes `git status M` (modified, unstaged) entries — not just `??` untracked files. Inspect ` M` entries with `git diff --stat` before picking a new task. Modified-orphan recovery uses the same path as untracked-orphan adoption. (Source: #385)

RULE: [2026-04-12] When seeding new ORM rows with new fields, the existing reader endpoint can 500 even if seed tests pass — the Pydantic response model may not tolerate the new shapes. Run the reader endpoint's test file alongside the seed task BEFORE committing. (Source: #385)

RULE: [2026-04-12] Pre-pick existence check: before starting any task, verify the endpoint/file doesn't already exist in git. Backlog writers don't always re-check git state when drafting new batches. (Source: #357)

RULE: [2026-04-12] When composing per-farm service into coop aggregate, READ the service's actual return shape BEFORE writing the aggregator. One read prevents an AttributeError debug cycle. (Source: #355)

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

RULE: [2026-04-11] NDVIResult requires `ndvi_std` (NOT NULL), SoilAnalysis requires `sampled_at` (NOT NULL) — not `created_at` alone. When writing test fixtures, grep `nullable=False` on the ORM model before inserting. Disease risk triggers: humidity>70 → +20 (alone=low), humidity+temp>35 → +30 (medium). humidity alone is NOT enough to reach medium. (Source: session #327 ghost recovery #184)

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
RULE: [2026-04-11] For season-aware tests: compute which season datetime.utcnow() falls in BEFORE writing test data, then plant data in matching months. Never assume future months = current season.

### Session #407 Reflexion — 2026-04-15
RULE: [2026-04-15] When WAL marker (PENDING) exists in activity_log from a prior crashed session, finalize it by editing the existing entry (replace PENDING + fill SHA) rather than appending a duplicate.

### Session #406 Reflexion — 2026-04-15
RULE: [2026-04-15] PostToolUse hook auto-commits + pushes after full-suite. Check git log before manual commit. Hook also pre-fills activity_log and done.md — verify but don't duplicate.

### Session #405 Reflexion — 2026-04-12
RULE: [2026-04-12] Ghost commit verification: (1) `git log --oneline -3` confirm at HEAD, (2) `git show --stat <sha>` confirm file list, (3) `pytest <isolated_test_file> -q` confirm green — never skip step 3, even when step 2 looks perfect.
RULE: [2026-04-12] Bash tool cwd does NOT persist between calls. For repeated git ops on a non-cwd repo, use `git -C /abs/path` or chain `cd /abs/path && git ...` inline every time.

### Session #402 Reflexion — 2026-04-12
RULE: [2026-04-12] NEVER pipe a long-running background command through `| tail -N`. Always redirect: `> /tmp/X.out 2>&1`, then grep the file in a separate call. Piping through tail loses the pytest summary line.
RULE: [2026-04-12] Ghost-commit backfill + bogus-PENDING cleanup in the same session as a new WORK task is fine when they are causally linked (prerequisites). These are metadata corrections, not "second tasks" — they don't violate the one-task-per-session rule.

### Session #399 Reflexion — 2026-04-12
RULE: [2026-04-12] When extending an ORM seed list with nullable=True fields AND Pydantic declares them non-Optional, ALWAYS populate every nullable field in new rows — never rely on ORM default. Prevention: write batch-2 test asserting `isinstance(m.problems, list) and len >= 1` FIRST.
RULE: [2026-04-12] When backlog is empty AND last N sessions were router-disjoint (seed extensions, util refactors), highest-ROI replenishment is another instance of the SAME pattern (~15-20 tool calls vs 25-40 for a new endpoint class).

### Session #398 Reflexion — 2026-04-12
RULE: [2026-04-12] When `Bash(run_in_background=true)` pytest output file is empty (process visible in `ps`), DO NOT retry — use `Monitor` or wait on PID. A duplicate pytest doubles CPU and creates commit-race risk.
RULE: [2026-04-12] Shared formula/util extraction MCE: (1) write 4 golden tests importing not-yet-existing symbol (ImportError RED), (2) create util, confirm GREEN, (3) replace literals in each site, (4) run ALL consumer test files BEFORE full suite. ~12 tool calls vs ~25 for "rewrite all at once."

### Session #392 Reflexion — 2026-04-12
RULE: [2026-04-12] When a WORK session introduces a new tagged APIRouter, run `pytest tests/test_openapi_docs.py` BEFORE commit. It enforces: (a) tags=["..."] appears in app.py openapi_tags with description, (b) every route has description= or docstring. 30-second gate prevents red-main.
RULE: [2026-04-12] For new-WORK sessions (not orphan): commit as soon as isolated tests are green, THEN run full suite as non-regression. Files sitting untracked during a 6-min suite run is an open window for sibling sessions to adopt them.

### Session #365 Reflexion — 2026-04-12
RULE: [2026-04-12] When multiple endpoints compute the same domain metric, READ the existing formula and reuse EXACT constants/weights — don't re-derive. Divergent formulas for the same concept look like data-integrity bugs to grant reviewers.
RULE: [2026-04-12] Session-number collision at log-write time: bump number to max(concurrent_session) + 1. The PROMPT.md mechanism handles this automatically.

### Session #339 Reflexion — 2026-04-11
RULE: [2026-04-11] ORPHAN ADOPTION COMMIT ORDER: isolated test → stage → commit → push → full-suite non-regression. INVERTS standard flow — code was already written, isolated test confirms green, and waiting for full suite is a window for concurrent sessions to beat you to the commit.
RULE: [2026-04-11] Concurrent-session race is now the dominant collision mode. When orphan sweep finds multiple clusters, pick ONE cluster's files and leave the rest — don't stage multiple concurrent orphans in one commit.

### Session #337 Reflexion — 2026-04-11
RULE: [2026-04-11] When orphan files match current_task.md spec exactly, read-files → run-tests → commit takes ~6 tool calls vs ~25 for TDD rewrite. First action: parallel Read on all orphan files + git diff on modified api file.
RULE: [2026-04-11] Re-read current_task.md at commit time — a concurrent session may have rewritten it with a different task claiming the same number. Earliest commit wins; other session renumbers.

### Session #304 Reflexion — 2026-04-11
RULE: [2026-04-11] When building composite scores from existing services: call the service functions and map their output fields (urgency_level, risk_score) to inverse sub-scores. Never re-implement. Urgency → score: none=100, low=75, moderate=50, severe=25.

| 2026-04-11 | 2875 | Crop resilience score (#156, session #304) |

### Session #302 Reflexion — 2026-04-11
RULE: [2026-04-11] When multiple consecutive ghost sessions accumulate, check git status for ALL untracked files before committing the first — commit everything that passes tests in sequence, then pick the next new task. Don't commit piecemeal if 3 ready artifacts are sitting in the working tree.

| 2026-04-11 | 2865 | Multi-field health comparison (#155, session #302) |

### Session #303 Reflexion — 2026-04-11
RULE: [2026-04-11] When ghost detection shows model + service files untracked but no test failures on those files: the ONLY missing piece is the route registration. Check farms.py imports first — if they're already there, just add the @router.get handler at the bottom.
RULE: [2026-04-11] AGENTS.md minimalism finding (arxiv 2602.11988): comprehensive context files REDUCE agent success rates. Before adding any rule to PROMPT.md, require documented failure evidence from activity_log — not "this might help" speculation.
RULE: [2026-04-11] Agent code churn (arxiv 2604.00917): AI-generated code has higher churn than human code. Prefer extending existing functions and files over creating new ones — fewer files = less churn = more durable output.

### Session #301 Reflexion — 2026-04-11
RULE: [2026-04-11] For alert effectiveness endpoints, query Alerts via Field → Farm join. Pattern: `db.query(Alert).join(Field).filter(Field.farm_id == farm_id)`.
| 2026-04-11 | 2857 | Alert response effectiveness (#154, session #301) |

### Session #300 Reflexion — 2026-04-11
RULE: [2026-04-11] Farm ORM uses `state` column (not `location`). Fixture: `Farm(name=..., state="Jalisco", total_hectares=...)`.
| 2026-04-11 | 2848 | Per-crop treatment effectiveness (#152, session #300) |

### Session #281 Reflexion — 2026-04-11
RULE: [2026-04-11] cultivOS uses reportlab (not fpdf2) for PDF generation. Pattern: io.BytesIO + SimpleDocTemplate + doc.build(story) → buf.getvalue() → Response(content=bytes, media_type="application/pdf").

| 2026-04-11 | 2704 | Regen scorecard PDF (#136, session #281) |

### Session #292 Reflexion — 2026-04-11
RULE: [2026-04-11] For 3-day predictive risk endpoints composing multiple signals: evaluate disease risk score FIRST (strongest signal), then health score, then weather humidity as tiebreaker. Return Low when weather data is absent rather than raising an error.

| 2026-04-11 | 2774 | Predictive risk alert (#151, session #292) |

### Session #294 Reflexion — 2026-04-11 (META)
RULE: [2026-04-11] Order backlog tasks by NEAREST grant deadline first — Impulsora (April 30) before FODECIJAL (May 14).

| 2026-04-11 | — | META: session #292 backfill + NORTH_STAR update + backlog reorder (session #294) |

### Session #293 Reflexion — 2026-04-11 (META)
RULE: [2026-04-11] Before adding reflexion entries for sessions in a META session, search the full knowledge.md for "Session #NNN Reflexion" to confirm they don't already exist. Sessions write their own reflexions; META sessions should only backfill when confirmed absent.

| 2026-04-11 | — | META: knowledge.md pruning + test count backfill (session #293) |

### Session #288 Reflexion — 2026-04-11 (META)
RULE: [2026-04-11] FODECIJAL grant narrative requires four evidence types: (1) AI accuracy (disease/yield prediction), (2) farmer accessibility (Spanish voice-first output), (3) longitudinal impact (before/after health progress), (4) financial ROI (economic impact MXN). When replenishing backlog, ensure at least one task per evidence type is queued.

| 2026-04-11 | 2741 | META: Backlog replenishment + NORTH_STAR update (session #288) |

### Session #287 Reflexion — 2026-04-11
RULE: [2026-04-11] For multi-trigger disease risk endpoints: segment at_risk_diseases by trigger dictionary keyed by factor name ("humidity", "ndvi_drop", "ph", "temp"). Each trigger extends the list independently. Deduplication not needed — each trigger produces distinct diseases. Pattern: `_DISEASES_BY_TRIGGER: dict[str, list[dict]]` + extend per positive check.

| 2026-04-11 | 2741 | Disease outbreak risk assessment (#141, session #287) |

### Session #286 Reflexion — 2026-04-11
RULE: [2026-04-11] Farm-level ranking endpoints that aggregate per-field computed scores: call the existing field-level service per field (don't re-implement the logic), collect results, sort, return. Pattern: `[compute_X(field, db) for field in fields]` → sort → wrap in farm-level response.

| 2026-04-11 | 2731 | Field prioritization ranking (#140, session #286) |

### Session #285 Reflexion — 2026-04-11
RULE: [2026-04-11] NDVIResult fixtures require `zones=[]` (nullable=False JSON column).
RULE: [2026-04-11] Multi-source composite endpoints: `_latest(db, Model, field_id)` helper + per-source if-blocks appending to a factors list.

| 2026-04-11 | 2726 | Field stress report (#139, session #285) |

### Session #282 Reflexion — 2026-04-11
RULE: [2026-04-11] For farmer vocabulary knowledge-base, generic entries (crop=None) should be included when filtering by a specific crop — filter as `r.crop is None or r.crop.lower() == crop_lower`. This preserves cross-crop phrases in crop-filtered results.

| 2026-04-11 | 2712 | Farmer vocabulary database (#137, session #282) |

### Session #280 Reflexion — 2026-04-11
RULE: [2026-04-11] cultivOS phenology stages are Spanish: siembra, vegetativo, floracion, fructificacion, cosecha. Always grep phenology.py GrowthStageResult before writing any stage-based dispatch table.

| 2026-04-11 | 2699 | Per-field upcoming treatments (#135, session #280) |

### Session #279 Reflexion — 2026-04-11
RULE: [2026-04-11] Before full-suite commit run, check `git status --short` for untracked `?? tests/test_*.py` files. Unimplemented test files cause suite failures — implement or delete before running.
| 2026-04-11 | 2692 | Farm comparison (#133) + knowledge unified search (#134, session #279) |

### Session #278 Reflexion — 2026-04-11
RULE: [2026-04-11] yield_model.predict_yield() `total_kg` already accounts for hectares — pass directly as projected_yield_kg, don't divide again.
| 2026-04-11 | 2669 | Seasonal yield forecast (#132, session #278) |

### Session #277 Reflexion — 2026-04-11
RULE: [2026-04-11] When current_task.md has unchecked steps but `git log` shows the commit message matches the task, the task is a ghost-committed session. Run tests to confirm green, then proceed immediately to backfill logging and pick next task. Do NOT re-implement.

| 2026-04-11 | 2662 | Agronomist tips knowledge base (#130, session #276 ghost) |

### Session #270 Reflexion — 2026-04-10
RULE: [2026-04-10] HealthScore fixture column name: `ndvi_mean` (not `ndvi_avg`). Grep db/models.py before writing fixtures.

### Session #269 Reflexion — 2026-04-11
RULE: [2026-04-11] At session start, cross-reference the most recent activity_log entry with `git log HEAD` commit message. If they don't match → fetch/pull needed or log was backfilled optimistically. Verify with `git log --oneline -5`.

### Session #268 Reflexion — 2026-04-10
RULE: [2026-04-10] When ghost recovery tests ALL pass on first run, go directly to self-critique → full suite → commit. Don't re-read implementation; only read if tests fail.

### Session #265 Reflexion — 2026-04-10
RULE: [2026-04-10] Ghost session with `feature.py` + existing `feature_v2.py`: check `api/__init__.py` for duplicate router registrations — FastAPI silently uses the first-registered; second is dead code.

### Session #263 Reflexion — 2026-04-10
RULE: [2026-04-10] Filter two tables by same datetime column: convert once (`datetime.combine(start_date, time.min)`), apply to both. FastAPI `date` Query param auto-validates ISO format + returns 422 on invalid input.

### Session #262 Reflexion — 2026-04-10
RULE: [2026-04-10] Ghost detection: check done.md AND sessions.json, not just activity_log.md. Task in done.md may be missing from sessions.json.

### Session #261 Reflexion — 2026-04-10
RULE: [2026-04-10] List-filter endpoint with Python-side params: DB query first (indexed params), then stacked Python list comprehensions. Guard: `if m.field and lower in [x.lower() for x in m.field]` for nullable JSON.

### Session #258 Reflexion — 2026-04-09
RULE: [2026-04-09] Before picking ANY backlog task, grep for target endpoint path AND feature keywords — backlog duplicates accumulate when sessions don't cross-check.
RULE: [2026-04-09] Per-entity scoped variants of global analytics: new pure function filtering by entity_id + Pydantic subclass + nested router with _get_parent validator + 6-7 tests. Duplicate + specialize, don't refactor global.

SKILL: add-nested-scoped-variant — pure function filtering by entity_id + Pydantic subclass adding identity fields + nested router with _get_parent validator
  WHEN: per-farm/per-field variant of an existing global analytics endpoint needed
  DONE: unknown parent 404, empty entity returns zero-defaults, populated entity excludes other entities' data, MAPE/metric matches known fixture

### Session #257 Reflexion — 2026-04-09
RULE: [2026-04-09] When testing "next HealthScore after treatment" delta logic, put each treatment sample on its OWN Field — otherwise later treatments on the same field pick up the earlier treatment's post-score and cross-contaminate deltas. Same trap applies to any temporal-next-event query over a shared parent entity.

### Archived Reflexions (#242-#258, 2026-04-08/09)
- RULE: [2026-04-09] Weather alert pure service: threshold check with severity tiers (moderate/critical) + action list. Keep detection pure, wire through existing CRUD router.
- RULE: [2026-04-09] When adding region-specific data (seeds, calendars), add a `region` param with default to existing functions — don't create parallel functions.
- RULE: [2026-04-08] Per-farm aggregate endpoints combining fields/treatments/scores: batch-fetch with `field_ids.in_()` first, then loop. Avoids N+1.
- RULE: [2026-04-08] Commit code BEFORE logging when context budget is low (<30%) — ghost sessions crash between commit and log write.
- RULE: [2026-04-08] Reasoning-execution gap: agents write correct plans then ignore them during execution. Invariant #4 (verify action matches plan) prevents this.
- RULE: [2026-04-08] `db.flush()` after `db.add()` before querying the same model in test fixtures — SQLAlchemy doesn't auto-flush on query in test context.
- RULE: [2026-04-08] HealthScoreOut.trend must be `str | None` — manually created ORM records may have None trend. Check Pydantic optionality vs ORM nullable when model_validate fails.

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
**FieldLark** (Advancing Eco Agriculture, 2026): regenerative-first AI agronomy chatbot trained on 19 years of field-proven biology/soil-health data. **Darli** (BIS Research, 2026): multi-language AI chatbot for small-scale farmers, personalized regenerative guidance. Both are direct WhatsApp/voice competitors — cultivOS differentiator remains Jalisco-specific TEK integration + sensor validation (FODECIJAL alignment score). (Source: BRAIN session #328)

## Ancestral Knowledge — Maya Milpa System

**Milpa**: maize + beans + squash polyculture, 3,500+ years on karst soils. Beans fix N, squash retains moisture. 160 species, ~20 indigenous soil types, 16 rain classifications (xok k'iin calendar). 75% of Maya farmers abandoning traditional practices — platform preservation has cultural value. Sources: FAO GIAHS, UC Press Elementa 2025, ScienceDirect.

## Reference Architectures

**AgriRegion** (arxiv 2512.10114): Region-aware RAG with geospatial metadata injection + region-prioritized re-ranking.

**AgriGPT** (arxiv 2508.08632): Tri-RAG (dense + sparse + multi-hop knowledge graph).

**Farmer.Chat** (Digital Green): 1M+ farmers, 16 languages. Voice: Whisper → translate → LLM → translate back → TTS. Key: translate-process-translate-back outperforms direct multilingual generation. Progressive onboarding. $0.35/farmer.


## Test Suite History

| Date | Tests | Note |
|------|-------|------|
| 2026-04-11 | 3014 | Health volatility + action plan (#177/#173, session #317) |
| 2026-04-11 | 3025 | Sensor data freshness (#175, session #318 background) |
| 2026-04-11 | 3034 | Regen practice adoption rate (#176, session #318 background) |
| 2026-04-11 | 3044 | Farm regional benchmark (#178, session #318/320 background) |
| 2026-04-11 | 3054 | Cooperative carbon summary (#179, session #319) |
| 2026-04-11 | 3063 | Risk-weighted field priority (#180, session #319/321 background) |
| 2026-04-11 | 3072 | Fertilizer recommendation for stress (#181, session #319 background) |
| 2026-04-11 | 3108 | WhatsApp-ready farm status (#185, session #323) |
| 2026-04-11 | 3118 | Cooperative FODECIJAL readiness score (#186, session #324) |
| 2026-04-11 | 3128 | Field 30-day health prediction (#187, session #325) |
| 2026-04-11 | 3137 | Cooperative disease outbreak risk aggregate (#184, session #327) |
| 2026-04-11 | 3146 | Organic treatment success rate by crop type (#189, session #329) |
| 2026-04-11 | 3161 | Annual farm performance summary (#188, session #330) |
| 2026-04-11 | 3180 | Field NDVI 90-day trajectory (session #333) |
| 2026-04-11 | 3198 | Cooperative weekly action plan aggregate (#192, session #337) |
| 2026-04-15 | 3489 | /frescura-sensores frontend page (#229, session #414) |

## Competitive Intelligence — FODECIJAL Positioning

**Hyperlocal agriculture** (Rest of World, Apr 2026): Western AI models fail in Global South (crop recognition gaps, forest mapping errors). Rikin Gandhi (FarmerChat): "Agriculture is hyperlocal." cultivOS differentiator: built on Mexican/LATAM data from day one — recommendations are calibrated, not extrapolated.

**Agent code churn** (GitClear 2024, arxiv 2604.00917): AI-generated code has 41% higher churn. cultivOS test suite (3000+ tests catching regressions) = scientific rigor differentiator for grant reviewers.

### Session #271 Reflexion — 2026-04-10
RULE: [2026-04-10] PROJECT.md and PROMPT.md branch name: trust `git branch --show-current`, not the docs. PROJECT.md drifts.

### Session #272 Reflexion — 2026-04-11
RULE: [2026-04-11] TDD means tests-run-red before implementation. Checkpoint: write tests → mark step 2 [x] → run tests → see red → THEN implement.

### Session #273 Reflexion — 2026-04-10
RULE: [2026-04-10] When creating a new dedicated router file, ensure the parent router file does NOT also define the same routes. Duplicate operation IDs only fail in full test suite, not isolation.

### Session #274 Reflexion — 2026-04-11
RULE: [2026-04-11] WeatherRecord NOT NULL columns: wind_kmh AND description. Grep nullable=False before writing fixtures.
RULE: [2026-04-11] When creating a router with a new tag name, add the tag to app.py's openapi_tags list in the SAME step — not after tests run.

### Session #275 Reflexion — 2026-04-11
RULE: [2026-04-11] First test for a service returning a dict should assert EXACT key names. "Key-schema assertion" pattern catches route/service key mismatch at TDD stage with zero implementation cost.

### Session #277b Reflexion — 2026-04-11
RULE: [2026-04-11] Ghost with ORM + tests + Pydantic but no endpoint: check seeds.py, then add SEED LIST + seed function + route endpoint + app.py startup call in sequence — these 4 are always missing together.

### Session #280b Reflexion — 2026-04-11
RULE: [2026-04-11] Non-regression: if test count drops after your changes, treat it as a failing test. Check count_after >= count_before before committing.

### Session #281b Reflexion — 2026-04-11
RULE: [2026-04-11] Multiple ghost tasks can queue up. After committing one ghost recovery, check current_task.md again before logging — it may contain a second ghost with pre-written code.

### Session #282 Reflexion — 2026-04-11
RULE: [2026-04-11] MAST FM-3.1 (premature termination) prevention: `grep "\- \[ \]" autoagent/memory/current_task.md`. Any output = task not done. Run before every verification gate.

### Session #283-#284 Reflexion — 2026-04-11
RULE: [2026-04-11] HealthScore fixture column name is `scored_at` (not `recorded_at`); there is no `ndvi_score` column. Grep before writing.
RULE: [2026-04-11] Staging is effectively committing (PostToolUse hook auto-commits + pushes). Do not stage until commit message is ready; check git log before any manual commit after staging.

### Session #289 Reflexion — 2026-04-11
RULE: [2026-04-11] PostToolUse hook may auto-commit before `git push` runs. Always `git log --oneline -3` BEFORE `git add` to establish baseline.
| 2026-04-11 | 2749 | Farmer daily briefing (#289) |

### Session #291 Reflexion — 2026-04-11
RULE: [2026-04-11] When spec mentions a column name that doesn't exist in ORM, grep an existing service that uses that model to find the correct column name and threshold pattern.
| 2026-04-11 | 2765 | Water stress early warning (#291) |

### Session #294b Reflexion — 2026-04-11
RULE: [2026-04-11] When comparing ORM datetime columns in Python, use `datetime` objects not `date` objects. Convert: `datetime(d.year, d.month, d.day)`.
| 2026-04-11 | 2796 | Farm health progress report (#294) |

### Session #296 Reflexion — 2026-04-11
RULE: [2026-04-11] Run `git log --oneline -5` at session start + cross-reference activity_log BEFORE writing current_task.md — prevents ghost backfill wasted context.
RULE: [2026-04-11] Ghost sessions that modify tracked files AND create untracked files show as both M and ?? in git status. Stage ALL changed files in one commit.
| 2026-04-11 | 2809 | Soil carbon baseline + projection (#145, session #296) |
| 2026-04-11 | 2819 | Cooperative portfolio health ghost recovery (#297) |

### Session #297 Reflexion — 2026-04-11
RULE: [2026-04-11] When background task notifications show stale test counts, the hook may have already committed. Run `git log --oneline -5` immediately.
| 2026-04-11 | 2830 | Cooperative portfolio (#144) + field timeline (#147, session #297) |

### Session #298 Reflexion — 2026-04-11
RULE: [2026-04-11] When adding `Optional[str]` Query param to a FastAPI route, always add `from typing import Optional` — missing import causes NameError at startup, not at test time.
| 2026-04-11 | 2830 | Field intervention timeline (#298) |

### Session #299 Reflexion — 2026-04-11
RULE: [2026-04-11] After a >5min full-suite run, check git log before committing — a concurrent instance may have committed during the wait.
RULE: [2026-04-11] TreatmentRecord required non-nullable fields: health_score_used, problema, causa_probable, tratamiento, costo_estimado_mxn, urgencia, prevencion, organic. `treatment_type` does NOT exist.
| 2026-04-11 | 2839 | Farm carbon audit (#299) |

### Session #312 Reflexion — 2026-04-11
RULE: [2026-04-11] Grep exact Farm ORM fields before writing fixtures: `grep -A15 "class Farm\b" src/cultivos/db/models.py`. `location` vs `municipality`/`location_lat` is a recurring fixture bug.
| 2026-04-11 | 2942 | Field soil health trajectory (#312) |

### Session #306 Reflexion — 2026-04-11
RULE: [2026-04-11] Ghost recovery with pre-checked steps in current_task.md: run tests first, skip reading implementation. Tests passing = code is correct.
RULE: [2026-04-11] "Vibe architecting" (arxiv 2604.04990): Before any new ORM model, route shape, or service boundary, add `ARCH DECISION: [what] — [why]` to current_task.md.
RULE: [2026-04-11] At budget <20%, if a test fails AND single retry also fails: Stage+commit as PARTIAL with failing test name in commit message. Debugging at <20% budget produces high-confidence wrong hypotheses.
| 2026-04-11 | 2891 | Alert frequency analysis ghost recovery (#306) |
| 2026-04-11 | 3137 | Cooperative disease outbreak risk (#184, session #327) |


### Session #315 Reflexion — 2026-04-11
RULE: [2026-04-11] Write the activity_log entry IMMEDIATELY after clearing current_task.md (step 4.6), not last. Post-commit logging fails when left to end of session.

### Session #319 Reflexion — 2026-04-11
RULE: [2026-04-11] Untracked files ≠ done. "Done" requires: tests green → staged → committed → pushed. Untracked files = ghost-premature-done anti-pattern.

### Session #322 Reflexion — 2026-04-11
RULE: [2026-04-11] Multi-task sessions are the primary cause of activity_log gaps. After commit + minimum log write (step 4.6), do NOT open backlog.md — the second task always steals the logging budget. SESSION COMPLETE GATE enforces this at the exact moment of temptation.

### Session #330 Reflexion — 2026-04-11
RULE: [2026-04-11] When a new aggregate endpoint needs CO2e totals, reuse compute_carbon_audit(farm, db) — never re-implement SOC math.

### Session #333 Reflexion — 2026-04-11
RULE: [2026-04-11] When a backlog task # collides with a concurrent session mid-build, commit your work without the # — descriptive commit message only. Leave the other session's untracked files untouched.
RULE: [2026-04-11] Trajectory services with mixed "higher/lower is better" metrics need a direction flag: `_direction(months, key, higher_is_better: bool)`.
| 2026-04-11 | 3180 | Field NDVI 90-day trajectory (session #333) |
| 2026-04-11 | 3225 | Cooperative 30-day health prediction (#195, session #340) |
| 2026-04-11 | 3233 | Cooperative sensor freshness rollup (#196, session #342) |
| 2026-04-11 | 3239 | Farm irrigation efficiency aggregate (#200, session #344 ghost backfill of commit 8752513) |
| 2026-04-11 | 3248 | Farm alert escalation backlog (#197, session #345) |
| 2026-04-11 | 3254 | FODECIJAL platform stats dynamic computation (orphan adoption, session #346) |

### Session #346 Reflexion — 2026-04-11
RULE: [2026-04-11] When `git status --short` shows ONLY untracked files after a long gap, follow up with `git diff --stat HEAD` — catches modified tracked files that truncated git status output hid.
RULE: [2026-04-11] Tier-1 emergency commit: when (a) isolated test subset is green, (b) 5+ concurrent pytest processes visible, (c) change is additive to disjoint files — skip full suite. Orphan tests already prove it works; non-regression risk is bounded by "additive + disjoint."
RULE: [2026-04-11] Ghost commit backfill is a legitimate WORK task (not skip-and-next). Recovery: (1) verify HEAD files match spec, (2) isolated tests green, (3) full-suite non-regression, (4) backfill done.md + activity_log + NORTH_STAR + remove backlog entry + clear current_task.md, (5) commit memory-only diff. ~12 tool calls, zero code changes.

### Session #340 Reflexion — 2026-04-11
RULE: [2026-04-11] When 3+ concurrent pytest processes are visible in `ps aux`, skip full-suite and trust targeted-file pytest. For orphan adoptions (isolated files + one additive route block), `pytest tests/test_new_file.py -q` is sufficient. Full-suite contention costs 10+ minutes with zero new signal.
RULE: [2026-04-11] On orphan adoption: run `git log --oneline -3` AFTER first test file read, BEFORE the long full suite — detects if a concurrent session already committed the same spec.
| 2026-04-12 | 3267 | Field crop calendar event log (#198 orphan adoption, session #347) |
| 2026-04-12 | 3275 | Cooperative crop diversity score (#199, session #354) |
| 2026-04-12 | 3281 | Cooperative annual report aggregate (#200, session #355) |
| 2026-04-12 | 3286 | Cooperative data completeness aggregate (#201, session #357) |

### Session #347 Reflexion — 2026-04-12
RULE: [2026-04-12] During orphan adoption, run `git status --short` once more BEFORE `git add` — concurrent sessions may have modified disjoint files that shouldn't be in your commit. After `git add <paths>` and before `git commit`, re-inspect staged files; use `git restore --staged <path>` to unstage anything outside your task scope.
| 2026-04-12 | 3313 | Cooperative FODECIJAL evidence pack (#208, session #366) |

### Session #366 Reflexion — 2026-04-12
RULE: [2026-04-12] PostToolUse auto-commit hook runs BETWEEN tool calls. If `git add` silently no-ops — run `git log --oneline -5` first. The hook likely already committed. Verify HEAD matches your intended work, then `git push` and log.
RULE: [2026-04-12] For pure-composition endpoints (compose 3+ existing compute_*() services), use `monkeypatch.setattr` on the imported names rather than building DB fixtures for all N underlying services. 5 tests in ~60 lines vs hundreds of lines of DB setup.
| 2026-04-12 | 3334 | Field NDVI-health correlation (#212, session #378) |
| 2026-04-12 | 3344 | Seed 10 more ancestral TEK methods (#216, session #384) |

### Session #384 Reflexion — 2026-04-12
RULE: [2026-04-12] When full-suite reports failures in API tests after adding ORM columns, check for a stale `cultivos.db` in the project root before assuming a Pydantic/route bug. The lifespan startup creates this file on first non-test run but doesn't migrate new columns; conftest uses in-memory DB. Fix: `rm cultivos.db` + re-run. Signal: re-running the isolated test already passes.

### Session #378 Reflexion — 2026-04-12
RULE: [2026-04-12] When backlog ≤2 autonomous tasks AND every remaining task has a stale claim, ADD a new backlog task and build it — not race on a claimed one. Scope new tasks to touch only disjoint standalone files (e.g. single-table HealthScore endpoints avoid db/models.py collision entirely).
RULE: [2026-04-12] HealthScore stores ndvi_mean, ndvi_std, thermal_max, thermal_min, stress_pct, soil_ph INLINE — any "correlate X against Y" endpoint over these metrics queries HealthScore ONLY. No NDVIResult/SoilAnalysis/ThermalResult joins needed. Simpler fixtures, zero join edge cases.

| 2026-04-12 | 3344 | BUG-A1 ancestral endpoint 500 fix (#386) — problems/crops None→[] coercion |
| 2026-04-12 | 3390 | #215 /historial-enfermedades frontend page (session #394) — predicted, suite running |

### Session #386 Reflexion — 2026-04-12
RULE: [2026-04-12] When a seed function explicitly passes `problems=method.problems`, SQLAlchemy `default=list` does NOT fire — explicit None bypasses the default and inserts NULL. If Pydantic declares the field as non-nullable `list[str]`, every GET breaks with ResponseValidationError. Prefer `field_validator(..., mode="before")` coercing None→[] — it backfills existing NULL rows too. (Source: BUG-A1)
RULE: [2026-04-12] Fastest path to exception under `raise_server_exceptions=False`: reproduce with TestClient(app, raise_server_exceptions=True) + `dependency_overrides[get_db] = lambda: db` + seed_fn(db). Full traceback pinpoints the exact Pydantic field — saves ~5 tool calls.

### Session #397 Reflexion — 2026-04-12
RULE: [2026-04-12] When composing regen_score = organic_pct * W1 + avg_health * W2, decide explicitly whether a month WITHOUT health data should produce a score. For milestone purposes: NO (organic-only month shouldn't satisfy threshold). For trajectory/historical: YES. If a shared util is extracted, it must expose BOTH policies.
RULE: [2026-04-12] When a backlog task lists N milestones by name, re-count the spec list before implementing. The spec is the source of truth — the test mirrors it, not vice versa.
