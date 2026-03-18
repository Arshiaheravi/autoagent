# Agent Knowledge Base

This file is written and updated by the agent itself after every session.
It captures patterns, lessons, discoveries, and best practices that persist across sessions.
The agent reads this at the start of every session to avoid repeating mistakes.

Fill this in as the agent learns. The agent will append new lessons automatically.

---

## Project Patterns

[The agent will fill this in as it works on the project]

## Validation Commands

[The agent will fill in project-specific validation commands here]

## Known Issues / Watch Out For

[The agent will document gotchas and edge cases here]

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
