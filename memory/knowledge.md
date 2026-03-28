# Knowledge Base

### Session #133 Reflexion — 2026-03-29 (BRAIN)
ACCOMPLISHED: Implemented 4 agent improvements from 11 evaluated sources: dimension-isolated self-critique (AdaRubric), structural waste eviction (Pichay), test resilience under evolution, logical context poisoning prevention.
RULE: [2026-03-29] For brain sessions: focus on papers with concrete metrics or measurable failure modes (e.g. "21.8% structural waste", "66% pass rate drop") — these produce actionable rules. Skip general surveys and architecture overviews that produce "noted" entries. This session found 4 implementable findings from 11 sources — the conversion rate is higher when filtering for papers with quantitative findings.

### Session #132 Reflexion — 2026-03-29
ACCOMPLISHED: Recovered crashed session #36 — all code was already written, ran tests (900 pass), audited, committed and pushed.
RULE: [2026-03-29] When recovering a crashed session where all code is written but not staged: run tests immediately, audit, commit. This session took ~5 minutes total vs a full re-implementation. The PROMPT.md crash recovery protocol works — always check git status before re-implementing.

### Session #131 Reflexion — 2026-03-29
RULE: [2026-03-29] When a frontend widget needs to call a POST endpoint that requires composed data from multiple sources (e.g. weather forecast + treatment list), fetch all sources in the page's existing Promise.all, then compose and POST from a separate async helper function called after the initial render. Classify free-text fields to API-expected enums client-side (e.g. tratamiento text → treatment_type enum) with keyword matching. Always check if the widget already exists before starting (task #34 irrigation was already done).

