# Agent Backlog — Open Tasks Only

Completed tasks are moved to `autoagent/memory/done.md` — never accumulate [x] items here.

---

## HIGH PRIORITY — Core / Revenue

- **Seed Track Record with real historical data** — Seb action: hit `POST /api/admin/signals/seed` with 20–30 real PLAY signals from IBKR/TFSA statements (ticker, entry price, entry date, pattern type, confidence score). Activates the trust loop.

- **Auto-trader — Alpaca paper trading first** — When a PLAY signal fires, automatically place a trade via Alpaca API using the signal's position size. Phase 1: paper trading only (Alpaca sandbox). Needs: broker connection per user (store API keys), trade executor service (order on PLAY detection), position monitor (daily check for stop loss hit or signal window expired → auto-exit + log outcome back to Track Record), user settings page (enable/disable, max $ per trade, min confidence threshold, market filter), trade log view. Use `os.getenv("ALPACA_API_KEY")` + `os.getenv("ALPACA_SECRET_KEY")` — add to KEYS_NEEDED.md. Start with paper mode, manual approval option before going live.

---

## MEDIUM PRIORITY — User Value

- **Onboarding flow** — show new subscriber what PLAY means and how to act on it.

---

## LOW PRIORITY — Polish & Signal Quality

- **Market regime filter** — suppress signals during high VIX / bear trend periods.
- **Sector rotation overlay** — weight signals higher in leading sectors.
- **Score weight retuning** — rebalance scoring weights based on outcome data (quarterly task).

---

## AGENT SELF-GROWTH

- **Agent architecture review** — read run.py fully, find one improvement to the agent loop itself.
