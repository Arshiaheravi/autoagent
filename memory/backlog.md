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

- **Seed Track Record with real historical data** *(Seb action — skip until Seb provides data)*
  Hit `POST /api/admin/signals/seed` with 20–30 real PLAY signals from IBKR/TFSA statements.
  **Expected impact**: Activates trust loop — users see real verified returns, not empty page. Direct conversion driver.

---

## MEDIUM PRIORITY — Signal Quality & UX

- **Custom price target alerts** — Users set custom entry trigger price on any signal card (stored in `Alert` table with `target_type="entry"`). Alert fires when price crosses target.
  **Expected impact**: Users who set alerts return daily → increases DAU and email engagement.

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
