# Agent Backlog — Open Tasks Only

Completed tasks are moved to `autoagent/memory/done.md` — never accumulate [x] items here.

---

## HIGH PRIORITY — Core / Revenue

- **Seed Track Record with real historical data** — Seb action: hit `POST /api/admin/signals/seed` with 20–30 real PLAY signals from IBKR/TFSA statements (ticker, entry price, entry date, pattern type, confidence score). Activates the trust loop.
- **Real-time PLAY alert push notification** — WebSocket or SSE push to browser when new PLAY signal appears during market hours. Competitors (Trade Ideas, TC2000) deliver in <1 second. Currently only email alerts.
- **US screener: expand Finviz pull** — increase daily signal volume beyond 400 tickers.

---

## MEDIUM PRIORITY — User Value

- **Watchlist feature** — subscriber pins tickers, gets alerted on any tier change (WATCH → PLAY).
- **Onboarding flow** — show new subscriber what PLAY means and how to act on it.

---

## LOW PRIORITY — Polish & Signal Quality

- **Market regime filter** — suppress signals during high VIX / bear trend periods.
- **Sector rotation overlay** — weight signals higher in leading sectors.
- **Score weight retuning** — rebalance scoring weights based on outcome data (quarterly task).

---

## AGENT SELF-GROWTH

- **Agent architecture review** — read run.py fully, find one improvement to the agent loop itself.