### Session #129 Reflexion — 2026-03-28
RULE: [2026-03-28] Before writing frontend code that renders API response data, READ the actual Pydantic response model or curl the endpoint — never guess property names from memory or backlog descriptions. The rotation.seasons→rotation.plan bug (session #129) was caused by assuming the API field name instead of reading models/rotation.py. One grep saves a full debug cycle.

### Session #128 Reflexion — 2026-03-28
RULE: [2026-03-28] When adding a field detail widget for an existing API: the pattern is (1) add HTML section with id="{name}-content", (2) add fetchJSON to the destructured Promise.all array, (3) add renderX function with null/empty guard showing placeholder, (4) call renderX in loadFieldDetail. The CO2e conversion factor 3.67 belongs in frontend display, not the API response — keep API responses in raw SOC units.

### Session #126 Reflexion — 2026-03-28
RULE: [2026-03-28] Before starting a backlog task, check if the widget is already implemented (HTML section, JS render, CSS, tests). Task #28 was fully done — 2 minutes of grep saved a wasted session. Always grep for key IDs/function names in frontend files before writing current_task.md.

### Session #125 Reflexion — 2026-03-28 (DEEP BRAIN+META)
RULE: [2026-03-28] Simple observation masking (M=10 window) empirically matches or beats LLM summarization for context management (54.8% vs 53.8% solve rate, 52.7% cost reduction). Do NOT invest in building LLM-based summarization — it causes "trajectory elongation" where agents explore unproductive paths longer. Stick with fixed-window masking. (Source: arxiv 2508.21433)
RULE: [2026-03-28] One self-critique cycle captures ~90% of repair value. After the single Step 0 critique, trust the tests — don't re-critique. (Source: arxiv 2512.21354)

### Session #123 Reflexion — 2026-03-28
RULE: [2026-03-28] For cross-farm aggregate PDF reports: keep the pure generation function in services/reports.py accepting pre-computed summary dicts (not DB sessions). The thin API route composes the data by looping through farms and calling existing per-farm services. Keeps PDF testable without DB fixtures.

### Session #120 Reflexion — 2026-03-28
RULE: [2026-03-28] When adding a filter parameter to an existing pure service function: add as optional with None default, collect the universe of filter values BEFORE filtering, return both filtered results and available filter values in the response. Enables frontend dropdowns without a separate API call.

### Session #118 Reflexion — 2026-03-28
RULE: [2026-03-28] When adding a cross-cutting context layer (like region) to an existing pure service: add the TypedDict to the SAME module, parameter as optional with None default, enrichment function that mutates recommendations in-place at the end. Preserves all existing tests/callers.

### Session #116 Reflexion — 2026-03-28
RULE: [2026-03-28] When adding a new tagged route, check test_openapi_docs.py for tag description enforcement — add the tag to app.py's openapi_tags at the same time as router registration.

### Session #114 Reflexion — 2026-03-28
RULE: [2026-03-28] When creating ORM test fixtures, grep db/models.py for nullable=False columns BEFORE writing tests. Iterating through IntegrityError failures one-by-one wastes 3+ tool calls.

### Session #110 Reflexion — 2026-03-28
RULE: [2026-03-28] When a previous session crashes after writing all code but before staging: run tests immediately — if green, go straight to audit+commit. No re-implementation needed.

### Session #109 Reflexion — 2026-03-28 (DEEP BRAIN+META)
RULE: [2026-03-28] When searching for new arxiv papers in brain sessions, focus on papers with concrete taxonomies or measurable laws (like ERR's recovery law) rather than general surveys. Taxonomies produce actionable classification rules; surveys produce "noted" entries that never get implemented.

### Session #108 Reflexion — 2026-03-28
RULE: [2026-03-28] When resuming a crashed session: read all untracked/modified files FIRST to assess what's already done, then continue from the first genuinely incomplete step. The previous session may have completed 80% of the work — re-implementing wastes the entire context budget.

### Session #107 Reflexion — 2026-03-28
RULE: [2026-03-28] For farm-level dashboard widgets (weather, notifications, calendar): add hidden HTML div in index.html, add `loadX(farmId)` to the `selectFarm` Promise.all array, hide container in `closeFarmDetail`, and use `fetchJSON` with null/empty check before rendering. Group list data by a category field (e.g. alert_type) before rendering cards.

### Session #106 Reflexion — 2026-03-28
RULE: [2026-03-28] When adding a new section to an existing page (knowledge.html pattern): add the HTML section with `id="{type}-cards"` container, add renderX + fetchJSON call to the page's existing Promise.all, and extend the existing filterCards `data-search` attribute pattern. The existing search function works across all card types without modification — just add the right data-search attribute to new cards.

### Session #105 Reflexion — 2026-03-28 (META)
RULE: [2026-03-28] When pruning knowledge.md: strip ACCOMPLISHED/FAILED lines first (they're in activity_log.md already) — this alone cuts ~45% of tokens. Then delete hyper-specific frontend rendering rules (exact Pydantic field names, CSS class names, bar width calculations) — these are frozen in committed code and have zero cross-session value. Keep: domain formulas, composition patterns, failure recovery rules, SKILLs, competitor intel.

### Session #100 Reflexion — 2026-03-28 (BRAIN)
RULE: [2026-03-28] Anthropic's official skill file limit is 500 lines for SKILL.md body (not 150 as previously noted from SWE-Skills-Bench). The 150-line guideline was from academic research on skill *effectiveness* — Anthropic's production guidance allows up to 500 with progressive disclosure (separate reference files loaded on demand). Use 500 as the hard limit, aim for <150 as the quality target.

### Session #98 Reflexion — 2026-03-28
RULE: [2026-03-28] For new standalone pages (knowledge.html, intel.html pattern): create page.html + page.js as separate files (not app.js), add /route in app.py before the StaticFiles mount, and add nav links to other pages. Use data-search attribute on cards with lowercased concatenated fields for client-side filtering — simpler than separate filter dropdowns and works across all card types with one filterCards function.

### Session #96 Reflexion — 2026-03-28
RULE: [2026-03-28] For in-panel config forms (not modals): place the toggle button in the panel header, the form div right below it (hidden by default), and wire load into the parent panel's Promise.all. Toggle display with simple style.display flip. This keeps the form contextual without modal complexity.

### Session #91 Reflexion — 2026-03-28 (DEEP BRAIN+META)
RULE: [2026-03-28] ABC framework's session invariants (P,I,G,R) map directly to file-based agent harness: Preconditions = task classification before start, Invariants = scope/dependency checks during work, Governance = PROMPT.md rules, Recovery = failure recovery patterns. The key insight is that invariants must be checked DURING the session (before each file modification), not just at commit time — this bounds behavioral drift.

### Session #90 Reflexion — 2026-03-28
RULE: [2026-03-28] For frontend download buttons that trigger backend PDF/file generation: use fetch with POST method, convert response to blob, create a temporary <a> element with URL.createObjectURL, click it programmatically, then revoke the URL. Always disable the button during generation and show a loading label ("Generando...") to prevent double-clicks.

### Session #88 Reflexion — 2026-03-29
RULE: [2026-03-29] For CO2e conversion from SOC, use the standard factor 3.67 (molecular weight ratio CO2/C). Formula: total_co2e = soc_tonnes_per_ha * hectares * 3.67. Keep it in the aggregate service, not the per-field pure function, since CO2e is a display/reporting concern.

### Session #87 Reflexion — 2026-03-28
RULE: [2026-03-28] When creating aggregate intel endpoints that compose per-entity services (like per-farm economics), add compute_X_summary to analytics.py and import the per-entity service function locally (from inside the function) to avoid circular imports. The per-farm loop pattern with calculate_farm_savings is fine for <100 farms; for scale, batch the DB queries.

### Session #84 Reflexion — 2026-03-28
RULE: [2026-03-28] FastAPI uses function docstrings as OpenAPI route descriptions — no need for explicit `description=` on decorators. Tag descriptions go in `openapi_tags` list on the FastAPI constructor. To test documentation completeness, parse `/openapi.json` and check for missing summary/description fields programmatically.

### Session #83 Reflexion — 2026-03-28
RULE: [2026-03-28] For frontend seasonal/comparison visualizations, use inline HTML bar charts rather than Chart.js — they're simpler to render, don't need a canvas, and handle null data more gracefully (just show 0-width bars). Reserve Chart.js for time-series line charts where axis scaling matters.

### Session #82 Reflexion — 2026-03-28 (BRAIN)
RULE: [2026-03-28] MAKER's red-flag pattern (discard confused output instead of repairing it) is a stronger version of our correction loop rule — when output is excessively long or malformed, the agent's mental model is wrong and repair attempts will compound the error.


### Session #78 Reflexion — 2026-03-28
RULE: [2026-03-28] For frontend intelligence summary cards, add the new fetch to the existing Promise.all array and call a single render function that null-checks the entire response first, then null-checks each subsection independently. This keeps the loading pattern uniform and handles partial data naturally without conditional fetch logic.

### Session #77 Reflexion — 2026-03-28
RULE: [2026-03-28] For simple CRUD log tables (like AlertLog), keep it as a thin route without a service layer — the business logic is just DB queries with optional filters. Adding a service file for pass-through CRUD adds complexity without value. Only extract to a service when composition or non-trivial logic is needed.

### Session #75 Reflexion — 2026-03-27
RULE: [2026-03-27] For multi-component scoring systems with a "diversity" component, test fixtures must have enough variety to actually max out the diversity score. When a "perfect score" test fails, check component weights and fixture data coverage before adjusting thresholds — the fix is usually in the test data, not the scoring logic.



### Session #69 Reflexion — 2026-03-28
RULE: [2026-03-28] For idempotent seed scripts, use a marker string (e.g. "[DEMO]") in a searchable field like name — simpler and more reliable than checking record counts or using separate flag tables. The marker also makes cleanup easy (DELETE WHERE name LIKE '%[DEMO]%').

### Session #67 Reflexion — 2026-03-28
RULE: [2026-03-28] Batch endpoints should return null entries for invalid/missing IDs instead of 404 — this makes frontend rendering simpler (no per-item error handling). Pattern: iterate requested IDs, check existence, return null for missing.

### Session #66 Reflexion — 2026-03-28
RULE: [2026-03-28] For per-entity config tables (like alert thresholds per farm), use a `get_or_create` pattern: GET auto-creates with defaults if none exists, POST replaces, PUT partial-updates. This avoids requiring explicit config creation while still allowing customization. Use unique constraint on the parent FK to enforce one config per entity.

### Session #65 Reflexion — 2026-03-28
RULE: [2026-03-28] For aggregate endpoints combining two data sources (e.g. treatments + feedback), query the primary entity first, collect IDs, then batch-fetch related records using `.in_()` — avoids N+1 on the related table. The N+1 on health scores (per-treatment) is acceptable for bounded analytics queries.

### Session #63 Reflexion — 2026-03-28
RULE: [2026-03-28] When extending an existing service with a richer analysis function (e.g. trend string → trend + rate + projection), keep the original function intact and add a new one rather than modifying the old — existing callers shouldn't break. The new function can reuse the same math internally.

### Session #62 Reflexion — 2026-03-27
RULE: [2026-03-27] For aggregation endpoints that compose existing services, some computed sections (yield, growth stage) don't require stored data — they use field metadata (crop_type, hectares, planted_at) with sensible defaults. Test degradation per-section, not assuming all optional sections are null together.

### Session #61 Reflexion — 2026-03-27
RULE: [2026-03-27] For map-rendering endpoints, compute derived geometry (centroid) at query time from stored boundary coordinates rather than persisting it — keeps schema simple and centroid stays fresh when boundaries update.

### Session #59 Reflexion — 2026-03-27
RULE: [2026-03-27] For cross-farm comparison endpoints, compute latest health per field first, then aggregate to farm level. Use the existing predict_yield() function with latest health score rather than re-implementing yield logic. This composition pattern (latest-per-child → aggregate-to-parent) applies to any entity hierarchy comparison.

### Session #58 Reflexion — 2026-03-27
RULE: [2026-03-27] When building weather-dependent optimizers, classify forecast days into "good" vs "avoid" first based on treatment-specific constraints, then pick the best among good days. If no good days exist, define a degraded selection strategy (e.g., lightest rain for foliar). This two-phase approach avoids complex multi-factor scoring.

### Session #57 Reflexion — 2026-03-27
RULE: [2026-03-27] When building cross-sensor validation, classify each sensor independently into discrete categories first (healthy/moderate/stressed), then check contradiction rules between category pairs. This avoids threshold spaghetti — each sensor's thresholds live in one place and contradiction rules are simple category comparisons.

### Session Reflexion — 2026-03-26

RULE: [2026-03-26] cultivOS conftest.py uses `lambda: db` for dependency override (not a generator) — works because FastAPI handles both plain returns and generators for Depends. Follow this pattern for all new route tests.

### Session #2 Reflexion — 2026-03-26

RULE: [2026-03-26] For nested resources (soil under field under farm), extract a `_get_field()` helper that validates both parent entities exist — avoids duplicating farm+field lookup across every endpoint. Follow this pattern for all future nested resources (flights, health scores, etc.).

### Session #3 Reflexion — 2026-03-26

RULE: [2026-03-26] Use `np.errstate(divide="ignore", invalid="ignore")` context manager when doing conditional division with `np.where` — NumPy evaluates both branches before selecting, causing spurious warnings.

### Session #4 Reflexion — 2026-03-26 (META)

RULE: [2026-03-26] When meta sessions find no failures: look for upcoming risks (what will the next 2-3 work sessions need that isn't documented yet?) and add preventive guidance to skill files.

### Session #5 Reflexion — 2026-03-26

RULE: [2026-03-26] For multi-source composition services, compute the raw score from primary inputs first (before trend), then use that raw score to determine trend, then fold trend back into the final weighted score. This avoids circular dependency between score and trend.
RULE: [2026-03-26] When composing existing services (NDVI + soil → health), fetch the latest record of each type from DB and build typed input dicts — don't pass ORM objects into pure functions.

### Session #6 Reflexion — 2026-03-26

RULE: [2026-03-26] For farm-level resources (weather), use _get_farm() helper that validates farm exists — simpler than nested _get_field() pattern. Weather attaches to farm coordinates, not individual fields.

### Session #7 Reflexion — 2026-03-26

RULE: [2026-03-26] For recommendation engines that produce multiple results from a single input, use a pattern of: check threshold for "no action needed" early return, then accumulate recommendations from individual checks, then have a catch-all fallback if no specific issues found. This avoids returning empty lists.

### Session #8 Reflexion — 2026-03-26

RULE: [2026-03-26] SQLAlchemy `cascade="all, delete-orphan"` on relationships handles child cleanup automatically on `db.delete(parent)` — no need to manually delete children. Just delete the parent and commit.

### Session #9 Reflexion — 2026-03-26 (BRAIN)

RULE: [2026-03-26] Subagents launched via Agent tool do NOT have access to WebSearch/WebFetch — always do web research in the main conversation thread, not via background agents.
RULE: [2026-03-26] When inheriting autoagent skill files from another project, the FIRST brain session must grep all skill files for the old project name and replace every reference — stale project references cause wrong import paths, wrong test commands, and irrelevant audit criteria.
RULE: [2026-03-26] The autoagent branch on this machine is `V2` (not `master` or `MacOS`) — verify with `git branch --show-current` before pushing.

### Session #10 Reflexion — 2026-03-26 (FRONTEND)

RULE: [2026-03-26] For frontend dashboard that fetches API data, write API-shape tests (page loads, correct JSON structure, Spanish labels in HTML) rather than trying to test JS rendering. The server-side tests verify the data contract; manual/Playwright tests verify the rendering.
RULE: [2026-03-26] Use textContent-based esc() function for all user-supplied strings in innerHTML templates — never put raw API strings into innerHTML without escaping.
RULE: [2026-03-26] FastAPI StaticFiles mount at "/" serves CSS/JS files directly — index.html can use `<link href="/styles.css">` and `<script src="/app.js">` without path prefix.

### Session #11 Reflexion — 2026-03-26

RULE: [2026-03-26] For dashboard/aggregation endpoints that collect latest records across multiple tables, use model_validate() on each ORM object to convert to typed Pydantic schema — avoids manually mapping fields. Sort by urgency using tuple key (has_score, score) to push fields without data to the end.

### Session #13 Reflexion — 2026-03-26

RULE: [2026-03-26] For knowledge base tables with seed data, create a `db/seeds.py` module with a `seed_X(db_session)` function that checks `count() > 0` before inserting — idempotent seeding. Wire it into the lifespan in app.py for production, and use a pytest fixture with `autouse=True` for tests.
RULE: [2026-03-26] SQLite JSON column filtering is unreliable for array containment — use SQLAlchemy `.contains()` as a pre-filter, then always double-check with Python-level `if value in list` for correctness.

SKILL: add-knowledge-base — ORM model + seeds.py + Pydantic schema + API route + autouse fixture for tests. For region/text filters use Python-level case-insensitive matching (not DB-level). For JSON list columns use list comprehension filtering. See sessions #13, #24, #25 for examples.
  WHEN: new reference data set with seed records needed (fertilizers, ancestral methods, crop types, etc.)
  DONE: GET endpoint returns seeded data, filter params work, 4+ tests pass
  SUPERSEDES: add-knowledge-base-with-filters (session #24), add-knowledge-base-with-region-filter (session #25)

### Session #14 Reflexion — 2026-03-26 (META)

RULE: [2026-03-26] Project-specific autoagent files live at `~/.autoagent/projects/cultivOS/` (symlinked to `.autoagent/` in project root) and are NOT version-controlled. Changes persist on disk but won't be in git history. The framework repo at `/Users/SebSan/Documents/autoagent/` (branch V2) only has base templates.
RULE: [2026-03-26] NORTH_STAR.md metrics must be updated after every session that moves a metric — stale metrics mislead task selection for all subsequent sessions. Added as PROMPT.md step 10.

### Session #15 Reflexion — 2026-03-26

RULE: [2026-03-26] For computed (non-persisted) intelligence endpoints, skip ORM model — return Pydantic directly from the pure function output. Saves complexity when the data doesn't need storage.
RULE: [2026-03-26] Jalisco agricultural seasons: temporal (Jun-Oct, rainy, main growing), secas (Nov-May, dry, cover crops or drought-tolerant), transicion (transition). Use these in all crop/rotation/irrigation logic.

SKILL: add-computed-endpoint — pure function + Pydantic schema + API route, no ORM needed for read-only computed data. For endpoints composing multiple optional sources, use default fallback values (not None) for graceful degradation. See sessions #15, #16 for examples.
  WHEN: new read-only computed/intelligence endpoint needed (rotation, irrigation, yield, etc.)
  DONE: pure function returns typed dict, API returns Pydantic model, test with all inputs AND with each input missing
  SUPERSEDES: add-computed-endpoint-composing (session #16)

### Session #16 Reflexion — 2026-03-26

RULE: [2026-03-26] For irrigation/computed endpoints that compose multiple optional data sources, use default fallback values (not None) inside the pure function — this avoids NoneType errors while letting the schedule degrade gracefully with partial data.


### Session #17 Reflexion — 2026-03-26

RULE: [2026-03-26] When adding auth to an existing API, create an `admin_headers` conftest fixture that registers+logins a test admin — then update ALL existing test files that call protected endpoints to use it. Grep for every `client.post("/api/farms"` and `client.get("/api/farms"` to find them all.
RULE: [2026-03-26] For JWT without external libraries: base64url-encode header+payload, HMAC-SHA256 sign, strip `=` padding. On decode, re-pad with `"=" * (4 - len % 4)` before b64decode. Use `hmac.compare_digest()` for timing-safe comparison.

SKILL: add-auth-rbac — User model + auth.py (hash/verify/JWT/dependencies) + auth routes + require_role dependency factory + admin_headers test fixture

### Session #18 Reflexion — 2026-03-26 (DEEP/BRAIN)

RULE: [2026-03-26] WebFetch cannot parse PDF files — they render as raw binary. For PDF sources, search for blog summaries or HTML versions instead.
RULE: [2026-03-26] The ACE curation cycle (merge duplicates, mark superseded, preserve domain-specific thresholds) should be applied to knowledge.md every 10 sessions to prevent context bloat without losing calibration data.
RULE: [2026-03-26] When searching for new agent techniques, the highest-value sources are: ICLR/NeurIPS agent papers (arxiv), JetBrains Research blog, Anthropic engineering blog, and everything-claude-code repo. General "best practices" articles mostly repeat known patterns.

SKILL: brain-research — parallel web searches (5+), fetch most actionable results, extract concrete rules, implement in PROMPT.md/skills, log all sources to prevent re-reads

### Session #19 Reflexion — 2026-03-27

RULE: [2026-03-27] When auth_enabled is a config toggle, auth test files MUST set the env var and clear the settings cache (get_settings.cache_clear()) in an autouse fixture. Other test files that use admin_headers don't need it because they rely on the default (disabled) behavior.
RULE: [2026-03-27] For cross-farm analytics that query latest-per-field data, iterate fields and query latest record per field individually — SQLite doesn't support window functions well enough for a single-query approach, and N+1 is fine when N is the number of fields (hundreds, not millions).

SKILL: add-analytics-endpoint — analytics service with DB queries + Pydantic response models + API route with require_role("admin", "researcher"), no ORM persistence needed

### Session #20 Reflexion — 2026-03-27

RULE: [2026-03-27] For separate pages served by FastAPI (like /intel), add the route BEFORE the StaticFiles mount — StaticFiles is a catch-all and will intercept the path if mounted first.
RULE: [2026-03-27] For dark-theme pages coexisting with light-theme pages, use a body class (e.g. `.intel-body`) to scope all dark overrides, keeping shared component classes (`.health-badge`) overrideable with `.intel-body .health-badge`.

SKILL: add-frontend-page — separate HTML + JS files, route in app.py before StaticFiles mount, body class for theme scoping, tests check HTML containers + key text

### Session #21 Reflexion — 2026-03-27

RULE: [2026-03-27] For error envelope middleware, use Starlette exception handlers registered on the app, not FastAPI middleware — exception handlers catch HTTPException directly while middleware sees the already-formed response.
RULE: [2026-03-27] For pagination, add limit/offset query params with sensible defaults (limit=50, offset=0) to list endpoints — don't retrofit existing callers, keep backward-compatible by defaulting.

SKILL: add-error-envelope — exception handlers on app for HTTPException + generic 500, pagination via limit/offset query params with defaults

### Session #22 Reflexion — 2026-03-27

RULE: [2026-03-27] When adding a new input source to health scoring, redistribute weights proportionally (reduce existing weights) rather than adding new weight on top — sum must stay 1.0. Verify existing health tests still pass with new weights.
RULE: [2026-03-27] For classification-based features, put the classify function in the Pydantic models file (not the service) since it's called at record creation time in the API route — keeps the service pure and the classification co-located with the schema.

SKILL: add-classified-record — ORM model with classification column + Pydantic schema with classify function + API route that classifies on create + integration into existing composition services (health, recommendations)

### Session #23 Reflexion — 2026-03-27 (META)

RULE: [2026-03-27] When backlog drops below 5 autonomous tasks, the next meta session MUST replenish it — backlog starvation wastes entire work sessions on task discovery instead of building.
RULE: [2026-03-27] Post-task logging (activity_log + knowledge.md reflexion) is the most context-vulnerable step — it runs last when context is fullest. If context is tight after commit, prioritize the RULE line in knowledge.md (most valuable) over the full activity log entry (reconstructable from git log + done.md).



### Session #26 Reflexion — 2026-03-27

RULE: [2026-03-27] For trend computation from time series, use linear regression slope rather than just comparing first/last values — it's robust to noise and handles any number of data points. Slope threshold of 3.0 per observation works for health scores (0-100 scale).
RULE: [2026-03-27] **FastAPI route ordering**: Place ALL named routes (`/history`, `/stats`, `/treatment-history`, etc.) BEFORE dynamic path parameter routes (`/{id}`, `/{score_id}`) — otherwise FastAPI matches the string as a path parameter. This applies to every router. (Consolidated from sessions #26, #31, #35)

SKILL: add-history-trend-endpoint — pure trend function (linear regression) + HistoryOut schema wrapping list + computed trend + API route ordered before dynamic path params

### Session #28 Reflexion — 2026-03-27

RULE: [2026-03-27] For PDF generation with ReportLab, use pageCompression=0 in SimpleDocTemplate to keep text searchable in raw bytes — enables simple byte-level assertions in tests without needing a PDF reader library.
RULE: [2026-03-27] For report/export endpoints that return binary files, use FastAPI Response(content=bytes, media_type="application/pdf") — not FileResponse. This avoids writing to disk and is cleaner for generated content.

SKILL: add-pdf-report — pure service (data dicts in, bytes out) + API route returning Response(media_type="application/pdf") + pageCompression=0 for testability

### Competitor Intelligence — 2026-03-27

**Kilimo** (Argentina, operates in Mexico): AI irrigation recommendations via satellite + weather + soil sensors. Reaches 2,000+ farmers in 7 LATAM countries. Sends recommendations via app or SMS. Saved 72 billion liters of water in 2 years. Key differentiator: water-saving focus.
**Agrosmart** (Brazil, pan-LATAM): 100,000+ farmers, real-time weather + soil monitoring. Claims 60% water reduction, 20% energy cost savings. Sensor-heavy approach.
**xFarm Technologies** (Europe, expanding LATAM): €36M Series C. Focus on traceability, regenerative agriculture, MRV. Has Brazilian team.
**Ruuts** (LATAM): Regenerative agriculture MRV. Holistic management practices, works with thousands of farmers.
**Madre Tierra** (Michoacán, Mexico): 150 strawberry producers, 600+ additional farmers. 50% carbon footprint reduction, 19.1 ton/ha yield increase through regenerative practices.

**RegenCrops** (India, global): AI pest/disease detection + regenerative farming guidance. Claims 33% soil carbon increase, 95% water savings, 76% synthetic input reduction. Mobile-first app with field sensors. Closest competitor to cultivOS's regenerative positioning but India-focused, no ancestral knowledge integration, no drone pipeline.

**cultivOS differentiation**: Ancestral knowledge integration (no competitor has this), drone-first intelligence (vs satellite-first competitors), organic-only recommendations, Jalisco-specific crop data. Gap: SMS alerts for irrigation — Kilimo proves this is a validated delivery channel for Mexican farmers. RegenCrops validates that regenerative AI platforms can achieve dramatic resource savings — cultivOS should cite similar metrics in FODECIJAL application.

**Precision ag criticism (FODECIJAL positioning)**: InsideClimateNews (Feb 2026) reports that conventional precision ag has NOT proven environmental benefits — pesticide/fertilizer use actually increased since adoption. Nature portfolio study found sustainability claims "not fully tested nor supported by evidence." HEAL Food Alliance warns precision ag pushes small farmers out while entrenching corporate consolidation. **cultivOS counter-narrative**: We are regenerative-first (100% organic recommendations), ancestral-knowledge-driven (not corporate-tech-driven), and small-farm-focused — the opposite of what critics warn about. This is a strong FODECIJAL differentiator: cultivOS is precision ag that serves small farmers and the environment, not Big Ag. (Source: InsideClimateNews 2026-02-28)

**Mexico water efficiency data (2026-03-28, FODECIJAL narrative)**: Bayer World Water Day 2026 (Mar 22): 700+ precision ag devices monitoring 25,820 hectares across 15 Mexican states, saving 18.7M m³ of water — equivalent to needs of 74,000 households. CARLOTA platform achieves ~20% water reduction via real-time analytics. CONAGUA officials stressed need to move toward precision agriculture. Of Mexico's 653 aquifers, 115 are overexploited (as of 2023). **cultivOS positioning**: Our thermal stress detection + irrigation optimization directly addresses CONAGUA's call. Unlike Bayer (hardware-heavy, corporate), cultivOS is accessible to small farms via WhatsApp + drone-as-a-service. (Source: Yucatan Times 2026-03-22, Mexico News Daily)

**Carbon MRV competitors update (2026-03-27)**: Perennial developed VT0014 (Verra-approved digital soil mapping tool). EOSDA uses Landsat/Sentinel satellite ML models for SOC assessment. Yale Planetary Solutions building AI-powered low-cost soil sensing with open-access database. Spacenus creates 10×10m SOC maps from satellite + strategic soil samples. CoolFarm Tool is a free carbon footprint calculator. cultivOS approach: estimate SOC from existing soil organic matter % in our DB — zero marginal cost, no satellite dependency.

### Anthropic Knowledge Graph Cookbook — 2026-03-28
Anthropic published a knowledge graph construction cookbook (Mar 27) using structured outputs (SDK >= 0.77.0). Pattern: entity/relation extraction from text → JSON triples → knowledge graph. Could power a Cerebro crop-disease-treatment-soil knowledge graph for Jalisco, enabling multi-hop reasoning ("this field had X problem on Y crop with Z soil — what worked for similar?"). Reference: https://github.com/anthropics/anthropic-cookbook/tree/main/capabilities/knowledge_graph

### Agriculture AI Reference Architectures — 2026-03-28

**AgriRegion** (arxiv 2512.10114): Region-aware RAG for agricultural advice. Key innovation: geospatial metadata injection layer + region-prioritized re-ranking. Queries retrieve region-specific knowledge first, then fall back to general knowledge. Benchmark: 160 questions across 12 agricultural subfields. **cultivOS application**: When building recommendation engine for multi-region (Jalisco vs Ontario), inject region metadata (climate zone, soil type, growing season) into every RAG query to ensure Jalisco-specific recommendations for Jalisco farms and Ontario-specific for Canadian farms.

**AgriGPT** (arxiv 2508.08632): First comprehensive LLM ecosystem for agriculture. Key innovation: Tri-RAG (dense retrieval + sparse retrieval + multi-hop knowledge graph reasoning) for factual accuracy. Open-sourced model + dataset + benchmark. **cultivOS application**: When knowledge base grows large enough, consider multi-hop reasoning across crop types, soil conditions, and treatment history — e.g., "this field had Problem X on Crop Y with Soil Z, what worked for similar combinations?"

### WhatsApp Reference Architecture — Farmer.Chat (2026-03-27)

**Farmer.Chat** (Digital Green + Gooey.AI): 830,000+ users, 5M+ queries across Kenya, Nigeria, Ethiopia, India, Brazil. Deployed on WhatsApp + Telegram.
**Architecture**: RAG + LLM (GPT-4 filter, GPT-3.5 response) + vector embeddings for knowledge base. Modular: Knowledge Builder → Query Orchestration → AI Modules → Multimodal Processing.
**Voice pipeline**: Whisper ASR → text → detect language → translate to English → LLM → translate back → TTS response. Key insight: generating directly in source language performs worse than translate-process-translate-back.
**Design patterns for low-literacy farmers**:
- Progressive onboarding: Start → Category → Crop Selection (minimizes cognitive load)
- Follow-up question suggestions increased engagement 45%
- Voice + photos + text input (multimodal)
- 20-30 second video tutorials for feature adoption
- Flesch-Kincaid readability 60-80
**Metrics**: 75% answer rate, 9s avg response time, $0.35/farmer (100x cheaper than traditional extension). 66% of unanswered queries due to content gaps (not model failure).
**cultivOS application**: When building WhatsApp MVP (task #11), follow this architecture but substitute Claude API for GPT, use cultivOS knowledge bases (fertilizers, ancestral methods, crops) as RAG source, and add drone imagery as input modality. Spanish-first with Whisper for voice.

### Session #30 Reflexion — 2026-03-27

RULE: [2026-03-27] When renaming an ORM column, grep the entire codebase for the old column name before committing — silent references in other test files or services break at runtime with no static analysis warning.
RULE: [2026-03-27] For GPS polygon area: project lon/lat to local meters using cos(avg_latitude) correction for longitude, then apply Shoelace. At ~20°N (Jalisco), 1° lon ≈ 104.5 km, 1° lat ≈ 110.6 km. Good enough for field-scale accuracy (<1% error).

SKILL: add-geo-utility — pure function in utils/geo.py (coordinates in, hectares out) + Pydantic field_validator for boundary constraints + auto-compute on create/update in API route
  WHEN: new spatial/geometric computation needed on field data
  DONE: unit test with known GPS coordinates passes within tolerance, API integration test confirms computed value in response

SKILL: add-nested-crud-with-stats — Pydantic schemas + nested API router with /stats before list route + _get_field helper + Counter for aggregation
  WHEN: new resource needing CRUD + aggregated stats under a parent entity
  DONE: POST creates record, GET lists chronologically, /stats returns correct aggregations, 404 on missing parent

### Session #34 Reflexion — 2026-03-27

RULE: [2026-03-27] For yield/prediction endpoints that scale a baseline by a quality metric (health score), use a linear multiplier with a non-zero floor (e.g. 0.20 + score/100 * 0.80) — even stressed fields produce some yield. Add ±20% uncertainty band as default when no statistical model is available.

### Session #35 Reflexion — 2026-03-27

RULE: [2026-03-27] For sub-routes on nested routers (e.g. `/treatment-history` on a `/treatments` router), the test URL must include the full prefix.
RULE: [2026-03-27] For effectiveness/before-after comparison endpoints, find the closest score BEFORE (<=) and AFTER (>) the event date using separate queries ordered desc/asc respectively. Use a threshold (±5 points) to classify as effective/neutral/ineffective — avoids noise from small fluctuations.

### Session #36 Reflexion — 2026-03-27

RULE: [2026-03-27] For Jalisco seasonal classification, secas spans Nov-May crossing year boundaries — assign secas start_year as the November year (Jan-May dates use year-1). This prevents splitting one secas season into two entries.
RULE: [2026-03-27] When adding a field-level endpoint to a cross-farm analytics router (intel.py), create a separate `seasonal_router` with its own prefix to avoid path conflicts — register both in app.py.

### Session #37 Reflexion — 2026-03-27 (DEEP)

RULE: [2026-03-27] FODECIJAL 2026 requires TRL 4→5/6 maturity and IP/copyright registration. cultivOS software should have copyright registration filed before May 14 deadline. COECyTJAL also has PROPIN (Fomento Jalisciense a la Propiedad Intelectual) 2026 — a separate fund specifically for IP protection costs. Seb should check both. This is a Seb action item.
RULE: [2026-03-27] When researching agent techniques, focus on papers with concrete failure taxonomies (like AgentDebug's 5 categories) over general reliability frameworks — taxonomies give agents specific classification steps they can follow mid-session, while frameworks are too abstract to act on.

### Session #38 Reflexion — 2026-03-27

RULE: [2026-03-27] For CSV import endpoints using FastAPI UploadFile, use `async def` route + `await file.read()`. Parse CSV in a pure service function (bytes in, structured result out), handle DB operations and duplicate detection in the route. Place `/import-csv` route before `/{soil_id}` dynamic routes.

SKILL: add-csv-import — pure parser (bytes in, records+errors out) + async route with UploadFile + duplicate detection via existing DB dates + row-level error reporting
  WHEN: bulk data import from CSV file needed
  DONE: valid CSV creates records, invalid rows return row-level errors with line numbers, duplicates skipped, 4+ tests pass

### Session #39 Reflexion — 2026-03-27

RULE: [2026-03-27] For NDVI-anomaly-based risk assessment, use a decision tree combining NDVI mean, stress_pct, ndvi_std, and thermal_stress_pct. High std = patchy = pest; low std + no thermal = nutrient deficiency; low NDVI + high thermal = disease. Interpretable and debuggable without ML.
RULE: [2026-03-27] When adding a field-level endpoint to an existing knowledge router (disease.py has /api/knowledge/diseases), create a separate router (disease_risk_router) with the field-level prefix to avoid path conflicts — register both in app.py.

### Session #40 Reflexion — 2026-03-27

RULE: [2026-03-27] In test fixtures that create data via API calls, ALWAYS assert the POST status code (e.g. `assert resp.status_code == 201`) — with `raise_server_exceptions=False`, validation errors are silently swallowed and downstream GETs return empty lists, making the real cause invisible.
RULE: [2026-03-27] For field detail pages fetching many APIs, use Promise.all for parallel loading. Each render function handles its own section independently with a placeholder fallback — never block the whole page on one missing data source.

### Session #41 Reflexion — 2026-03-27

RULE: [2026-03-27] For dashboard widgets that show per-farm data (weather), load in selectFarm() alongside field data using Promise.all — keeps the widget scoped to the selected farm and loads in parallel with field data.

### Session #42 Reflexion — 2026-03-27

RULE: [2026-03-27] cultivOS error envelope format is `{"error": {"code": "...", "message": "..."}}` not `{"detail": "..."}` — all test assertions on error responses must use `resp.json()["error"]["message"]`.

SKILL: add-mission-plan — pure function (boundary coords in, MissionPlan TypedDict out) + Pydantic schema + API route + drone specs lookup table
  WHEN: new drone flight planning or optimization feature needed
  DONE: pure function returns typed dict with waypoints, API returns MissionPlanOut, tests verify waypoint coverage + metadata + edge cases

### Session #37 Reflexion — 2026-03-27 (DEEP/BRAIN)

RULE: [2026-03-27] SWE-Skills-Bench (arxiv 2603.15401) found that 80% of agent skills provide zero measured improvement, and 3 skills actually degraded performance by -9 to -10% due to template anchoring. Skills should encode abstract decision guidance, not production-grade code templates. Keep skills under 150 lines.
RULE: [2026-03-27] Self-verification is 85-95% confirmatory (arxiv 2602.03485). Scale self-critique intensity to change scope: full for multi-file, light for single-file, skip for config/docs. This saves 2-5 tool calls per trivial task.

### Session #43 Reflexion — 2026-03-27 (BRAIN)

RULE: [2026-03-27] For WhatsApp agricultural chatbots: translate-process-translate-back outperforms direct multilingual LLM generation (Farmer.Chat finding). Design voice pipeline as Whisper ASR → translate to English → LLM/RAG → translate to Spanish → TTS. Progressive onboarding (Start → Category → Crop) reduces cognitive load for low-literacy users.

### Session #44 Reflexion — 2026-03-27

RULE: [2026-03-27] When creating ORM fixtures in tests, always grep for the actual column definitions in db/models.py first — don't guess column names from Pydantic models or memory. ThermalResult has NOT NULL on temp_std and pixels_total.

### Session #45 Reflexion — 2026-03-27

RULE: [2026-03-27] For anomaly detection comparing consecutive readings in a time series, sort by timestamp ascending and iterate consecutive pairs — comparing each pair catches mid-series anomalies, not just latest-vs-first. Use threshold >15 for health scores (0-100 scale) and >20% for NDVI relative drops.

### Session #47 Reflexion — 2026-03-27

RULE: [2026-03-27] For matching reference data (ancestral methods) to computed recommendations, filter by problem_type first (exact match on practice_type), then by crop compatibility (intersection of crop lists). Return the best match with its scientific_basis field as validation evidence. Keep matching logic pure (no DB calls) — pass pre-loaded methods list in.

### Session #48 Reflexion — 2026-03-27

RULE: [2026-03-27] For aggregation endpoints that join two tables (FarmerFeedback + TreatmentRecord), use explicit `.join()` with the FK relationship and filter on the joined table's column — SQLAlchemy returns tuples of (model1, model2) which must be destructured.

### Session #51 Reflexion — 2026-03-27

RULE: [2026-03-27] For calendar/phenology features with month-range windows, handle year-wrapping (e.g. Oct-Mar spans Dec→Jan) with `start <= month or month <= end` when `start > end`. Keep the calendar as a static list of dicts — no DB needed for reference phenology data that changes only seasonally.

### Session #52 Reflexion — 2026-03-27

RULE: [2026-03-27] For phenology/growth stage features, define stage durations per crop as cumulative day thresholds in a static dict — iterate to find which threshold the elapsed days fall under. Keep water/nutrient multipliers co-located with stage definitions (same tuple) for easy lookup from other services.

### Session #53 Reflexion — 2026-03-27

RULE: [2026-03-27] For composite scoring functions that combine multiple factors (delta, probability, cost), normalize cost to a 0-1 factor (capped at max like 5000 MXN/ha) rather than dividing directly — prevents cheap treatments dominating purely on low cost. Use `max(1.0 - cost/cap, 0.1)` to ensure a minimum floor.

### Session #54 Reflexion — 2026-03-27 (DEEP/BRAIN+META)

RULE: [2026-03-27] For context compression, the most impactful strategy is the sawtooth pattern: consolidate findings into current_task.md checkpoint notes every ~15 tool calls, then rely on notes instead of raw tool outputs. Combined with compression ratios (tool outputs 10:1-20:1, old turns 3:1-5:1), this addresses context exhaustion — the only recurring harness failure mode. (Sources: Focus arxiv 2601.07190, Zylos Research 2026, ACON framework)

### Session #56 Reflexion — 2026-03-27

RULE: [2026-03-27] When extending a pure function with additional input signals (weather on top of NDVI/thermal), compose by calling the base function first and appending to its results list — don't fork or duplicate the base logic. This keeps the original behavior stable while layering new intelligence.

### Test Suite History (milestones)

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
| 2026-03-28 | 879 | PASS | Latest (crop rotation widget) |
