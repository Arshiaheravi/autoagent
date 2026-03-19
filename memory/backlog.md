# Agent Backlog

This file is maintained by the autonomous agent. It reads this every session,
picks the highest-value task, implements it, then updates this file.

---

## HIGH PRIORITY — Core / Revenue

### Accuracy Proof (trust = conversions)
- [x] **[SESSION #1] PLAY signal win rate endpoint** — `GET /api/signal-stats` DONE. Aggregates resolved PLAY signals (10+ td old). Returns win rate, avg return, avg win, avg loss, best pattern, by-pattern breakdown. 15/15 tests pass.
- [x] **[SESSION #1] Win rate display on Track Record page** — DONE. Green headline bar above stat cards shows "PLAY Signal Win Rate: X% | Avg +Y% | Avg Win +Z% | Best: Pattern | N signals". Fetches from /api/signal-stats on page init.
- [x] **[SESSION #5] Public signal ledger** — Track Record page with full table (ticker, pattern, entry price, current price, return %, status badge) + stat cards (win rate, signals tracked, avg return, best pick) is BUILT. Backend `/api/signal-history` is BUILT. Gap was data — now unblocked by admin seed endpoint.
- [x] **[SESSION #5] Admin signal seed endpoint** — `POST /api/admin/signals/seed` DONE. Password-protected, deduplicates on (ticker, spotted_date), auto-computes week_start, validates all fields. Seb can import real IBKR/TFSA historical trades immediately. 11/11 tests pass.
- [ ] **Seed Track Record with real historical data** — Seb action: hit `POST /api/admin/signals/seed` with 20–30 real historical PLAY signals from IBKR/TFSA statements (ticker, entry price, entry date, pattern type, confidence score). This activates the trust loop.
- [x] **[SESSION #6] Volume distribution penalty** — calculate_volume_quality() now penalizes distribution: dry_up_ratio >= 1.0 → -5 pts, >= 1.50 → -10 pts. Prevents distributing setups from reaching PLAY. 4 new tests pass.
- [x] **[SESSION #6] Backtest tagging endpoint** — PUT /api/admin/signals/{id}/outcome adds exit_price, outcome (WIN/LOSS), outcome_date to LeaderboardEntry. signal_stats + signal_history prefer stored outcomes over live prices. Feedback loop closed. 8 new tests pass.
- [x] **[SESSION #7] Weekly accuracy report** — `GET /api/admin/accuracy-report` DONE. Admin JWT required. Returns win rate by week_start (desc), pattern_type (desc by win_rate), market (alpha). Full DB audit (no 90-day cutoff). 7 new tests pass.

### Revenue
- [x] **[SESSION #2–3] Stripe subscription + frontend upgrade flow** — DONE. Free/Pro/Elite, checkout, webhook, portal, pricing modal, tier badge, limit banner, post-checkout toast. Activates when Seb sets STRIPE_SECRET_KEY.
- [x] **[SESSION #4] Email alerts (Resend API)** — DONE. send_play_alert(), notify_play_subscribers(), SignalAlertSubscription, signal_alerts routes. Activates when Seb sets RESEND_API_KEY.
- [x] **[SESSION #6] Pricing modal correction** — Fixed Trade Ideas price anchor from $127–$254/mo to accurate $89–$167/mo.
- [x] **[SESSION #7] Landing page SEO** — DONE. index.html: keyword-rich title ("+112% IBKR | TSX + US"), improved meta description, OG tags, Twitter card, canonical URL, robots meta, keywords meta, JSON-LD SoftwareApplication schema. Seb still needs to add og-image.png (800×418px).
- [x] **[SESSION #8] Footer YMYL disclaimer** — "Past personal returns do not guarantee future results. Not financial advice." Added to footer per CSA/OSC compliance requirements.
- [x] **[SESSION #8] Canadian-first hero copy** — "Built for Canadian TFSA and RRSP investors." added as hero subtitle line. Targets highest-volume uncontested Canadian keyword.
- [x] **[SESSION #8] R:R calculation per signal** — `calculate_reward_risk()` in analysis.py (pure function, 8 unit tests). rr_ratio/risk_pct/target_price on StockSignal model. Signal cards show "R:R X.X:1 | Stop: $XX | Target: $XX" (muted, below pattern name). No competitor offers per-signal R:R at point of detection.
- [x] **[SESSION #13] FAQPage structured data** — 12 Q&A pairs (all 7 patterns, 4 signal tiers, TFSA/CRA, score calculation) in JSON-LD. Zero competitors have this.
- [x] **[SESSION #13] Organization schema** — in head, boosts E-E-A-T authority signals.
- [x] **[SESSION #13] WebApplication schema** — upgraded from SoftwareApplication, includes offers/pricing.
- [x] **[SESSION #13] og:image:width/height attributes** — 1200/630 dimensions added.

### Coverage
- [ ] US screener: expand Finviz pull, increase daily signal volume
- [x] **[SESSION #5] Pre-market scan** — 6am ET APScheduler cron added to scheduler.py. Mon–Fri, calls save_leaderboard_snapshot(). Pro email alerts now fire before market open.
- [x] **Canadian-first marketing angle** — "Built for Canadian TFSA and RRSP investors." in hero; TSX-70+ prominently in FAQ schema.
- [x] **TFSA-safe swing trading messaging on Learn tab** — TFSA vs RRSP level in Learn tab has full CRA Ahamed v. The King (2024 TCC) context, "2-4 week holds = swing investing not business income".
- [x] **[SESSION #13] CRA/TFSA disclaimer to onboarding** — "Signals target 2–4 week continuation holds. Not financial advice. Consult a tax professional regarding TFSA trading activity." shown below Create Account button.
- [x] **[SESSION #13] Score distribution on dashboard** — "Top: XX" shown in Opportunities context line when PLAY signals exist (e.g. "3 Play · 8 Watch · 45 scanned · Top: 91").
- [ ] US screener: expand Finviz pull, increase daily signal volume

---

## MEDIUM PRIORITY — User Value

- [x] **[SESSION #8] R:R calculation on each signal** — calculate_reward_risk() built + displayed on cards
- [x] Pattern type win rate breakdown — `by_pattern` in `/api/signal-stats` + Track Record tab display already done.
- [x] **[SESSION #13] Score distribution analysis** — "Top: XX" in Opportunities context line. Full admin histogram at `/api/admin/score-distribution`.
- [ ] Watchlist feature: subscriber pins tickers, gets alerted on any tier change
- [x] **[SESSION #25] Public win rate display on hero/landing** — hero-stats-strip bar shows PLAY Win Rate / Avg Return / Signals Tracked below hero canvas; only renders when play_total >= 10.
- [x] **Kelly position sizing endpoint** — `/api/debug/kelly/{ticker}` built + half_kelly_pct shown on Elite PLAY signal cards.

---

## MEDIUM PRIORITY — Competitor Gap Closers (researched 2026-03-19)

- [x] **[SESSION #24] Pattern backtesting — "OddsMaker" equivalent** — PatternSnapshot table + GET /api/backtest + Track Record table. Per-pattern win rate from all-time historical detections (10+ trading days old). 10 new tests.
- [ ] **fastapi-cache2 Redis decorator on `/api/dashboard`** — Wire `@cache(expire=300)` to dashboard route. Cache wrapper exists in `services/cache.py` but not applied to routes. Eliminates cold-load latency for returning users. QUICK WIN: 1-2 hour task, infrastructure already exists.
- [ ] **Real-time PLAY alert push notification** — WebSocket or SSE push to browser tab when a new PLAY signal appears during market hours. Currently only email alerts (Resend). Competitors (Trade Ideas, TC2000) deliver alerts in <1 second.
- [ ] **Signal card share URL** — `/signal/{ticker}/{date}` renders a shareable signal card (OG-image friendly). Enables organic growth via social sharing. TradingView community setups = network effect.
- [x] **[SESSION #20] US screener cap: 200 → 400 tickers** — Finviz result cap doubled. More candidates = more daily PLAY signals for Pro subscribers.

## LOW PRIORITY — Polish & Marketing

- [ ] Onboarding: show new subscriber what PLAY means and how to act on it
- [ ] Market regime filter: suppress signals during high VIX / bear trend periods
- [ ] Sector rotation overlay: weight signals higher in leading sectors
- [ ] Score weight retuning based on outcome data (quarterly)

---

## COMPLETED

[Agent marks tasks [x] here as they are finished]

---

## AGENT SELF-GROWTH (schedule every 5th session)

- [x] **[SESSION #20] Research queue** — Populated 5 items for next self-growth session
- [x] **[SESSION #20] Anthropic updates** — claude-opus-4-6 is current; Haiku 3 retires Apr 19 2026
- [x] **[SESSION #20] Financial audit** — $0.42 total / 19 sessions; VS Code mode = free; no changes needed
- [x] **[SESSION #20] GitHub/FastAPI best practices** — 3 techniques found: batching (done), Redis decorators (gap), Semaphore(10) for 429s
- [ ] **Agent architecture review** — Read run.py fully, find one improvement (deferred to next self-growth)
