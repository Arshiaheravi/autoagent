# Agent Backlog — Open Tasks Only

Completed tasks are moved to `autoagent/memory/done.md` — never accumulate [x] items here.

---

## HIGH PRIORITY — Core / Revenue

- **Seed Track Record with real historical data** — Seb action: hit `POST /api/admin/signals/seed` with 20–30 real PLAY signals from IBKR/TFSA statements (ticker, entry price, entry date, pattern type, confidence score). Activates the trust loop.

- **Auto-trader — Alpaca paper trading first** — When a PLAY signal fires, automatically place a trade via Alpaca API using the signal's position size. Phase 1: paper trading only (Alpaca sandbox). Needs: broker connection per user (store API keys), trade executor service (order on PLAY detection), position monitor (daily: stop loss hit or signal window expired → auto-exit + log outcome to Track Record), user settings (enable/disable, max $ per trade, min confidence, market filter), trade log view. Use `os.getenv("ALPACA_API_KEY")` + `os.getenv("ALPACA_SECRET_KEY")` — add to KEYS_NEEDED.md. Paper mode first, manual approval option before going live. BUY at next market open after signal, SELL when: stop hit OR target hit OR signal window expires.

- **Smart Money Tracker — "Follow the Top 1%" (Pro/Elite only)** — New page tracking real portfolios of elite public investors (SEC 13F filings + congress disclosures + curated list). Subscribers follow traders and get instant in-app + email alerts when a move happens. Killer feature: "Convergence Alert" — when a top trader buys a stock that StockCards simultaneously rates PLAY → gold card "Algorithm + Smart Money agree". Data: SEC 13F free public API + OpenInsider congress disclosures (free). Backend: `TrackedTrader` + `TraderPosition` + `UserFollowedTrader` models, `GET /api/smart-money/traders`, `GET /api/smart-money/feed` (SSE), `GET /api/smart-money/convergence`. Frontend: new "Smart Money" nav tab, trader leaderboard cards, live SSE feed, convergence gold cards. Gating: Free=blurred+upgrade CTA, Pro=5 follows+email alerts, Elite=unlimited+congress feed. Add `WHALE_WISDOM_API_KEY` to KEYS_NEEDED.md (optional).

- **Polymarket Live Smart Money Feed — track top wallets in real time (Pro/Elite only)** — Live feed inside StockCards watching top-performing Polymarket wallets 24/7. The moment an elite wallet places a bet it appears in the subscriber's feed + instant email notification. No Telegram — everything in the web app. Backend worker polls Polymarket public REST API (`https://data-api.polymarket.com/profiles?limit=50&sortBy=profit`) every 60 seconds, detects new trades, pushes to SSE subscribers. No API key needed — Polymarket is fully public on-chain. Show: wallet leaderboard by verified ROI, live bet feed (market question, YES/NO, $ amount, odds), follow/unfollow wallets. Convergence alert: when top wallet bets on macro event affecting a current PLAY signal (e.g. "Fed cuts rates" → flag rate-sensitive stocks). Backend: `PolymarketWallet` + `PolymarketBet` + `UserFollowedWallet` models, APScheduler 60s job, `GET /api/polymarket/wallets`, `GET /api/polymarket/feed` (SSE), `GET /api/polymarket/convergence`, `POST /api/polymarket/follow/{address}`. Gating: Free=blurred, Pro=5 follows+email, Elite=unlimited+push notifications+CSV export.

---

## MEDIUM PRIORITY — User Value

