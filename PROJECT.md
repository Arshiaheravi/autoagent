# Project: StockCards.ca

---

## North Star

**Grow subscriber account balances. Track it. Prove it. Sell it.**

The product is P&L. Not charts. Not cards. Not a pretty UI.

If the signals don't make people money, nothing else matters.
If the signals do make people money, everything else sells itself.

**Current proof:**
- IBKR: **+112.51%**
- TFSA: **+58.56%**

These numbers must grow. Every sprint, every week, every release — the question is:
*Did accuracy improve? Did the returns go up?*

---

## What We're Building

A **signal prediction engine** wrapped in a subscription product.

We screen thousands of stocks, detect high-probability continuation patterns at the exact moment they matter — near all-time highs, before the breakout — and rank them by probability of winning.

Subscribers get: the signal, the score, the pattern, the entry context.
They trade it. They make money. They stay subscribed. They refer friends.

**That is the entire loop.**

---

## The Prediction Engine (Core IP)

### Signal Tiers — Ranked by Win Probability

| Tier  | Score | Meaning                                          |
|-------|-------|--------------------------------------------------|
| PLAY  | 70+   | Highest confluence. Statistically strongest setup. Act. |
| WATCH | 50–69 | Near alignment. Trigger not confirmed yet. Monitor. |
| DECK  | 30–49 | Structure forming. Too early. Stay aware.        |
| PASS  | <30   | Low probability. Skip. Capital preservation.     |

**PLAY signals are the product.** Everything is optimized to make PLAY signals win more often.

### What Drives the Score (Accuracy Levers)

Each criterion adds or removes points. Combined score = predicted win probability.

| Criterion               | Why It Predicts a Winner                              |
|-------------------------|-------------------------------------------------------|
| Pattern quality         | Tighter, cleaner patterns break out more reliably     |
| Pole strength           | Stronger prior move = stronger continuation tendency  |
| ATH proximity           | Breakouts at ATH face no overhead resistance          |
| Volume confirmation     | Pole volume up + consolidation volume down = textbook |
| RSI alignment           | Momentum not overbought at breakout = room to run     |
| Consolidation tightness | Coiled = explosive. Loose = sloppy. Tight wins.       |
| Trend context           | With the trend, not against it                        |

### 7 Patterns Detected

- **Flag** — parallel channel consolidation (highest reliability)
- **Pennant** — converging symmetrically
- **Ascending Triangle** — flat ceiling, rising floor (bullish bias)
- **Symmetric Triangle** — moderate convergence
- **Falling Wedge** — both declining (bullish in uptrend)
- **Descending Triangle** — flat floor, declining ceiling (warned: bearish risk)
- **Rising Wedge** — both rising, lows faster (warned: trap risk)

Bearish patterns are flagged, not hidden. Signal integrity > signal count.

---

## Accuracy Growth Plan

This is the engine that compounds returns over time.

### Phase 1 — Tighten the Gates (Now)
- Volume confirmation gate: reject patterns with flat consolidation volume
- Pole concentration: measure only the 35 bars before consolidation (no slow grinds)
- Minimum consolidation: reject anything under 12 bars (too fresh to be a pattern)
- Dynamic flat threshold: scale tightness tolerance with consolidation length

### Phase 2 — Build the Feedback Loop
- Tag every PLAY/WATCH signal as WIN or LOSS after 20 trading days
- Store outcome data: entry price, pattern type, score, days held, % return
- Weekly audit: did last week's PLAYs win? What score threshold had the best hit rate?
- Tune score weights based on outcome data — systematic, not guesswork

### Phase 3 — Predictive Scoring (Machine-Assisted)
- Feed tagged outcomes into a model (logistic regression or gradient boost)
- Replace hand-tuned weights with data-derived weights
- Target: PLAY signals win >65% of the time. Report that win rate publicly.
- A/B test thresholds: is 70 the right PLAY cutoff or should it be 75?

### False Positive Guards (Non-Negotiable)
These must ALWAYS fail — if they pass, accuracy is broken:
- PEY-type slow grind: steady climb ≠ pole. Must score PASS.
- Rising wedge after extended run: trap pattern. Must be warned.
- Desc. triangle: bearish structure. Flag it, don't score it as PLAY.

---

## Business Model — Money In

