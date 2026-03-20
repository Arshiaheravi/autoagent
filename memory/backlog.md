# Agent Backlog — Open Tasks Only

Completed tasks are moved to `autoagent/memory/done.md` — never accumulate [x] items here.

---

## HIGH PRIORITY — Core / Revenue

- **Seed Track Record with real historical data** — Seb action: hit `POST /api/admin/signals/seed` with 20–30 real PLAY signals from IBKR/TFSA statements (ticker, entry price, entry date, pattern type, confidence score). Activates the trust loop.

- **Smart Money Tracker — "Follow the Top 1%" (Pro/Elite only)** — A full feature inside StockCards that tracks the portfolios of elite, verified stock traders and shows Pro/Elite subscribers exactly what they're buying and selling — in real time. Subscribers follow traders they trust and get instant in-app + email alerts the moment a move happens, so they can mirror it within minutes. No guessing, no complex analysis needed — just follow proven performers transparently.

  ---

  **CORE CONCEPT**
  StockCards already detects PLAY signals algorithmically. Smart Money adds a second layer: human alpha. When the algorithm AND a top trader agree on a stock — that convergence is the strongest possible signal. Show that overlap prominently ("Algorithm + Smart Money agree on AAPL").

  ---

  **TRADER LEADERBOARD PAGE** (`/smart-money`, Pro/Elite gated)
  - Grid of trader cards, sorted by verified ROI (30d / 90d / 1yr toggle)
  - Each card shows: name/handle, avatar, verified return %, win rate, # active positions, last move date, strategy tag (e.g. "Growth", "Value", "Momentum")
  - "Follow" toggle on each card — subscriber picks who to track
  - Free users see blurred cards + "Upgrade to Pro to unlock" overlay
  - Admin seeds initial list of 10-15 elite traders via `POST /api/admin/traders/seed`

  **TRADER PROFILE PAGE** (`/smart-money/{trader-id}`)
  - Full current portfolio: each holding, entry date, position size %, current return, StockCards signal tier (PLAY/WATCH/DECK) for that ticker
  - Historical moves table: date, ticker, action (BUY / ADD / TRIM / EXIT), size change
  - Performance chart: cumulative return over time
  - "Algorithm overlap" section: which of their current holdings also have a PLAY/WATCH signal right now

  **LIVE MOVE FEED** (right panel or dedicated tab)
  - Real-time stream of moves by followed traders — same card aesthetic as signal cards
  - Card shows: trader avatar + name, ticker, action (BUY/TRIM/EXIT), position size %, time ago, StockCards rating for that ticker
  - Sorted newest first, filterable by trader / ticker / action type
  - SSE stream (same pattern as dashboard) — updates live without page refresh

  **CONVERGENCE ALERTS** — the killer feature
  - When a top trader buys a stock that StockCards simultaneously rates PLAY → trigger "Smart Money + Algorithm Convergence" alert
  - Shown as a special gold card in the feed: "AAPL — Flag Pattern (92%) + followed by 3 smart money traders"
  - Email + push notification immediately
  - These convergence signals are the premium hook — no competitor offers this

  **INSTANT ALERTS** (Pro/Elite)
  - Email + in-app notification the moment a followed trader makes any move
  - Alert includes: trader name, ticker, action, position size, StockCards rating, one-click link to trader profile
  - Frequency control: "Immediately / Daily digest / Weekly digest"

  ---

  **DATA SOURCES** (use all three in combination)
  1. **SEC 13F filings** (free, public, quarterly) — covers all funds >$100M AUM. Parse via `https://efts.sec.gov/LATEST/search-index` + EDGAR full-text search. Detect position changes between quarters = BUY/TRIM/EXIT signals.
  2. **OpenInsider / Senate/House stock disclosures** (free, public) — US senators and congress members must disclose trades within 45 days. These are the most predictive signals publicly available. Parse `https://efts.sec.gov/LATEST/search-index` or scrape openinsider.com.
  3. **Manual curated list** — Seb manually adds 10-15 known top traders (Burry, Ackman, etc.) with their public disclosure links. Agent parses on a weekly cron.

  **Data freshness:**
  - 13F: updated quarterly — show "as of Q4 2025" label
  - Congress disclosures: updated within 45 days of trade — show exact disclosure date
  - Manual: updated when Seb triggers `POST /api/admin/traders/{id}/refresh`

  ---

  **BACKEND**
  - `TrackedTrader` model: id, name, handle, source (13F/congress/manual), verified_roi_30d, verified_roi_90d, win_rate, strategy_tag, last_updated, is_active
  - `TraderPosition` model: trader_id, ticker, market, shares, shares_pct_of_portfolio, reported_date, action (BUY/ADD/TRIM/EXIT), price_at_report
  - `UserFollowedTrader` model: user_id, trader_id, followed_at
  - `GET /api/smart-money/traders` — leaderboard (Pro/Elite gated)
  - `GET /api/smart-money/traders/{id}` — full profile + portfolio
  - `GET /api/smart-money/feed` — live move feed for followed traders (SSE)
  - `POST /api/smart-money/follow/{id}` — follow/unfollow
  - `GET /api/smart-money/convergence` — tickers where algorithm + smart money agree
  - Background cron (weekly): fetch latest 13F + congress filings, parse deltas, store new TraderPosition rows, trigger alerts for followed traders
  - `os.getenv("OPENINSIDER_ENABLED")` — toggle congress scraping on/off
  - Add `WHALE_WISDOM_API_KEY` to KEYS_NEEDED.md (optional upgrade for real-time 13F)

  **FRONTEND**
  - New "Smart Money" tab in main nav — lock icon for free users
  - Trader leaderboard (card grid, sortable)
  - Trader profile page
  - Live feed panel (SSE stream, same pattern as dashboard)
  - Convergence cards (gold highlight, separate section at top of feed)
  - Paywall: free users see 2 blurred trader cards + "Upgrade to Pro — see where the top 1% is moving"

  **GATING**
  - Free: see the page exists, 2 blurred cards, upgrade CTA
  - Pro ($29/mo): full leaderboard, follow up to 5 traders, email alerts
  - Elite ($79/mo): unlimited follows, convergence alerts, congress disclosure feed, API access