- **Watchlist feature** — subscriber pins tickers, gets alerted on any tier change (WATCH → PLAY). Volume dry-up alert: when a watched stock shows VDU (volume < 50% of 50-day avg) for 3+ consecutive days → email alert (O'Neil breakout signal).

- **Onboarding flow** — show new subscriber what PLAY means and how to act on it. First login modal walkthrough.

- **Account settings page** — Dedicated /account view: subscription tier, watchlist, alert preferences (email on/off), API key status, last login. Needed before first paying user.

- **Signal comparison modal** — "Compare" button pins 2 signal cards side-by-side. Shows both patterns, scores, R:R, sector rank. Frontend-only, no backend changes.

- **Canadian ticker expansion** — Add 20+ more TSX stocks to FALLBACK_CA: SHOP, MG, WN, EMP.A, QSR, GIL, CAE, SNC, IFC, X, LUN, ARX. Handle .UN and .B suffixes.

---

## LOW PRIORITY — Polish & Signal Quality

- **Market regime filter** — suppress signals during high VIX / bear trend periods.
- **Sector rotation overlay** — weight signals higher in leading sectors.
- **Score weight retuning** — rebalance scoring weights based on outcome data (quarterly task, needs seeded Track Record first).

- **Score weight retuning** — rebalance scoring weights based on outcome data (quarterly task, needs seeded Track Record first).

---

## AGENT SELF-GROWTH

- **Agent architecture review** — read run.py fully, find one improvement to the agent loop itself.

- **Download and integrate `everything-claude-code` repo — pick what's useful, skip the rest** — Fetch and review `https://github.com/affaan-m/everything-claude-code` (a production-grade Claude Code harness with 26 agents, 108+ skills, 57+ commands, hooks, and rules). Do NOT blindly copy everything — read each section and only pull in what directly improves how the autoagent works on StockCards. Specific things to extract and integrate:

  **Hooks** — high value, extract immediately:
  - `hooks.json` pattern: PreToolUse / PostToolUse / Stop hooks for session lifecycle
  - `session-start.js` + `session-end.js` scripts: load/save context between sessions
  - `pre-compact.js` + `suggest-compact.js`: context compaction management
  - `evaluate-session.js`: post-session quality scoring
  - Adapt these hooks for the autoagent's own session loop in `run.py` — not Claude Code hooks, but equivalent logic

  **Skills to extract** (save relevant ones to `autoagent/skills/`):
  - `security-review` → merge into `autoagent/skills/audit.md` (security checklist)
  - `tdd-workflow` → merge into `autoagent/skills/testing.md`
  - `api-design` → merge into `autoagent/skills/coding.md`
  - `backend-patterns` → merge into `autoagent/skills/coding.md`
  - `frontend-patterns` → merge into `autoagent/skills/design.md`
  - `verification-loop` → extract the retry/exit-condition logic into `autoagent/PROMPT.md`
  - `continuous-learning` → extract the instinct/learning pattern into knowledge.md format
  - `autonomous-loops` → extract any loop-control patterns useful for the session runner
  - `search-first` → extract research-before-coding discipline into `autoagent/skills/research.md`
  - `plankton-code-quality` → extract code quality rules into `autoagent/skills/audit.md`

  **Commands to adapt** (not slash commands — adapt the logic into PROMPT.md or skills):
  - `/code-review` logic → add to audit.md review checklist
  - `/refactor-clean` logic → add to audit.md Leo (code quality) section
  - `/security-scan` logic → add to audit.md Marcus (security) section
  - `/update-docs` logic → remind agent to update CLAUDE.md after architectural changes
  - `/checkpoint` logic → already handled by current_task.md but improve the format

  **Rules to extract** (language/framework guidelines):
  - Python rules → merge relevant ones into `autoagent/skills/coding.md`
  - Git workflow rules → merge into `autoagent/skills/git.md`
  - Testing rules → merge into `autoagent/skills/testing.md`
  - Security rules → merge into `autoagent/skills/audit.md`
  - Performance rules → merge into `autoagent/skills/audit.md` Ama section

  **Skip entirely** (not relevant to StockCards):
  - TypeScript, Go, C++, Swift, Java, PHP, Rust skills (wrong language)
  - Next.js, Laravel, Django, Spring Boot framework skills (wrong stack)
  - iOS/Apple capabilities (liquid-glass-design, foundation-models-on-device)
  - MCP server configs for GitHub/Supabase/Vercel/Railway (not used)
  - frontend-slides, article-writing, content-engine (not relevant)

  Fetch raw files directly from GitHub: `https://raw.githubusercontent.com/affaan-m/everything-claude-code/main/skills/[skill-name]/SKILL.md`. No cloning needed.

- **Download and integrate all Anthropic official skills** — Clone or download all 17 skills from `https://github.com/anthropics/skills` into `autoagent/skills/anthropic/`. Read each one and extract the rules/patterns into the agent's own skill files so they are available every session without needing to re-fetch. The most useful ones for this project are:
  - `webapp-testing` → merge into `autoagent/skills/playwright.md` (Playwright patterns for testing the frontend)
  - `frontend-design` → merge into `autoagent/skills/design.md` (production-grade UI patterns)
  - `mcp-builder` → save as `autoagent/skills/mcp.md` (for future MCP integrations)
  - `claude-api` → save as `autoagent/skills/claude_api.md` (when building Claude-powered features)
  - `pdf`, `xlsx`, `docx` → save as `autoagent/skills/office.md` (for any export features)
  - `skill-creator` → read and use to improve the agent's own skill files
  - Download approach: use `curl` or `WebFetch` to fetch each raw SKILL.md file directly from GitHub raw URLs (e.g. `https://raw.githubusercontent.com/anthropics/skills/main/webapp-testing/SKILL.md`). No cloning needed — just fetch the markdown and save locally.
  - After saving, update `autoagent/PROMPT.md` AVAILABLE SKILLS list so the agent knows they exist and reads them when relevant.
