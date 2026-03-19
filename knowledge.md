# Agent Knowledge Base

This file is written and updated by the agent itself after every session.
It captures patterns, lessons, discoveries, and best practices that persist across sessions.
The agent reads this at the start of every session to avoid repeating mistakes.

Fill this in as the agent learns. The agent will append new lessons automatically.

---

## Project Patterns

- All routes in `src/stockcards/routes/`, registered in `src/stockcards/app.py` via `app.include_router()`
- Analysis functions in `services/analysis.py` are pure (no I/O, no yfinance) — testable in isolation
- Ticker resolution: `resolve_yf_ticker("BNS", "CA")` → `"BNS.TO"` for yfinance; `display_ticker("BNS.TO")` → `"BNS"` for display
- Canadian universe: `FALLBACK_CA` list in `services/screener.py`
- Admin endpoints use `_require_admin` dependency pattern (from `routes/admin.py`)
- Signal scoring: additive (no single gate kills a signal); PLAY=70+, WATCH=50-69, DECK=30-49, PASS=<30
- Frontend: single-page app in `frontend/index.html` — all CSS in `frontend/styles.css`, all JS in `frontend/app.js`
- Test runner: `py -m pytest tests/ -q --ignore=tests/test_e2e.py` (Python 3.14 at `C:/Users/arshi/AppData/Local/Python/bin/python.exe`)
- DB models in `db/models.py`; migrations via Alembic or raw SQL in `db/`

## Validation Commands

Run tests: `py -m pytest tests/ -q --ignore=tests/test_e2e.py`
Import check: `py -c "from src.stockcards.app import create_app; print('OK')"`

## Known Issues / Watch Out For

- Python is at `C:/Users/arshi/AppData/Local/Python/bin/python.exe` (Python 3.14) — use `py` or full path
- Never add `.TO` suffix in the frontend — backend handles all ticker resolution
- Don't measure poles across the full 75-bar window — use concentrated 35-bar measurement
- Don't call yfinance inside `analysis.py` — keep it pure math
- When patching optional imports in tests, patch the guard function (e.g. `_get_resend_module`), NOT the raw third-party symbol
- Use `pytest.importorskip("selenium")` for optional browser drivers or collection crashes entire suite
- `stop_price` from `calculate_reward_risk()` must be wired through: model field + route + frontend

## Lessons Learned

### Session #1 — 2026-03-17

**Monkeypatching imported functions**: When a route imports `_fetch_current_prices` from
`signal_history_service`, monkeypatch at `stockcards.routes.signal_stats._fetch_current_prices`
(the local binding), NOT at the service module, for pytest monkeypatch to work correctly.

**Active signal exclusion is critical for win rate credibility**: Including Active signals (still in their
breakout window) inflates the win rate because they haven't had time to fail. Only Late/Expired signals
(10+ trading days old) give a statistically honest picture. This distinction is the product's claim to
credibility versus competitors who cherry-pick win rates.

**Python 3.14 test env**: This machine uses Python 3.14 at
`C:/Users/arshi/AppData/Local/Python/bin/python.exe`. Run tests with:
```
cd "C:/Users/arshi/OneDrive/Desktop/StockCards.ca"
PYTHONPATH=src "C:/Users/arshi/AppData/Local/Python/bin/python.exe" -m pytest tests/test_signal_stats.py -v
```

**Track Record page already has basic win rate**: The existing `loadTrackRecord()` in app.js already
computes a win rate client-side from ALL signals (including Active). The new `/api/signal-stats`
endpoint provides the RESOLVED win rate (subset, more rigorous), shown as a separate headline bar
above the existing stat cards. These serve different purposes — don't remove the existing stat cards.

---

## Competitive Intelligence — 2026-03-17

**Zero competitors publish win rates.** Verified via direct site scrapes:
- Trade Ideas ($89–$178/mo): Holly AI mentioned but NO win rate published
- TrendSpider ($89–$349/mo): No performance claims anywhere
- Scanz ($199–$699/mo): Feature count marketing, no accuracy claims
- StockCharts ($19.95–$49.95/mo): Charting only, no signals
- SwingTradeBot ($19.99–$24.99/mo): US only (NYSE/NASDAQ/AMEX), no Canadian coverage

