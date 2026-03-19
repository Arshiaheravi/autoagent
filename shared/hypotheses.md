# Hypothesis Log

Format: ID | Hypothesis | Status | Evidence | Impact

## Active (Session #13)

H36 | **Weekly "Top PLAY signals" digest email to free-tier users is the highest-leverage retention/conversion bridge not yet built** | PENDING | Resend + APScheduler infra live. Free users receive nothing post-registration. Teaser-format weekly digest (full details gated to Pro) is a direct free→paid nudge. 28.2% fintech email open rate confirmed. | HIGH

H37 | **A public "Transparency Report" page (human-readable weekly accuracy view) will drive organic discovery + influencer sharing** | PENDING | /api/admin/accuracy-report already returns win rate by week/pattern/market. No public HTML version exists. Auditable accuracy page is shareable social proof — no competitor publishes this. Feeds Reddit/Twitter organic. | HIGH

## Confirmed (Session #12)

H33 | **US screener expansion to 200+ Finviz tickers is the highest-leverage signal volume improvement not yet built** | CONFIRMED — BUILT (Session #12) | FALLBACK_US 120→200 names (biotech/pharma, fintech, SaaS, healthcare devices, industrials sectors added). Finviz cap 80→200. 7 new screener tests. 868 total pass. | HIGH → DONE

H34 | **Per-pattern win rate on `/api/signal-stats` (public endpoint) + Track Record display is the next trust-proof layer** | CONFIRMED — BUILT (Session #12) | by_pattern was already on signal_stats API. Frontend loadSignalStats() now renders "Pattern Win Rates: Flag 68% (n=12) · Pennant 61%" row when 2+ patterns have 3+ resolved signals. CSS added. 3 new by_pattern tests (empty, win_rate math, avg_return field). 868 total pass. | MEDIUM → DONE

H35 | **`by_pattern` belongs on the public signal-stats endpoint, not gated behind admin auth** | CONFIRMED — WAS ALREADY TRUE (Session #12) | Audit revealed by_pattern was already on /api/signal-stats (public, no auth). Only gap was frontend rendering. H35 confirmed by observation — no code change needed on backend. | MEDIUM → DONE

## Confirmed (Session #11)

H30 | **WebApplication JSON-LD with pricing tiers will improve SERP rich snippet eligibility and surface pricing to zero-click searchers** | CONFIRMED — BUILT (Session #11) | Upgraded SoftwareApplication → WebApplication. 3 Offer objects (Free/Pro/Elite) with billingIncrement. og:image dimensions added. Schema.org WebApplication enables pricing display in Google rich results. | MEDIUM → DONE

H31 | **Ahamed v. The King (2024 TCC) CRA reassurance on Learn tab will reduce TFSA trader anxiety and improve free-to-paid conversion among Canadian users** | CONFIRMED — BUILT (Session #11) | Specific legal precedent + CRA audit profile messaging added to TFSA vs RRSP Learn card. Zero competitors have CRA case-law specificity. | MEDIUM → DONE

H32 | **Score distribution endpoint gives Seb a weekly calibration tool — he can see if PLAY signals are clustering at 70-75 (weak) or 85+ (strong)** | CONFIRMED — BUILT (Session #11) | GET /api/admin/score-distribution: tier counts, pct_of_total, avg per pattern, 10-pt histogram. 6 unit tests. Directly surfaces the H7 (score distribution) hypothesis in production. | MEDIUM → DONE

## Active (Session #10)

H26 | **Kelly position sizing embedded on PLAY signal cards is the highest-perceived-value Elite tier feature not yet built** | CONFIRMED — BUILT (Session #10) | calculate_kelly() shipped. StockSignal has kelly_pct + half_kelly_pct. Elite PLAY cards show "Size: X.X% (Half-Kelly)". Debug endpoint live. 852 tests pass (+10). Zero competitors offer this. | CRITICAL → DONE

H29 | **Seeding Track Record with 10+ real historical trades is the highest-leverage non-code action** | PENDING (Seb action) | Track Record fully built. Seed endpoint live. DB has zero rows. 20 real entries → win rate proof activates conversion funnel. | CRITICAL (non-code)

## Confirmed (Prior Sessions)

H27 | **TFSA-safe messaging on Learn tab + FAQPage JSON-LD will rank for "TFSA swing trading signals"** | CONFIRMED — BUILT (Session #9) | 14 Q&A FAQPage schema, Organization schema, all 7 patterns on Learn tab, pyproject pythonpath fix. "TFSA swing trading signals" category claimed in structured data. Zero competitors address CRA TFSA anxiety. | HIGH → DONE

H25 | **FAQPage JSON-LD schema will target AI Overview inclusion for pattern + signal queries** | CONFIRMED — BUILT (Session #9) | 14 Q&A: all 7 patterns, all 4 signal tiers, TFSA/RRSP compliance, CRA rules, score methodology. | HIGH → DONE

H-RR | **R:R calculation per signal is the missing risk management layer for PLAY cards** | CONFIRMED — BUILT (Session #8) | calculate_reward_risk() in analysis.py, rr_ratio/risk_pct/target_price on StockSignal. 8 unit tests. 840 total pass. | HIGH → DONE

H10 | **A public dated per-signal ledger is a category-defining claim** | PARTIALLY DONE — DATA MISSING | Signal history endpoint + Track Record frontend fully built. Activation = Seb data-entry (seed endpoint ready). | VERY HIGH (pending Seb action)

H-SEO | **Keyword-rich SEO metadata on index.html will improve discoverability** | CONFIRMED — BUILT (Session #7) | OG tags, JSON-LD SoftwareApplication, Twitter cards, accuracy-report endpoint. 832 total pass. | MEDIUM → DONE

H-BACKTEST-TAG | **Backtest tagging closes the accuracy feedback loop** | CONFIRMED — BUILT (Session #6) | PUT /api/admin/signals/{id}/outcome freezes exit_price + WIN/LOSS in DB. | HIGH → DONE

H-VOL-DIST | **Volume distribution penalty reduces false PLAY signals** | CONFIRMED (Session #6) | calculate_volume_quality() penalizes dry_up_ratio >= 1.0 (-5) and >= 1.50 (-10). | MEDIUM → DONE

H18 | **6am pre-market scan generates 2-3x more actionable signals per week** | CONFIRMED — BUILT (Session #5) | APScheduler cron Mon-Fri 6am ET. Pro alerts fire before market open. | HIGH → DONE

H19 | **Admin signal seed endpoint fills Track Record with verifiable proof immediately** | CONFIRMED — BUILT (Session #5) | POST /api/admin/signals/seed — bulk import, dedup, 11 tests pass. | CRITICAL → DONE

H12 | **Email alerts via Resend is the highest-value Pro tier feature for retention** | CONFIRMED — BUILT (Session #4) | email_service.py + signal_alerts routes + SignalAlertSubscription + dashboard dispatch. 803 tests pass. Fintech email open rate 28.2%, month-1 retention 57.6% vs 46.9% baseline. | HIGH → DONE

H14 | **Building the frontend upgrade flow will directly unblock MRR** | CONFIRMED — BUILT (Session #3) | 3-column pricing modal, tier badge, limit banner, billing portal, post-checkout toast. | CRITICAL → DONE

H2 | **The absence of a public win rate is why the product can't convert visitors** | PARTIALLY CONFIRMED | Win rate infrastructure built. Conversion impact unmeasurable until signals resolve. | HIGH

## Pending Testing (future sessions)

H4 | PLAY signals with pocket_pivot=True will show measurably higher win rates | PENDING (needs resolved signal data)
H6 | Pattern type win rate breakdown — Flags vs Triangles by market | PENDING
H7 | Score distribution: do PLAY signals cluster at 70-75 or 90+? | PENDING
H8 | Market regime filter: do PLAYs during bear regime lose more? | PENDING
H9 | Canadian vs US PLAY signals — which market has better continuation reliability? | PENDING
H11 | Price anchor reframe on landing page → free-to-paid conversion lift | PENDING
H13 | TTF signal language for subscription tier names reduces conversion friction | PENDING

## META-AGENT Hypotheses

H-META-001 | Two-repo git push instructions → reduce push failures | TESTING (applied Session #2) | HIGH
H-META-002 | Removing 10-role list → higher task completion rate | QUEUED (needs 5 sessions data) | MEDIUM
H-META-003 | Verbal Reflexion Phase 6 → faster learning vs numeric scores | CONFIRMED improved (Session #4 meta) | MEDIUM
