# Agent Backlog — Open Tasks Only

Completed tasks are moved to `autoagent/memory/done.md` — never accumulate [x] items here.

---

## HIGH PRIORITY — Core / Revenue

- **Seed Track Record with real historical data** — Seb action: hit `POST /api/admin/signals/seed` with 20–30 real PLAY signals from IBKR/TFSA statements (ticker, entry price, entry date, pattern type, confidence score). Activates the trust loop.

- **Tight base quality score** — Add `tight_base_score` to `analysis.py` — detect when consolidation price range in last 10 bars is <3% of price ("tight area" per O'Neil). Add +10 score bonus in `signals.py` and `tight_base` boolean field on `StockSignal`. Chip on card face: "Tight Base". Pure function = easily testable. O'Neil's #1 breakout precursor; directly improves signal quality and win rate.

- **Score velocity chip** — Add `score_velocity` to `StockSignal` = average daily score change over last 5 `DailyScore` records (DB query, no new table). Show "+3/day" green chip or "-2/day" red chip on card face. Signals strengthening toward PLAY are the highest-conviction entries.

---

## MEDIUM PRIORITY — Signal Quality & UX

- **Telegram bot PLAY alerts** — Add Telegram as a notification channel alongside Discord. `POST https://api.telegram.org/bot{TOKEN}/sendMessage` with `TELEGRAM_BOT_TOKEN` env var (same pattern as discord_service.py). Fire after daily scan, formatted as rich text. Add to KEYS_NEEDED.md. Many traders check Telegram over Discord.

- **Signal CSV export** — `GET /api/export/signals?market=US|CA` returns CSV (ticker, pattern, score, ATH%, R:R, stop, regime, sector_rank). Pro/Elite tier only. Single route, no new model. Useful for RRSP/TFSA trade log and backtesting in Excel.

- **Historical signal search** — `GET /api/signals/history` with filters (ticker, pattern, score_min, days) + frontend search bar on Track Record page. Queries existing `PatternSnapshot` table. Lets users prove the system works on specific tickers they already know.

- **Custom price target alerts** — Users can set a custom entry trigger price on any signal card (stored in `Alert` table with `target_type="entry"`). Alert fires when price crosses target. Extends existing alert infrastructure with no new model needed.

---

## LOW PRIORITY — Infrastructure

- **Win rate by sector heatmap** — Table on Track Record page showing each sector's historical PLAY win rate from `PatternSnapshot + sector_rank` data. No new endpoints, just route logic + frontend table. Helps traders focus on hot sectors and validate sector rotation bonus.

- **Install documentation-lookup skill from everything-claude-code v1.9.0** — Fetch `https://github.com/affaan-m/everything-claude-code` and install the `documentation-lookup` skill. Enables pulling live API reference docs (yfinance, alpaca-py, Anthropic SDK) in-context during coding sessions without tab-switching.

- **Score weight retuning** — Rebalance scoring weights based on outcome data (quarterly task, needs seeded Track Record first).

---

## AGENT SELF-GROWTH

- **Fetch anthropic-cookbook patterns/agents** — Fetch `https://github.com/anthropics/anthropic-cookbook/tree/master/patterns/agents` and extract any multi-agent coordination or tool-use patterns not already in our skill files. Also check `extended_thinking/` for selective CoT patterns. Merge useful rules into coding.md or create a new agents.md skill file.

- **Agent architecture review** — DONE this session (run.py cost logging fix + --type override). Next: read `autoagent/meta/PROMPT.md` and `autoagent/meta/BRAIN_PROMPT.md` for one improvement each.

- **Extract hooks from everything-claude-code** — Fetch and review only the hooks section of `https://github.com/affaan-m/everything-claude-code`: `hooks.json` pattern, `session-start.js`, `session-end.js`, `pre-compact.js`, `evaluate-session.js`. Extract any patterns that improve session lifecycle management. Save useful patterns to `autoagent/meta/PROMPT.md` or create `autoagent/hooks/` directory. Skip skills — already done in session #54.

---
