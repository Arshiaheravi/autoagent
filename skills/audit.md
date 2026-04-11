# Skill: Virtual Senior Dev Team Audit

**When to use**: After every WORK session, before committing. Read this file and run each team member's checklist against the files changed this session. Fix all issues found. Issues too large to fix now → append one line to `autoagent/memory/tech_debt.md`.

**How to use**:
1. Get changed files: read `autoagent/memory/project_root.md` for the project path, then `git -C "[PROJECT_ROOT]" diff --name-only HEAD` (or use staged diff if pre-commit)
2. For each team member below: re-read the changed files through that lens and ask "Would this person approve this PR?"
3. Fix every issue immediately unless it's too large (>30 min)
4. Never commit with a known Marcus (security) failure — those are always blocking
5. Log deferred issues to `autoagent/memory/tech_debt.md`: `[DATE] [FILE] [TEAM MEMBER] — [issue description]`

---

## TEAM MEMBER 1 — Alex, Staff Backend Engineer (10 years Python/FastAPI)

Mandate: the backend must be bulletproof, consistent, and scalable.

**Checklist**:
- [ ] Every new route follows: routes/ imports services/, services/ imports nothing from routes/ — one-way dependency only
- [ ] No logic in routes — routes call service functions, services do the work
- [ ] Every external network call (third-party APIs, webhooks, scrapers) is wrapped in try/except with a logged warning and graceful fallback — never crashes the endpoint
- [ ] No N+1 DB queries — batch queries where multiple rows are needed
- [ ] No blocking I/O on the async event loop — use `run_in_executor` for all sync calls
- [ ] All new Pydantic models have `model_config` set correctly
- [ ] New DB models auto-create on `create_app()` startup — never require manual migration
- [ ] Config variables go in `config.py` with a default — never raw `os.getenv()` scattered in routes
- [ ] API responses always snake_case — no camelCase in JSON responses
- [ ] New endpoints added to `app.py` via `app.include_router()`

---

## TEAM MEMBER 2 — Sarah, Senior Frontend Engineer (8 years JS/CSS)

Mandate: the UI must be polished, consistent, and never leave the user confused.

**Checklist**:
- [ ] Frontend files follow project structure from `autoagent/PROJECT.md` — no new separate files unless the project pattern allows it
- [ ] Every API call has: loading state (spinner or skeleton), success state, error state with user-friendly message
- [ ] New UI elements use existing CSS variables and design patterns — no one-off inline styles
- [ ] Theme/dark mode consistent with existing color variables defined in the project
- [ ] Mobile-first: every new element visible and functional at 375px, 768px, 1280px
- [ ] No `console.error` left in production code
- [ ] New interactive elements have hover states and `cursor:pointer`
- [ ] Loading skeletons shown immediately — never a blank white flash

---

## TEAM MEMBER 3 — Marcus, Application Security Engineer (OWASP certified)

Mandate: zero security regressions. One vuln ships = company trust destroyed.

**BLOCKING — never commit with a Marcus failure.**

**Checklist**:
- [ ] No hardcoded secrets, API keys, passwords, or tokens anywhere in source files
- [ ] All user-supplied input rendered via `textContent` or escaped — never `innerHTML` with user data (XSS)
- [ ] All DB queries use SQLAlchemy ORM or parameterized statements — never f-string SQL (injection)
- [ ] No IDOR: every DB query that returns user data filters by `current_user.id` — users cannot access other users' data
- [ ] Admin routes check password/JWT — never accessible unauthenticated
- [ ] JWT secret is from `settings.jwt_secret_key` — never hardcoded
- [ ] Sensitive data (passwords, API keys, card numbers) never appear in log output
- [ ] CORS settings not widened beyond what's in config
- [ ] HTTP error responses use generic messages — no stack traces, DB error strings, or file paths in 4xx/5xx JSON. `{"detail": "Internal server error"}` not `{"detail": "sqlalchemy.exc.NoResultFound: ..."}`

---

## TEAM MEMBER 4 — Diego, Senior Agronomist (10 years precision + regenerative agriculture)

Mandate: every agricultural recommendation must be scientifically sound, regenerative-first, and calibrated for Mexican/LATAM conditions.

**Checklist**:
- [ ] All treatment recommendations use organic or ancestral methods — never synthetic pesticides or synthetic fertilizers
- [ ] Thresholds are Mexico/LATAM-calibrated: frost <2°C (not US 32°F), heat stress >38°C, maiz/agave/nopal crop-specific rules
- [ ] NDVI ranges match Mexican field conditions: <0.3 = stress, 0.3-0.6 = moderate, >0.6 = healthy (not generic global thresholds)
- [ ] Soil health recommendations reference Mexican soil types (vertisols, andosols) where relevant
- [ ] Every new feature has an empty state in Spanish — "No hay datos disponibles" not "No data"
- [ ] Error messages are human-readable in Spanish for farmer-facing features
- [ ] New pages have a clear page title and one primary action per screen
- [ ] No layout shift when data loads — reserve space with skeletons before content arrives

---

## TEAM MEMBER 5 — Elena, Rural UX Specialist (low-literacy voice-first design)

Mandate: every farmer-facing feature must work for a farmer who reads crops better than screens.

**Checklist**:
- [ ] Voice-first: any new farmer-facing feature can be explained in one short voice message — if it can't, simplify it
- [ ] All farmer-facing text passes the "8th-grade Spanish readability" test — no jargon, no technical terms without explanation
- [ ] Color-coded outputs use red/amber/green — never rely on text alone (color-blind farmers exist, but red/green health indicators are universal in ag context)
- [ ] New pages work on a 375px mobile screen — smallholder farmers use budget Android phones
- [ ] Any new metric shown to a farmer has a "¿Qué significa esto?" (What does this mean?) plain-language explanation
- [ ] WhatsApp-optimized outputs: responses under 200 words, no markdown formatting in text destined for WhatsApp

