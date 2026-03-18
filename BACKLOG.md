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
- [ ] **FAQPage structured data on Learn tab** — pattern explanations (flag, pennant, triangle, wedge) as FAQ JSON-LD → expandable Q&A rich snippets in SERPs. Zero competitors have this. [Researcher confirmed]
- [ ] **Organization schema** — helps Google build knowledge panel, boosts E-E-A-T authority signals.
- [ ] **WebApplication schema** (upgrade from SoftwareApplication) — enables star ratings + pricing in SERP rich snippets.
- [ ] **og:image:width/height attributes** — add explicit 1200/630 dimensions to existing OG image tag for faster social rendering.

### Coverage
- [ ] US screener: expand Finviz pull, increase daily signal volume
- [x] **[SESSION #5] Pre-market scan** — 6am ET APScheduler cron added to scheduler.py. Mon–Fri, calls save_leaderboard_snapshot(). Pro email alerts now fire before market open.
- [ ] **Canadian-first marketing angle** — update landing page copy to call out TSX/TFSA/RRSP angle explicitly — [Research] SwingTradeBot, Trade Ideas, TrendSpider all US-only. StockCards' TSX-70+ is a structural moat for Canadian swing traders.
- [ ] **TFSA-safe swing trading messaging on Learn tab** — Add explicit note: "StockCards signals target 2–4 week continuation holds, not day trading. TTF methodology is TFSA-compliant." Addresses biggest Canadian investor anxiety (CRA TFSA day-trading rules). Zero competitors address this. [Researcher Session #8]
- [ ] **CRA/TFSA disclaimer to onboarding** — "These signals target 2–4 week continuation trades. Consult a tax professional regarding your TFSA trading activity." [Researcher Session #8]

---

## MEDIUM PRIORITY — User Value

- [x] **[SESSION #8] R:R calculation on each signal** — calculate_reward_risk() built + displayed on cards
- [ ] Pattern type win rate breakdown: which pattern wins most in CA vs US?
- [ ] Score distribution analysis: are PLAY signals clustered at 70-75 or 90+?
- [ ] Watchlist feature: subscriber pins tickers, gets alerted on any tier change
- [ ] Public win rate display: "PLAY signals: 67% win rate, avg +8.3%"
- [ ] **Kelly position sizing endpoint** — `GET /api/debug/kelly/{ticker}` returns suggested position size from signal win rate + avg R:R. [Research] No competitor does this at signal level. ~0.5 days, high perceived value for serious traders.

---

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

- [ ] **Research queue** — Process items in research_queue.md
- [ ] **Anthropic updates** — Fetch latest models, pricing, features
- [ ] **Financial audit** — Review spend, optimize model routing
- [ ] **GitHub knowledge absorption** — Absorb current best practices
- [ ] **Agent architecture review** — Read run.py fully, find one improvement
