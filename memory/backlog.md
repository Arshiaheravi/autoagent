# Agent Backlog — Open Tasks Only

Completed tasks are moved to `autoagent/memory/done.md` — never accumulate [x] items here.

---

## HIGH PRIORITY — Core / Revenue

- **Seed Track Record with real historical data** — Seb action: hit `POST /api/admin/signals/seed` with 20–30 real PLAY signals from IBKR/TFSA statements (ticker, entry price, entry date, pattern type, confidence score). Activates the trust loop.

- **Score breakdown tooltip on signal cards** — On hover/tap of the confidence score, show a small popover listing each scoring component (e.g. "+8 MA stack, +5 sector, -5 earnings, -15 regime"). Traders want to know WHY a score is 73 vs 71. Builds trust and explains the system without requiring docs. Frontend-only + model already has all component fields.

- **Signal score history sparkline** — For each signal card, show a tiny 5-bar sparkline of the last 5 daily confidence scores. Traders can see if a setup is strengthening (score rising toward PLAY) or fading. Requires: store daily score per ticker in DB (new DailyScore table), backtest scheduler writes it, frontend renders it inline on card.

---

## MEDIUM PRIORITY — User Value

- **Canadian ticker expansion** — Add 20+ more TSX stocks to FALLBACK_CA: diversified sectors (consumer discretionary, real estate, tech). Targets: SHOP, MG, WN, EMP.A, QSR, GIL, CAE, SNC, IFC, RY (already in), X, LUN, ARX, KEG.UN. Each needs special-case handling for .UN or .B suffixes.

- **Earnings calendar view** — New "Earnings" tab showing all WATCH and PLAY signals with upcoming earnings in the next 30 days. Sorted by days-to-earnings. Helps traders plan around binary events. Uses days_to_earnings field already on StockSignal.

- **Volume dry-up alert** — Watchlist feature: alert user when a watched WATCH/DECK signal shows VDU (volume < 50% of 50-day avg) for 3+ consecutive days — O'Neil VDU signal that breakout is imminent. New check in watchlist scan logic + email.

- **Signal comparison modal** — "Compare" button lets user pin 2 signal cards side-by-side in a split modal. Shows both patterns, scores, R:R, sector rank. Helps traders decide between two competing setups. Frontend-only, no backend changes.

- **Account settings page** — Dedicated /account view showing: current subscription tier, watchlist, alert preferences (email on/off), API key status, last login. Currently this info is scattered or unavailable. Needed before first paying user.

---

## LOW PRIORITY — Polish & Signal Quality

- **Score weight retuning** — rebalance scoring weights based on outcome data (quarterly task, needs seeded Track Record first).

- **False positive filter: stale consolidation penalty** — Patterns consolidating >80 bars should get a -5 penalty. Momentum fades in very long consolidations. Pure analysis.py change + tests. Currently no upper bound on consolidation age.

- **Agent architecture review** — read run.py fully, find one improvement to the agent loop itself.

---

## AGENT SELF-GROWTH

- **Agent architecture review** — read run.py fully, find one improvement to the agent loop itself.