**Price gap is real**: Nothing at $29/mo offers pattern signals + win rate. Nearest competitors are $89+/mo (Trade Ideas Basic) or $24.99/mo (SwingTradeBot, US-only screener, no signals).

**Canadian market moat**: StockCharts charges extra ($9.95/mo addon) for TSX data. SwingTradeBot explicitly excludes Canadian markets. No dedicated TSX signal product with curated universe exists at this price point.

**Signal ledger > win rate headline**: Publishing a 67% win rate is good. Publishing a *dated, per-signal table* of every PLAY call with entry price and outcome is proof. No competitor does this. It reframes the product from "screener" to "accountable signal service."

**analysis.py is genuine IP**: No Python library (TA-Lib, pandas-ta, stockstats) detects multi-bar structural patterns (flags, pennants, triangles, wedges). These only detect single-bar candlestick patterns. The custom detection in analysis.py is not replicable from any existing library.

**Win rate psychology thresholds**: 60%+ PLAY win rate is the paid conversion floor. Below 55% requires strong R:R documentation. 70%+ justifies $99-$149/mo pricing. Real metric is expectancy = (WR × avg_win) - (LR × avg_loss).

**MarketSmith/MarketSurge (IBD) is methodological competitor**: ~$150/mo, targets cup-with-handle and flat base consolidations near ATH via CAN SLIM. US-only, no win rate published, no gamification. StockCards is cheaper + Canadian + scored tiers.

**Trade Ideas Trustpilot**: 2.3/5 from 28 reviews. "Overwhelming," "no mobile," "dated interface" at $178/mo. Market is ready for a better product.

**Libraries to evaluate for backtesting**:
- `vectorbt` (0.28.4, Jan 2026) — batch signal backtesting, score threshold optimization
- `QuantStats` (0.0.81, Jan 2026) — performance tear sheets
- `backtesting.py` (0.6.5, Jul 2025) — per-pattern win rate computation

**Keys to add for upcoming features**:
- `RESEND_API_KEY` — Resend.com email API, free tier 3,000 emails/mo, for PLAY signal alerts
- `STRIPE_SECRET_KEY` + `STRIPE_WEBHOOK_SECRET` — Stripe Billing for subscriptions
- `CLERK_PUBLISHABLE_KEY` + `CLERK_SECRET_KEY` — Clerk auth (or use custom JWT)

---

## API Key Protocol (ALWAYS FOLLOW)

When a task requires a third-party API key that is not set:
1. Implement the full code anyway — use the env var name as a placeholder (e.g. `os.getenv("STRIPE_SECRET_KEY")`)
2. Update `autoagent/KEYS_NEEDED.md` — add the key row with status ❌ and a note under "Agent Notes" with the date, service, and what feature it unlocks
3. Keep going — never stop or wait for a key. The user fills it in whenever they have time and the feature activates automatically.

KEYS_NEEDED.md is an informational checklist for the user, not a blocker for the agent.

---

## Session #5 — QA — 2026-03-17

### Lesson: Never patch a third-party module that isn't installed

**Root cause**: `test_email.py` patched `resend.Emails.send` directly. Because `resend` isn't installed, `patch()` failed with `ModuleNotFoundError` before any test logic ran — 13 tests crashed silently.

**Fix**: Patch the internal helper (`_get_resend_module`) that wraps the import, not the third-party symbol itself. For tests that must inspect the returned module, inject it via `patch.dict(sys.modules, {"resend": mock})` — this works even when the package isn't installed and avoids `builtins.__import__` recursion.

**Rule**: When a service wraps an optional import in a guard function (e.g. `_get_resend_module`), that guard IS the patch point for tests. Patching deeper into the optional library requires the library to be installed.

### Lesson: Guard E2E test imports with pytest.importorskip

Use `pytest.importorskip("selenium")` at the top of any test module that requires an optional browser driver. Missing the import without this guard crashes the *entire* test collection, turning a "2 skips" situation into a hard error.

### Reflexion — Session #5

