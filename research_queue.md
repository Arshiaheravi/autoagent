# Research Queue

Items to research in the next self-growth session.
Delete an item after researching it and updating knowledge.md.

---

- [HIGH] **Backtesting architecture for 7 patterns** — Added 2026-03-19
  _Why: Trade Ideas "OddsMaker" is #1 unbuilt competitor feature gap. Need to understand how to store historical pattern detections and compare to N-day-forward returns. Research: how does TrendSpider implement historical pattern backtesting? What data schema is needed?_

- [HIGH] **fastapi-cache2 integration with existing Redis wrapper** — Added 2026-03-19
  _Why: `services/cache.py` exists but `@cache()` decorators aren't wired to `/api/dashboard`. Wiring this would eliminate cold-load latency for returning users. Research: fastapi-cache2 docs, how to integrate with an existing Redis client (not a new connection)._

- [MEDIUM] **yfinance Semaphore pattern for 429 avoidance** — Added 2026-03-19
  _Why: Silent 429s from yfinance cause empty data returns that look like analysis failures. A semaphore(10) limits concurrency and prevents throttling. Research: what's the right limit? How to detect and log 429s from yfinance._

- [MEDIUM] **Claude Batch API discount for signal analysis** — Added 2026-03-19
  _Why: If API mode ever re-activates, running signal scoring commentary via Claude Batch API gives 50% discount vs real-time. Research: Anthropic batch API docs, response time SLAs, use case fit._

- [LOW] **Signal card share URL / embed widget** — Added 2026-03-19
  _Why: TradingView community-published setups create network effect. A shareable signal card URL would enable organic growth. Research: what do signal-sharing tools look like in 2026?_
