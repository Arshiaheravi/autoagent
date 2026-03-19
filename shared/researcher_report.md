# Researcher Report — Session #1 — 2026-03-17

## Competitor Intelligence

### Pricing Landscape

| Tool | Price | Win Rate Published? | Notes |
|------|-------|--------------------|----|
| Trade Ideas (Holly AI) | $127–$254/mo | YES — 60–68% backtested | Only competitor publishing win rates. Cherry-picking critiques exist. |
| TrendSpider | $107–$447/mo | NO | Sells on "automation saves time" not alpha |
| Finviz Elite | $39.50/mo | NO | Screener only, no signal service |
| Koyfin | $39–$79/mo | NO | Bloomberg-lite fundamentals, not signals |
| Simply Wall St | $7.50–$20/mo | NO | Beginner/long-term, not active traders |

**StockCards Pro at $29/mo undercuts every technical tool and is the only Canadian-market focused option.**

### Reddit / Trader Frustrations with Pattern Screeners

1. **False positives are #1 complaint** — "every line can be perceived as a pattern." Most tools require heavy manual filtering. StockCards' false positive guards (PEY rejection, min 12-bar consolidation, concentrated pole measurement) are a real differentiator.
2. **No context awareness** — tools detect shapes but ignore ATH proximity, uptrend, sector strength. StockCards already solves this with its scoring system.
3. **Scan ≠ real setup** — screeners flag price behavior but don't classify patterns correctly or with confidence scores.
4. **Cost frustration** — $107+/mo for TrendSpider draws anger for a tool users still drive manually. StockCards at $29/mo with automated scoring is a compelling alternative.
5. **Regime blindness** — tools trained on historical patterns fail during volatile periods. StockCards v4 adds market_regime_penalty (-15 pts when SPY < SMA200).

### What Win Rate Threshold to Publish

- **60–65%: credible and competitive** — matches what professionals target. Trade Ideas claims this range.
- **<60%: not worth claiming** — below psychological threshold for "this works"
- **>70-75%: red flag** — professionals are skeptical; seen as cherry-picking
- **65% is the target** — strong, publishable, defensible if tied to clear definition

**Best claim format**: *"Setups that score PLAY break out within 20 trading days at a 65% rate."*
Pair it with sample size for full credibility.

## Strategic Implications for StockCards

1. **Win rate at 65%+ is a genuine competitive differentiator** — only Trade Ideas publishes one, at $127+/mo. StockCards at $29/mo with a published win rate undercuts them entirely.
2. **The false positive guards are marketing copy** — explicitly calling out "we reject slow grinds, wedge traps, and weak poles" resonates directly with the #1 Reddit complaint.
3. **ATH + context-awareness + volume confirmation** is exactly what traders want and don't get from Finviz/TrendSpider. Lead with this in marketing.
4. **Don't overclaim** — if the actual win rate is 55-60%, publish it anyway with the R:R ratio. A 55% win rate with 2:1 R/R is a profitable system and honesty builds trust.
5. **Canadian market exclusivity** is an untapped angle — no competitor covers TSX signals at this level of pattern specificity.

---

# Researcher Report — Session #10 — 2026-03-18

## Topic: Kelly Position Sizing Competitive Landscape

## Verdict: WHITE SPACE CONFIRMED

Kelly-at-signal-detection is genuinely novel. Zero competitors close the loop from "detected pattern" to "specific position size for your account."

## Competitor Survey

| Competitor | Kelly? | Signal-level integration? | Notes |
|---|---|---|---|
| TradeSearcher | Yes (standalone) | None | Separate tool page, user types own stats manually |
| SwingTradeBot | No (ATR-based) | Partial (ticker pre-load, user still types account) | Closest, requires manual bridging |
| TrendSpider | No | None | Free calculator only, separate from scans |
| Trade Ideas | No (educational only) | None | Holly signals have entry/stop but no position size |
| Finviz | No | None | No position sizing anywhere |
| TradersPost | User-coded | N/A | Execution layer, requires Pine Script |
| Verified Investing | Manual (human) | Manual | Operator's personal allocation, not mathematical |

## The Precise Gap

SwingTradeBot is the closest competitor — pre-loads ticker into a calculator — but uses ATR/fixed-% not Kelly, and user still manually types account size and risk. No signal service computes Kelly from pattern-quality stats and outputs it on the signal card.

## Reddit Pain Points (verified)

1. "I know the setup, I don't know how much to buy." — most common pain point
2. Multi-position confusion: 5 positions × 1% = 5% exposed, no tool addresses this
3. Fixed % vs. Kelly mismatch: flat 1% rule applied to every setup regardless of signal quality
4. Pattern stop vs ATR stop cascades into share count — no consensus tool

## Implication for StockCards

StockCards now ships the only signal card in the market that outputs:
- Pattern type + confidence score
- Entry price, stop price, target price
- R:R ratio
- Half-Kelly position size (% of account)

This is a defensible feature cluster. No competitor can replicate the Kelly integration without first building the pattern detection + confidence scoring layer.

## Sources
- TradeSearcher: https://tradesearcher.ai/tools/kelly-criterion-simulator
- SwingTradeBot: https://swingtradebot.com/blog/position-sizing-calculator
- TrendSpider: https://trendspider.com/calculators/trading-and-investing/position-size/
- Trade Ideas: https://www.trade-ideas.com/2025/04/04/the-role-of-position-sizing-in-your-risk-management-plan/
- TradersPost: https://blog.traderspost.io/article/kelly-criterion-position-sizing-automated-trading
