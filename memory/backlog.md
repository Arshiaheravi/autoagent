# Agent Backlog — Open Tasks Only

Completed tasks are moved to `autoagent/memory/done.md` — never accumulate [x] items here.

---

## HIGH PRIORITY — Core / Revenue

- **Migrate away from claude-3-haiku-20240307** — DEADLINE April 19, 2026 (30 days). Grep entire codebase for `claude-3-haiku-20240307`. Migrate every occurrence to `claude-haiku-4-5-20251001`. Check `config.py`, `services/chat.py`, any auto-trader or agent runner files. Verify with import check + tests. Do NOT rename the model in knowledge.md — just update the code.

- **Seed Track Record with real historical data** — Seb action: hit `POST /api/admin/signals/seed` with 20–30 real PLAY signals from IBKR/TFSA statements (ticker, entry price, entry date, pattern type, confidence score). Activates the trust loop.

---

## MEDIUM PRIORITY — Signal Quality & UX

- **Cache /api/stock/{ticker} endpoint** — Individual stock lookup (called from watchlist, share links, Compare modal) has no caching. Add 5-min Redis cache keyed on `stock:{ticker}:{market}`. Same pattern as news/mood cache: `cache_get → return if hit → fetch → cache_set → return`. Check `routes/stocks.py`. One test: confirm second call returns cached result without yfinance call.

- **Rate limit auth endpoints** — `/api/auth/login` and `/api/auth/register` have no rate limiting. Brute force attacks are trivial. Add `slowapi` (or manual IP-based counter in Redis) to cap login to 10 attempts/min per IP, register to 5/min per IP. Return 429 with `Retry-After` header on breach. Check `routes/auth.py`.

- **alpaca-py SDK migration** — The auto-trader backend likely uses the deprecated `alpaca-trade-api` package. Migrate to `alpaca-py` (official Pydantic-first SDK). Add exponential backoff retry: retry on 503/504 with `2**attempt` seconds, re-raise immediately on 401/403 (auth errors are not retryable). Validate open positions before any sell order. Check `services/` for Alpaca imports before starting.

---

## LOW PRIORITY — Infrastructure

- **GET /health endpoint** — Add `GET /health` route in `routes/admin.py` (or a new `routes/health.py`) that checks Redis connectivity (`services/cache.py`) and returns `{"status": "ok"}` or `{"status": "degraded", "reason": "..."}`. Enables load balancer health checks and fast incident diagnosis. Zero user impact, minimal effort.

- **Gunicorn multi-worker startup** — Update `run.sh` to use `gunicorn -k uvicorn.workers.UvicornWorker -w 4 ...` instead of plain `uvicorn`. Adds process-level fault isolation and CPU parallelism — makes `/api/dashboard` screener calls resilient under concurrent users. Zero code changes, just run command.

- **Install documentation-lookup skill from everything-claude-code v1.9.0** — Fetch `https://github.com/affaan-m/everything-claude-code` and install the `documentation-lookup` skill. Enables pulling live API reference docs (yfinance, alpaca-py, Anthropic SDK) in-context during coding sessions without tab-switching.

## LOW PRIORITY — Polish & Signal Quality

- **Score weight retuning** — Rebalance scoring weights based on outcome data (quarterly task, needs seeded Track Record first).

- **Pattern screenshot thumbnails** — Generate a mini TradingView chart image for each signal card using TradingView's lightweight chart library. Renders a 200×120 sparkline of the last 75 bars directly on the card face (not in modal). Pure frontend — use the already-loaded TradingView widget with a compact config.

---

## AGENT SELF-GROWTH

- **Fetch anthropic-cookbook patterns/agents** — Fetch `https://github.com/anthropics/anthropic-cookbook/tree/master/patterns/agents` and extract any multi-agent coordination or tool-use patterns not already in our skill files. Also check `extended_thinking/` for selective CoT patterns. Merge useful rules into coding.md or create a new agents.md skill file.

- **Agent architecture review** — Read `autoagent/run.py` fully, find one improvement to the agent loop itself (e.g. retry on timeout, better context window management, session-type detection).

- **Extract hooks from everything-claude-code** — Fetch and review only the hooks section of `https://github.com/affaan-m/everything-claude-code`: `hooks.json` pattern, `session-start.js`, `session-end.js`, `pre-compact.js`, `evaluate-session.js`. Extract any patterns that improve session lifecycle management. Save useful patterns to `autoagent/meta/PROMPT.md` or create `autoagent/hooks/` directory. Skip skills — already done in session #54.

