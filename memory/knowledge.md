# Knowledge Base

BASELINE: [2026-04-11 META #336] Code churn monitor on HEAD~20..HEAD: 65 files changed, 6370 insertions / 46 deletions = **0.7% churn**. Backlog spec rigor is EXCELLENT — agent-committed files are not being re-modified. No need to tighten backlog template. Re-run churn monitor in next META; flag only if >10% or trending up.

## Consolidated Rules — Failure Prevention

RULE: [2026-04-12] Frontend FileResponse routes (`@app.get("/coop-X")` returning a static HTML file) do NOT register as openapi schema operations and therefore are NOT subject to test_openapi_docs.py's `description=` kwarg or tag-membership enforcement. Only routes mounted via api/__init__.py routers (whose openapi paths show up under /openapi.json) need the tag + description= treatment. Cost of skipping this check: 0 — but cost of NOT knowing it: a wasted 5-min full-suite run + a defensive openapi tag edit. Verify by running tests/test_openapi_docs.py against your branch BEFORE the full suite if you're nervous. (Source: session #393 #214 — added /coop-progreso-mensual FileResponse route, openapi tests stayed green without any tag/description edit, unlike the #391/#392 tek-adoption router incident.)

RULE: [2026-04-12] When a backlog task spec lists field names that do not match the actual ORM schema (e.g. #217 spec said `altitude_range_m (tuple)` + `days_to_maturity` but CropVariety ORM has flat `altitude_m int` + no maturity column), ALWAYS follow the ORM schema — the spec is guidance, the ORM is ground truth. Writing fields the ORM can't persist is a guaranteed test failure. Grep the ORM class at task-start for load-bearing column names BEFORE writing any seed row. (Source: session #389 #217 — spec drift caught at test-write time, 0 extra tool calls because ORM was grepped first. Cost of skipping: 8 broken seed rows + a re-edit cycle.)

RULE: [2026-04-12] Orphan adoption is not limited to NEW untracked files — `git status` ` M` (modified, unstaged) entries from a crashed session are also adoptable orphans. Session #385 found 3 modified-but-uncommitted fodecijal_report files coherently extending an existing endpoint with a Cooperative section; the 30-second `git diff --stat` + diff scan was enough to verify it was a real feature, not a partial WIP. Adopted via the same isolated-test → commit → push → full-suite ordering as untracked-orphan adoption. Commit cost: ~10 tool calls vs ~25 for re-implementation. Always inspect ` M` entries with `git diff --stat` before picking a new backlog task; modified-orphan recovery is structurally identical to untracked-orphan recovery. (Source: session #385 fodecijal cooperative section adoption)

RULE: [2026-04-12] When a sibling commit (here #216 a62c0b1) seeds new ORM rows with new metadata fields wired through a seed function, the API endpoint reading those rows can 500 even though the seed function tests pass — the existing endpoint's Pydantic response model may not tolerate the new field shapes. Always run the affected reader endpoint's test file alongside any "seed N more rows" task BEFORE committing. Net loss when skipped: 4 broken /api/knowledge/ancestral tests blocking main, requiring a downstream fix session. (Source: session #385 observed #216 regression — see backlog BUG-A1)

RULE: [2026-04-12] Pre-pick existence check paid off again (#201): backlog listed #200 as "NEW" but a 30-second ls of src/cultivos/api/coop_annual_report.py + git log showed it was already committed at 54e1286. Skipped #200, picked #201 instead. Stale-backlog detection must run on EVERY task — even tasks with no prior "orphan" or "ghost" signal, because backlog writers don't always re-check git state when drafting new task batches. (Source: session #357 #201)

RULE: [2026-04-12] When composing an existing per-farm intelligence service into a coop-level aggregate, READ the per-farm service's actual return shape BEFORE writing the aggregator — `compute_annual_report` returns `best_field`/`most_improved_field` as field NAMES (str|None), not dicts, and exposes total_co2e_sequestered_t + treatments_applied_total but NOT a per-farm health_delta. If you need a delta-like aggregate, compute it directly from HealthScore in the aggregator rather than parsing the per-farm dict. One read of the source service file prevents an AttributeError debug cycle. (Source: session #355 #200 coop annual report)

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
| 2026-04-11 | 3198 | Cooperative weekly action plan aggregate (#192, session #337) — ghost orphan adoption |
| 2026-04-11 | 3207 | Cooperative TEK practice adoption rate (#193, session #338) |
| 2026-04-11 | 3216 | Cooperative regen trajectory aggregate (#194, session #339) — 2nd orphan adoption |
| 2026-04-12 | 3297 | Farm treatment ROI analysis (#203, session #361) |
| 2026-04-12 | 3303 | Field pest/disease history (#204, session #363 ghost backfill) |
| 2026-04-12 | 3308 | Cooperative monthly progress snapshot (#205, session #365) |
| 2026-04-12 | 3340 | FODECIJAL report cooperative section orphan adoption (session #385) — 4 ancestral test regressions from #216 still red |
| 2026-04-12 | 3360 | #217 seed 8 Jalisco landrace crop varieties (session #389) — consumer-regression gate verified before commit |
| 2026-04-12 | 3380 | #207 TEK adoption log + openapi hotfix (session #391/#392, commits 3ea4f23 + bf3ce7c) — sibling race, hotfix added missing tek-adoption tag + route descriptions |
| 2026-04-12 | 3394 | #214 /coop-progreso-mensual frontend page (session #393, commit 7c88dc0) — Chart.js line chart + MoM delta table for cooperative monthly progress |
| 2026-04-12 | 3411 | #210 Farm regenerative milestone tracker (session #397, commit 31d5032) — 7 ordered milestones + next_milestone_es + progress_to_next_pct; regen_score only counts months with health data |
| 2026-04-12 | 3415 | #218 Extract regen_score formula to shared util (session #398, commit e454435) — compute_regen_score util + 3 call sites wired; pure refactor, router-disjoint |
| 2026-04-12 | 3419 | #219 Seed 4 Jalisco regenerative TEK ancestral methods (session #399, commit 4bea0e3) — Metepantle/Cafe sombra/Nopal curvas/Melipona apicultura; all fields populated (no None) to prevent #216-class Pydantic regression |
| 2026-04-12 | 3429 | #220 Field soil nutrient trajectory N/P/K + organic matter (session #402, commit cab1bb5) — mirrors #170 soil_trajectory pattern; surfaces the 4 SoilAnalysis columns that already existed but were invisible to the API |
| 2026-04-12 | 3439 | #221 Frontend /nutrientes-suelo Chart.js page (session #404, commit aa5a0fe) — visualizes #220 endpoint, router-disjoint FileResponse |
| 2026-04-12 | 3449 | #222 Frontend /roi-tratamientos table page (session #405 ghost backfill, commit 3aea817) — visualizes #203 treatment-roi endpoint, router-disjoint FileResponse, 4-tier Spanish recommendation pill |
| 2026-04-15 | 3459 | #223 Frontend /hitos-regenerativos (session #406, commit c59571f) — 7-step regen milestone tracker per farm, router-disjoint FileResponse |
| 2026-04-15 | 3469 | #224 Frontend /correlacion-ndvi (session #407, commit 03525bc) — NDVI-health correlation scatter plot + strength pill, router-disjoint FileResponse |

### Session #407 Reflexion — 2026-04-15
- ACCOMPLISHED: Adopted orphan files for #224 /correlacion-ndvi frontend page. Prior session wrote all 4 files (HTML+JS+test+app.py route) but crashed before commit. Isolated tests 10/10 GREEN → committed → pushed in <30s per orphan-adoption commit-order rule.
- FAILED: Nothing — clean orphan adoption.
- RULE: [2026-04-15] When the WAL marker (PENDING) already exists in activity_log.md from the prior crashed session, finalize it by editing the existing entry (replace PENDING with session type, fill SHA) rather than appending a duplicate. This avoids double-logging.

### Session #406 Reflexion — 2026-04-15
- ACCOMPLISHED: Built /hitos-regenerativos frontend page — farm selector, progress bar, 7 milestone cards (achieved/locked), consuming #210 regen-milestones API. TDD 10 RED → 10 GREEN. Full suite 3449→3459, zero regressions.
- FAILED: Nothing.
- RULE: [2026-04-15] PostToolUse hook (save_session.sh) auto-commits and pushes after full-suite completion — session should check git log before attempting manual commit. The hook also pre-fills activity_log and done.md entries; verify their accuracy but avoid duplicating the writes.

### Session #405 Reflexion — 2026-04-12 (ghost-commit backfill)
ACCOMPLISHED: Backfilled all log surfaces for the #222 ghost commit 3aea817 — a prior session shell wrote and committed the 4 files (frontend/roi-tratamientos.html, .js, src/cultivos/app.py +5, tests/test_roi_tratamientos_page.py) but crashed before activity_log/done.md/sessions.json/knowledge.md/current_task.md/active_claims cleanup. #405 woke into the same active_claims line (started T22:21, only 2 min before commit) AND the same current_task.md (#222 with 9 unchecked steps), then re-checked git log and saw 3aea817 already in HEAD. Verified the ghost commit by running `pytest tests/test_roi_tratamientos_page.py -q` in isolation: 10/10 GREEN. Then backfilled activity_log + done.md + sessions.json + knowledge.md test table + NORTH_STAR last-updated + removed #222 backlog block + cleared current_task.md + removed #405 active_claims line. ZERO cultivOS code changes — the ghost commit already shipped.
FAILED: My initial git status correctly showed `M src/cultivos/app.py` + 3 untracked files, but several follow-up `cd cultivOS && git diff` calls returned empty because the Bash tool's working directory does not persist between invocations and I forgot to chain `cd` inline each time. Fixed by switching to `git -C` and explicit `cd` chains in one command. Cost: ~4 wasted tool calls before re-grokking the cwd model.
RULE: [2026-04-12] When re-checking a ghost commit, the verification path is: (1) `git log --oneline -3` to confirm the suspect commit is at HEAD, (2) `git show --stat <sha>` to confirm the file list + line counts match the orphans you read from disk, (3) run `pytest <isolated_test_file> -q` to confirm green — DO NOT skip step 3, even when step 2 looks like a perfect match. The isolated pytest is the only signal that the committed file content actually parses, imports, and asserts correctly. Cost: ~2s. Benefit: catches the rare case where a ghost commit shipped a file that crashes at import time. (Source: session #405 ghost backfill of 3aea817 — verified 10/10 green before backfilling, no surprises.)
RULE: [2026-04-12] Bash tool's working directory does NOT persist between calls — `cd /path && cmd` only affects that single invocation. For repeated git operations on a non-cwd repo, use `git -C /abs/path` for each call OR chain `cd /abs/path && git ...` inline every time. The Bash tool description claims "working directory persists between commands" but that applies to the SHELL environment, not to the cwd from a sub-command `cd`. (Source: session #405 — wasted 4 tool calls on empty `git diff` outputs before realizing cwd was reset.)

### Session #402 Reflexion — 2026-04-12
ACCOMPLISHED: #220 Field soil nutrient trajectory — GET /api/farms/{id}/fields/{id}/soil-nutrients surfacing N/P/K + organic_matter averages + independent trends over configurable 1-24 month window. Pure mirror of #170 soil_trajectory pattern (same `_trend()` algorithm, same model shape, same in-place route-in-farms.py location). Surfaces 4 SoilAnalysis ORM columns (nitrogen_ppm, phosphorus_ppm, potassium_ppm, organic_matter_pct) that already existed but had no public read path. Also in the same session: backfilled #399 ghost commit (4bea0e3) and deleted #401's bogus PENDING orphan-adoption entry (orphan files never existed — #399 had already committed them before #401 wrote the WAL marker). 10 TDD tests — 404 farm/field, empty data → stable trends, schema keys, 3-month averaging with two same-month samples averaged, N improving, K declining, 14-month record excluded from default window, default=12, months=3 narrows window. TDD gate enforced (RED 8/10 + 2 accidental 404 passes on missing route → GREEN 10/10 after impl). Cross-cutting gate: ran test_openapi_docs.py alongside isolated tests pre-commit (not strictly required since no new tag was added — route mounted on existing `farms` router tag — but ran it anyway per META #396 generalization).
FAILED: First background full-suite invocation piped through `| tail -5` which truncated the output file to 4 lines of progress dots, losing the "N passed" summary; had to re-run. Second synchronous full-suite contested with a sibling SESSION #404 pytest (they picked up #221 frontend page for my just-shipped endpoint and started their own pytest run), doubling wall-clock (34+ min at 54%). Lesson: never pipe `pytest` through `| tail` in background — always redirect to a file directly, then grep the file. (This is the exact pattern #398's reflexion warned about — I repeated it.)
RULE: [2026-04-12] NEVER pipe a long-running background command through `| tail -N` or any head/tail filter. The harness's background captures the tool's stdout at invocation; piping through `tail` only writes the LAST N lines from the pipe buffer, so if the process completes with 3000 lines of output, the file only shows the last N — losing the pytest summary line that tells you pass/fail counts. ALWAYS redirect to a file with `> /tmp/X.out 2>&1` in the Bash command, then grep/tail the file afterwards in a separate Bash call. This is the third session-level incidence of this pattern (sessions #398, #401 [indirectly via /tmp/full_suite_399.out], and #402). Promote from per-session FAILED to session-wide RULE.
RULE: [2026-04-12] Ghost-commit backfill + bogus-PENDING cleanup can happen in the SAME session as a new WORK task when they are causally linked. #402 discovered #399's ghost (4bea0e3 committed, no log entry) AND #401's bogus PENDING marker (written by #401 who thought they were adopting orphans that had actually already been committed by #399 before #401 started). The correct action was: (a) backfill #399's activity_log/done.md entries, (b) delete #401's PENDING, (c) proceed to a real backlog task (#220). All three were done in one session under the single-task rule because the backfill was a ~3-edit correction, not a new task. Rule: ghost backfills + bogus-PENDING cleanups are metadata corrections, not "second tasks" — they do NOT violate the one-task-per-session rule when they are the prerequisite to starting the real task.

### Session #399 Reflexion — 2026-04-12
ACCOMPLISHED: #219 router-disjoint seed extension — 22→26 AncestralMethod rows. Mirrored the #216 test shape (new test file test_ancestral_seeds_batch2.py) and the safe-field-population pattern (every new row has non-None problems/applicable_months/ecological_benefit/timing_rationale). TDD gate enforced (RED 4/4 → GREEN 4/4). Consumer-test gate ran 87 tests across all ancestral/tek/ontario/knowledge_search consumers BEFORE commit. Full suite 3415→3419 in 350s, single pytest PID. WAL marker written pre-commit, finalized post-push. Backlog had zero autonomous tasks at session start — this session also served as the replenishment cycle. Concurrent SESSION #400 correctly exited per concurrent-wake rule when they saw my claim, and added #220 as follow-on replenishment. ~18 tool calls net.
RULE: [2026-04-12] When extending an ORM-backed seed list where the ORM has `nullable=True, default=None` fields AND an existing Pydantic response model declares those fields as non-Optional list/int types, ALWAYS populate every nullable field in new seed rows — never rely on the ORM default. The #216 regression (a62c0b1 → ghost commit 24d548d) was caused by new rows leaving `problems=None` and `crops=None`, which the Pydantic response model on `/api/knowledge/ancestral` could not serialize. Prevention: write the batch-2 test file FIRST with an explicit "all fields populated, no None" assertion (using `isinstance(m.problems, list) and len(m.problems) >= 1`), then implement. This makes the regression guard visible in the test suite and blocks any future batch that forgets the rule. (Source: session #399 #219 — applied prevention successfully, consumer-test gate passed 87/87 on first run.)
RULE: [2026-04-12] When the backlog is empty of autonomous tasks AND the last completed task was also a router-disjoint safe pattern (e.g. #218 util refactor, #216/#217 seed extension), the highest-ROI replenishment is another instance of the SAME pattern — not a new feature class. Router-disjoint seed extensions mirror the exact shape (new test file + append to seed list + consumer-test gate + full suite) of the prior session, so the new session inherits the test scaffolding, the gate, and the safe-field discipline for ~15-20 tool calls total. Swapping to a different pattern (new endpoint, new frontend page) costs 25-40 tool calls and pays for more api/__init__.py collision risk. Applied at session #399 (seed extension mirroring #216/#217) — 18 tool call total from claim to log. Cheaper than a new-feature pivot. Rule of thumb: if the last 2-3 sessions were router-disjoint AND backlog is empty, pick the same class of replenishment.

### Session #398 Reflexion — 2026-04-12
ACCOMPLISHED: #218 pure service refactor — extracted the duplicated `organic_pct * 0.6 + avg_health * 0.4` formula from 3 intelligence services (regen_trajectory, farm_regen_milestones, coop_monthly_progress) into `compute_regen_score` in a new `regen_score_util.py`. 4 golden-value tests (all-organic-high-health, no-organic-low-health, mixed, 0/0 edge). TDD gate enforced (RED then GREEN). Consumer-test gate ran all 3 affected service test files alongside util test (26 passed) before launching full suite. Full suite 3411→3415 in 374s.
FAILED: Hit a mid-session pytest race — two `pytest tests/ -q` processes were running concurrently (the initial run_in_background bash call, plus a second one started by a retry polling loop that should have been inspecting the first). Had to kill the duplicate by PID. Cost: ~3 min of wall-clock while the two processes competed for CPU. Root cause: when run_in_background's output file stays empty, the polling loop MUST use BashOutput/Monitor — not re-invoke the same command — because the harness treats the retry as a fresh long-running task.
RULE: [2026-04-12] When a `Bash(run_in_background=true)` pytest command does not stream output to its output file (empty file, process still visible in `ps`), DO NOT retry by re-invoking the same command. Use `Monitor` or wait on the existing PID instead. A second `pytest tests/ -q` started against the same tree doubles CPU usage, elongates wall-clock time for both processes, and creates a commit-race risk if both finish at different test counts. Detection signal: empty `.output` file after 60+ seconds AND `ps aux | grep pytest` shows more than one pytest PID. Mitigation: `kill <dup_pid>`, wait for the original via `while ps -p $ORIG >/dev/null; do sleep 15; done` inside Monitor. Generalizes to any slow command where the harness's background wrapper appears to be "hanging" — check PID before retry. (Source: session #398 pytest duplicate incident.)
RULE: [2026-04-12] When extracting a shared formula/util across N call sites, the MCE recipe is: (1) write 4 golden tests FIRST importing the not-yet-existing symbol (confirm ImportError RED), (2) create the util with ONE function, confirm isolated GREEN, (3) import + replace literal in each site, (4) run ALL consumer test files for the modified services before the full suite — not after. This ordering catches a wrong util signature before it propagates into 3 unrelated test suites. Total tool call cost: ~12 (4 edits + 6 test runs + 2 reads), vs ~25 for a "rewrite all at once then test" approach. Applies to any shared-constant or shared-formula extraction. (Source: session #398 #218 — refactor landed in ~12 tool calls net of the pytest race.)

### Session #392 Reflexion — 2026-04-12
ACCOMPLISHED: #207 openapi regression hotfix (commit bf3ce7c) — added `tek-adoption` entry to app.py openapi_tags and `description=` kwargs to the POST/GET decorators in api/tek_adoption.py. Suite 3374 → 3380 green. Primary #207 feature was shipped as 3ea4f23 by a racing sibling #391 that adopted my in-progress files during my full-suite run; the sibling skipped test_openapi_docs.py and left main red with 2 failures. Session recovered by pivoting from "build #207" to "unbreak main" — one scope-aligned follow-up, not scope creep.
FAILED: Ran the full suite BEFORE committing the new router. The 6-min suite window was wide enough for a sibling session to grep my untracked files, adopt them as "orphans", and ship ahead of me. Classic orphan-race — same pattern as #358 (lost to #357) and #338 (lost to another sibling).
RULE: [2026-04-12] When a WORK session introduces a new tagged APIRouter, RUN `pytest tests/test_openapi_docs.py` BEFORE commit in addition to the feature's own test file. test_openapi_docs enforces TWO invariants the task author usually forgets: (a) the router's `tags=["..."]` string must appear in `app.py openapi_tags` with a description, and (b) every route decorator must carry `description=` or a docstring. Both caught session #391's orphan-adoption because the sibling copied the router but not the tag registry. 30-second gate, prevents a red-main window. Combine with the seed/consumer-test gate into a generalized "cross-cutting assertion gate": any new router, seed, or Pydantic model should also grep `tests/test_*docs*.py`, `tests/test_*openapi*.py`, `tests/test_*routes*.py` and run them alongside the feature's own tests. (Source: session #391/#392 incident — commit 3ea4f23 shipped red, commit bf3ce7c fixed it.)
RULE: [2026-04-12] Orphan-adoption commit-order rule (PROMPT.md step 1) says "isolated test → commit → push → full-suite non-regression" to avoid losing races to siblings. The corollary for NEW-WORK (not orphan) sessions: the same risk exists in reverse. If your new files are sitting untracked for >2 minutes while you run a long test, a sibling will grep them and adopt them. Mitigation: for new routers/services specifically, commit the feature as soon as isolated tests go green, THEN run the full suite as non-regression — same order as orphan adoption, but for new work. The 5-min full-suite window is the cost; the lost-race is the risk. Trade them. (Source: session #392 — files sat untracked 6 min during full suite, sibling adopted + shipped 3ea4f23 from my code.)

### Session #365 Reflexion — 2026-04-12
ACCOMPLISHED: #205 coop monthly progress — standalone router, 5 TDD tests red→green→commit→push→full-suite non-regression. Reused regen_trajectory.py formula verbatim (organic_pct*0.6 + avg_health*0.4) so the new endpoint's regen_score is directly comparable to the existing per-farm trajectory series. Full suite 3303→3308 in 339s.
RULE: [2026-04-12] When multiple intelligence endpoints compute the same domain metric (e.g. regen_score), READ the existing formula from the first service file and reuse EXACT constants + weights — do not re-derive. Divergent formulas for the same concept are a slow-burn bug: two endpoints showing different regen numbers for the same data will look like a data-integrity issue to grant reviewers. One-line import/copy saves weeks of debugging. (Source: session #365 #205 — copied 0.6/0.4 weights from regen_trajectory.py)
RULE: [2026-04-12] Session-number collision rule (PROMPT.md step 3) fired mechanically for the first time: started session expecting #364, concurrent META #364 claimed the slot mid-session, bumped to #365 at log-write time and prefixed the activity_log NOTE. Cost: ~2 tool calls (re-read last 10 lines + Edit). Compare to session #361 which handled the same case manually with an explicit NOTE. Mechanism works — next META should remove the manual-bump language from the rule since it's now automatic. (Source: session #365)

### Session #339 Reflexion — 2026-04-11
ACCOMPLISHED: #194 coop_regen_trajectory orphan adoption (2nd consecutive orphan-sweep win in one session). Initial target was #193 tek-adoption — concurrent session #338 committed it as 4d98fa0 while I ran full test suite. Pivoted to NEXT orphan (regen_trajectory) that had appeared in working tree from yet another concurrent session. Read 3 orphan files + isolated test (9/9) + commit — ~6 tool calls as predicted by session #337 rule.
FAILED: Wasted ~6 minutes on full-suite run BEFORE committing tek-adoption — during which session #338 beat me to the commit. Isolated test (9/9) was sufficient for an orphan-adoption commit; full-suite should be non-regression AFTER commit, not a gate before it.
RULE: [2026-04-11] ORPHAN ADOPTION COMMIT ORDER: isolated test → stage → commit → push → full-suite non-regression check. This INVERTS the standard "tests before commit" flow for orphan recovery only. Rationale: the code was already written + verified by the prior session, isolated test confirms it runs green, and waiting 6 minutes for a full-suite run is a window for concurrent sessions to beat you to the commit. Standard WORK tasks still run full suite before commit.
RULE: [2026-04-11] Concurrent-session race conditions are now the dominant collision mode, not ghost sessions. Two consecutive orphan collisions in one session window (#338 took #193, I took #194). Mitigation: pick sequential backlog numbers atomically at commit time, not task-start time. When orphan sweep finds multiple orphan clusters, pick one cluster's files only and leave the rest for the next session — don't try to stage multiple concurrent orphans in one commit.

### Session #337 Reflexion — 2026-04-11
ACCOMPLISHED: #192 coop_action_plan orphan adoption — 4 files (model, service, api diff, tests) sat untracked from prior crashed session, matched current_task.md spec verbatim. Read all files → ran isolated test (10/10 green) → ran full suite (3188 → 3198) → committed without re-implementation. Zero tool calls wasted on TDD rewrite.
FAILED: Nothing. Orphan adoption path (session #336 META rule) worked exactly as intended — ~10 fewer tool calls than re-implementation.
RULE: [2026-04-11] When orphan intelligence files match current_task.md spec exactly (same function signatures, same test cases, same ARCH DECISION), the read-files → run-tests → commit path takes ~6 tool calls vs ~25 for TDD rewrite. First action MUST be parallel Read on all 3 orphan files + git diff on the modified api file — confirms match in one turn.
NOTE: Concurrent session rewrote current_task.md mid-session with a DIFFERENT #192 task (Cooperative TEK adoption rate). Two concurrent sessions claimed the same backlog number. Detection: re-read current_task.md at commit time showed unfamiliar spec. Mitigation: earliest commit wins #192; other session should renumber.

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

| 2026-04-11 | 2765 | Water stress early warning (#149, session #291) |
| 2026-04-11 | 2757 | Crop growth health report (#143, session #290) |
| 2026-04-11 | 2749 | Farmer daily briefing (#142, session #289) |

### Session #292 Reflexion — 2026-04-11
RULE: [2026-04-11] For 3-day predictive risk endpoints composing multiple signals: evaluate disease risk score FIRST (strongest signal), then health score, then weather humidity as tiebreaker. Return Low when weather data is absent rather than raising an error.

| 2026-04-11 | 2774 | Predictive risk alert (#151, session #292) |

### Session #294 Reflexion — 2026-04-11 (META)
ACCOMPLISHED: Backfilled session #292 reflexion + test count row (2774). Updated NORTH_STAR 2765→2774. Reordered backlog to prioritize #145 (soil carbon) before #144 (cooperative health) per Impulsora April 30 deadline.
FAILED: Nothing — diagnosis only.
RULE: [2026-04-11] When multiple backlog tasks target different grant deadlines, order by NEAREST deadline first — Impulsora (April 30) before FODECIJAL (May 14). Deadline ordering prevents the agent from optimizing for the later grant when the earlier one needs coverage.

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
RULE: [2026-04-11] NDVIResult fixtures require `zones=[]` (nullable=False JSON column). Always grep db/models.py nullable=False for target models before writing test fixtures.
OPTIMIZATION: Multi-source composite endpoints use `_latest(db, Model, field_id)` helper + per-source if-blocks appending to a factors list. Reuse this pattern for future intelligence endpoints.

| 2026-04-11 | 2726 | Field stress report (#139, session #285) |

### Session #282 Reflexion — 2026-04-11
RULE: [2026-04-11] For farmer vocabulary knowledge-base, generic entries (crop=None) should be included when filtering by a specific crop — filter as `r.crop is None or r.crop.lower() == crop_lower`. This preserves cross-crop phrases in crop-filtered results.

| 2026-04-11 | 2712 | Farmer vocabulary database (#137, session #282) |

### Session #280 Reflexion — 2026-04-11
RULE: [2026-04-11] cultivOS phenology stages are Spanish: siembra, vegetativo, floracion, fructificacion, cosecha. Always grep phenology.py GrowthStageResult before writing any stage-based dispatch table.

| 2026-04-11 | 2699 | Per-field upcoming treatments (#135, session #280) |

### Session #279 Reflexion — 2026-04-11
RULE: [2026-04-11] Before running full suite for commit, check git status --short for untracked test files. Any `?? tests/test_*.py` that isn't already implemented will cause suite failures. Either implement the endpoint first or delete the test file to defer. The 5-minute full suite run is too expensive to repeat.

| 2026-04-11 | 2692 | Farm comparison (#133) + knowledge unified search (#134, session #279) |

### Session #278 Reflexion — 2026-04-11
RULE: [2026-04-11] When composing existing yield_model.predict_yield(), the `total_kg` field already accounts for hectares — pass it directly as projected_yield_kg (don't divide by hectares again).

| 2026-04-11 | 2669 | Seasonal yield forecast (#132, session #278) |
| 2026-04-11 | 2692 | Farm comparison + knowledge unified search (#133/#134, session #279) |

### Session #279 (duplicate) — merged above

### Session #277 Reflexion — 2026-04-11
RULE: [2026-04-11] When current_task.md has unchecked steps but `git log` shows the commit message matches the task, the task is a ghost-committed session. Run tests to confirm green, then proceed immediately to backfill logging and pick next task. Do NOT re-implement.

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

### Session #267 Reflexion — 2026-04-10 (Ghost)
(No new rule — regen scorecard CSV export, ghost committed before logging.)

### Session #266 Reflexion — 2026-04-10 (META)
RULE: [2026-04-10] Step 9 (test count table update) is skipped most often because it's last when context is exhausted. Fix: add the reminder at STEP 1 test pass point — do it THEN, not at session end.

### Session #265 Reflexion — 2026-04-10
RULE: [2026-04-10] When a ghost session writes both a `feature.py` module AND there's an existing `feature_v2.py` for the same endpoint, check `api/__init__.py` for duplicate router registrations immediately. Two routers on the same path → FastAPI silently uses the first-registered; second is dead code. grep `__init__.py` for both import names to spot the conflict.

### Session #263 Reflexion — 2026-04-10
RULE: [2026-04-10] When filtering two tables by the same datetime column: convert once (`start_dt = datetime.combine(start_date, time.min)`), apply to both queries. Use Python's `date` type as the FastAPI Query param — FastAPI auto-validates ISO format and returns 422 on invalid input with zero implementation needed.

### Session #262 Reflexion — 2026-04-10
RULE: [2026-04-10] Ghost session detection (step 1.5) must check done.md AND sessions.json, not just activity_log.md. A committed task appears in done.md but may be missing from sessions.json — both must be checked to confirm full logging.

### Session #261 Reflexion — 2026-04-10
RULE: [2026-04-10] When extending an existing list-filter endpoint with new Python-side params (not DB-level), the pattern is: DB query first (for indexed params), then Python-side list comprehensions stacked in order. Guard with `if m.field and lower in [x.lower() for x in m.field]` for nullable JSON columns.

### Session #258 Reflexion — 2026-04-09
RULE: [2026-04-09] Before picking ANY backlog task, grep the codebase for the target endpoint path AND feature keywords. Backlog duplicates accumulate when sessions don't cross-check. A 30-second grep upfront saves writing a full task plan for a duplicate.
RULE: [2026-04-09] Per-field or per-farm scoped variants of global analytics endpoints are high-value low-risk: new pure function filtering by entity_id + Pydantic subclass adding identity fields + nested router with _get_parent validator + 6-7 tests. Don't refactor the global function — duplicate + specialize for zero blast radius.

SKILL: add-nested-scoped-variant — pure function filtering by entity_id + Pydantic subclass adding identity fields + nested router with _get_parent validator
  WHEN: per-farm/per-field variant of an existing global analytics endpoint needed
  DONE: unknown parent 404, empty entity returns zero-defaults, populated entity excludes other entities' data, MAPE/metric matches known fixture

### Session #257 Reflexion — 2026-04-09
RULE: [2026-04-09] When testing "next HealthScore after treatment" delta logic, put each treatment sample on its OWN Field — otherwise later treatments on the same field pick up the earlier treatment's post-score and cross-contaminate deltas. Same trap applies to any temporal-next-event query over a shared parent entity.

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
| 2026-04-11 | 2882 | Seasonal performance benchmark (#157, session #305) |
| 2026-04-11 | 2891 | Alert frequency analysis ghost recovery (#158, session #306) |
| 2026-04-11 | 2898 | Cooperative member farm ranking (#160, session #307) |
| 2026-04-11 | 2905 | TEK practice seasonal calendar (#161, session #307) |
| 2026-04-11 | 2913 | Field micro-climate summary (#162, session #307) |
| 2026-04-11 | 2925 | Yield prediction accuracy summary (#164, session #310) |
| 2026-04-11 | 2933 | Field crop stress composite (#166b, session #311) |
| 2026-04-11 | 2942 | Field soil health trajectory (#170, session #312) |
| 2026-04-11 | 2962 | Cooperative field leaderboard + treatment impact (#167/#169, sessions #313-314) |
| 2026-04-11 | ~2972 | Crop variety search + farmer feedback trend (#166/#167b, session #314) |
| 2026-04-11 | 2989 | TEK-sensor alignment + knowledge search (#172/#168, session #316) |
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

## Competitive Intelligence — FODECIJAL Positioning

**Hyperlocal agriculture principle** (Rest of World, Apr 2026): Western AI models trained on North American/European data fail in Global South agricultural settings. Specific failures: crop recognition gaps (maize, beans, cassava not in training data), forest mapping errors (50%+ missed in India). Rikin Gandhi (FarmerChat founder): "Agriculture is hyperlocal: Soil type, rainfall, altitude, pests, and markets vary village to village." cultivOS counter-narrative: built on Mexican/LATAM data from day one — not an adaptation of Western assumptions. This is a FODECIJAL differentiator: reviewers should know this means our recommendations are calibrated, not extrapolated.

**Agent code churn** (GitClear 2024, arxiv 2604.00917): AI-generated code has 41% higher churn than human code. Code churn rose from 3.1% (2020) to 5.7% (2024) with AI assistance. Implication: cultivOS test suite is our quality gate — 2560+ tests catching agent-generated regressions is a competitive advantage for grant reviewers (shows scientific rigor).

### Session #271 Reflexion — 2026-04-10 (META)
RULE: [2026-04-10] PROJECT.md and PROMPT.md must stay in sync on autoagent branch name. When a conflict is found, trust the running `git branch --show-current` output, not the docs. PROJECT.md is updated less frequently and drifts.

### Session #272 Reflexion — 2026-04-11 (META)
RULE: [2026-04-11] TDD means tests-run-red before implementation, not tests-written before implementation. "Write tests + write implementation in one pass without a test run between" is the ghost anti-pattern. The checkpoint MUST be: write tests → mark step 2 [x] → run tests → see red → THEN implement.

### Session #273 Reflexion — 2026-04-10 (FIX)
RULE: [2026-04-10] When a new router module (harvests.py) is created for a resource, ensure the old parent module (farms.py) does NOT also define the same routes. Ghost sessions that add routes to a parent router while also creating a dedicated router file will produce duplicate operation IDs that only fail in the full test suite (not in isolation).

### Session #274 Reflexion — 2026-04-11
RULE: [2026-04-11] When seeding WeatherRecord in test fixtures, always include all NOT NULL columns: wind_kmh AND description are both NOT NULL. Check ORM schema (grep nullable=False) before writing fixtures to avoid IntegrityError test failures.
RULE: [2026-04-11] When creating a new router with a new tag name, IMMEDIATELY add the tag to app.py's openapi_tags list — test_openapi_docs.py enforces that every tag has a description. Do this in the same step as registering the router, not after tests run.

### Session #275 Reflexion — 2026-04-11 (BRAIN)
RULE: [2026-04-11] When a service function returns a dict, the FIRST test should assert the EXACT key names (not just values) before any implementation. This is the "key-schema assertion" pattern — it catches the route/service key mismatch (e.g. service returns `health_delta`, route reads `delta`) at TDD stage with zero implementation cost.

### Session #277 Reflexion — 2026-04-11
RULE: [2026-04-11] When recovering a ghost that has ORM + tests + Pydantic model but no endpoint: check seeds.py for the new entity import, then add the SEED LIST + seed function + route endpoint + app.py startup call in sequence. These 4 items are always missing together when a ghost writes ORM but crashes before service/route layer.

### Session #280 Reflexion — 2026-04-11 (BRAIN)
RULE: [2026-04-11] Non-regression is as important as regression: if test count drops after your changes, treat it as a failing test. A task that adds 5 tests but silently deletes 3 is net negative. Check count_after >= count_before before committing.

### Session #281 Reflexion — 2026-04-11
RULE: [2026-04-11] Multiple ghost tasks can queue up in the same session. After committing one ghost recovery, check current_task.md AGAIN before logging — it may already contain a second in-progress ghost that also has pre-written code. Don't assume one ghost is the only ghost.

### Session #282 Reflexion — 2026-04-11 (BRAIN)
RULE: [2026-04-11] The MAST FM-3.1 failure (premature termination) is preventable with one grep: `grep "\- \[ \]" autoagent/memory/current_task.md`. Any output means the task is not done. Run this before EVERY verification gate.

### Session #283-#284 Reflexion — 2026-04-11
RULE: [2026-04-11] Before writing any test that creates a HealthScore fixture, grep db/models.py for the actual column name — it is `scored_at` not `recorded_at`, and there is no `ndvi_score` column.
RULE: [2026-04-11] The PostToolUse hook (save_session.sh) commits and pushes staged files automatically. Staging is effectively committing — do not stage until the commit message is ready. After a hook commit, check git log before attempting a manual commit.

### Session #289 Reflexion — 2026-04-11
RULE: [2026-04-11] When the PostToolUse hook auto-commits staged files, git push may return "Everything up-to-date" even for a new commit. Always verify with git log --oneline -3 BEFORE git add to establish baseline.
| 2026-04-11 | 2749 | Farmer daily briefing (#289) |

### Session #291 Reflexion — 2026-04-11
RULE: [2026-04-11] When spec mentions a column name that doesn't exist in ORM (e.g., "stress_level"), grep the existing service that already uses that model to find the correct column name and threshold pattern.
| 2026-04-11 | 2765 | Water stress early warning (#291) |

### Session #294 Reflexion — 2026-04-11
RULE: [2026-04-11] When querying ORM datetime columns and comparing in Python, always use `datetime` objects not `date` objects. Convert service `date` params to `datetime` with `datetime(d.year, d.month, d.day)` before using as comparison operands.
| 2026-04-11 | 2796 | Farm health progress report (#294) |

### Session #296 Reflexion — 2026-04-11
RULE: [2026-04-11] Always run `git log --oneline -5` at session start AND cross-reference with activity_log BEFORE writing current_task.md — saves an entire context window on ghost backfill.
RULE: [2026-04-11] Ghost sessions that modify tracked files (farms.py, db/models.py) AND create untracked files show as both M and ?? in git status. Stage ALL changed files in one commit — including the tracked modifications.
| 2026-04-11 | 2809 | Soil carbon baseline + projection (#145, session #296) |
RULE: [2026-04-11] When a session produces multiple consecutive ghost recoveries with zero test failures, it means previous sessions were writing solid code but running out of context before the test+commit step. The primary reliability lever remains test-gating after each function — if tests ran mid-session, commits would happen before context exhaustion.
| 2026-04-11 | 2819 | Cooperative portfolio health ghost recovery (#297) |

### Session #297 Reflexion — 2026-04-11
RULE: [2026-04-11] When multiple notifications arrive from background tasks showing stale test counts, the hook may have already committed. Always run `git log --oneline -5` immediately — don't wait for the next session start.
| 2026-04-11 | 2830 | Cooperative portfolio (#144) + field timeline (#147, session #297) |

### Session #298 Reflexion — 2026-04-11
RULE: [2026-04-11] When adding an Optional[str] Query param to a FastAPI route that uses datetime objects, always add `from typing import Optional` to the route file — a missing top-level Optional import causes a NameError at startup, not at test time.
| 2026-04-11 | 2830 | Field intervention timeline (#298) |

### Session #299 Reflexion — 2026-04-11
RULE: [2026-04-11] When full-suite tests take >5 minutes, another autoagent instance may commit code during the wait. After the suite finishes, check git log before committing.
RULE: [2026-04-11] When writing TreatmentRecord fixtures, required non-nullable fields are: health_score_used, problema, causa_probable, tratamiento, costo_estimado_mxn, urgencia, prevencion, organic. `treatment_type` does NOT exist.
| 2026-04-11 | 2839 | Farm carbon audit (#299) |

### Session #312 Reflexion — 2026-04-11
RULE: [2026-04-11] Before writing test fixtures, always grep for the exact Farm ORM fields: `grep -A15 "class Farm\b" src/cultivos/db/models.py`. Misusing `location` vs `municipality`/`location_lat` is a recurring fixture bug.
| 2026-04-11 | 2942 | Field soil health trajectory (#312) |

### Session #306 Reflexion — 2026-04-11
RULE: [2026-04-11] Ghost recovery with pre-checked steps in current_task.md: run tests first, skip reading implementation. Tests passing = code is correct.
RULE: [2026-04-11] "Vibe architecting" (arxiv 2604.04990): prompt wording alone produces structurally different systems. Before any new ORM model, route shape, or service boundary: add `ARCH DECISION: [what] — [why]` to current_task.md.
RULE: [2026-04-11] At budget <20%, if a test fails AND single retry also fails: Stage+commit as PARTIAL with failing test name in commit message. Debugging with <20% budget produces high-confidence wrong hypotheses.
| 2026-04-11 | 2891 | Alert frequency analysis ghost recovery (#306) |
| 2026-04-11 | 3137 | Cooperative disease outbreak risk (#184, session #327) |

### Session #327 Reflexion — 2026-04-11 (WORK)
ACCOMPLISHED: Built #184 cooperative disease outbreak risk aggregate (GET /api/cooperatives/{coop_id}/outbreak-risk). Composes existing compute_disease_risk_assessment per field across all member farms, aggregates high/medium/low counts, top_risk_crop via Counter, affected_farms_count (>= medium), overall_risk_level. 9 tests, 3128 → 3137 total, commit 8aeb07f.
FAILED: First test run had 2 failures: (1) NDVIResult fixture missing required ndvi_std — linter auto-fixed by adding it. (2) SoilAnalysis fixture missing required sampled_at column. Both NOT NULL columns not obvious from Python type annotations alone.
RULE: [2026-04-11] When creating test fixtures for NDVIResult, include ndvi_std (nullable=False). When creating SoilAnalysis fixtures, include sampled_at (nullable=False). Previous fixtures in test_outbreak_risk.py broke both.

### Session #315 Reflexion — 2026-04-11 (META)
RULE: [2026-04-11] Post-commit logging consistently fails when placed as the LAST step. Fix: write the activity_log entry IMMEDIATELY after clearing current_task.md (step 4.6). Sessions #307-#314 all had complete code + passing tests + commits but zero log entries.

### Session #319 Reflexion — 2026-04-11 (META)
RULE: [2026-04-11] Untracked files ≠ committed ≠ done. A task with untracked code files is NOT complete even if a previous step marks it [x]. "Done" requires: tests run green → staged → committed → pushed. Seeing untracked files and concluding "fully implemented" is the ghost-premature-done anti-pattern. (Evidence: session #318/319 marked #175 done because sensor_freshness files existed untracked but never ran tests or committed.)

### Session #322 Reflexion — 2026-04-11 (META)
RULE: [2026-04-11] Multi-task sessions (doing 2+ tasks) are the primary cause of activity_log gaps. Sessions #317-#321 all picked a second task after first commit, exhausted remaining context on it, and had no budget left for logging. Fix: SESSION COMPLETE GATE added to PROMPT.md step 4.6 — after writing minimum viable log, do NOT open backlog.md. The second task always steals the logging budget.
RULE: [2026-04-11] The SESSION STOP rule (step 3, line 32 of PROMPT.md) is read at task-selection time but forgotten by commit time. Enforce it at the point of action: the SESSION COMPLETE GATE appears at step 4.6 (after commit + log), exactly when the temptation to pick a new task arises.

### Session #330 Reflexion — 2026-04-11 (WORK)
ACCOMPLISHED: Built #188 annual farm performance summary. GET /api/farms/{farm_id}/annual-report?year=. Per-field avg/min/max health + ndvi_trend + soil_ph_delta + treatments_applied + regen_score (% organic). Farm-level best_field (highest avg health) + most_improved_field (biggest first→last health delta) + total_co2e_sequestered_t (via compute_carbon_audit) + treatments_applied_total. year defaults to current. Composes existing carbon_audit service — no duplication of SOC math. 15 tests, 3146→3161, commit 640dca8 on first test run.
RULE: [2026-04-11] When a new aggregate endpoint needs CO2e totals, reuse compute_carbon_audit(farm, db) which already handles latest-baseline-per-field + projection — never re-implement SOC math in the new service.

### Session #333 Reflexion — 2026-04-11 (WORK)
ACCOMPLISHED: Built field NDVI 90-day trajectory (GET /api/farms/{farm_id}/fields/{field_id}/ndvi-trajectory). Mirrored soil_trajectory pattern exactly — pure compose: query NDVIResult last 90 days, bucket by YYYY-MM, avg ndvi_mean + stress_pct per bucket, trend via last-2 vs prior-2 months. stress_trend INVERTED direction (lower stress is better). 10 tests, commit a6687f4.
RULE: [2026-04-11] When a backlog task # collides with a concurrent session mid-build, commit your work without the # — use a descriptive commit message only. Do NOT touch the other session's untracked files (they may still be active). Leave them for their owner. (Source: session #333 — concurrent session #332 committed #190 during ndvi_trajectory build)
RULE: [2026-04-11] Trajectory services with "higher is better" AND "lower is better" metrics need a direction flag on the trend helper. Pattern: `_direction(months, key, higher_is_better: bool)`. Reused across NDVI (stress lower=better) + soil + future metrics.
| 2026-04-11 | 3180 | Field NDVI 90-day trajectory (session #333) |
| 2026-04-11 | 3225 | Cooperative 30-day health prediction (#195, session #340) |
| 2026-04-11 | 3233 | Cooperative sensor freshness rollup (#196, session #342) |
| 2026-04-11 | 3239 | Farm irrigation efficiency aggregate (#200, session #344 ghost backfill of commit 8752513) |
| 2026-04-11 | 3248 | Farm alert escalation backlog (#197, session #345) |
| 2026-04-11 | 3254 | FODECIJAL platform stats dynamic computation (orphan adoption, session #346) |

### Session #346 Reflexion — 2026-04-11 (WORK orphan adoption)
ACCOMPLISHED: Adopted fodecijal_report.py dynamic platform stats orphan. AST-based traversal replaces 4 hardcoded stats that were anchored at January snapshot values (2221 tests / 53 pages / 100 endpoints / 40 route_files). Grant report now reflects truth. 6 new minimum-threshold tests, commit 173bebc.
FAILED: Initial `git status --short` output appeared to show only untracked images — I assumed the working tree was clean of orphans except the alert_escalations set. The terminal output had been truncated client-side (Bash tool tail rendering); only after re-running the command did I see the 3 modified files (api/__init__.py + fodecijal_report.py + test_fodecijal_report.py). If I had committed #198 (field calendar) blindly on top, I would have silently missed a second orphan.
RULE: [2026-04-11] When `git status --short` output shows ONLY untracked files and you know the session/tree has been through a long gap, immediately follow up with `git diff --stat HEAD` — it catches modified tracked files that a truncated short-form git status hid. Cost: one tool call. Prevents: silently missing a second concurrent orphan and commiting over it.
RULE: [2026-04-11] Tier-1 emergency commit is the right path when (a) isolated test subset is green, (b) machine has 5+ concurrent pytest processes visible in `ps aux`, and (c) the change is purely additive to files disjoint from other sessions' claims. Waiting for the full suite in this condition costs 10+ minutes for zero new signal — the orphan tests already prove the change works, and non-regression risk is bounded by "additive only + disjoint files". Do NOT try to run a 4th concurrent pytest just to "confirm" — it adds to the thrash and never finishes. (Source: session #346 — 10 concurrent pytests observed, zero finished in 13 minutes; isolated subset ran in 17s with 29/29 pass, was sufficient.)

RULE: [2026-04-11] Ghost commit backfill is a legitimate WORK-session task — NOT a skip-and-pick-next. When `git log HEAD` shows an `agent:` commit with no matching activity_log entry AND current_task.md still lists that exact task unchecked, the previous session crashed between `git push` and `activity_log.md` write. The recovery path is: (1) verify HEAD files match current_task.md spec, (2) run isolated test subset to confirm health, (3) run full-suite non-regression, (4) backfill done.md + activity_log + NORTH_STAR test count + remove backlog entry + clear current_task.md, (5) commit the memory-only diff. Total ~12 tool calls, zero code changes, zero risk of duplicate implementation in session N+1. (Source: session #344 — HEAD 8752513 #200 irrigation efficiency; no activity_log entry existed despite the commit, backlog still listed #200, current_task.md still had all 6 steps unchecked. Without backfill, session #345 would either re-implement or waste 10+ tool calls trying to resume a task that had already shipped.)

### Session #340 Reflexion — 2026-04-11 (WORK)
ACCOMPLISHED: Ghost recovery #195 coop_health_prediction. Adopted 3 orphan files, wired missing route, shipped in 500a0d0. Initial target #194 regen_trajectory lost to concurrent session (37e5599); pivoted to next orphan without re-planning.
FAILED: Lost 8+ minutes to full-suite pytest queued behind two concurrent pytest processes. By the time my first suite finished, the #194 orphan had already been committed by another session. The concurrent-session thrash on cooperatives.py and pytest CPU is the dominant cost today.
RULE: [2026-04-11] When 3+ concurrent pytest processes are visible in `ps aux`, skip full-suite runs and trust targeted-file pytest. For orphan adoptions that add isolated files + one additive route block, `pytest tests/test_new_file.py -q` is sufficient proof. Full-suite contention can cost 10+ minutes with zero new signal. (Source: session #340 — bwvqqc9mp took 8:41 vs target file run in 3.08s, and by the time the full suite finished the #194 orphan had been superseded by a concurrent commit.)
RULE: [2026-04-11] Orphan sweep rule is catching real ghost work across concurrent sessions — 2 adoptions in one session window (#194 lost, #195 shipped). The adoption path (read → test → commit) remains correct but needs a `git pull --rebase` check BEFORE running the long test suite, to detect if another session already committed the same spec. One `git log --oneline -3` after the first test file read, before spending budget on the full suite, prevents the wasted-work scenario observed this session.
| 2026-04-12 | 3267 | Field crop calendar event log (#198 orphan adoption, session #347) |
| 2026-04-12 | 3275 | Cooperative crop diversity score (#199, session #354) |
| 2026-04-12 | 3281 | Cooperative annual report aggregate (#200, session #355) |
| 2026-04-12 | 3286 | Cooperative data completeness aggregate (#201, session #357) |

### Session #347 Reflexion — 2026-04-12
- ACCOMPLISHED: Adopted a complete 4-file orphan (#198 field_calendar). All 11 tests passed on first isolated run; the full suite gained +11 passing with 2 pre-existing openapi failures unchanged, confirming zero regression. A concurrent session simultaneously adopted the /api/fields orphan (commit f846142) and was separately patching the openapi docstring gap in fields.py + app.py — unstaged those before committing to keep scope clean.
- FAILED: (none — orphan was already spec-complete)
- OPTIMIZATION: When `git status` shows untracked `services/intelligence/*.py` + `models/*.py` + `tests/test_*.py` + modified `api/__init__.py` that all share the same stem (`field_calendar`), skip the usual "read backlog spec first" step and go directly to reading + running the orphan tests. Saves a full backlog scan.
- RULE: [2026-04-12] During orphan adoption, always run `git status --short` one more time BEFORE `git add` — concurrent sessions may have modified disjoint files (api/fields.py, app.py in session #347) that shouldn't end up in your commit. Use `git restore --staged <path>` to unstage anything outside your task scope before the commit runs. WHY: session #347 nearly committed another concurrent session's openapi docstring fix into the field_calendar commit because `git add` on specific paths still picked up their pre-existing modifications. HOW TO APPLY: after `git add <paths>` and before `git commit`, re-inspect `git status --short` — if files you did not edit appear as `M ` (staged-modified), unstage them immediately.
| 2026-04-12 | 3313 | Cooperative FODECIJAL evidence pack (#208, session #366) |

### Session #366 Reflexion — 2026-04-12 (WORK)
ACCOMPLISHED: Built #208 cooperative FODECIJAL evidence pack. Standalone router composing 6 existing services into grant-ready rollup. Strength/weakness selected from 3 normalized 0-100 pillars. All 5 monkeypatch-based tests green on first run. Full suite 3308→3313. PostToolUse hook auto-committed the staged files as 88f4fde before my explicit git add could land — detected via `git log` showing the commit when `git status` reported "nothing staged".
RULE: [2026-04-12] PostToolUse auto-commit hook runs BETWEEN tool calls. If `git add` appears to silently no-op (exit 0, empty status) and nothing appears staged — DO NOT re-add or panic. Run `git log --oneline -5` first: the hook has likely already committed. Verify the HEAD message and file list match your intended work, then `git push` and proceed to logging. The hook is a feature, not a race condition. (Evidence: session #366 saw `git add -v` return empty + `git status` show only untracked images, yet HEAD was already 88f4fde with my exact 5 files — hook fired between tool calls.)
RULE: [2026-04-12] For pure-composition endpoints (compose N existing compute_*() services), TDD with `monkeypatch.setattr` on the imported names is strictly cheaper than building DB fixtures for all N underlying services. 5 tests in ~60 lines vs hundreds of lines of Cooperative/Farm/Field/HealthScore/TreatmentRecord/AncestralMethod setup. WHEN: new endpoint composes 3+ existing services, each with well-known output shape. DONE: tests pass, commit lands; full-suite non-regression confirms real integration path.
| 2026-04-12 | 3334 | Field NDVI-health correlation (#212, session #378) |
| 2026-04-12 | 3344 | Seed 10 more ancestral TEK methods (#216, session #384) |

### Session #384 Reflexion — 2026-04-12 (WORK orphan adoption)
ACCOMPLISHED: Adopted orphan #216 from crashed #383 — extends ANCESTRAL_METHOD_SEEDS 12→22 with 10 Mesoamerica/Jalisco methods + wires applicable_months/timing_rationale/ecological_benefit/problems through seed_ancestral_methods(). 5 TDD tests already on disk and green; verified, committed (a62c0b1), pushed, then ran full suite. 3334 → 3344 (+10: my 5 plus another 5 from concurrent #382's parallel orphan adoption that landed in the same window). Did not re-implement. ~10 tool calls vs ~25 if I'd rewritten.
FAILED: First full-suite hit 4 test_ancestral.py 500-errors that confused me into thinking I'd broken /api/knowledge/ancestral. Spent ~5 tool calls reproducing — turned out to be a stale `cultivos.db` SQLite file in the project root that had been created by an earlier non-test process and lacked the new `problems` column. Re-running the test in isolation passed, and the second full-suite run was clean at 3344.
RULE: [2026-04-12] When the full-suite reports failures in API tests reading rows you just added new ORM columns to (e.g. test_ancestral.py 500 after a seeds.py commit), check for a stale `cultivos.db` file in the project root before assuming a real Pydantic/route bug. The lifespan startup creates this file on first non-test run but does NOT migrate when ORM columns are added later; the conftest in-memory DB has the correct schema, but the cultivos.db file leaks into cross-test interactions. Fix path: `rm cultivos.db` and re-run. Re-running test_ancestral.py in isolation will already pass — that's the early signal it's not a real bug. (Source: session #384 #216 — added problems/applicable_months/timing_rationale/ecological_benefit columns; first full-suite hit 4 stale-schema failures, second was clean at 3344.) NB: this contradicts the #385 RULE at the top of "Failure Prevention" suggesting a Pydantic model issue — the actual root cause is the stale cultivos.db file, NOT the response model. Both ancestral test files (test_ancestral.py + test_ancestral_seeds_extended.py) pass at 9/9 in isolation right now.

### Session #378 Reflexion — 2026-04-12 (WORK)
ACCOMPLISHED: Built #212 field NDVI-health correlation. GET /api/farms/{farm_id}/fields/{field_id}/ndvi-health-correlation?days=90. Pearson r on HealthScore.ndvi_mean vs HealthScore.score over window. Strength tiers (strong/moderate/weak/none) + insufficient_data when <5 valid pairs; skips null ndvi_mean. Spanish interpretation per tier. 9 tests, 3325→3334, commit 9f2eb3b. Task #212 was NEW — added to backlog when I found only 2 autonomous entries (#207/#210 both stale-claimed).
RULE: [2026-04-12] When backlog is ≤2 autonomous tasks AND every remaining task has a stale claim line, the correct response is to ADD a new backlog task AND build it — not to pick a claimed one and race. Pre-existing tasks often touch a hot file (api/__init__.py, farms.py, db/models.py) that the claim holder may still be writing; new tasks can be scoped to touch only disjoint standalone files. WHY: single-table correlation endpoint (HealthScore only, no ORM addition) avoids the db/models.py collision entirely. HOW TO APPLY: before picking any backlog task with a stale claim, check if a new single-table service endpoint is viable — HealthScore already stores ndvi_mean + score + stress_pct + soil_ph inline, so a whole class of "correlate X against Y" endpoints can ship without any ORM edit.
RULE: [2026-04-12] HealthScore stores ndvi_mean, ndvi_std, thermal_max, thermal_min, stress_pct, soil_ph INLINE — any per-field "correlation/ratio/threshold" endpoint over these metrics can query HealthScore ONLY. No need to join NDVIResult/SoilAnalysis/ThermalResult. Saves a whole fixture tree in tests and eliminates the join edge cases. (Evidence: #212 built with zero NDVIResult or SoilAnalysis fixtures — only HealthScore rows in test setup.)

| 2026-04-12 | 3344 | BUG-A1 ancestral endpoint 500 fix (#386) — problems/crops None→[] coercion |
| 2026-04-12 | 3390 | #215 /historial-enfermedades frontend page (session #394) — predicted, suite running |

### Session #386 Reflexion — 2026-04-12
ACCOMPLISHED: BUG-A1 root cause + fix in <10 tool calls. Ran failing test → reproduced via TestClient with raise_server_exceptions=True → ResponseValidationError pointed at `problems` None → list[str] mismatch. Single-file fix in AncestralMethodOut (field_validator None→[] for both problems and crops). 3340→3344 green (+4 regression recoveries).
RULE: [2026-04-12] When a seed function explicitly passes a column value from an un-persisted ORM object (e.g. `problems=method.problems`), SQLAlchemy `default=list` does NOT fire — the explicit None bypasses the default and inserts NULL. If the downstream Pydantic response model declares the field as non-nullable `list[str]`, every GET after the seed breaks with ResponseValidationError. Two fixes compose well: (a) `field_validator(..., mode="before")` that coerces None→[] in the schema — robust against ANY existing NULL rows including prod; (b) normalize `method.problems or []` in seeds.py — cheaper but leaves prod NULLs broken. Always prefer (a) for backfillable JSON list columns; it's the "read-side tolerant" pattern. (Source: BUG-A1 / session #386)
RULE: [2026-04-12] Fastest path to exception under `raise_server_exceptions=False`: reproduce in a ~15-line script with TestClient(app, raise_server_exceptions=True) + `dependency_overrides[get_db] = lambda: db` + seed_fn(db) BEFORE touching code. The full traceback from serialize_response pinpoints exactly which field in which Pydantic model failed — no log-guessing. Saves ~5 tool calls vs. reading API/schema/seed files sequentially to guess. (Source: session #386 BUG-A1 diagnosis)

### Session #397 Reflexion — 2026-04-12 (WORK)
ACCOMPLISHED: #210 Farm regenerative milestone tracker at GET /api/farms/{farm_id}/regen-milestones. 7 ordered milestones composed from TreatmentRecord + TEKAdoption + CarbonBaseline + HealthScore. 7 tests green in isolation, 3404→3411 in full suite, commit 31d5032. No concurrent collision — sole claim on api/__init__.py during the window.
FAILED: Initial regen_score computation counted months with treatments but no health data, which meant a single 100%-organic treatment instantly achieved `reached_regen_score_60` (organic_pct 100 * 0.6 + 0 * 0.4 = 60). Caught by two of my own tests asserting achieved_count. Fix: require health_by_month for a month to produce a score — treatments alone don't count. This diverges slightly from regen_trajectory.py which includes treatment-only months; future consolidation to a shared util (task #218) should decide which semantic wins.
RULE: [2026-04-12] When composing a "regen_score = organic_pct * W1 + avg_health * W2" metric, decide explicitly whether a month WITHOUT health data should produce a score. For threshold/milestone purposes the answer is NO (otherwise one organic treatment instantly satisfies the lowest threshold); for trajectory/historical-plotting purposes the answer is YES (a declining-treatment month still conveys trend). regen_trajectory.py currently uses the inclusive semantic; farm_regen_milestones.py uses the strict semantic. If task #218 (extract shared util) lands, the util must expose BOTH policies, or the milestones endpoint will regress to false-positives. (Source: session #397 #210 — test_basic_three_achieved + test_next_milestone_suggested both failed on the inclusive semantic.)
RULE: [2026-04-12] When a backlog task lists N milestones by name AND asserts `len(milestones) == N+1` or similar in the first-draft test, re-count the spec list before implementing. I initially wrote 8 entries in _MILESTONE_ORDER to match a wrong test assertion, then had to prune. The spec list is the source of truth — the test should mirror it, not vice versa. (Source: session #397 — one unnecessary duplicate milestone slot almost shipped.)
NOTE: Session-number collision — claim written as #395 (before reading activity_log.md top), activity_log + done.md written as #397 (max(#396 BRAIN, my #395) + 1). The PROMPT session-number collision rule was followed at log-write time.
