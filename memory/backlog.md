# Agent Backlog — Open Tasks Only

Completed tasks are moved to `autoagent/memory/done.md` — never accumulate [x] items here.

---

## HIGH PRIORITY — Core / Revenue

- **Seed Track Record with real historical data** — Seb action: hit `POST /api/admin/signals/seed` with 20–30 real PLAY signals from IBKR/TFSA statements (ticker, entry price, entry date, pattern type, confidence score). Activates the trust loop.

---

## MEDIUM PRIORITY — User Value

- **Canadian ticker expansion** — Add 20+ more TSX stocks to FALLBACK_CA: diversified sectors (consumer discretionary, real estate, tech). Targets: SHOP, MG, WN, EMP.A, QSR, GIL, CAE, SNC, IFC, RY (already in), X, LUN, ARX, KEG.UN. Each needs special-case handling for .UN or .B suffixes.

- **Volume dry-up alert** — Watchlist feature: alert user when a watched WATCH/DECK signal shows VDU (volume < 50% of 50-day avg) for 3+ consecutive days — O'Neil VDU signal that breakout is imminent. New check in watchlist scan logic + email.

- **Signal comparison modal** — "Compare" button lets user pin 2 signal cards side-by-side in a split modal. Shows both patterns, scores, R:R, sector rank. Helps traders decide between two competing setups. Frontend-only, no backend changes.

- **Account settings page** — Dedicated /account view showing: current subscription tier, watchlist, alert preferences (email on/off), API key status, last login. Currently this info is scattered or unavailable. Needed before first paying user.

---

## LOW PRIORITY — Polish & Signal Quality

- **Score weight retuning** — rebalance scoring weights based on outcome data (quarterly task, needs seeded Track Record first).

- **Agent architecture review** — read run.py fully, find one improvement to the agent loop itself.

---

## AGENT SELF-GROWTH

- **Agent architecture review** — read run.py fully, find one improvement to the agent loop itself.