---

- **Polymarket Live Smart Money Feed — track top wallets in real time (Pro/Elite only)** — A live feed inside StockCards that watches the top-performing Polymarket wallets 24/7. The moment an elite wallet places or updates a bet, it appears instantly in the subscriber's feed and triggers an in-app + email notification. No Telegram, no delay — everything live in the web app.

  **HOW IT WORKS — LIVE POLLING**
  Polymarket's REST API and WebSocket feed are fully public (no API key needed, all on-chain). The backend runs a background worker that:
  1. Every 60 seconds: fetches the top 50 wallets by all-time ROI from `https://data-api.polymarket.com/profiles?limit=50&sortBy=profit`
  2. For each followed wallet: polls their recent trades via `https://data-api.polymarket.com/activity?user={address}&limit=20`
  3. Detects NEW trades since last check (compare trade IDs) → stores in DB → pushes to all SSE subscribers instantly
  4. Background task runs forever via APScheduler (same pattern as pre-market scan already in the codebase)

  **WHAT SUBSCRIBERS SEE**
  - **Wallet Leaderboard** (`/polymarket`): top wallets ranked by verified all-time profit, 30d ROI, win rate. Each card: wallet address (shortened), total profit, win rate, # active positions, last bet timestamp. "Follow" toggle.
  - **Live Feed** (SSE stream, updates without refresh): each new bet from a followed wallet appears as a card showing — market question (e.g. "Will Fed cut rates in June?"), YES/NO side, amount bet ($), implied odds (%), wallet's historical win rate on similar markets, time ago. Cards sorted newest first.
  - **Convergence Alert** (gold card, killer feature): when a top wallet bets on a macro event that directly affects a current StockCards PLAY signal — e.g. wallet bets "Fed cuts rates" → highlight all rate-sensitive PLAY signals (utilities, REITs, bonds). Show: "Smart Money on Polymarket predicts X → impacts these PLAY signals."
  - **Wallet Profile page**: full bet history, active positions, cumulative P&L chart, win rate by category (politics / economics / crypto / sports).

  **INSTANT NOTIFICATIONS**
  - In-app: live SSE card appears immediately in feed
  - Email (Resend): "🎯 [Wallet 0x1a2b] just bet $12,000 YES on 'Fed cuts June' (72% odds)" — sent within 60 seconds of the trade
  - Push notification (VAPID): same message, one click opens the feed

  **GATING**
  - Free: see leaderboard blurred, 0 followed wallets, upgrade CTA "See what smart money is betting — upgrade to Pro"
  - Pro ($29/mo): full leaderboard, follow up to 5 wallets, email alerts
  - Elite ($79/mo): unlimited follows, convergence alerts, push notifications, CSV export of bet history

  **BACKEND NEEDED**
  - `PolymarketWallet` model: address, display_name, total_profit_usd, roi_30d, win_rate, last_synced
  - `PolymarketBet` model: wallet_address, market_id, market_question, side (YES/NO), amount_usd, odds_pct, placed_at, outcome (WIN/LOSS/OPEN)
  - `UserFollowedWallet` model: user_id, wallet_address, followed_at
  - APScheduler job (every 60s): poll Polymarket API for new trades on followed wallets, store deltas, trigger SSE push + email
  - `GET /api/polymarket/wallets` — top wallet leaderboard (Pro/Elite gated)
  - `GET /api/polymarket/feed` — SSE stream of live bets from followed wallets
  - `GET /api/polymarket/wallets/{address}` — full wallet profile
  - `POST /api/polymarket/follow/{address}` — follow/unfollow
  - `GET /api/polymarket/convergence` — macro bets that overlap with current PLAY signals
  - No external API key needed — Polymarket API is fully public

## MEDIUM PRIORITY — User Value

- **Volume dry-up alert** — Watchlist feature: alert user when a watched WATCH/DECK signal shows VDU (volume < 50% of 50-day avg) for 3+ consecutive days — O'Neil VDU signal that breakout is imminent. New check in watchlist scan logic + email.

- **Account settings page** — Dedicated /account view showing: current subscription tier, watchlist, alert preferences (email on/off), API key status, last login. Currently this info is scattered or unavailable. Needed before first paying user.

---

## LOW PRIORITY — Polish & Signal Quality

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