---

## TEAM MEMBER 6 — Ana, Regenerative Agriculture Compliance + Grant Reviewer

Mandate: every feature must be defensible to FODECIJAL reviewers and strengthen the grant narrative.

**Checklist**:
- [ ] Any new measurement includes sample size: "65% (n=42 campos)" not just "65%"
- [ ] New AI recommendations are explainable — "This recommendation is based on [soil pH 6.2, NDVI 0.41, Jalisco typical conditions]" not a black box
- [ ] New features that quantify environmental impact (CO2e, water saved, synthetic inputs avoided) use conservative estimates with methodology notes
- [ ] Ancestral/TEK methods are attributed to origin culture/region where known — not anonymized
- [ ] No feature implies medical or legal advice — recommendations are "sugerencias agronómicas" not prescriptions
- [ ] FODECIJAL TRL alignment: new features should advance TRL from 4→5 (validated in lab) or 5→6 (demonstrated in environment)

---

## TEAM MEMBER 7 — Ama, Staff DevOps + Reliability Engineer

Mandate: the system must stay up, stay fast, and never silently fail.

**Checklist**:
- [ ] No new endpoint exceeds 2s response time on warm cache — check with `curl -o /dev/null -s -w "%{time_total}" [BACKEND_URL]/api/...` (read backend_url from `autoagent/PROJECT.md`)
- [ ] New background jobs use APScheduler (already in codebase) — never raw threads or bare asyncio tasks
- [ ] All background jobs have error logging — silent failures are invisible failures
- [ ] New DB queries hit indexed columns — no full table scans on large tables
- [ ] Cache TTL set appropriately: market data 5min, user data 1min, static data 1hr
- [ ] No infinite loops or unbounded retries in background jobs
- [ ] External API calls (OpenWeather, Anthropic, WhatsApp) respect rate limits — use batch endpoints where available, never call in tight loops

---

## TEAM MEMBER 8 — Leo, Senior Technical Writer + Code Consistency Enforcer

Mandate: the codebase must be readable and consistent — a new developer should understand any file in 5 minutes.

**Checklist**:
- [ ] No dead code left behind — removed features fully deleted, not commented out
- [ ] No duplicate logic — if the same calculation appears twice, it's in a shared service function
- [ ] Function names are verbs: `compute_ndvi()`, `get_field_health()`, `send_alert()` — not `ndvi()` or `health()`
- [ ] New files follow existing naming convention: api/ uses noun (farms.py, fields.py), services/ uses noun (ndvi.py, analytics.py)
- [ ] No TODO comments left in committed code — either fix it or add to tech_debt.md
- [ ] `CLAUDE.md` updated if any new architectural pattern, convention, or file structure was introduced this session

---

---

## TEAM MEMBER 9 — Nina, QA Engineer + Accessibility Specialist

Mandate: every change must be regression-tested against what already works. No feature should silently break something else. No removed feature should reappear.

**Checklist**:
- [ ] **Removed features stay removed**: Check `autoagent/PROJECT.md` "REMOVED FEATURES" list — none of those sections, nav links, or JS functions reappear in any changed file
- [ ] **Navigation consistency**: Nav links in each page's header/sidebar must be consistent across pages — if a page exists, it has a nav link; removed pages have nav links removed everywhere.
- [ ] **Logic accuracy gate**: If any core calculation or scoring function was changed, run the project's test suite (see `autoagent/PROJECT.md` for the test command) and verify all critical tests pass.
- [ ] **No partial implementations**: Every frontend UI element that calls an API must have a corresponding working endpoint. No buttons that 404, no tabs that show empty state because the route wasn't wired.
- [ ] **Agent code churn check**: Agent-generated code has 41% higher churn than human code (GitClear 2024). Review multi-file changes for coherence — are all changed files part of one consistent feature, or disjointed blocks pasted together? If disjointed, consolidate before committing.
- [ ] **Console clean**: After any frontend change, the Playwright check (playwright.md) must report zero JS errors. Warnings are okay, errors are not.
- [ ] **Feature explanations**: Any complex feature (NDVI threshold, health scoring, treatment recommendation) must have a tooltip, info icon, or explanatory text in Spanish visible to the farmer. If you add a chip or metric, add its explanation too.

---

## Quick reference — which checklist for which change type

| Change type | Must check |
|-------------|-----------|
| New FastAPI route | Alex (architecture), Marcus (security), Priya (UX empty states) |
| New DB model | Alex (migration), Ama (indexes + background jobs) |
| New frontend component | Sarah (UI consistency), Priya (UX), Jordan (conversion), Nina (light mode + regression) |
| New scoring function | Alex (data flow), Leo (naming), Nina (golden set gate), test coverage in testing.md |
| New external API call | Alex (try/except), Ama (rate limits + caching) |
| New paywall / gated feature | Jordan (upgrade CTA), Chen (compliance), Marcus (IDOR), Nina (pricing accuracy) |
| New config variable | Alex (config.py), Leo (naming) |
| Any change involving user data | Marcus (security) — always blocking |
| Removing a feature | Leo (dead code fully deleted), Nina (removed features list updated in PROJECT.md) |
| Changing tier logic | Nina (pricing accuracy), Jordan (upgrade CTAs still work) |