1. **ACCOMPLISHED**: Fixed 13 broken `test_email.py` tests and 1 collection-crashing `test_e2e.py` import error. Result: 798 passed, 2 skipped (was 785 passed + 13 failed + 1 collection crash).
2. **FAILED**: Nothing failed in this session. The root cause of both bugs was missing-package guards — straightforward once diagnosed.
3. **DIFFERENT**: Next session: check `pytest --collect-only` first to catch import errors before running, so I spot collection crashes in PHASE 2 not after full run.
4. **RULE**: Patch the module guard function (`_get_resend_module`), not the raw third-party symbol — works without the package installed and is more robust to API changes.

---

## Session #6 Lesson — Freeze outcomes at the DB layer, not the API layer

signal_stats and signal_history originally computed return_pct from live prices on every request.
Adding `exit_price`/`outcome` columns to the DB table and checking them BEFORE the live price fetch
is the right pattern: the DB becomes the source of truth for closed trades. The API layer
doesn't need to know whether a price is "live" or "stored" — it just uses whatever is available.
Pattern: `current = e.exit_price if (e.exit_price and e.exit_price > 0) else prices.get(e.ticker)`

---

## Session #9 (QA) — 2026-03-18

### Reflexion

1. **ACCOMPLISHED**: Found and fixed a silent bug — `stop_price` from `calculate_reward_risk()` was never wired into the `StockSignal` model or dashboard route, so the frontend R:R card stop price always showed '—'. Added `stop_price` field to model, passed it in dashboard.py, and added 2 model tests. Suite: 842 passed (was 840).

2. **FAILED**: Nothing failed. Bug was caught by reading the frontend diff carefully and tracing `s.stop_price` through the API contract.

3. **DIFFERENT**: Next session: when reviewing diffs that add new dict-valued results (like `rr_data = {...}`), immediately cross-check that ALL dict keys are consumed (model + route + frontend). A partial wiring is a silent bug that tests don't catch unless you specifically check model fields.

4. **RULE**: When a function returns a dict with N keys, verify all N keys are threaded through: (1) route passes them to model constructor, (2) model has fields for them, (3) frontend uses them by the same name.

---

## Session #10 (UX) — 2026-03-19

### Mobile Nav Drawer

Added hamburger menu + full-height slide-in drawer for viewports <768px.
CSS pattern: drawer uses `display:flex` + opacity/transform transition rather than height animation — avoids reflow jank on low-end phones.
JS pattern: body scroll-lock (`document.body.style.overflow = ''`) must be restored in BOTH `closeMobileNav()` AND after any navigation — otherwise the page stays locked if user taps a link.
Escape key handler attached to `document` so it works regardless of focus state.

### Validation Commands
Run tests: py -m pytest tests/ -q --ignore=tests/test_e2e.py

### Reflexion

1. **ACCOMPLISHED**: Completed the partially-added mobile nav feature (HTML existed, CSS+JS were missing). Added `.nav-hamburger`, `.mobile-nav-drawer` styles + `toggleMobileNav()`, `closeMobileNav()`, `mobileNavigateTo()` functions. 868 tests pass (unchanged).

2. **FAILED**: Nothing failed. The HTML scaffolding was already in the git diff, which made the task straightforward to identify and finish.

3. **DIFFERENT**: Next session: run `git diff` at the start to find any in-progress partial work before picking a new task — it may be faster to finish something 70% done than start fresh.

4. **RULE**: When HTML is added but CSS/JS is absent, always check if corresponding styles and functions exist before treating it as a new task — it may be a half-finished feature from a prior session.

---

## Session #11 (Research) — 2026-03-19

### Lesson: "Computed but hidden" is a common gap — always check model fields vs route vs frontend

When adding a feature in a prior session, it's easy to compute a value for scoring but forget to expose it. The earnings data was computed inside `analyze_stock()` and used for penalty scoring, but `days_to_earnings` and `earnings_near` were never added to the `StockSignal` model — so the frontend had no way to show users WHY their signal score was lower.

Pattern to follow: every time a function returns a dict, verify all keys are threaded through (1) route passes them to model, (2) model has fields for them, (3) frontend uses them. This is the "Session #9 rule" applied proactively, not reactively.

