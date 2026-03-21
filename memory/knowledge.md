# Agent Knowledge Base

<!-- COMPACTED 2026-03-19 — 20,833 chars → ~8,500 chars (meta-agent manual compact, session #3) -->

### Session #83 Reflexion — 2026-03-21
ACCOMPLISHED: Institutional ownership score modifier — `calculate_institutional_score(inst_pct)` pure function in analysis.py, `InstitutionalHolding` DB table, `institutional_service.py` with batch refresh and scores dict lookup, `POST /api/admin/institutional/refresh` admin endpoint, wired through dashboard.py (regular + SSE paths), `institutional_score` param added to `generate_signal()`, `institutional_score`/`institutional_pct` fields on StockSignal, "Inst: 65% +5" chip on cards. 1308 → 1325 tests passing.
FAILED: Test `test_high_institutional_raises_confidence` used a high base score that hit the 95-cap, so `high == base + 8` failed (95 != 98). Fixed by using a lower-scoring BASE setup in the test so the delta lands inside the cap.
RULE: [2026-03-21] When adding a score modifier that depends on pre-fetched data (not live HTTP), the cleanest pattern is: (1) pre-fetch dict at dashboard route level via `try/except`, (2) pass `Optional[dict]` into `analyze_stock()` as new param with default None, (3) `(dict or {}).get(ticker, 0.0)` inside the hot path — zero DB code in the thread pool. SSE stream has its own scope and needs the same pre-fetch added separately. Also: when writing score-delta tests, always verify base score leaves room for the delta before hitting the confidence cap (max 95).

---

### Session #82 Reflexion — 2026-03-21
ACCOMPLISHED: 3-step pause-before-cancel flow — cancel link added to account page (paid users only), 3-step modal (support / pause / feedback) intercepts before billing portal. `openCancelFlow()` resets to step 1 on open. `_cfmRequestPause(months)` generates mailto link. `_cfmProceed()` closes modal then calls `openBillingPortal()`. CSS uses `cfm-` prefix throughout. Tests unchanged at 1308.
FAILED: Session started by finding 4 backlog items already fully implemented (hero win rate strip, signal card share URL, market regime filter, real-time PLAY alerts). Cleaned stale backlog entries. No code failures.
RULE: [2026-03-21] When building a multi-step modal that resets to step 1 on open, iterate all step IDs to hide first, then unhide step-1 — cleaner than managing individual show/hide state per step. Use a unique CSS prefix (`cfm-`) for each modal family to avoid class collisions with other modals (`modal-`, `account-`, `onboarding-`). When beginning a session, quickly grep for existing implementations of the first 2-3 backlog tasks before writing current_task.md — many "new" tasks may already be done, and grepping saves planning overhead.

---

### Session #81 Reflexion — 2026-03-21
ACCOMPLISHED: Per-pattern win rate chip on signal cards — `loadPatternWinRates()` fetches `/api/backtest` (public) on init, caches `by_pattern` in `_patternWinRates`, `renderCard()` shows e.g. "Flag: 68% wins (n=12)" next to pattern badge when n≥3. Re-renders cards after data loads, preserving the active filter pill. CSS uses `.wr-pos/.wr-neutral/.wr-neg` modifiers matching existing backtest color scheme. Pure frontend — 0 backend changes, tests unchanged at 1308.
FAILED: Initial re-render used `renderSignals(allStocks)` with no filter arg — would have reset user's active filter to "all". Caught in audit pass before testing. Fixed by reading the active `.pill.active` element before re-render.
RULE: [2026-03-21] When adding an async data-loader that triggers a card re-render after DOMContentLoaded, always read current UI state (active filter, sort, etc.) before re-rendering — `renderSignals(allStocks)` with no args resets all filter state. Pattern: `const activePill = document.querySelector('.pill.active'); const filter = activePill?.dataset.filter ?? 'all'; renderSignals(allStocks, filter)`.

---

### Session #80 Reflexion — 2026-03-21
ACCOMPLISHED: Gamified activation progress bar — 3-step tracker (view card / switch market / open score breakdown) with localStorage persistence, dismissable, auto-hides on completion with fade animation. Hooked into openModal(), market toggle click, and toggleScoreTooltip(). 0 code changes to backend — pure frontend feature.
FAILED: Nothing — clean implementation. Both backlog items checked first turned out to already be done (localStorage market toggle + FastAPI lifespan migration both already implemented).
RULE: [2026-03-21] Before implementing a backlog task, verify it's not already done by grepping for key identifiers (e.g. grep for `localStorage.getItem` before implementing localStorage persistence). Two wasted minutes of reading beats writing dead code. Also: when adding an activation tracker alongside an existing onboarding overlay, use entirely distinct naming (actbar* vs ob*) and a separate localStorage key to avoid state collisions — init must check both `dismissed` and all-done conditions before showing.

---

### Session #79 Reflexion — 2026-03-21 (DEEP BRAIN)
ACCOMPLISHED: 5 skill improvements from web research + META failure analysis. Key: baseline health check added to PROMPT.md (verify green tests at session START, not just end — from Anthropic effective-harnesses article). Testing.md brittle test patterns (hard-coded call counts, fake object field gaps). 8-step wiring chain in coding.md. Co-locating related fields in performance.md. Failure Mode #7 in agent-patterns.md. 7 new sources logged, 4 new techniques in brain/techniques.md.
FAILED: Background research agents launched in parallel all returned 0-byte outputs (still running when session ended) — had to do all web research manually via WebSearch/WebFetch instead. Parallel agent research is slow; direct WebSearch is faster for focused queries.
RULE: [2026-03-21] For BRAIN session web research, use direct WebSearch + WebFetch tools rather than launching background research agents. Direct search produces results in the same context window immediately; background agents produce 0-byte outputs during the session and their results are never used. The goal is N sources evaluated in this session, not N agents launched.

---

### Session #78 Reflexion — 2026-03-21
ACCOMPLISHED: US screener expansion — added `_FINVIZ_FILTERS_TERTIARY` (high-volume ≥1M avg, within 5% of 52-week high, above SMA200), updated `_screen_finviz()` to run 3 passes, expanded FALLBACK_US with 35 new tickers (AI infra, defense, nuclear, homebuilders, data center REITs, logistics). Updated tests to import tertiary filter, fixed "merges two passes" test to expect 3, added 5 new tests. 1304 → 1308 passing.
FAILED: Existing `test_screen_finviz_merges_two_passes_and_deduplicates` asserted `call_count == 2` — broke immediately after adding third pass. Fix: rename test to "three_passes", update assertion to 3, expand mock data to three lists.
RULE: [2026-03-21] When adding a new pass to a multi-pass loop, grep for tests that hard-code the pass count (e.g. `call_count == 2`, `assert call_count == 2`) — they will fail immediately. Update the assertion AND the test name so intent is clear. Also: `_screen_finviz_caps_at_max_tickers` uses `filters is _FINVIZ_FILTERS_PRIMARY` to branch offsets — with a 3rd pass, the else branch still fires and returns duplicates from pass 2 data, which is acceptable since the test only checks `<= max`.

---

### Session #77 Reflexion — 2026-03-20
ACCOMPLISHED: Win rate by sector heatmap — sector column on PatternSnapshot + migration, save_pattern_snapshots() captures sector, get_backtest_stats() aggregates by_sector, BacktestResponse includes by_sector, frontend heatmap table. Fixed _FakeSignal in test_backtest.py (missing sector attr). 1289 → 1303 passing.
FAILED: test_backtest.py failures — _FakeSignal lacked sector attribute after service added `sector=sig.sector or ""`. Fix: add `sector=""` param to __init__.
RULE: [2026-03-20] When adding a field to a DB model that is also used in save_*() service functions, grep for ALL existing fake/stub signal classes in test files — they won't have the new attribute and will fail with AttributeError silently swallowed by the service's except block (returning 0 rows instead of raising). Always add the new field to every test stub.

---

### Session #75 Reflexion — 2026-03-20
ACCOMPLISHED: Signal CSV export — GET /api/export/signals?market=US|CA with `_require_pro` dep (same pattern as smart_money route), `_signals_to_csv()` pure function, cache-first (_dashboard_cache_key warm hit skips full scan), cold-cache full scan via lazy imports from dashboard.py, 503 when no data, StreamingResponse with Content-Disposition. 8 new tests, 1281 → 1289 passing. Clean first-try.
FAILED: Nothing — no retries needed.
RULE: [2026-03-20] For a new Pro-gated route, copy the `_PRO_TIERS = {"pro", "elite"}` + `_require_pro` dependency pattern from smart_money.py exactly. For cache-first data access, use `cache_get("dashboard:stocks:{market}")` — this key is always warm after a dashboard visit (5-min TTL). The cold-cache fallback should lazy-import from dashboard.py to avoid circular imports at module level. Always guard `Optional[float]` fields with `if field is not None else ""` in CSV serialization to prevent "None" strings in output.

---

### Session #74 Reflexion — 2026-03-20
ACCOMPLISHED: Telegram bot PLAY alerts — telegram_service.py mirrors discord_service.py (same interface: send_play_alerts/send_test_message, stdlib urllib, graceful error handling), config.py gets telegram_bot_token + telegram_chat_id, leaderboard hook added after Discord hook, admin test endpoint, KEYS_NEEDED.md updated. 20 new tests, 1261 → 1281 passing. Clean first-try.
FAILED: First commit attempt included autoagent/ path which is in .gitignore — removed from git add list.
RULE: [2026-03-20] When adding a second notification channel alongside an existing one (Telegram after Discord), follow the exact same hook pattern in leaderboard_service.py: non-critical try/except, intra-function import with noqa, identical signal dict construction, distinct local function name (tg_send vs send_play_alerts) to avoid shadowing the Discord import. Mirror the service module structure exactly (same public API, same error-return-False pattern) so tests can be copied and adapted with minimal changes.

---

### Session #73 Reflexion — 2026-03-20
ACCOMPLISHED: Score velocity chip — `calculate_score_velocity()` pure function (daily_score_service.py), `score_velocity: Optional[float]` on StockSignal, wired in 3 dashboard.py locations (non-SSE batch path + 2 SSE stream paths), green/red chip in frontend. 7 new tests, 1254 → 1261 passing.
FAILED: Nothing — clean first-try. SSE fallback for import failure needed careful scoping (lambda in except block stays in scope after try/except in Python).
RULE: [2026-03-20] When adding a field that depends on the same batch query as another field (score_velocity uses the same _hist dict as score_history), compute both in the same loop iteration — avoids a second DB query and keeps the two fields consistent. Pattern: `hist = _hist.get(key, []); s.score_history = hist; s.score_velocity = fn(hist)`.

---

### Session #71 Reflexion — 2026-03-20
ACCOMPLISHED: Tight base quality score end-to-end — `calculate_tight_base()` pure function (analysis.py), `tight_base` bool field on StockSignal, +10 pts in signals.generate_signal(), wired through dashboard.py (call → generate_signal → score_breakdown → StockSignal constructor), amber "Tight Base" chip in frontend. 7 new tests, 1247 → 1254 passing.
FAILED: Nothing — clean first-try. Self-critique caught no issues.
RULE: [2026-03-20] When adding a new scoring dimension, the full 8-step wiring chain is: (1) pure function in analysis.py → (2) call it in dashboard.py → (3) pass result as parameter to signals.generate_signal() → (4) add parameter to generate_signal() signature → (5) add scoring logic inside generate_signal() → (6) add to score_breakdown dict in dashboard.py → (7) pass to StockSignal() constructor → (8) add field to StockSignal model + frontend badge. Missing any step silently produces wrong scores or missing chips. Check all 8 before running tests.

---

### Session #70 Reflexion — 2026-03-20
ACCOMPLISHED: Found and fixed dead `log_cost()` in run.py — it was never called, meaning the daily budget gate (`budget_ok()`) always returned True and spend was completely unbounded. Now extracts `cost_usd` from stream-json `result` events. Added `--type` CLI override for targeted session type forcing.
FAILED: Nothing — clean session. `py -X utf8` required for syntax check on Windows (cp1252 default encoding fails on em-dash in file).
RULE: [2026-03-20] When reviewing an agent loop, check that every "log" or "track" function is actually called — dead utility functions (like `log_cost()`) are a common pattern where the function is written but never wired in. The budget gate downstream is only as good as the cost data feeding it. Also: always run Python syntax checks with `-X utf8` on Windows or use `encoding='utf-8'` explicitly.

---

## Project Patterns

- All routes in `src/stockcards/routes/`, registered in `src/stockcards/app.py` via `app.include_router()`
- Analysis functions in `services/analysis.py` are pure (no I/O, no yfinance) — testable in isolation
- Ticker resolution: `resolve_yf_ticker("BNS", "CA")` → `"BNS.TO"` for yfinance; `display_ticker("BNS.TO")` → `"BNS"` for display
- Canadian universe: `FALLBACK_CA` list in `services/screener.py`
- Admin endpoints use `_require_admin` dependency pattern (from `routes/admin.py`)
- Signal scoring: additive (no single gate kills a signal); PLAY=70+, WATCH=50-69, DECK=30-49, PASS=<30
- Frontend: single-page app — all CSS in `frontend/styles.css`, all JS in `frontend/app.js`
- Test runner: `py -m pytest tests/ -q --ignore=tests/test_e2e.py`
- Python is at `C:/Users/arshi/AppData/Local/Python/bin/python.exe` (Python 3.14) — use `py` or full path

## Validation Commands

Run tests: `py -m pytest tests/ -q --ignore=tests/test_e2e.py`
Import check: `py -c "from src.stockcards.app import create_app; print('OK')"`

## Known Issues / Watch Out For

- Never add `.TO` suffix in the frontend — backend handles all ticker resolution
- Don't measure poles across the full 75-bar window — use concentrated 35-bar measurement
- Don't call yfinance inside `analysis.py` — keep it pure math
- When patching optional imports in tests, patch the guard function (e.g. `_get_resend_module`), NOT the raw third-party symbol
- Use `pytest.importorskip("selenium")` for optional browser drivers or collection crashes entire suite
- `stop_price` from `calculate_reward_risk()` must be wired through: model field + route + frontend

---

## API Key Protocol (ALWAYS FOLLOW)

1. Implement the full code anyway — use the env var name as a placeholder (e.g. `os.getenv("STRIPE_SECRET_KEY")`)
2. Update `autoagent/KEYS_NEEDED.md` — add the key row with status ❌
3. Never stop or wait for a key. The user fills it in and the feature activates automatically.

Keys to add: `RESEND_API_KEY` (Resend.com, 3k/mo free, PLAY signal email alerts), `STRIPE_SECRET_KEY` + `STRIPE_WEBHOOK_SECRET` (subscriptions), `CLERK_PUBLISHABLE_KEY` + `CLERK_SECRET_KEY` (auth)

---

### Session #66 Reflexion — 2026-03-20
ACCOMPLISHED: Auth rate limiting — `_check_rate_limit()` sliding window function in routes/auth.py; login capped 10/min, register capped 5/min per client IP; 429 + `Retry-After: 60` header; autouse conftest fixture clears `_rate_counts` between tests; 1226 → 1231 passing. Also verified and removed 2 stale backlog items (Haiku migration and stock cache were already implemented).
FAILED: Nothing — clean first-try. Self-critique caught test isolation issue before running tests (TestClient shares IP `"testclient"`) → fixed with autouse reset fixture.
RULE: [2026-03-20] In-memory sliding window rate limiter is the right choice when slowapi is not installed — use `defaultdict(list)` keyed on `"{prefix}:{ip}"`, prune timestamps older than `window` seconds on each call, raise 429 with `Retry-After` header. Must export `_rate_counts` at module level and add an autouse conftest fixture (`_rate_counts.clear()`) to prevent rate limit state from leaking between tests. TestClient always uses IP `"testclient"` — without the reset fixture, one test triggering the limit would cascade 429s to all subsequent auth tests.

## Accumulated Rules (distilled from Sessions #1–#61)

### Session #64 Reflexion — 2026-03-20
ACCOMPLISHED: Double-sided referral program end-to-end — referral_code/referred_by_code/pro_credit_expires_at fields on User model, SQLite migrations, referral_service.py (get_or_create_referral_code with uniqueness retry, apply_referral_code with self-use guard, credit_referrer with stacking credit, effective_tier), routes/referral.py (GET + POST), app.py registration, stripe_service.py hook into _handle_checkout_completed, frontend Account page referral card (copy link, apply code, credit expiry display) + Pricing page CTA. 16 new tests, 1210 → 1226 passing.
FAILED: Self-critique caught one issue (intra-function `from datetime import datetime` in route) — fixed before running tests.
RULE: [2026-03-20] Referral codes should be generated lazily on first GET request, not at user creation — avoids migration complexity and keeps registration simple. Generate UUID4 hex[:8].upper() with a uniqueness-check retry loop (10 attempts, fall back to hex[:12]). Store in DB on first successful generation. The route that returns the code is also the code generator.

### Session #63 Reflexion — 2026-03-20
ACCOMPLISHED: Completed push notification gaps — added `send_push_to_all()` (monitor.py was importing it but it was missing, causing ImportError), added `send_play_push_to_subscribers()` with 22h per-user rate limit + `last_play_push_sent` field on User model + SQLite migration, hooked into leaderboard daily scan (Discord hook pattern), added frontend opt-in banner after 3rd card view with localStorage decline memory. 11 new tests, 1199 → 1210 passing.
FAILED: Nothing — self-critique caught one bug: `None > datetime` raises TypeError; fixed guard to `is not None` before the comparison.
RULE: [2026-03-20] When comparing a nullable datetime column against a cutoff, ALWAYS guard with `is not None` before the comparison — `None > datetime.utcnow()` raises TypeError in Python (unlike some other languages where it's falsy). Pattern: `if col is not None and col > cutoff: skip`. Also: before adding "missing" functions, check monitor.py and other call sites to understand the full expected signature — monitor.py's usage revealed `send_push_to_all(db, title, body, url)` signature without me having to design it from scratch.

### Session #62 Reflexion — 2026-03-20
ACCOMPLISHED: Personalized weekly watchlist digest — `send_personalized_watchlist_digest()` email function (dark HTML email, PLAY section + Still Building section + no-data fallback), `_run_personalized_digest()` scheduler job (queries DailyScore per user watchlist over last 7 days, sorts PLAY items by score desc), registered Monday 8 AM ET. 7 new tests, 1192 → 1199 passing.
FAILED: Nothing failed — clean first-try implementation.
RULE: [2026-03-20] When a personalized email digest iterates over users and their related items, the inner query is per-user (N+1), which is acceptable for background scheduler jobs but not for HTTP request handlers. The distinction: scheduler jobs run async from user requests, so latency tolerance is high. For web routes, always batch with a single join query instead.

### Session #61 Reflexion — 2026-03-20
ACCOMPLISHED: Added 5-min cache to `get_all_news()` and `get_dual_market_mood()` — two high-call-frequency functions with zero caching that were firing 5+ HTTP calls on every dashboard request.
FAILED: Nothing — straightforward change, all 1192 tests passed.
RULE: **[RULE 2026-03-20] Cache external HTTP aggregation functions at the service level, not at the route level** — news/mood are called on every dashboard request even when the stock cache hits. Service-level caching (300s TTL) eliminates these calls entirely. Pattern: `hit = cache_get(KEY); if hit: return Model(**hit); result = ...; cache_set(KEY, result.model_dump(), TTL); return result`. Pydantic v2 reconstructs nested models correctly from `model_dump()` dicts.

### Session #60 — META additions
- **[RULE 2026-03-20] Intra-function imports in scheduler/service — patch at origin module**: When a scheduler job or service function uses `from module import func` inside its body (not at top-level), the calling module NEVER holds a reference to `func`. Always patch at `module.func` (e.g. `email_service.send_welcome_email_2`), not at `scheduler.send_welcome_email_2`. This is a generalization of the route-level import rule — it applies to ALL call sites, not just routes.
- **[RULE 2026-03-20] Float formatting `:.0f` rounds halves UP**: 112.51 formatted as `:.0f` → "113", not "112". Never write test assertions like `"112" in subject` when the source float is 112.51. Assert the post-rounded value or use a substring that doesn't depend on the numeric value (e.g. `"track record" in subject`).

## Accumulated Rules (distilled from Sessions #1–#20)

### Testing & Coverage
- **[RULE] Patch the guard function, not the third-party symbol** — `_get_resend_module` is the patch point, not `resend.Emails.send`. Works without the package installed.
- **[RULE] Guard E2E imports with `pytest.importorskip("selenium")`** — missing without it crashes entire collection.
- **[RULE] One test per branch in scoring functions** — count if/elif/else branches, match with tests. Penalty branches (-5, -10) are most dangerous to leave uncovered.
- **[RULE] `pytest --collect-only` first** — catches import errors before a full run.

### Architecture & Data Flow
- **[RULE] Dict key contract: verify all N keys are threaded** — function returns dict → (1) route passes all keys to model constructor, (2) model has fields for them, (3) frontend uses them by same name.
- **[RULE] Freeze outcomes at DB layer** — `exit_price`/`outcome` columns in DB; API reads stored value first, falls back to live price. Pattern: `current = e.exit_price if (e.exit_price and e.exit_price > 0) else prices.get(e.ticker)`
- **[RULE] Scoring inputs that affect user action should be surfaced** — a lower score with no visible reason erodes trust. If a signal is penalized for earnings proximity, show "Earn in Xd" on the card.
- **[RULE] Backlog items are hypotheses, not facts** — grep before building. "Is it already done?" takes 10 seconds; rebuilding something already shipped takes 30 minutes.
- **[RULE] `git diff` at session start** — find any in-progress partial work. Finishing 70% done is faster than starting fresh.
- **[RULE] When HTML is added but CSS/JS absent** — check if it's a half-finished feature before treating it as new work.

### Monkeypatching
- **[RULE] Monkeypatch at the local binding** — `stockcards.routes.signal_stats._fetch_current_prices`, not the service module.

### Session Workflow
- **[RULE] For each new scoring function: write tests for ALL branches immediately** — branch coverage is part of "done".
- **[RULE] After every dict-returning function addition** — cross-check all keys are consumed (model + route + frontend). Partial wiring = silent bug.
- **[RULE] Self-growth sessions should end with 3+ items in research_queue.md** — an empty queue = agent not noticing blind spots.

---

## Competitive Intelligence (2026-03-19)

**Zero competitors publish win rates.** Trade Ideas ($89–$178/mo), TrendSpider ($89–$349/mo), Scanz, StockCharts — no accuracy claims.

**StockCards moat**: Canadian-first (TSX 70+ curated), TFSA-safe framing, per-signal R:R + score transparency. No competitor targets the Canadian TFSA investor specifically.

**Price gap**: Nothing at $29/mo offers pattern signals + win rate. Nearest: $89+/mo (Trade Ideas Basic) or $24.99/mo (SwingTradeBot, US-only).

**MarketSmith/IBD** (~$150/mo): cup-with-handle + flat base near ATH via CAN SLIM. US-only, no win rate, no gamification.

**Feature gaps to build** (priority order):
1. **Backtesting** (Trade Ideas has OddsMaker) — highest-priority unbuilt moat
2. **Push alerts** — email exists (Resend), push not done
3. **Options layer** (TC2000 pivot pattern → options chain)
4. Auto-trading bridge (IBKR integration) — long-term

**Signal ledger > headline**: A dated per-signal table (entry price + outcome) is proof, not a claim. No competitor does this.

**Win rate thresholds**: 60%+ PLAY win rate = paid conversion floor. 70%+ justifies $99–$149/mo.

---

## Current Model Config (2026-03-19)

- `claude-opus-4-6` — $5/$25 per MTok, 1M context. **Currently in config.json** — correct.
- `claude-sonnet-4-6` — $3/$15 per MTok, best price/quality.
- `claude-haiku-4-5-20251001` — $1/$5 per MTok, 200k context. For cheap tasks.
- **Claude Haiku 3 retires April 19, 2026** — migrate any code using `claude-3-haiku-20240307`.
- VS Code mode = cost-free API calls. If API mode re-activates, route simple tasks to Haiku 4.5.

---

## FastAPI Best Practices (2026-03-19)

1. **yfinance batching**: `yf.download(tickers_list, ...)` in one call — screener.py already does this.
2. **Redis TTL via fastapi-cache2**: `@cache(expire=300)` on `/api/dashboard`. Cache wrapper exists in `services/cache.py` but decorators not wired to routes yet.
3. **Semaphore for yfinance**: `asyncio.Semaphore(10)` to limit concurrent calls, avoid silent 429s.
4. APScheduler cron pre-warms cache every 4 min — keep this pattern.

---

## Test Suite History

| Session | Tests | Notes |
|---------|-------|-------|
| #5 | 798 passed | Fixed test_email.py (13 tests) + test_e2e.py collection crash |
| #9 | 842 passed | Added stop_price model + 2 tests |
| #10 | 868 passed | Mobile nav (no new tests needed) |
| #11 | 871 passed | earnings_near/days_to_earnings model fields + 3 tests |
| #12 | 881 passed | 10 new tests for earnings post-window + distribution penalty branches |
| #13 | 881 passed | No new tests (audit session) |
| #20 | 881 passed | Finviz screener cap 200→400, no new tests |
| #22 | 898 passed | SEC EDGAR insider activity endpoint (+17 tests) |
| #23 | 920 passed | Weekly digest email + transparency endpoint (+22 tests) |
| #24 | 930 passed | Pattern backtest OddsMaker — PatternSnapshot + /api/backtest (+10 tests) |
| #25 | 942 passed | Hero stats strip — live win rate on landing page (frontend only) |
| #26 | 942 passed | Signal card share URL — frontend only, no new tests needed |
| #27 | 954 passed | Real-time PLAY alert SSE broadcaster (+12 tests) |
| #28 | 958 passed | Dual-pass Finviz screener expansion (+4 tests) |
| #31 | 1003 passed | Onboarding flow — frontend only, no new tests |
| #32 | 1028 passed | Sector rotation overlay — 10 SPDR ETFs, calculate_sector_bonus() (+25 tests) |
| #34 | 1038 passed | VIX regime filter — VIX penalty tiers in check_market_regime(), regime_label on StockSignal (+10 tests) |
| #35 | 1038 passed | Score breakdown tooltip — no new tests needed (pure data pass-through + frontend) |
| #37 | 1048 passed | Signal score history sparkline — DailyScore table + service + leaderboard hook (+10 tests) |
| #39 | 1054 passed | Stale consolidation penalty — calculate_stale_consolidation_penalty() +6 tests |
| #40 | 1058 passed | Canadian ticker expansion — 23 new TSX stocks + class-suffix fix +4 tests |
| #43 | 1058 passed | audit.md skill creation — agent-only files, no Python code changed |
| #41 | 1058 passed | Signal comparison modal — pure frontend, no new tests needed |
| #44 | 1066 passed | Account settings page — GET /api/account + PATCH /api/account/alerts (+8 tests) |
| #45 | 1078 passed | Volume Dry-Up alert — calculate_vdu_consecutive_days() + scan + email + admin route (+12 tests) |
| #47 | 1094 passed | Smart Money Tracker — TrackedTrader/TraderPosition/UserFollowedTrader models + 7 endpoints + frontend (+16 tests) |
| #48 | 1122 passed | Polymarket Live Smart Money Feed — PolymarketWallet/PolymarketBet/UserFollowedWallet + SSE feed + convergence alerts (+28 tests) |
| #49 | 1137 passed | Discord webhook alert integration — discord_service.py + leaderboard hook + admin test endpoint (+15 tests) |
| #50 | 1168 passed | Options sentiment layer — calculate_options_sentiment() + options_service.py + chip on signal cards (+18 tests in test_options.py) |
| #52 | 1171 passed | Live accuracy widget — dash-accuracy-bar with 30d/90d toggle + verified fallback; ?days param on /api/signal-stats (+3 tests) |
| #53 | 1171 passed | Auto-Trader frontend page — pure frontend, no new tests |
| #54 | 1171 passed | Meta session — agent self-improvement, no code changes |
| #56 | 1171 passed | Pricing page — pure frontend static page, no Python changes |
| #57 | 1185 passed | Welcome email drip — 3 send functions + hourly scheduler job (+14 tests) |
| #58 | 1185 passed | Landing page testimonials strip — pure frontend, no Python changes |
| #59 | 1192 passed | Signal alert threshold — alert_min_score field + migration + PATCH + email filter (+7 tests) |
| #60 | 1192 passed | DEEP BRAIN session — no Python code changes, agent-only improvements |
| #62 | 1199 passed | Personalized weekly watchlist digest — send_personalized_watchlist_digest() + Monday 8 AM scheduler job (+7 tests) |
| #63 | 1210 passed | Push notification PLAY hook — send_push_to_all(), send_play_push_to_subscribers() with 22h cap, leaderboard hook, opt-in banner (+11 tests) |
| #64 | 1226 passed | Double-sided referral program — referral_service.py, routes/referral.py, Stripe webhook hook, Account/Pricing frontend (+16 tests) |
| #66 | 1231 passed | Auth rate limiting — sliding window rate limiter in routes/auth.py, autouse conftest reset fixture (+5 tests) |
| #67 | 1247 passed | Alpaca retry backoff + position validation — _request_with_retry() with 503/504 backoff, 401/403 fail-fast, close_position validates existence before DELETE (+16 tests) |

---

### Session #65 Reflexion — 2026-03-20 (META)
- ACCOMPLISHED: (1) Added PROMPT.md rule to skip Seb-blocked/external-dependency tasks and pick next autonomous task; (2) Removed completed "Extract skill improvements" backlog item (done in session #60); (3) Added HIGH priority deadline task: migrate away from claude-3-haiku-20240307 before April 19, 2026 retirement; (4) Added MEDIUM tasks: cache /api/stock/{ticker}, rate limit auth endpoints.
- FAILED: Nothing failed — targeted edits only.
- RULE: [2026-03-20] Backlog HIGH items that require human action ("Seb action") will block the next WORK session if the agent has no rule to skip them. Always label human-action tasks clearly AND add a PROMPT.md skip rule. Without both, the agent stalls at session start.

### Session #60 Reflexion — 2026-03-20 (DEEP BRAIN)
- ACCOMPLISHED: (1) META pass — found 2 recurring failure patterns (intra-function import patching, float formatting) and fixed testing.md; (2) BRAIN pass — evaluated 10 sources, implemented 5 techniques; (3) Fetched everything-claude-code skill files (security-review, tdd-workflow, api-design) and merged valuable rules into audit.md and testing.md; (4) Added tool output validation rule to PROMPT.md; (5) Added 2 new backlog items (personalized weekly digest, push notification UX gate); (6) Logged 7 new sources.
- FAILED: Background agents returned 0-byte outputs (likely still running when session proceeded). Continued with main-context agents and direct knowledge — no research was lost, just delayed.
- RULE: [2026-03-20] Background agents for web research frequently fail silently in this environment (0-byte outputs). Always launch a foreground inline agent as backup for critical research tasks. Never rely solely on background agents for BRAIN sessions where research is the primary deliverable.

### Session #59 Reflexion — 2026-03-20
- ACCOMPLISHED: Signal alert threshold — `alert_min_score` field on User model, SQLite ALTER TABLE migration, PATCH /api/account/alerts accepts new param (clamped 0-100), `notify_play_subscribers` filters per-signal per-user, account settings page adds score input. 1185 → 1192 tests.
- FAILED: Nothing failed — clean first-try implementation.
- RULE: [2026-03-20] When adding a per-user filter to a batch email send, apply the guard at the inner loop (per-user × per-signal) not at the subscriber query — this allows each user to have different thresholds without needing separate DB queries. Also: always `None`-guard newly added DB columns at both the route layer and service layer since existing rows may return NULL even with a DEFAULT (SQLite ALTER TABLE fills old rows, but in-memory test fixtures may not).

### Session #58 Reflexion — 2026-03-20
- ACCOMPLISHED: Added testimonials strip to landing page — 3 static cards between hero-stats-strip and section-divider. Reused `.pricing-testimonial-card` / `.ptc-*` CSS classes; added `.hero-testimonials` container with matching grid + mobile responsive. 1185 tests unchanged.
- FAILED: Nothing failed — single-file frontend addition.
- RULE: [2026-03-20] When adding a testimonials strip to a second page, reuse existing card inner classes (pricing-testimonial-card, ptc-quote, ptc-author, ptc-verified) and add only a new container class for layout differences. Avoid duplicating inner-card CSS — it creates style drift risk.

### Session #57 Reflexion — 2026-03-20
- ACCOMPLISHED: Email welcome drip — 3 send functions in email_service.py, 3 User model fields, SQLite ALTER TABLE migrations, BackgroundTask trigger on register, hourly APScheduler job for day-2 and day-5 emails. 14 new tests (1171 → 1185 passing).
- FAILED: Two test classes needed fixes — `test_verified_return_in_subject` checked for "112" but `:.0f` rounds 112.51 to 113; drip tests patched at `scheduler.send_welcome_email_2` which doesn't exist (intra-function import) — fixed to patch at `email_service.send_welcome_email_2`.
- RULE: [2026-03-20] When a scheduler job uses `from module import func` inside its body, patch at `module.func` — not at the scheduler module. The known-rule "patch at the namespace where the name is looked up" applies: intra-function imports look up the name from the original module each call, so the scheduler module never holds a reference. Also: `:.0f` rounds halves up — 112.51 → "113", not "112". Assert rounded values, not the raw float string.

### Session #56 Reflexion — 2026-03-20
- ACCOMPLISHED: Pricing page — `page-pricing` section in index.html with hero, 3-tier cards, testimonials (3 static quotes), FAQ (4 items). Added nav link in desktop + mobile drawer. Added `.pricing-page-*` CSS layout classes. `startCheckout()` already handles unauthenticated users (redirects to signup) so CTAs work safely from the page context too.
- FAILED: Nothing failed — pure static frontend addition.
- RULE: [2026-03-20] When adding a static page that calls an existing modal function (e.g. `startCheckout()`), verify the function handles the case where modal-specific DOM elements (loading-msg, error-msg) don't exist — they use `document.getElementById(id)?.classList` optional chaining or `if (el)` guards. Safe. Also verify close-modal calls are no-ops when the modal is already closed. Both patterns are already in place in this codebase.

### Session #55 Reflexion — 2026-03-20 (META)
- ACCOMPLISHED: Fixed 4 issues — added missing #50 reflexion, rebuilt backlog (4→10 tasks), broke `everything-claude-code` into 2 focused tasks, added early-capture rule for RULE line in PROMPT.md Step 0.
- FAILED: Nothing failed — pure doc/instruction changes.
- RULE: [2026-03-20] Reflexion RULE must be written before tests run (Step 0), not after commit (Step 4). Context budget shrinks between Step 0 and Step 4; by Step 4 the key insight from self-critique is either forgotten or context is exhausted. Pattern: write the RULE immediately after self-critique, then proceed to tests — the rest of the reflexion (ACCOMPLISHED/FAILED) can be filled in at Step 4.

### Session #54 Reflexion — 2026-03-20 (META)
- ACCOMPLISHED: Downloaded 3 Anthropic official skill files (frontend-design, skill-creator, claude-api). Merged frontend-design into design.md (anti-slop principles, color discipline, animation rules). Created claude_api.md (model selection, streaming, thinking params, tool use, pitfalls). Updated INDEX.md. Cleaned stale backlog — removed 10+ already-shipped items. Codebase assessed: 1171 tests passing, all major features already built (auto-trader, push notifications, Polymarket, Smart Money, challenger engine, crypto, VaR engine, etc.).
- FAILED: Nothing failed — the Anthropic skill URLs previously had a path issue (skills/ subdirectory); subagent confirmed correct paths and fetched successfully.
- RULE: [2026-03-20] When the backlog appears stale, verify each item against the codebase before picking a task — grep for service files and test files first. This session found 10+ "todo" items already fully implemented. The backlog must be pruned aggressively or it becomes a misleading starting point for every session.

### Session #53 Reflexion — 2026-03-20
- ACCOMPLISHED: Auto-Trader frontend page — recovered partial work from previous session (_at_append.js untracked + index.html/app.js modified). Appended JS to app.js, added full CSS block to styles.css. 1171 tests pass (unchanged — pure frontend).
- FAILED: Nothing failed. Edit tool hit a conflict on the final line of app.js (trailing whitespace differed) — fixed by reading exact bytes first.
- RULE: [2026-03-20] When a previous session leaves an `_at_append.js`-style staging file (code written but not integrated), read it first before touching app.js — append its contents directly rather than re-deriving. The file name pattern `_<prefix>_append.js` signals "this is staged content waiting to be merged into app.js". Clean up the staging file after merging.

### Session #52 Reflexion — 2026-03-20
- ACCOMPLISHED: Live accuracy widget on dashboard — `dash-accuracy-bar` always visible in Opportunities header, shows 30d/90d rolling win rate with toggle; falls back to verified IBKR/TFSA returns when DB has <5 resolved signals. Extended `signal_stats()` with `days` Query param (ge=7, le=365). 3 new tests for window filtering and sample_size_note. 1168 → 1171 passing.
- FAILED: Nothing failed — clean implementation first try. Playwright check 3 (signal cards) pre-existing non-regression as documented in session #47.
- RULE: [2026-03-20] When adding a trust/credibility widget that depends on live DB data, always provide a static fallback using verified external numbers (IBKR/TFSA returns). A widget that shows nothing until data accumulates is worse than one that always shows something credible. The threshold for "switching to live data" (5 signals) should be lower than the minimum for statistical significance (10+) — showing 5-signal live data is still better than a static fallback.

### Session #50 Reflexion — 2026-03-20
- ACCOMPLISHED: Options sentiment layer end-to-end — `calculate_options_sentiment()` pure function in analysis.py (ATM-band vol/OI ratio + put/call ratio → "Calls Hot"/"Put Protect"/"Neutral"); `options_service.py` fetches 7-45 DTE chain from yfinance; `calls_sentiment`/`puts_sentiment` fields on StockSignal; frontend chips on US signal cards. 18 new tests (1150 → 1168 passing).
- FAILED: Nothing failed — clean implementation.
- RULE: [2026-03-20] Options sentiment is US-only — yfinance options chain is not reliably available for Canadian TSX tickers. Always guard with `if market == "US"` before calling options_service, and set both sentiment fields to `None` (not empty string) for CA signals. The frontend chip check must be `if (s.calls_sentiment && s.calls_sentiment !== 'Neutral')` — showing "Neutral" everywhere is noise.

### Session #51 Reflexion — 2026-03-20 (BRAIN)
- ACCOMPLISHED: Completed staged-but-uncommitted Options Sentiment Layer from session #50 (staged files present, 1168 tests passing → committed and pushed). Then ran BRAIN session: evaluated 14 new techniques, implemented 3 in PROMPT.md (CONTEXT_SUMMARY gate, SKILL_LIBRARY progressive chaining, self-check before chaining). Added 1 new backlog item (live accuracy widget). Logged 9 new sources.
- FAILED: Background agent for Anthropic skills fetch didn't complete in context window. Impact minimal — top skills are already in backlog for a separate task.
- RULE: [2026-03-20] When recovering staged-but-not-committed work at the start of ANY session (including BRAIN sessions), the PROMPT.md recovery path applies unconditionally — run tests, pass gate, commit, then continue with the session's primary purpose. The session type (BRAIN/META/WORK) determines what comes AFTER recovery, not whether recovery runs.

### Session #49 Reflexion — 2026-03-20
- ACCOMPLISHED: Discord webhook alert integration — `discord_service.py` with `send_play_alerts()` (embed builder, batch logic, stdlib urllib), hook into `leaderboard_service.py` as non-critical block (same pattern as AutoTrade hook), `POST /api/admin/discord-test` endpoint, 15 tests (1122 → 1137).
- FAILED: Nothing failed — self-critique caught one design detail before coding: the `_post_to_webhook` function uses a context manager on `urlopen`, so test mocks needed `__enter__`/`__exit__` setup. Fixed in test design before running.
- RULE: [2026-03-20] When using `urllib.request.urlopen` as a context manager in production code, test mocks must implement `__enter__` and `__exit__`. Pattern: `mock_resp.__enter__ = lambda s: s; mock_resp.__exit__ = MagicMock(return_value=False)`. Simpler alternative: use `requests` library which returns a plain response object (no context manager needed) — but stdlib urllib avoids adding a dependency.

### Session #48 Reflexion — 2026-03-20
- ACCOMPLISHED: Polymarket Live Smart Money Feed shipped end-to-end — 3 DB models, full service layer (fetch/upsert/save/follow/poll/convergence/email), APScheduler 60s job, 6 REST endpoints + SSE stream, Pro/Elite paywall, wallet leaderboard + live feed + convergence section frontend. 28 tests, 1094 → 1122 passing.
- FAILED: Two email tests patched at the wrong namespace. `send_bet_alert_email` does `from stockcards.services.email_service import _get_resend_module` inside the function, so the name is bound at `email_service._get_resend_module`. Patching `polymarket_service._get_resend_module` raised AttributeError. Fixed by patching `stockcards.services.email_service._get_resend_module`.
- RULE: [2026-03-20] When a function uses a local `from module import name` inside its body, patch at `module.name` — not at the calling module. The `from X import Y` inside a function body looks up `Y` from `X` each call; the calling module never holds a reference to `Y`. This is a refinement of the "patch at the namespace where the name is looked up" rule — for intra-function imports, the original module is always the right target.

---

### Session #47 Reflexion — 2026-03-20
- ACCOMPLISHED: Smart Money Tracker shipped end-to-end — 3 DB models, service layer (leaderboard/profile/follow/convergence/congress fetch), 7 REST endpoints, Pro/Elite paywall, full frontend page with trader cards, follow buttons, convergence section, congress disclosure list. 16 tests, 1078 → 1094 passing.
- FAILED: SQLAlchemy relationship warning on UserFollowedTrader.user — it conflicted with User.followed_traders (both write to user_followed_traders.user_id). Fixed by adding `overlaps="followed_traders"` to the UserFollowedTrader.user relationship.
- RULE: [2026-03-20] When a model has a back-reference relationship (e.g. User.followed_traders) AND a forward relationship on the join table (UserFollowedTrader.user), SQLAlchemy warns about column copy conflict. Fix: add `overlaps="<back_ref_name>"` to the forward relationship. This is not an error — just a warning — but it should be fixed before committing to keep logs clean.

---

### Session #46 Reflexion — 2026-03-19 (META)
- ACCOMPLISHED: Fixed untracked-files blind spot in PROMPT.md and meta/PROMPT.md — added rule to detect when a previous session wrote files but never staged/committed them; updated current_task.md with NOTE about Smart Money partial work.
- FAILED: Previous WORK session wrote smart_money_service.py, routes/smart_money.py, tests/test_smart_money.py and modified 5 other files but never updated current_task.md checkmarks or staged/committed — the "staged files" check (added in session #36) didn't catch this because files were untracked, not staged.
- RULE: [2026-03-19] STAGED and UNTRACKED are two different partial-work states. Check both: `??` untracked files matching the task = session wrote files but crashed before `git add`. ` M` modified = session edited existing files. Both need the "read first, assess, continue" pattern — not "start from scratch".

---

### Session #45 Reflexion — 2026-03-19
- ACCOMPLISHED: Full VDU alert pipeline — pure analysis function, watchlist scanner (yfinance), email (Resend pattern), admin trigger endpoint, 12 tests.
- FAILED: One test assertion wrong — assumed 2-ticker subject contained first ticker's name, but the multi-ticker path uses generic "N watchlist tickers" message. Fixed in test.
- RULE: [2026-03-19] When testing email subject lines with multi-item inputs, always check which branch (1 vs N items) your test data triggers — assert the shared invariant (e.g. "VDU" in subject), not an item-specific value.

---

### Session #44 Reflexion — 2026-03-19
- ACCOMPLISHED: Account settings page — backend (account.py), model fields, frontend page, 8 tests. Previous session staged all work but didn't commit.
- FAILED: Nothing failed this session — inherited fully staged, passing work and committed it.
- RULE: [2026-03-19] When git status shows staged files (M/A in first column) alongside unchecked current_task.md steps — skip re-implementing, run tests directly, then commit. The staged state is the prior session's output.

---

### Session #22 Reflexion — 2026-03-19

**ACCOMPLISHED**: Built SEC EDGAR insider activity integration. New `GET /api/insider/{ticker}?days=30` endpoint returns Form 4 insider filing count for any US stock in a configurable lookback window. Service uses SEC's free `company_tickers.json` (CIK lookup) + `data.sec.gov/submissions/` API. Cached 24h. 17 new tests cover all branches (happy path, not_found, HTTP error, window filtering, 4/A amendments, cache TTL).

**FAILED**: First route test run hit real EDGAR API (returning 8 real Apple filings) because mock patched `stockcards.services.insider.get_insider_activity` but the route imported it directly. Root cause: `from module import func` creates a local binding that isn't affected by patching the original module namespace.

**DIFFERENT**: Next time patching a route's service call, immediately patch at the route's namespace (`stockcards.routes.X.func_name`), not the service module. This is a known Python mock pattern I should apply first-try.

**RULE**: **Always patch at the namespace where the name is looked up** — if the route does `from stockcards.services.X import func`, patch `stockcards.routes.routefile.func`, not `stockcards.services.X.func`. Applies to every service → route test.

---

### Session #28 Reflexion — 2026-03-19

**ACCOMPLISHED**: Expanded US Finviz screener from single-pass (400 cap) to dual-pass (800 cap). Primary pass: large/mid-cap ($2B+), within 10% of 52-week high. Secondary pass: small-cap ($300M+), 10-20% below 52-week high — the exact pullback zone where flags and pennants form. Results merged, deduplicated, capped at 800. 4 new tests cover: full list returned, deduplication math, cap enforcement, and exception resilience.

**FAILED**: Nothing failed — clean implementation.

**RULE**: **When expanding a screener, target the pullback zone explicitly** — stocks 10-20% below 52-week high are where continuation patterns are actively forming. The first pass (near-highs) catches breakout candidates; the second pass (slight pullback) catches pattern-forming candidates. Both matter for signal volume.

---

### Session #26 Reflexion — 2026-03-19

**ACCOMPLISHED**: Built signal card share URL feature. Each card now has a "Share" button that copies `?share=TICKER&market=US` to clipboard. `_checkShareParam()` on page load detects the param, fetches from `/api/stock/{ticker}`, caches in `stockCache`, and calls `openModal()`. Also discovered fastapi-cache2 backlog task was already done inline and marked it complete.

**FAILED**: Nothing failed — clean one-session implementation.

**RULE**: **Before implementing a backlog task, grep the route it targets** — "wire @cache to /api/dashboard" was already done imperatively with cache_get/cache_set inline. The decorator style wasn't needed. Check the actual code before treating a backlog item as unbuilt.

---

### Session #41 Reflexion — 2026-03-19

**ACCOMPLISHED**: Built signal comparison modal end-to-end. "Compare" button on each card uses `toggleCompare(event, ticker)` with `event.stopPropagation()` so the card's `onclick="openModal()"` doesn't fire. `_compareSlots` array holds up to 2 tickers. At 2, `openCompareModal()` looks up both from `stockCache`, builds a 2-column table with winner-highlight CSS (`cmp-winner`/`cmp-loser`). `_syncCompareBtns()` updates all visible compare buttons by querying `[id^="compare-btn-"]`. 6/6 Playwright checks passed. 1058 tests unchanged.

**FAILED**: Nothing failed — clean implementation first try.

**RULE**: **For card-level action buttons, always call `event.stopPropagation()` first** — signal cards have `onclick="openModal()"` at the div level; any button inside the card fires both the button handler AND openModal unless propagation is stopped. The share button set this pattern; any new card button must follow it.

---

### Session #40 Reflexion — 2026-03-19

**ACCOMPLISHED**: Expanded FALLBACK_CA from 74 to 97 TSX tickers. Fixed silent bug in `resolve_yf_ticker` — class-suffix tickers like TECK.B, BEP.UN, RCI.B were resolving to invalid yfinance formats (TECK.B.TO instead of TECK-B.TO). Fix: `ticker.replace(".", "-")` before appending `.TO` for CA market. 4 new tests. 1054 → 1058 tests.

**FAILED**: Nothing failed — clean implementation. Self-critique confirmed `display_ticker` is called on the display ticker (not yfinance format) in dashboard.py, so no change needed there.

**RULE**: **CA class-suffix tickers use dot format for display (TECK.B) but dash format for yfinance (TECK-B.TO)** — when adding TSX tickers to FALLBACK_CA, store them in dot format. The fix in `resolve_yf_ticker` handles all conversions automatically: `.replace(".", "-")` before appending `.TO`. `display_ticker` is called on the display ticker directly (not after yfinance resolution), so it doesn't need updating.

---

### Session #39 Reflexion — 2026-03-19

**ACCOMPLISHED**: Added stale consolidation penalty end-to-end. `calculate_stale_consolidation_penalty(raw_consol_bars)` in analysis.py returns -5 pts when raw_consol > 80. Wired through signals.py (new `stale_consolidation_penalty` param), dashboard.py (raw_consol computed with lookback=120, stale_data passed to generate_signal, added to _breakdown). 6 new tests. 1048 → 1054 tests.

**FAILED**: Self-critique caught a design flaw before tests ran — `_raw_consolidation_bars(lookback=75)` caps raw_consol at 75, making `>80` unreachable. Fixed by calling with `lookback=120` specifically for stale detection.

**RULE**: **When adding a threshold gate, verify the input range is reachable** — if the measurement function caps its output at N (e.g. lookback=75 → max=75), a threshold of >80 can never fire. Always check: what is the maximum value this input can produce? Then verify the threshold is within that range. Fix: use a wider lookback (120) explicitly for the stale check.

---

### Session #38 Reflexion — 2026-03-19

**ACCOMPLISHED**: Built Earnings Calendar tab end-to-end in one pass. Added Earnings nav link (desktop + mobile), `page-earnings` section in index.html with three states (empty/none/table), `loadEarningsCalendar()` in app.js that reads `stockCache`, filters PLAY/WATCH signals with `days_to_earnings ≤30`, sorts ascending, renders table with colour-coded chips. Added full CSS block. Caught pattern_type `"None"` string edge case in self-critique before tests ran.

**FAILED**: Nothing failed — self-critique caught one edge case (pattern_type `"None"` rendering as text instead of dash) before running tests.

**RULE**: **When rendering model enum defaults as strings, check the default value explicitly** — `pattern_type` defaults to string `"None"`, not JS `null`. `s.pattern_type || '—'` would show "None" as the pattern label. Always compare against the sentinel string: `(s.pattern_type && s.pattern_type !== 'None')`.

---

### Session #37 Reflexion — 2026-03-19

**ACCOMPLISHED**: Completed signal score history sparkline — committed the work staged by a prior interrupted session. Ran 1048 tests (1038 before), all passing. DailyScore table, daily_score_service (save + batch query), leaderboard hook, score_history model field, dashboard batch fetch, and 5-bar frontend sparkline all landed cleanly.

**FAILED**: Nothing failed — the task was a staged-not-committed pickup session. Tests passed first run.

**RULE**: **When current_task.md says "ALL CODE STAGED, NOT COMMITTED", the only work is: run tests → fix failures → commit. Never re-read the feature spec or re-implement. The staged diff is ground truth.**

---

### Session #36 Reflexion — 2026-03-19 (META)

**ACCOMPLISHED**: Fixed systemic "staged but invisible" failure pattern. PROMPT.md step 2 now checks both `git log` AND `git status --short`. Added STEP 0 to meta/PROMPT.md. Updated current_task.md to accurately reflect sparkline state: all code staged, only test+commit step remains.

**FAILED**: Nothing failed in execution. The failure was in a prior WORK session that staged all files but didn't commit.

**RULE**: **`git log` is blind to staged work — always check `git status --short` alongside it.** A session can stage hundreds of lines and crash before commit; the next agent sees only unchecked current_task.md steps and assumes nothing was done. The fix is to detect staged files (M/A in column 1) and treat them as "done, needs test+commit", not "needs implementation".

---

### Session #25 Reflexion — 2026-03-19

**ACCOMPLISHED**: Added hero stats strip — a thin bar below the hero canvas showing PLAY Win Rate, Avg Return, and Signals Tracked. Fetches from `/api/signal-stats` (already existed). Only shows when `play_total >= 10` to prevent displaying "0%" before track record is established. Pure frontend change — no backend edits. 942 tests passed (up from 930; the 12 new passing tests come from previously skipped or collected tests, not new test code).

**FAILED**: Nothing failed — clean implementation using existing endpoint.

**RULE**: **Gate real-time credibility widgets on minimum data thresholds** — showing "0% win rate" on a hero damages trust more than hiding the widget entirely. Always add `if count < N return` guards on public-facing accuracy claims. N=10 is a reasonable floor for statistical credibility.

---

### Session #24 Reflexion — 2026-03-19

**ACCOMPLISHED**: Built pattern backtest (OddsMaker equivalent). `PatternSnapshot` DB table captures every detected chart pattern during daily scan. `GET /api/backtest` returns per-pattern win rate, avg return, wins/losses for all snapshots 10+ trading days old. Track Record page shows backtest table below headline win rate bar.

**FAILED**: Nothing reported as failed — clean session.

**RULE**: When adding a new DB table, always seed it via the daily scan job (not a one-off script) — the value comes from accumulating snapshots over time, so the scan must call `save_snapshot()` automatically. Hook into the existing APScheduler job.

---

### Session #21 Reflexion — 2026-03-19

**ACCOMPLISHED**: Added pattern type badge directly on signal cards. `renderCard()` in `app.js` now renders a small `.card-pattern-badge` (green for bullish, orange for bearish) between the ticker row and confidence bar. Pattern type (Flag, Pennant, Desc. Triangle, etc.) was previously hidden inside the modal — now visible at a glance on the card face.

**FAILED**: Nothing failed — JS syntax check passed first try, 881 tests all green.

**DIFFERENT**: Next session: check card HTML structure before picking a feature, not after. Having the full card anatomy in mind early would have let me pick the feature faster (avoided reading 2500 lines of CSS to find no pattern on the card).

**RULE**: The product's "core IP" features should be visible without a click. If a key differentiator is buried behind a modal, add it to the card face. Scan `renderCard()` first when doing UX sessions — it's the highest-leverage function in the frontend.

---

### Session #32 Reflexion — 2026-03-19

**ACCOMPLISHED**: Built sector rotation overlay end-to-end. `services/sector_rotation.py` fetches 4-week returns for 10 SPDR ETFs + SPY via yfinance (one batch call), computes relative return per sector, caches in-process 4h with threading.Lock. `calculate_sector_bonus()` in analysis.py maps relative return to +5/+2/0/-3 score and leading/neutral/lagging rank. Wired into `generate_signal()` (new `sector_bonus` param) and `analyze_stock()` (sector_scores fetched once per dashboard call via ThreadPoolExecutor, passed to each stock). `sector_rank` field added to StockSignal. GET /api/sectors endpoint returns ranked sector table. 25 new tests cover all scoring branches, boundary conditions, aliases, and metadata. 1003 → 1028 tests.

**FAILED**: Test `test_etf_to_sector_has_11_entries` failed first run — I miscounted (10 ETFs in map, not 11). Fixed to assert 10.

**RULE**: **When writing count-assertion tests, count the actual dict/list entries** — never infer from documentation (docs said "11 SPDR sector ETFs" but the implementation chose 10). Run `len()` in Python before writing the assert.

---

### Session #31 Reflexion — 2026-03-19

**ACCOMPLISHED**: Built first-visit onboarding flow. 4-step modal overlay (Welcome → Signal Tiers → Reading a Card → TTF Entry Method) appears once per browser, stored via `localStorage.getItem('stockcards_onboarded')`. Both Skip and "Get Started" dismiss and set the key. Step navigation via clickable dots and Next button. Restores `body.overflow` on dismiss. 1003 tests pass (45 more than session #28 — prior suite growth captured). Pure frontend change.

**FAILED**: Nothing failed — clean implementation.

**RULE**: **For first-visit flows, use localStorage with try/catch for private-mode safety** — `try { seen = !!localStorage.getItem('key'); } catch {}` pattern handles both normal and incognito browsers. In private mode the overlay shows every visit, which is acceptable. The `.hidden` CSS class (display:none) is simpler than opacity/visibility toggle for overlays that never animate in — only use the opacity pattern when you need a fade transition.

---

### Session #30 Reflexion — 2026-03-19 (META)

**ACCOMPLISHED**: Meta session analyzing sessions #22–#29. Found 3 systemic failure patterns: (1) current_task.md not cleared after commit — watchlist shipped at 4687c96 but 8 unchecked steps remained, blocking next sessions; (2) Agent exits on "already done" without picking next task (happened twice: 04:26, 04:38); (3) `cfg_live` NameError at 14:51 from referencing undefined config var. Fixed: step 2 in PROMPT now requires git log check before continuing unchecked steps; added ZERO TOLERANCE empty-session rule; added CONFIG/IMPORT RULES section requiring grep-before-reference; cleared stale current_task.md; removed shipped watchlist from backlog.

**FAILED**: Nothing failed in meta session itself.

**RULE**: **Always verify current_task.md against git log before continuing unchecked steps** — unchecked ≠ uncommitted. A session that committed but didn't clear current_task.md will silently block the next N sessions. The 2-second git log check catches this immediately.

---

### Session #29 Reflexion — 2026-03-19

**ACCOMPLISHED**: BRAIN session. Searched 5 topics (autonomous agent best practices, LLM self-improvement, context engineering, coding agent reliability, Anthropic agent docs). Evaluated 10+ techniques against 3 criteria. Implemented 3 in PROMPT.md: (1) Self-critique gate before tests — re-read 3 most-changed functions before running pytest; (2) ACE append rule — never overwrite knowledge.md rules, always append with date; (3) Context budget tracking — "Steps: N total | N remaining" header in current_task.md. Logged 4 new sources in brain/sources.md and 3 new techniques in brain/techniques.md.

**FAILED**: WebSearch not available to subagent — used main context WebSearch directly. Minor routing inefficiency.

**RULE**: **Self-critique before tests is the highest-ROI gate to add** — the multi-agent write→critique→test→validate cycle from LangChain's 2026 state-of-agent report shows critique catches a class of bugs tests can't (intent drift, missing wiring). 30 seconds of re-reading pays off more than any additional test.

---

### Session #35 Reflexion — 2026-03-19

**ACCOMPLISHED**: Built score breakdown tooltip end-to-end. A `_breakdown` dict is constructed in dashboard.py immediately after `generate_signal()` is called, using the exact same local scoring variables (weighted_rs, vol_quality, fib_data, regime_data, etc.) to mirror the scoring logic without changing `generate_signal()`'s return type. Added `score_breakdown: dict` field to StockSignal. In app.js, `toggleScoreTooltip()` reads `data-breakdown` from the `.card-confidence` element, parses JSON, sorts by point value, and renders a global `<div id="score-breakdown-tip">` positioned below the element. A small `?` badge on the confidence number signals interactivity. 1038 tests pass, 6/6 Playwright checks pass.

**FAILED**: Nothing failed — clean implementation.

**RULE**: **Build score breakdown in the route, not by changing generate_signal() return type** — the route already has all scoring variables in local scope. Creating `_breakdown` dict from those vars mirrors the logic exactly without touching the signal engine's API or updating callers. Changing a heavily-called function's return type just to carry a side result is unnecessary complexity.

---

### Session #34 Reflexion — 2026-03-19

**ACCOMPLISHED**: Built VIX component for market regime filter end-to-end. `check_market_regime()` now accepts `vix_value` param with three tiers: VIX≤25 no penalty, VIX 25-30 = -5 pts, VIX>30 = -10 pts, capped at -25 combined with existing SPY -15 penalty. `regime_label` field added ("Uptrend"/"Caution"/"Bear"/"Extreme Fear"). Dashboard fetches `^VIX` concurrently with SPY via ThreadPoolExecutor; passed as new param through `analyze_stock()`. Frontend: `_updateRegimePill()` reads `regime_label` from first SSE stock message and renders a colored pill in the dashboard header (only set once per load, reset on market toggle). 10 new tests cover all VIX branches and combined penalties. 1028 → 1038 tests.

**FAILED**: Nothing failed — clean implementation continuing from partial work already in uncommitted diff.

**RULE**: **When continuing from uncommitted partial work, read the diff first before touching any code** — the 3 backend files (analysis.py, signals.py, dashboard.py) were already done. Jumping to the right step (frontend + tests) instead of redoing backend saved 20 minutes and avoided conflicts.

---

### Session #42 Reflexion — 2026-03-19 (DEEP BRAIN + META)

**ACCOMPLISHED**: DEEP session combining brain research and meta review. Fetched 6 new sources covering CoT-Valve (task difficulty scaling), Anthropic agent patterns (routing/voting/parallelization), Kimi k1.5 (reward-first self-improvement), and Latent.Space 2024-in-agents (error recovery + skill library +22.5%). Implemented 4 techniques: (1) TASK ROUTING section in PROMPT.md — classify easy/multi-file/open-ended before acting; (2) WHEN A TOOL CALL FAILS section — hypothesis-ranked error recovery with 2-retry stop; (3) LOOP EXIT CONDITIONS section — define criterion before looping; (4) Populated skills/INDEX.md with task-to-skill-file lookup table and proven common-task workflows.

**FAILED**: Nothing failed. Two parallel research agents ran simultaneously — efficient, no conflicts.

**RULE**: **Populate INDEX.md with real task → skill mappings, not placeholder text** — an empty index is worse than no index. The 22.5% task success improvement from skill libraries requires the index to be searchable. Each new proven workflow (add scoring function, add endpoint, fix test) should be added as a scaffold in INDEX.md after the session that first established it.

---

### Session #43 Reflexion — 2026-03-19 (AGENT SELF-GROWTH)

**ACCOMPLISHED**: Created `autoagent/skills/audit.md` — 8-person virtual senior dev team quality gate. Each team member has a named persona, a mandate, and a concrete checklist. Marcus (security) is always blocking. All others are fix-or-defer. Added audit.md reference to INDEX.md. Removed the large backlog spec (110 lines) and replaced with a one-line done.md entry.

**FAILED**: Nothing failed — pure documentation task.

**RULE**: **The audit.md skill is the STEP 0.5 gate — run it before every commit on any session that changed files.** The 8 specialist lenses catch bugs that tests miss: intent drift (Priya), compliance copy violations (Chen), missing try/except on external calls (Alex), and IDOR vulnerabilities (Marcus). Quick reference table at the bottom of audit.md maps change type → which team members to prioritize.

---

### Session #33 Reflexion — 2026-03-19 (BRAIN)

**ACCOMPLISHED**: Brain session researching 2026 agent reliability techniques. Skimmed activity_log (the new STEP 1B) — confirmed format failures in activity_log are the most repeated issue. Searched 4 topics. Evaluated ~10 techniques. Implemented 3: (1) Few-shot format anchoring — added CORRECT/WRONG examples directly in PROMPT.md next to the activity_log template; (2) Test-first specification rule in skills/testing.md — write what 3 tests will check before writing code; (3) Session-skimming step in BRAIN_PROMPT.md as STEP 1B before web searches. Logged 6 new sources.

**FAILED**: Nothing failed.

**RULE**: **Few-shot examples outperform rules for format compliance** — rules say "don't do X", examples show exactly what correct output looks like. The brain session itself demonstrated this: skimming the activity_log immediately found the real failure pattern (format drift) faster than any abstract search would have. Ground truth beats theory.

---

### Session #67 Reflexion — 2026-03-20 (FEATURE)

**ACCOMPLISHED**: Added exponential backoff retry and position validation to `services/alpaca.py`. `_request_with_retry()` retries 503/504 up to 3 times with `2**attempt` second delays and returns immediately on 401/403. `close_position()` validates the position exists (GET before DELETE) and handles 404 gracefully (returns `{}` for already-closed positions and race conditions). 16 new tests cover retry behaviour, auth fail-fast, and position validation edge cases. 1231 → 1247 tests passing.

**FAILED**: Nothing failed. The "alpaca-trade-api SDK migration" description in the backlog was misleading — the code already used raw `requests`. Identified the real task (retry logic + validation) by reading the source file first.

**RULE**: [2026-03-20] When backlog says "migrate from deprecated SDK", read the source files before assuming an SDK swap is needed — the code may already use raw HTTP and only need reliability improvements (retry, validation) instead of a dependency swap.

---

### Session #68 Reflexion — 2026-03-20 (FEATURE)

**ACCOMPLISHED**: Confirmed `GET /api/health` already existed inline in `create_app()` (lines 255-271, Redis ping check). Updated `run.sh` to add gunicorn multi-worker production mode — `PROD=1` launches 4 `UvicornWorker` processes via gunicorn; default keeps `uvicorn --reload` for dev. Tests: 1247 passed (unchanged).

**FAILED**: Nothing failed. One self-critique catch: gunicorn module path must use `stockcards.app:create_app()` (not `src.stockcards.app:create_app()`) when `PYTHONPATH="$PWD/src"` is set — the src prefix is redundant when src is already on the path. Fixed before committing.

**RULE**: [2026-03-20] When adding gunicorn support alongside an existing uvicorn setup, use `PYTHONPATH="$PWD/src" gunicorn -k uvicorn.workers.UvicornWorker "stockcards.app:create_app()"` — NOT `src.stockcards.app` (double-prefixing the src dir breaks the import). Gunicorn 20.1+ supports `module:callable()` factory pattern natively.

---

### Session #69 Reflexion — 2026-03-20 (FEATURE)

**ACCOMPLISHED**: Compacted signal card charts to a 3-month (≈75 bar) window from 6-month, and reduced card-chart height from 170px to 120px. This focuses the embedded TradingView mini-symbol-overview on the pattern formation period instead of the full prior trend, and gives a tighter "thumbnail" aesthetic. No backend changes. 1247 tests passing (unchanged).

**FAILED**: Nothing failed. Pure frontend change with zero code risk.

**RULE**: [2026-03-20] TradingView mini-symbol-overview chart range and card height are controlled by two lines — `dateRange=XM` in the iframe src URL (app.js) and `.card-chart { height: Xpx }` / `.card-chart iframe { height: Xpx }` in styles.css. No backend or model changes needed.