**Subscription SaaS.** Recurring revenue. Aligned with subscriber success.

| Tier    | Price    | Access                                              |
|---------|----------|-----------------------------------------------------|
| Free    | $0       | 3 signals/scan, US + CA markets, Dashboard + Learn  |
| Pro     | $29/mo   | Full signal feed, US + CA, real-time alerts, Discord, email |
| Elite   | $79/mo   | All Pro + AI Chat, backtest reports, Polymarket feed |

**Conversion**: Show the track record. +112% is the headline. Let the numbers close.

**Retention**: Subscribers who make money don't cancel. Accuracy is the retention strategy.

**Expansion**: US market is 10x the TAM. US PLAY signals = 10x the subscriber ceiling.

---

## Tech Stack

- **Backend**: Python 3.x + FastAPI (`src/stockcards/`)
- **Frontend**: HTML/CSS/JS — zero build tools, loads instantly (`frontend/`)
- **Data**: yfinance (OHLCV), Finviz (US screener), curated TSX universe (CA)
- **AI Layer**: Anthropic Claude — trade education chat, signal explanation
- **Cache**: Redis (optional, graceful fallback without it)
- **Payments**: Stripe (upcoming)
- **Auth**: JWT gating signal tiers (upcoming)

---

## Project Structure

```
frontend/
  index.html          → Single-page app: Dashboard / Learn / News
  styles.css          → Dark theme, card aesthetic
  app.js              → All frontend logic, API calls, TradingView widgets

src/stockcards/
  app.py              → Application factory
  config.py           → Settings from .env
  models/signals.py   → StockSignal, DashboardData schemas (API contract)
  routes/
    dashboard.py      → GET /api/dashboard — main signal feed
    stocks.py         → GET /api/stock/{ticker}
    admin.py          → Debug + performance tracking
    mood.py           → Market sentiment (CNN Fear & Greed)
    news.py           → RSS aggregation
    chat.py           → Claude AI chat
  services/
    analysis.py       → ALL pattern math — pure functions, no I/O, fully testable
    signals.py        → Score engine: converts pattern data → PLAY/WATCH/DECK/PASS
    screener.py       → Finviz (US) + curated TSX 70+ (CA)
    market_mood.py    → Sentiment feeds
    cache.py          → Redis wrapper
    chat.py           → Anthropic integration
  utils/helpers.py    → Ticker resolution (yfinance, TradingView, display formats)

tests/
  test_analysis.py    → Pattern detection + false positive guards
  test_signals.py     → Score engine correctness
  test_helpers.py     → Ticker resolution
```

---

## Running the App

```bash
./run.sh
# Backend: http://localhost:8000
# Frontend: http://localhost:3000

# Debug a specific signal:
# GET /api/debug/pattern/TICKER?market=CA
```

---

## Backlog — Ordered by Impact on Returns

### Accuracy (Highest Priority — This Is the Product)
- [ ] Volume gate: consolidation volume must contract vs pole volume or reject
- [ ] R:R calculation on each signal: reward/risk ratio displayed on card
- [ ] Backtest tagging endpoint: WIN/LOSS/OPEN status per signal
- [ ] Outcome storage: price at signal, price 20 days later, % return, tier
- [ ] Weekly accuracy report: PLAY win rate, avg return, best pattern type
- [ ] Score weight retuning based on outcome data (quarterly)
- [ ] Public win rate display: "PLAY signals: 67% win rate, avg +8.3%"

### Revenue (Second Priority — Turns Accuracy Into Money)
- [ ] Stripe subscription: Free / Pro / Elite tiers
- [ ] JWT auth: gate signal feed by subscription tier
- [ ] Email alerts: push PLAY signal to Pro+ subscribers within 5 min of detection
- [ ] Landing page: +112% IBKR front and center, live signal preview below the fold
- [ ] Onboarding: show new subscriber what PLAY means and how to act on it

### Coverage (More Signals = More PLAYs = More Value)
- [ ] US screener: expand Finviz pull, increase daily signal volume
- [ ] Pre-market scan: run screener at 6am before open
- [ ] Watchlist feature: subscriber pins tickers, gets alerted on any tier change