### Validation Commands
Run tests: py -m pytest tests/ -q --ignore=tests/test_e2e.py

### Reflexion — Session #11

1. **ACCOMPLISHED**: Exposed `days_to_earnings` and `earnings_near` on signal cards. Added 2 model fields, wired them in dashboard.py, added "Earn in Xd" warning chip to signal cards (red badge, monospace), added CSS class `.signal-earnings-warn`, and 3 new model tests. Suite: 871 passed (was 868).

2. **FAILED**: Nothing failed. The implementation was straightforward — the data was already computed, just not surfaced. Recognized the gap by cross-checking model fields against what was being computed in analyze_stock().

3. **DIFFERENT**: Next session: before picking a new task, scan for fields that are computed and used for scoring but NOT in the StockSignal model. Many scoring inputs (fib_score, rs_new_high_score, ma50_slope_score) are similarly hidden from users.

4. **RULE**: Scoring inputs should be surfaced to the frontend when they directly inform user action (e.g., "earnings coming up → don't enter"). A lower score with no visible reason erodes trust; a score with a visible reason builds it.

---

## Session #12 (QA) — 2026-03-19

### Lesson: Test EVERY branch of a scoring function — untested penalty = untrusted penalty

Two branches in analysis.py had zero test coverage:
1. `calculate_earnings_proximity(-1 to -5)`: post-earnings lighter penalty (-5 pts) existed in code but was never tested. Easy to silently break.
2. `calculate_volume_quality` distribution penalty (`dry_up_ratio >= 1.0` → -5, `>= 1.50` → -10): added in Session #6 but existing tests only checked the `>= 0.70 → 0 pts` boundary, not the actual penalty branches.

**How to find gaps**: read each `if/elif/else` branch in a scoring function and ask "does any test hit this branch with the correct expected output?". Uncovered branches in scoring functions are the most dangerous gaps because they silently affect user-facing confidence scores.

### Validation Commands
Run tests: py -m pytest tests/ -q --ignore=tests/test_e2e.py

### Reflexion — Session #12

1. **ACCOMPLISHED**: Added 10 targeted tests (6 for earnings proximity post-earnings window, 5 for volume distribution penalty branches) that hit previously untested scoring code branches. Suite: 881 passed (was 871).

2. **FAILED**: Nothing failed. Tests were straightforward — gaps were found by manually reading each if/elif/else branch in the two functions and verifying test coverage per branch.

3. **DIFFERENT**: Next session: for each new scoring function added, immediately write tests for ALL branches at the time of writing, not retroactively. Branch-by-branch coverage should be part of the "done" definition for any scoring function.

4. **RULE**: For every scoring function with if/elif/else chains: count the branches, count the tests, make them match. One test per branch minimum. Penalty branches (negative scores) are the most likely to be skipped and the most dangerous to leave untested.

---

## Session #13 (Engineer) — 2026-03-19

### Lesson: Always audit the backlog against the codebase — many "TODO" items are already done

Before implementing anything, grep for the feature in the code. In this session, 8 backlog items marked `[ ]` were actually already implemented (FAQPage schema, Organization schema, WebApplication schema, og:image dimensions, TFSA Learn tab messaging, Kelly endpoint, Canadian-first hero copy, pattern win-rate breakdown). Implementing them again would have been wasted effort.

**Check pattern**: For each unchecked `[ ]` backlog item, grep the relevant keyword in the codebase before writing a single line of code.

### Validation Commands
Run tests: py -m pytest tests/ -q --ignore=tests/test_e2e.py

### Reflexion — Session #13

1. **ACCOMPLISHED**: Added "Top: XX" score indicator to the Opportunities context line (shows highest PLAY signal score on the current market view — e.g. "3 Play · 8 Watch · 45 scanned · Top: 91"), and added a CRA/TFSA compliance disclaimer below the signup form "Create Account" button. Marked 8 stale `[ ]` backlog items as `[x]`. 881 tests still pass.

2. **FAILED**: Nothing failed — but wasted ~5 minutes confirming that backlog items like FAQPage schema and Kelly endpoint were already built. Should have grepped first.

