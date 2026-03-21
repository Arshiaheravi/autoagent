# Agent Backlog — Open Tasks Only

Completed tasks are moved to `autoagent/memory/done.md` — never accumulate [x] items here.

Every task must pass the impact filter: makes signals more accurate, brings users/revenue, or expands coverage.

---

## RECURRING — Full App QA Review (always keep one of these in backlog)

- **Full web app QA review** — Run as a multi-disciplinary audit of the entire app using all 9 team-member checklists in `skills/audit.md`. Use Playwright (playwright.md) to test every page: Dashboard (US + CA), Intelligence, Track Record, Leaderboard, Earnings, News, Learn, Polymarket, Pricing modal, Auth flow. Test both dark mode AND light mode. Check: no JS errors, no broken nav, pricing modal matches backend tier logic, no removed features (PROJECT.md "REMOVED FEATURES" list) reappear, every chip/metric has an explanation, mobile layout at 375px.
  **How to know this is done**: Playwright passes with 0 failures on all pages in both themes. All 9 audit checklists cleared. Any found issues fixed or logged to tech_debt.md.
  **Frequency**: After any large feature batch (3+ features) or anytime Seb reports a UX/UI issue.

---

## HIGH PRIORITY — Core / Revenue

- **Gamified onboarding completion bar** — New users who complete 3 activation moments (view 3 signal cards, toggle CA/US, open score breakdown) have 40-60% lower early churn. Add a progress bar on first load toward "unlock your first PLAY signal" to drive first-session depth.
  **Expected impact**: Direct early churn reduction — users who reach the activation moment convert and retain.

- **Persistent market toggle state (localStorage)** — Save CA/US market selection to localStorage so returning users see their last market. Currently lost on every page refresh. 10-line JS change, high DAU/MAU impact.
  **Expected impact**: Returning users land on their preferred market instantly — removes a micro-friction that degrades daily use.

- **FastAPI `lifespan` context manager migration** — Replace deprecated `@app.on_event("startup"/"shutdown")` with the `lifespan` async context manager (stable since FastAPI 0.103+). Slots into the `create_app()` factory cleanly. Correct place to warm screener cache and init Redis pool.
  **Expected impact**: Correctness — deprecated event hooks are removed in future FastAPI versions; this prevents a silent future breakage.

- **Seed Track Record with real historical data** *(Seb action — skip until Seb provides data)*
  Hit `POST /api/admin/signals/seed` with 20–30 real PLAY signals from IBKR/TFSA statements.
  **Expected impact**: Activates trust loop — users see real verified returns, not empty page. Direct conversion driver.

---

## MEDIUM PRIORITY — Signal Quality & UX

- **Custom price target alerts** — Users set custom entry trigger price on any signal card (stored in `Alert` table with `target_type="entry"`). Alert fires when price crosses target.
  **Expected impact**: Users who set alerts return daily → increases DAU and email engagement.

- **Signal card share URL** — `/signal/{ticker}/{date}` renders a shareable signal card (OG-image friendly). Enables organic growth via social sharing.
  **Expected impact**: Network effect — organic growth via TradingView community and social sharing.

- **Pattern backtesting — OddsMaker equivalent** — Store historical pattern detections + N-day-forward returns. Show users "this pattern has a 72% win rate over 20 trading days" at point of detection.
  **Expected impact**: #1 unbuilt moat vs Trade Ideas — trust + conversion driver.

- **Institutional 13F score modifier** — Use `edgartools` (pip) to pull SEC 13F-HR filings quarterly for the CA/US screener universe. New/increased institutional positions in the last quarter = +5 to +10 score modifier in `signals.py`. One quarterly batch job, no real-time feed needed. Retail traders can't easily see this at signal-card level — genuine differentiation.
  **Expected impact**: Signal accuracy improvement — institutional buying confirms breakout setups.

- **Sector heat map view on dashboard** — Alternative dashboard view mode: tickers grouped by sector, colored by signal tier (PLAY=green, WATCH=yellow, DECK=grey, PASS=red). Hover shows mini chart + key metrics inline. Matches Finviz/TradingView UX that experienced traders expect.
  **Expected impact**: Experienced traders who find the list view basic get a scanner-style orientation that reduces time-to-action.

- **Cancellation pause-before-cancel flow** — Replace direct cancel button with 3-step intercept: (1) offer support call, (2) offer 1-3 month pause (retains data and re-activates more readily), (3) exit feedback form. Paused accounts have much higher return rate than cancelled ones.
  **Expected impact**: Churn reduction — paused subscribers return; cancelled subscribers don't.

- **Real-time PLAY alert push notification** — WebSocket or SSE push to browser tab when a new PLAY signal appears during market hours. Currently only email alerts (Resend).
  **Expected impact**: Matches competitor alert speed (Trade Ideas, TC2000 deliver <1 second alerts).

- **Public win rate display on hero/landing** — Show verified win rate on hero/landing page (not just Track Record). Only show if n >= 10 resolved signals to avoid showing "0%".
  **Expected impact**: Top-of-funnel trust signal — converts visitors who never reach the Track Record tab.

---

## LOW PRIORITY — Infrastructure

- **Score weight retuning** — Rebalance scoring weights based on outcome data (quarterly task, needs seeded Track Record first).
  **Expected impact**: PLAY win rate +3-5% if weights are re-tuned against real outcomes.

- **Onboarding: show new subscriber what PLAY means** — After signup, show new subscriber an explainer of what PLAY means and how to act on it (entry, stop, target).
  **Expected impact**: Reduces churn from confused new users who don't know what to do with signals.

- **Market regime filter: suppress signals during high VIX / bear trend periods** — Add a regime filter that reduces signal output (or flags warnings) when VIX is elevated or market is in downtrend.
  **Expected impact**: Fewer false positives during bear markets — improves PLAY win rate quality.

- **Install documentation-lookup skill from everything-claude-code v1.9.0**
  **Expected impact**: Agent self-improvement — faster coding sessions.

---

## AGENT SELF-GROWTH

- **Fetch ECC `agent-eval` skill** — Download `affaan-m/everything-claude-code/skills/agent-eval/SKILL.md`. It has YAML-based task definitions + isolated git worktrees for benchmarking signal accuracy changes. Could power golden set regression testing.
  **Expected impact**: Automated regression testing of pattern detection changes — verifies PEY rejection + NTR detection after every `analysis.py` edit.

- **Fetch ECC `autonomous-loops` skill** — Download `affaan-m/everything-claude-code/skills/autonomous-loops/SKILL.md`. Six loop patterns including self-healing screener pipeline with CI integration.
  **Expected impact**: Screener reliability — self-healing loop patterns for the nightly CA/US scan.

- **Fetch anthropic-cookbook patterns/agents** — Extract multi-agent coordination or tool-use patterns not already in skill files.
  **Expected impact**: Agent reliability — fewer stuck sessions.

- **Extract hooks from everything-claude-code** — Review hooks section only, extract session lifecycle patterns.
  **Expected impact**: Agent reliability — better session start/end handling.

---
