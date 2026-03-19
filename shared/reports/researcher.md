# Researcher Report — 2026-03-18 (Session #9)

**Summary:** TFSA trading anxiety deep dive + FAQ schema 2025 status + Kelly sizing competitive gap
**Top finding:** Google restricted FAQPage accordion snippets to gov/health sites in 2023 — primary value is now AI Overview (GEO/AEO) inclusion. TFSA anxiety acutely heightened by 2024 Ahamed v. the King court case.
**Hypothesis challenge:** H25 reframed — value is AI Overview citation, not SERP accordion.
**New backlog items:** 2 (see below)

## Findings

### TFSA Day Trading — Top 3 Canadian Fears

1. **CRA reclassifying gains as business income** — active trading inside a TFSA gets treated as "carrying on a business," making ALL gains fully taxable as business income + retroactive interest and penalties. CRA referenced ~150 sells/year in an actual audit case. No explicit safe harbor number exists.

2. **No clear CRA threshold** — "There is no line drawn by the CRA" on how many trades is too many. Canadians obsess over frequency, holding period, and intent without any official guidance. This vagueness is the #1 discussion driver on Canadian finance forums.

3. **Ahamed v. the King (2024)** — A 2024 tax court case sharpened CRA's scrutiny framework. Active traders fear this signals escalating TFSA audits. Even multi-week swing traders are now nervous.

**Key nuance:** Documented audits almost exclusively involve financial professionals, over-contributions, or swap transactions — NOT ordinary retail swing traders holding for days/weeks. This is the precise reassurance StockCards can deliver.

### Competitor TFSA Messaging

| Tool | TSX Coverage | TFSA Language |
|------|-------------|---------------|
| SwingTradeBot Canada (canada.swingtradebot.com) | Yes (TSX/TSXV/NEO) | Zero |
| Trade Ideas | No | None |
| TrendSpider | No | None |
| Moomoo/Questrade | Yes (broker) | Generic |

**Verdict:** "TFSA swing trading signals" is an unoccupied positioning lane. No signal/screener tool says "TFSA-safe" or addresses CRA compliance framing.

### FAQ Schema CTR Uplift — 2025 Reality Check

Google restricted FAQPage accordion rich snippets to government and health-focused authoritative sites in 2023. For commercial sites:
- Traditional accordion snippets = **will NOT appear** in SERPs
- **AI Overview inclusion = primary value** — FAQPage markup makes pages 3.2x more likely to appear in Google AI Overviews (Search Engine Land 2024)
- Still fully worth building for AI search / GEO (Generative Engine Optimization) visibility

**Revised H25 framing:** FAQPage JSON-LD value = AI Overview citation for pattern queries + future-proofing for AI search, not traditional SERP accordion display.

### Per-Signal Kelly Criterion Competitive Gap

No retail stock signal product offers per-signal Kelly sizing embedded in the signal output:
- TradeSearcher has a standalone Kelly calculator (user must manually input win rate + R:R)
- Alpha Theory does Kelly at institutional portfolio level — not retail
- No product says "Suggested size: 4.2% of account" on the signal card itself

**Verdict:** Per-signal Kelly suggestion embedded directly in a signal card is a retail differentiator with zero current competition. H26 remains strong.

## Updated Hypothesis Status

**H25** — REFRAMED: FAQPage JSON-LD primary value = AI Overview citation (not accordion snippets). Still high value. Implement as planned.

**H27** — STRENGTHENED: Ahamed v. the King (2024) means TFSA anxiety is freshly heightened. The reassurance framing is precise: "CRA audits targeting TFSAs focus on financial professionals and extremely high-frequency traders — not retail swing traders at 2–4 week holds."

**H26 (Kelly sizing)** — STRENGTHENED: TradeSearcher has a standalone calculator but no signal-level integration. Per-signal Kelly is a genuine white space.

## New Backlog Items

- [ ] **TFSA CRA reassurance copy** — On TFSA vs RRSP Learn section, add: "CRA audits targeting TFSAs almost exclusively involve financial professionals and extremely high-frequency traders. StockCards' continuation signals target 2–4 week holds — well within ordinary swing trading." Reference: Ahamed v. the King (2024). [Researcher Session #9]
- [ ] **Kelly position sizing on signal card** — "Suggested position: 4.2% of account" based on signal win rate + avg R:R. No competitor does this at signal level. Strong Elite tier differentiator. [Researcher Session #9]
