# Knowledge Base

BASELINE: [2026-04-16 META #426] Code churn monitor on HEAD~20..HEAD: 95 files changed, 4012 insertions / 51 deletions = **1.3% churn** (unchanged from META #417). app.py touched 30x in last 7 days but all additive FileResponse routes — not rework. Agent-committed frontend pages NOT being re-modified. Spec rigor remains excellent.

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

### Recent Reflexions — 2026-04-12 to 2026-04-15

RULE: [2026-04-15] WAL marker (PENDING) from crashed session: finalize existing entry, don't append duplicate. (#407)
RULE: [2026-04-15] PostToolUse hook auto-commits + pushes after full-suite. Check git log before manual commit. Hook pre-fills activity_log and done.md. (#406)
RULE: [2026-04-12] Ghost commit verification: (1) git log -3, (2) git show --stat, (3) pytest isolated test. Never skip step 3. (#405)
RULE: [2026-04-12] NEVER pipe background command through `| tail -N`. Redirect to file, grep separately. (#402)
RULE: [2026-04-12] When extending ORM seeds with nullable=True fields AND Pydantic non-Optional: populate EVERY field in new rows. (#399)
RULE: [2026-04-12] Duplicate pytest doubles CPU + commit-race risk. Don't retry background pytest — use Monitor or wait on PID. (#398)
RULE: [2026-04-12] Shared formula extraction: (1) golden tests RED, (2) create util GREEN, (3) wire consumers, (4) consumer tests BEFORE full suite. (#398)
RULE: [2026-04-12] New tagged APIRouter → run test_openapi_docs.py BEFORE commit. Frontend FileResponse routes exempt. (#392)
RULE: [2026-04-12] Commit as soon as isolated tests green, THEN full suite as non-regression — untracked files during suite = race window. (#392)
RULE: [2026-04-12] Reuse EXACT formula constants across endpoints — divergent formulas = data-integrity bug to reviewers. (#365)
RULE: [2026-04-11] Orphan adoption commit order: isolated test → stage → commit → push → THEN full suite. (#339)
RULE: [2026-04-11] Orphan adoption: read-files → run-tests → commit takes ~6 tool calls vs ~25 for TDD rewrite. (#337)
RULE: [2026-04-11] Composite scores from services: call functions, map urgency→score (none=100, low=75, moderate=50, severe=25). (#304)

### Archived Reflexions (#280-#306, 2026-04-11) — rules consolidated above
Key domain-specific rules preserved:
- Farm ORM fixture: `Farm(name=..., state="Jalisco", total_hectares=...)` — uses `state` not `location`
- NDVIResult fixtures require `zones=[]` (nullable=False JSON)
- cultivOS uses reportlab for PDF: io.BytesIO + SimpleDocTemplate
- FODECIJAL grant needs 4 evidence types: AI accuracy, farmer accessibility, longitudinal impact, financial ROI
- Farm-level ranking: `[compute_X(field, db) for field in fields]` → sort → wrap
- Farmer vocab filter: `r.crop is None or r.crop.lower() == crop_lower` for generic entries

### Archived Reflexions (#258-#301, 2026-04-09 to 2026-04-11) — rules consolidated above
Additional domain-specific preserved:
- Alert → Farm join: `db.query(Alert).join(Field).filter(Field.farm_id == farm_id)` (#301)
- Disease risk triggers: segment by `_DISEASES_BY_TRIGGER` dict keyed by factor name (#287)
- Predictive risk: disease score FIRST → health → weather tiebreaker. Low when no weather data (#292)
- Phenology stages are Spanish: siembra, vegetativo, floracion, fructificacion, cosecha (#280)
- HealthScore fixture column: `ndvi_mean` not `ndvi_avg` (#270)
- yield_model.predict_yield() `total_kg` already accounts for hectares (#278)

### Archived Reflexions (#191-#268, 2026-04-08 to 2026-04-10) — rules consolidated above
Additional preserved:
- Treatment delta tests: put each sample on its OWN Field to avoid cross-contamination (#257)
- Ghost detection: check done.md AND sessions.json, not just activity_log (#262)
- Duplicate router registrations: FastAPI silently uses first-registered (#265)
- `db.flush()` after `db.add()` before querying same model in test fixtures (#242-258)
- HealthScoreOut.trend must be `str | None` — check Pydantic optionality vs ORM nullable (#242-258)
- PostToolUse hook auto-commits staged files AND updates sessions.json/activity_log/done.md (#289)
- Full pytest suite takes ~34 minutes for 3400+ tests. Run targeted first. (#289)

SKILL: add-nested-scoped-variant — pure function filtering by entity_id + Pydantic subclass + nested router with _get_parent validator
  WHEN: per-farm/per-field variant of an existing global analytics endpoint needed
  DONE: unknown parent 404, empty entity returns zero-defaults, populated entity excludes other entities' data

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
| 2026-04-11 | 3014 | Action plan + health volatility (sessions #317) |
| 2026-04-11 | 3161 | Annual farm report (#188, session #330) |
| 2026-04-11 | 3254 | FODECIJAL platform stats (session #346) |
| 2026-04-12 | 3286 | Coop data completeness (#201, session #357) |
| 2026-04-12 | 3344 | BUG-A1 fix + ancestral TEK seeds (#386/#384) |
| 2026-04-12 | 3415 | Regen score util extraction (#218, session #398) |
| 2026-04-15 | 3489 | /frescura-sensores frontend (#229, session #414) |
| 2026-04-15 | 3499 | /preparacion-fodecijal frontend (#237, session #418) |
| 2026-04-16 | 3519 | /plan-accion frontend (#239, session #420) |
| 2026-04-16 | 3529 | /reporte-anual frontend (#232, session #421) |
| 2026-04-16 | 3509 | /prediccion-salud frontend (#238, session #419) |
| 2026-04-16 | 3587 | /resiliencia frontend (#234, session #423) |
| 2026-04-16 | 3597 | /alineacion-tek frontend (#240, session #424) |
| 2026-04-16 | 3607 | /benchmark-regional frontend (#235, session #425) |
| 2026-04-17 | 3627 | /alertas-clima frontend (#241, session #429 ghost backfill of #428) |
| 2026-04-17 | 3637 | /calendario-campo frontend (#242, session #430) |

## Competitive Intelligence — FODECIJAL Positioning

**Hyperlocal agriculture** (Rest of World, Apr 2026): Western AI models fail in Global South. cultivOS differentiator: built on Mexican/LATAM data from day one.
**Agent code churn** (GitClear 2024, arxiv 2604.00917): AI-generated code has 41% higher churn. cultivOS test suite (3400+ tests) = scientific rigor differentiator.

### Session #425 Reflexion — 2026-04-16
- ACCOMPLISHED: #235 /benchmark-regional frontend page. Farm selector, percentile big number with color ring, better_than_pct badge, own vs regional health bars. 10 tests RED→GREEN. Commit f87d2d9.
- FAILED: Nothing.
- RULE: [2026-04-16] Farm-only selector pages (no field cascade) are simpler variant — same pattern minus field select + field change listener. No new rules needed.

### Session #430 Reflexion — 2026-04-17
- ACCOMPLISHED: #242 /calendario-campo frontend page. Farm+field cascade + year picker, 12-month grid with heat-color buckets keyed by event count (0/1-2/3-5/6-10/>10), busiest_month border highlight, click-cell-to-expand per-month breakdown panel (health/treatments/observations/TEK), total_events + busiest_month name KPIs. Spanish month names array. 10 tests RED→GREEN, openapi_docs 7/7 GREEN. Commit 23ecfce.
- FAILED: Nothing.
- RULE: [2026-04-17] Year-picker frontend pages: dynamically populate `<select>` with currentYear and 4 prior years (5-element list) at JS init using `new Date().getFullYear()`; default selected = current year. Reusable for any page that needs an annual scope (calendar, annual report). Dovetails with existing month-picker pattern (#240) — same DOM idiom, different scale.
- RULE: [2026-04-17] Calendar/heatmap grid frontends: small `heatClass(count)` function with bucket thresholds + CSS classes (.heat-0..heat-4) is simpler than computing `rgba()` values inline. Buckets give designer control + survives theme changes. Same shape reusable for sensor-freshness color grids.

### Session #429 Reflexion — 2026-04-17
- ACCOMPLISHED: #241 /alertas-clima ghost-commit backfill. Claim sat stale 22h (crashed #428). Git investigation revealed all 3 "orphan" files had actually been committed in b9649ab (audit remediation batch #2) but never pushed and never logged. Session path: isolated pytest 10/10 GREEN, push 3 pending commits (fe63311, b9649ab incl. #241, e04524b Sentry hook), full suite 3627 passed 0 failed.
- FAILED: Initial orphan assumption wrong — `git status --short` did not show html/js/test as `??`, only Sentry-modified files. Should have checked `git ls-files` before assuming untracked. Cost: ~2 extra tool calls before discovering files were already tracked.
- OPTIMIZATION: For ghost-commit situations where backlog task still lists in current_task.md but route + files exist in HEAD: run `git log --oneline -S <feature_keyword>` FIRST to find the committing commit, then verify if it's been pushed and logged. 3-call backfill instead of 5-call orphan adoption path.
- RULE: [2026-04-17] When current_task.md has unchecked steps and `git status` shows no matching untracked files, the orphan may be a PUSHED-OR-PENDING ghost-commit (files tracked but commit unpushed/unlogged). Run `git log --oneline -S <keyword>` to locate the ghost commit, check `git log origin/<branch>..HEAD` for unpushed status, verify logs. Backfill is ~2 calls cheaper than orphan-adoption re-stage-commit path because the commit already exists.
- RULE: [2026-04-17] PostToolUse hook auto-commits unstaged `M` files when `git add` runs, bundling unrelated WIP into a hook-authored commit. Before staging anything, check `git status` for unrelated ` M` files — if present, commit or stash them explicitly yourself before `git add` on your scope, so the hook doesn't attribute the unrelated changes to your task. (Evidence: session #429 running `git add frontend/alertas-clima.*` triggered hook auto-commit of Sentry `M` files into e04524b, which was correct in content but a timing surprise.)

### Session #424 Reflexion — 2026-04-16
- ACCOMPLISHED: #240 /alineacion-tek frontend page. Farm+field cascade + month selector, score ring with color border, practice cards with sensor_support pill + evidence_es. 10 tests RED→GREEN. Commit 9680b33.
- FAILED: Nothing.
- RULE: [2026-04-16] When backlog spec says field is string enum but actual Pydantic model uses bool — always follow ORM/model (knowledge.md rule #2). sensor_support: bool mapped to Confirmado/Sin datos in JS.

### Session #423 Reflexion — 2026-04-16
- ACCOMPLISHED: #234 /resiliencia frontend page. Farm+field cascade, score ring with color border, 4 component bars, grade pill. 10 tests RED→GREEN. Commit ba6b2d7.
- FAILED: Nothing.
- RULE: [2026-04-16] Confirmed: component-bar pattern (comp-track + comp-fill divs with inline width%) reusable for any multi-pillar display — same structure as FODECIJAL readiness bars.

### Session #421 Reflexion — 2026-04-16
- ACCOMPLISHED: #232 /reporte-anual frontend page. Farm selector + year picker, 4 KPI cards, per-field table with NDVI trend pills. 10 tests RED→GREEN. Commit ca659cb.
- FAILED: Nothing.
- RULE: [2026-04-16] Frontend pages with year picker follow same cascade pattern but use yearSelect instead of fieldSelect — no additional complexity vs farm+field cascade.

### Session #419 Reflexion — 2026-04-16
- ACCOMPLISHED: #238 /prediccion-salud frontend page. Farm+field cascade, dual big numbers, trend arrow, confidence pill, risk flag. 10 tests RED→GREEN. Commit 069be6d.
- FAILED: Nothing.
- RULE: [2026-04-16] Farm+field cascade pages are now a stable, fast pattern — 5 steps, ~15 tool calls. No new rules needed; existing patterns hold.

### Archived Reflexions (#271-#346, 2026-04-10/11) — rules consolidated or in PROMPT.md
Key unique rules preserved:
- HealthScore fixture: `scored_at` (not `recorded_at`), no `ndvi_score` column (#283)
- TreatmentRecord non-nullable: health_score_used, problema, causa_probable, tratamiento, costo_estimado_mxn, urgencia, prevencion, organic. `treatment_type` does NOT exist (#299)
- WeatherRecord non-nullable: wind_kmh AND description (#274)
- Staging = committing (PostToolUse hook auto-commits). Check git log before manual commit (#284)
- Trajectory direction flag: `_direction(months, key, higher_is_better: bool)` (#333)
- Stale `cultivos.db` in project root causes false test failures after ORM changes — `rm cultivos.db` (#384)
- HealthScore stores ndvi_mean, ndvi_std, thermal_max, thermal_min, stress_pct, soil_ph INLINE — correlate queries need HealthScore ONLY (#378)
- Seed `problems=method.problems` with explicit None bypasses SQLAlchemy `default=list` → NULL in DB → Pydantic 500. Fix: `field_validator(..., mode="before")` coercing None→[] (#386)
- regen_score months WITHOUT health data: NO for milestones, YES for trajectory. Shared util must expose BOTH policies (#397)
- Pure-composition tests: `monkeypatch.setattr` on imported names, not DB fixtures for all N services (#366)
- RULE: Orphan adoption — when a crashed session left RED + untracked impl files, first check api/__init__.py: if the new module is in the import tuple but missing from `include_router()` list, the crash happened between the two edits. One-line fix ships GREEN. (#431)
