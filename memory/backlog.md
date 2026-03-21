# Agent Backlog — Open Tasks Only

Completed tasks are moved to `autoagent/memory/done.md` — never accumulate [x] items here.

Every task must pass the impact filter: makes signals more accurate, brings users/revenue, or expands coverage.

---

## HIGH PRIORITY — Core / Revenue

- **Backtesting page** — `GET /api/backtest?pattern=flag&market=US|CA` queries `PatternSnapshot` table for all historical PLAY signals, computes win rate (% that reached target), avg gain, avg loss, avg hold days per pattern type. Frontend "Backtest" tab on Track Record page shows a table: pattern → signals → win rate → avg gain. No ML, pure historical outcome aggregation from existing DB.
  **Expected impact**: Win rate proof is the #1 conversion driver (zero competitors publish it). A dated per-signal win rate table = proof, not a claim. Unlocks $99–$149/mo tier justification.

- **Seed Track Record with real historical data** *(Seb action — skip until Seb provides data)*
  Hit `POST /api/admin/signals/seed` with 20–30 real PLAY signals from IBKR/TFSA statements.
  **Expected impact**: Activates trust loop — users see real verified returns, not empty page. Direct conversion driver.

---

## MEDIUM PRIORITY — Signal Quality & UX

- **Historical signal search** — `GET /api/signals/history` with filters (ticker, pattern, score_min, days) + frontend search bar on Track Record page. Queries existing `PatternSnapshot` table.
  **Expected impact**: Users can verify signal history on tickers they know → builds trust → retention.

- **Custom price target alerts** — Users set custom entry trigger price on any signal card (stored in `Alert` table with `target_type="entry"`). Alert fires when price crosses target.
  **Expected impact**: Users who set alerts return daily → increases DAU and email engagement.

- **Win rate by sector heatmap** — Table on Track Record page showing each sector's historical PLAY win rate from `PatternSnapshot + sector_rank` data. No new endpoints, just route logic + frontend table.
  **Expected impact**: Traders focus on hot sectors → higher win rate → validates sector rotation bonus.

---

## LOW PRIORITY — Infrastructure

- **Score weight retuning** — Rebalance scoring weights based on outcome data (quarterly task, needs seeded Track Record first).
  **Expected impact**: PLAY win rate +3-5% if weights are re-tuned against real outcomes.

- **Install documentation-lookup skill from everything-claude-code v1.9.0**
  **Expected impact**: Agent self-improvement — faster coding sessions.

---

## AGENT SELF-GROWTH

- **Fetch anthropic-cookbook patterns/agents** — Extract multi-agent coordination or tool-use patterns not already in skill files.
  **Expected impact**: Agent reliability — fewer stuck sessions.

- **Extract hooks from everything-claude-code** — Review hooks section only, extract session lifecycle patterns.
  **Expected impact**: Agent reliability — better session start/end handling.

---