3. **DIFFERENT**: Next session: before any implementation, take 2 minutes to grep each unchecked backlog item to confirm it's actually missing. Only then plan implementation.

4. **RULE**: A backlog item marked `[ ]` is a hypothesis, not a fact. Grep before you build. "Is it already done?" takes 10 seconds; rebuilding something already shipped takes 30 minutes.

---

## Session #20 (Self-Growth) — 2026-03-19

### Anthropic Model Updates (fetched live)

Current production models:
- **claude-opus-4-6** — $5/$25 per MTok, 1M context, 128k output. Best for complex reasoning.
- **claude-sonnet-4-6** — $3/$15 per MTok, 1M context, 64k output. Best price/quality.
- **claude-haiku-4-5** (`claude-haiku-4-5-20251001`) — $1/$5 per MTok, 200k context. Best for simple/cheap tasks.
- Claude Haiku 3 deprecated — **retires April 19, 2026**. Migrate any code using `claude-3-haiku-20240307`.
- All current models support Extended Thinking. Opus 4.6 + Sonnet 4.6 support Adaptive Thinking.

**Config is correct**: `config.json` already uses `claude-opus-4-6` — no change needed.

### Competitor Intelligence (2026-03-19)

**Feature gaps vs top competitors (TrendSpider, Trade Ideas, Finviz Elite, TC2000):**

1. **No backtesting** — Trade Ideas has "OddsMaker" (no-code backtest on patterns). Highest-priority gap.
2. **No push/real-time alerts** — email alerts exist (Resend), but no push notification on new PLAY signal.
3. **No options layer** — TC2000 lets users pivot from pattern → options chain in one click.
4. **No social/community layer** — TradingView Pine Script + community setups create network effect.
5. **Earnings calendar in signal cards** — now done (Session #11). Competitors don't surface this per-card.
6. **No auto-trading bridge** — Trade Ideas integrates with IBKR (signal → execution). Long-term moat.

**Key insight**: StockCards' moat is Canadian-first (TSX-70+ curated universe) + TFSA-safe framing + per-signal R:R + score transparency. No competitor targets the Canadian TFSA investor specifically.

### FastAPI Best Practices (2026-03-19)

1. **yfinance batching**: Use `yf.download(tickers_list, ...)` in one call — screener.py already does this. Don't loop individual `Ticker.history()` calls.
2. **Redis TTL via fastapi-cache2**: Apply `@cache(expire=300)` on `/api/dashboard` route handler. StockCards has Redis wrapper in `services/cache.py` but decorators not wired to routes yet.
3. **Background prefetch**: APScheduler cron already pre-warms cache every 4 min. Pattern is good — keep it.
4. **Semaphore for yfinance**: Add `asyncio.Semaphore(10)` to limit concurrent yfinance calls and avoid silent 429s.

### Financial Audit (2026-03-19)

- **Total cost**: $0.42 across 19 sessions (VS Code subscription mode = free API calls).
- **Model routing**: config.json uses `claude-opus-4-6` for all tasks — appropriate since VS Code mode is cost-free.
- No optimization needed. If API mode ever re-activates, switch simple tasks to Haiku 4.5 ($1/$5 per MTok).

### Session #20 Reflexion

1. **ACCOMPLISHED**: Self-growth session — researched Anthropic model updates (claude-opus-4-6 is current, Haiku 3 retires Apr 19 2026), identified 6 competitor feature gaps (backtesting is #1 unbuilt moat), found 4 FastAPI best practices (Redis decorator pattern is the key gap), increased Finviz screener cap from 200→400 tickers to double daily US signal volume.

2. **FAILED**: Nothing failed. Research queue was empty at session start — future sessions should add items during implementation phases when gaps are noticed.

3. **DIFFERENT**: Next session: when implementing a scoring function, immediately add an item to research_queue.md for "does competitor X have this feature? how do they surface it?" This prevents discovery gaps like the backtesting gap (known to competitors for years, not yet in backlog).

4. **RULE**: Self-growth sessions should always end with at least 3 items added to research_queue.md for the next self-growth session. An empty research queue = agent not noticing its own blind spots.

### Validation Commands
Run tests: py -m pytest tests/ -q --ignore=tests/test_e2e.py
