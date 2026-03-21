# Completed Tasks

All tasks removed from backlog after completion. Most recent at top.

---

## 2026-03-21

- **[SESSION #83] Institutional ownership score modifier** — Quarterly batch refresh (POST /api/admin/institutional/refresh) pulls yfinance inst % per ticker, stores in DB. calculate_institutional_score() pure function: >=70%→+8, >=50%→+5, >=30%→+3, <10%→-3. Wired into generate_signal(). "Inst: 65% +5" chip shown on signal cards. 17 new tests, 1308→1325.
- **[SESSION #82] Cancellation pause-before-cancel flow** — 3-step cancel intercept modal added: support offer → pause offer (1 or 3 months) → exit feedback form → billing portal. Cancel link shown only for paid subscribers. Pure frontend, reduces churn by adding structured off-ramp before Stripe portal.
- **[SESSION #81] Per-pattern win rate chip on signal cards** — Each signal card now shows e.g. "Flag: 68% wins (n=12)" next to the pattern badge when backtest data has n≥3 resolved signals; loaded from /api/backtest on init, re-renders cards preserving active filter.
- **[SESSION #80] Gamified activation progress bar** — 3-step first-session tracker (view card / switch market / open score breakdown) with localStorage persistence, dismissable gold bar, auto-hides on completion with fade animation.
- **[SESSION #78] US screener expansion** — Added third Finviz pass (high-volume near-ATH) + 35 new FALLBACK_US tickers across AI infra, defense, nuclear, homebuilders, data center REITs, logistics.

## 2026-03-20

- **[SESSION #77] Win rate by sector heatmap** — Backtest stats now aggregate by sector; Track Record page shows a table of sector win rates sorted by performance.

## 2026-03-20

- **[SESSION #75] Signal CSV export** — Added GET /api/export/signals?market=US|CA (Pro/Elite only); uses dashboard cache when warm; streams full signal grid as CSV with 21 columns; "Export CSV" button appears on dashboard for Pro/Elite users; 8 new tests.

- **[SESSION #74] Telegram bot PLAY alerts** — Added telegram_service.py that posts PLAY signals as formatted HTML messages to any Telegram channel; fires after daily scan alongside Discord; POST /api/admin/telegram-test to verify; TELEGRAM_BOT_TOKEN + TELEGRAM_CHAT_ID activate the feature.

## 2026-03-20

- **[SESSION #73] Score velocity chip** — Added score_velocity field showing avg daily score change (+X/day green, -X/day red) on signal card face so traders instantly see if a setup is strengthening toward PLAY or fading.

## 2026-03-20

- **[SESSION #71] Tight base quality score** — pure calculate_tight_base() detects last 10-bar range <3% of price; +10 pts in scoring; amber "Tight Base" chip on card face; 7 new tests
- **[SESSION #68] Gunicorn multi-worker + health endpoint** — PROD=1 in run.sh launches 4 gunicorn UvicornWorkers; confirmed GET /api/health already existed; 1247 tests passing
- **[SESSION #66] Auth rate limiting** — 10/min login, 5/min register per IP, 429 + Retry-After; in-memory sliding window, no new dependency; 5 new tests
- **[SESSION #64] Double-sided referral program** — unique referral codes per user; referee upgrade credits referrer 30 days Pro; Account page referral card + Pricing page CTA; 16 new tests
- **[SESSION #63] Push notification PLAY hook** — send_push_to_all() + 22h rate cap + opt-in banner after 3 card views; 11 new tests
- **[SESSION #62] Personalized weekly watchlist digest** — Monday 8 AM email per user showing which of their watchlist stocks hit PLAY this week vs still building; queries DailyScore history; 7 new tests
- **[SESSION #61] Cache news and mood fetches** — Added 5-min cache_get/cache_set to get_all_news() and get_dual_market_mood(); eliminates 5+ external HTTP calls on every repeat dashboard load
- **[SESSION #58] Landing page testimonials strip** — Added 3 social proof cards below hero canvas; reuses existing pricing-testimonial-card CSS with new .hero-testimonials container class

## 2026-03-20

- **[SESSION #56] Stripe pricing page** — Dedicated /pricing nav tab with hero, 3-tier cards (Free/Pro $29/Elite $79), testimonials, and FAQ; reuses modal CSS classes, CTAs wire to startCheckout().
- **[SESSION #54] Download and integrate Anthropic official skills** — Fetched frontend-design, skill-creator, and claude-api SKILL.md files; merged frontend-design principles into skills/design.md (anti-AI-slop rules, color discipline, animation guidelines); created skills/claude_api.md (model selection, streaming, tool use, pitfalls); updated INDEX.md; cleaned stale backlog items.
- **[SESSION #53] Auto-Trader Frontend** — Admin-gated page with Alpaca status, settings panel, account summary, and trade log table; complete UI for managing paper trading without raw API calls.
- **[SESSION #49] Discord Webhook Alert Integration** — discord_service.py sends PLAY signal embeds to a Discord channel after each daily scan; admin test endpoint; 15 new tests (1137 total). Set DISCORD_WEBHOOK_URL to activate.
- **[SESSION #48] Polymarket Live Smart Money Feed** — PolymarketWallet/PolymarketBet/UserFollowedWallet DB models; fetch_top_wallets, fetch_wallet_bets, poll_followed_wallets, get_convergence_alerts, send_bet_alert_email service; 6 REST endpoints + SSE feed; APScheduler 60s polling; Pro/Elite gated frontend with wallet leaderboard, live feed, convergence alerts section; 28 new tests (1122 total).
- **[SESSION #47] Smart Money Tracker** — TrackedTrader/TraderPosition/UserFollowedTrader DB models; leaderboard, profile, follow/unfollow, convergence, congress disclosure endpoints; Pro/Elite gated frontend page; 16 new tests (1094 total).

## 2026-03-19

- **[SESSION #45] Volume Dry-Up (VDU) alert** — calculate_vdu_consecutive_days() + scan_vdu_watchlist() + send_vdu_alert_email() + POST /api/admin/vdu-scan; 12 new tests (1078 total).
- **[SESSION #44] Account settings page** — GET /api/account + PATCH /api/account/alerts; last_login + email_alerts_enabled on User; /account frontend view with tier, watchlist, alert toggle; 8 new tests (1066 total).
- **[SESSION #43] Create autoagent/skills/audit.md** — 8-person virtual senior dev team audit skill (Alex/backend, Sarah/frontend, Marcus/security, Priya/UX, Jordan/growth, Chen/compliance, Ama/devops, Leo/consistency); STEP 0.5 in PROMPT.md was already wired; INDEX.md updated with audit.md reference.
- **[SESSION #41] Signal comparison modal** — "Compare" button on each card pins it; pinning 2 opens a side-by-side modal with pattern, score, R:R, ATH distance, sector rank, and top score drivers. Pure frontend. 1058 tests (unchanged).
- **[SESSION #39] Stale consolidation penalty** — >80 bar consolidations get -5 pts scoring penalty; prevents long dead bases from scoring as high as fresh patterns. 1048 → 1054 tests.
- **[SESSION #38] Earnings calendar view** — new Earnings tab shows PLAY/WATCH signals with earnings ≤30 days, sorted by proximity with colour-coded chips. Pure frontend. 1048 tests (unchanged).
- **[SESSION #37] Signal score history sparkline** — 5-bar inline sparkline on every signal card shows daily confidence trend; DailyScore table + batch service + leaderboard hook. 1038 → 1048 tests.
- **[SESSION #35] Score breakdown tooltip** — tapping the confidence number on any signal card shows a popover listing every scoring component (e.g. +20 Uptrend, -10 Earnings soon, +5 Sector). Built as per-component dict in dashboard.py, wired through StockSignal model, rendered as positioned overlay in frontend. 1038 tests (unchanged).
- **[SESSION #34] VIX market regime filter** — VIX now penalizes signal scores (-5 at VIX>25, -10 at VIX>30, capped at -25 combined); regime_label on every signal; dashboard header shows live "Market: Uptrend/Caution/Bear/Extreme Fear" pill. 1028 → 1038 tests.
- **[SESSION #32] Sector rotation overlay** — 10 SPDR ETF 4-week strength vs SPY fetched every 4h; leading sectors add +5 pts, lagging −3 pts to signal score; sector_rank field on every StockSignal; GET /api/sectors for frontend. 1003 → 1028 tests.
- **[SESSION #31] Onboarding flow** — 4-step first-visit walkthrough (Welcome → Signal Tiers → Reading a Card → TTF entry method) shown once via localStorage flag; dismissable with Skip or Get Started.
- **[SESSION #28] US screener dual-pass Finviz expansion** — primary pass (large/mid-cap near highs) + secondary pass (small-cap 10-20% pullback) raises daily candidate pool from 400 to 800 tickers. 954 → 958 tests passing.
- **[SESSION #27] Real-time PLAY alert SSE broadcaster** — persistent /api/play-alerts/live endpoint; open browser tabs get instant toast ("New PLAY: AAPL — Flag (82%)") when a new PLAY signal appears. 12 new tests, 942 → 954 passing.
- **[SESSION #26] Signal card share URL** — Share button copies `?share=TICKER&market=US` URL to clipboard; on page load with `?share=` param auto-opens modal. 942 tests pass.
- **[SESSION #26] fastapi-cache2 Redis decorator on `/api/dashboard`** — Already implemented inline using `cache_get`/`cache_set` (dashboard:stocks:{market} key, 5-min TTL).
- **[SESSION #25] Public win rate display on hero/landing** — hero-stats-strip bar shows PLAY Win Rate / Avg Return / Signals Tracked below hero canvas; only renders when play_total >= 10.
- **[SESSION #25] Kelly position sizing endpoint** — `/api/debug/kelly/{ticker}` built + half_kelly_pct shown on Elite PLAY signal cards.
- **[SESSION #24] Pattern backtesting — "OddsMaker" equivalent** — PatternSnapshot table + GET /api/backtest + Track Record table. Per-pattern win rate from all-time historical detections (10+ trading days old). 10 new tests.
- **[SESSION #23] Weekly digest email + transparency report page** — users can see agent track record and receive weekly signal summaries.
- **[SESSION #22] Score distribution on dashboard** — "Top: XX" shown in Opportunities context line (e.g. "3 Play · 8 Watch · 45 scanned · Top: 91"). Full admin histogram at `/api/admin/score-distribution`.
- **[SESSION #22] CRA/TFSA disclaimer to onboarding** — "Signals target 2–4 week continuation holds. Not financial advice. Consult a tax professional..." shown below Create Account button.
- **[SESSION #21] Pattern type badge on signal cards** — traders see Flag/Pennant/Triangle directly on card without clicking.
- **[SESSION #20] US screener cap: 200 → 400 tickers** — Finviz result cap doubled for more daily PLAY signals.
- **[SESSION #20] Earnings date warning on signal cards** — red chip when stock reports within 21 days.
- **[SESSION #19] Mobile hamburger menu** — users on phones can reach all nav links without zooming.
- **[SESSION #13] FAQPage structured data** — 12 Q&A pairs (all 7 patterns, 4 signal tiers, TFSA/CRA, score) in JSON-LD.
- **[SESSION #13] Organization + WebApplication schema** — E-E-A-T authority signals, upgraded from SoftwareApplication.
- **[SESSION #13] og:image dimensions** — 1200/630 added.

## 2026-03-18

- **[SESSION #8] Footer YMYL disclaimer** — "Past personal returns do not guarantee future results. Not financial advice."
- **[SESSION #8] Canadian-first hero copy** — "Built for Canadian TFSA and RRSP investors." as hero subtitle.
- **[SESSION #8] R:R calculation per signal** — calculate_reward_risk() in analysis.py. rr_ratio/risk_pct/target_price on signal cards.
- **[SESSION #7] Weekly accuracy report** — `GET /api/admin/accuracy-report`. Win rate by week, pattern, market. 7 new tests.
- **[SESSION #7] Landing page SEO** — keyword-rich title, OG tags, Twitter card, canonical URL, JSON-LD schema.
- **[SESSION #6] Volume distribution penalty** — dry_up_ratio >= 1.0 → -5pts, >= 1.50 → -10pts. 4 new tests.
- **[SESSION #6] Backtest tagging endpoint** — PUT /api/admin/signals/{id}/outcome. Feedback loop closed. 8 new tests.
- **[SESSION #6] Pricing modal correction** — Trade Ideas price anchor corrected to $89–$167/mo.
- **[SESSION #5] Public signal ledger** — Track Record page + /api/signal-history built.
- **[SESSION #5] Admin signal seed endpoint** — POST /api/admin/signals/seed. Password-protected, deduplicates. 11 tests.
- **[SESSION #5] Pre-market scan** — 6am ET APScheduler cron, Mon–Fri.
- **[SESSION #4] Email alerts (Resend API)** — send_play_alert(), notify_play_subscribers(), signal_alerts routes.
- **[SESSION #2–3] Stripe subscription + frontend upgrade flow** — Free/Pro/Elite, checkout, webhook, portal, pricing modal.
- **[SESSION #1] PLAY signal win rate endpoint** — GET /api/signal-stats. 15 tests pass.
- **[SESSION #1] Win rate display on Track Record page** — Green headline bar with win rate, avg return, best pattern.
- **TFSA-safe swing trading messaging on Learn tab** — CRA Ahamed v. The King (2024 TCC) context added.
- **Canadian-first marketing angle** — TSX-70+ prominently in FAQ schema.

## Agent Self-Growth

- **[SESSION #20] Research queue** — 5 items populated for self-growth session.
- **[SESSION #20] Anthropic updates** — claude-opus-4-6 current; Haiku 3 retires Apr 19 2026.
- **[SESSION #20] Financial audit** — $0.42 total / 19 sessions; VS Code mode = free.
- **[SESSION #20] GitHub/FastAPI best practices** — batching done, Redis decorators, Semaphore(10) for 429s.
- **[SESSION #40] Canadian ticker expansion** — FALLBACK_CA grows from 74 to 97 tickers; fixed class-suffix bug (TECK.B, BEP.UN, GIB.A all now resolve correctly to yfinance format).

## 2026-03-20
- **[SESSION #52] Live Signal Accuracy Widget** — Always-visible accuracy bar in dashboard header with 30d/90d toggle; verified IBKR/TFSA fallback when live data is sparse; ?days param on /api/signal-stats.
- **[SESSION #57] Email welcome drip sequence** — New users get 3 automated emails: instant PLAY tier explainer, day-2 signal card guide, day-5 upgrade prompt with verified +112% IBKR track record.

- **[SESSION #59] Signal alert threshold** — Users set minimum confidence score for PLAY alerts; signals below threshold are skipped per-user in email sends; account settings page shows score input next to email toggle.
- **[SESSION #63] Push notifications PLAY hook** — PLAY signals now send browser push notifications to subscribed users after each daily scan; 22h per-user rate cap prevents revocation; opt-in banner appears after 3rd card view; send_push_to_all() fixed ImportError in monitor.py.

## 2026-03-20
- **[SESSION #67] Alpaca retry backoff + position validation** — added _request_with_retry() with 503/504 exponential backoff and fail-fast on 401/403; close_position() now validates existence before DELETE and handles 404 gracefully

## 2026-03-20
- **[SESSION #69] Pattern screenshot thumbnails** — Signal card charts now show 3-month (≈75 bar) pattern window at 120px height instead of 6M/170px