### Intelligence (Accuracy Compound Loop)
- [ ] Pattern type win rate breakdown: which pattern wins most in CA vs US?
- [ ] Score distribution analysis: are PLAY signals clustered at 70-75 or 90+?
- [ ] Market regime filter: suppress signals during high VIX / bear trend periods
- [ ] Sector rotation overlay: weight signals higher in leading sectors

---

## Hard Rules

1. `analysis.py` is pure math. No yfinance, no HTTP, no side effects. Ever.
2. Services never import routes. One-way dependency only.
3. Backend owns all ticker resolution. Frontend never appends `.TO`.
4. A week with 2 strong PLAYs beats a week with 10 weak ones.
5. If a known winner (NTR, ADEA) stops scoring PLAY after a code change — revert.
6. If a known loser (PEY slow grind) starts scoring PLAY — revert immediately.
7. Track record numbers (112.51%, 58.56%) must be updated after every closed position.

---

## REMOVED FEATURES — DO NOT RE-ADD

These sections were deliberately removed. Never re-add nav links, page sections, or JS functions for any of these:

| Feature | Removed | Why |
|---------|---------|-----|
| Portfolio Monitor | 2026-03-21 | Not core product — no user demand, added nav clutter |
| Trade Challenger | 2026-03-21 | Not core product — removed with Portfolio |
| Smart Money Tracker | 2026-03-21 | Incomplete, no data source — misleading to users |
| Auto-Trader | 2026-03-21 | Admin-only tool, not subscriber-facing, security concern |
| Admin Panel (nav link) | 2026-03-21 | No public admin panel — admin ops via API endpoints only |
| Static performance counter (+112.51% hero badge) | 2026-03-21 | Static number not live — removed to avoid misleading |
| "Verified track record: IBKR..." dashboard blurb | 2026-03-21 | Same reason — not live-updated |

**Rule**: Before adding any feature, check this list. If it's here, do not add it back without an explicit instruction from Seb.

---

## Feature Explanations Requirement

Every non-obvious UI element must have user-facing explanation text. Required for:
- Score breakdown chips (what does "Tight Base: +10" mean?)
- Market regime pill (what is "Risk-On" vs "Risk-Off"?)
- Pattern names (Pennant, Falling Wedge — link to Learn page or show tooltip)
- Tier badges (what does "PLAY" mean? Link to signal guide)
- Velocity chip (what does "+2.3/day" mean?)

If you add a new chip, score component, or metric: add a tooltip or explain it inline. No metric should be orphaned without explanation.

---

## Agent Technical Config

### Test Command
```
py -m pytest tests/ -q --ignore=tests/test_e2e.py
```

### Python Command
`py` (Windows) — use `py` not `python3`

### Git Repos
- **Project repo**: `git -C "C:/Users/arshi/OneDrive/Desktop/StockCards.ca"`
  - Remote: `https://github.com/SebSanGar/StockCards.ca.git`
  - Branch: `main`
  - Commit prefix: `agent`
- **AutoAgent repo**: `git -C "C:/Users/arshi/OneDrive/Desktop/StockCards.ca/autoagent"`
  - Remote: `https://github.com/Arshiaheravi/autoagent.git`
  - Branch: `master`
  - Commit prefix: `meta`
- NEVER run `git add autoagent/` from project root — autoagent is in .gitignore

### Golden Set Gate
If you changed `src/stockcards/services/analysis.py` OR `src/stockcards/services/signals.py`:
```
py -m pytest tests/test_golden_set.py -v
```
All 9 must pass before committing. If any fail, your change degraded signal quality. Fix it first.
Log before/after score in activity_log: "GS01 before: WATCH(63) → after: PLAY(74) ✓"

### Codebase Rules (never break these)
- Routes in `src/stockcards/routes/`, registered in `src/stockcards/app.py` via `app.include_router()`
- Analysis functions in `services/analysis.py` are PURE — no yfinance, no HTTP, no I/O
- Never add `.TO` suffix in frontend — backend handles ticker resolution
- All CSS in `frontend/styles.css`, all JS in `frontend/app.js` — no separate files
- Signal scoring: PLAY=70+, WATCH=50-69, DECK=30-49, PASS=<30 (additive, no hard gates)
- Services never import routes. Routes import services. One-way dependency.
- Backend: snake_case. Frontend: camelCase. API responses: snake_case.
