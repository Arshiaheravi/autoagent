# Agent Backlog — Open Tasks Only

Completed tasks are moved to `autoagent/memory/done.md` — never accumulate [x] items here.

---

## HIGH PRIORITY — Core / Revenue

- **Seed Track Record with real historical data** — Seb action: hit `POST /api/admin/signals/seed` with 20–30 real PLAY signals from IBKR/TFSA statements (ticker, entry price, entry date, pattern type, confidence score). Activates the trust loop.

---

## MEDIUM PRIORITY — Signal Quality & UX

- **Cache decorator wiring** — Wire `@cache(expire=300)` from fastapi-cache2 to `/api/dashboard` endpoint. The cache wrapper exists in `services/cache.py` and the inline `cache_get/cache_set` calls exist in dashboard.py — replace the manual calls with the decorator pattern. Halves average API response time for repeat loads.

- **Push notifications (VAPID)** — Browser push for PLAY alerts. Generate VAPID key pair, store `VAPID_PRIVATE_KEY` / `VAPID_PUBLIC_KEY` in `.env`. Add `PushSubscription` DB model. Frontend subscribes via `navigator.serviceWorker` + `PushManager.subscribe()`. Backend sends push when a PLAY signal fires in the daily scan. Add keys to KEYS_NEEDED.md. Uses `py-vapid` + `pywebpush`. **UX rule**: opt-in offered after user views 3+ signal cards; max 1 PLAY push per day per user to prevent revocation.

- **alpaca-py SDK migration** — The auto-trader backend likely uses the deprecated `alpaca-trade-api` package. Migrate to `alpaca-py` (official Pydantic-first SDK). Add exponential backoff retry: retry on 503/504 with `2**attempt` seconds, re-raise immediately on 401/403 (auth errors are not retryable). Validate open positions before any sell order. Check `services/` for Alpaca imports before starting.

- **Double-sided referral program** — Add referral code to user model (UUID slug). Referrer gets 1 month Pro credit when referee upgrades. Surface CTA on Pricing page (already built). Add `GET /api/referral/code` and `POST /api/referral/apply` endpoints. Tie activation to Stripe webhook (upgrade event).

- **Personalized weekly signal digest** — Weekly email showing each user's watchlist signal changes ("3 of your watched stocks moved to PLAY this week"). More engaging than generic market recaps. Requires iterating over active users with watchlist entries and checking their signals against the stored DailyScore history. Fire every Monday 8 AM via APScheduler. Uses existing Resend email infrastructure.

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

- **Extract skill improvements from everything-claude-code** — Fetch only these skill files from `https://raw.githubusercontent.com/affaan-m/everything-claude-code/main/skills/`: `security-review/SKILL.md` → merge into `audit.md`, `tdd-workflow/SKILL.md` → merge into `testing.md`, `api-design/SKILL.md` → merge into `coding.md`, `verification-loop/SKILL.md` → extract retry/exit-condition logic into `PROMPT.md`. Targeted merges only — don't restructure existing files.
