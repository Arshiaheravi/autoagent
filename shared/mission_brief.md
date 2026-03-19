# Mission Brief — Session #12

**Date:** 2026-03-18
**Orchestrator:** Claude Sonnet 4.6
**Session type:** Signal volume expansion + trust proof display

---

## North Star Current Reading

- **IBKR**: +112.51% | **TFSA**: +58.56% (verified, static)
- **PLAY signal win rate**: UNKNOWN (Track Record has zero seed data — user action needed)
- **MRR**: $0 (Stripe keys not configured — user action needed)
- **Test suite**: 858 passed, 2 skipped

---

## Diagnosis

After 11 sessions, the product is fully built. The code gap to daily subscriber value is:
1. **US screener caps at 80 Finviz results** — `_run_finviz_query()` slices `[:80]`. FALLBACK_US has ~120 names. When Finviz is cold (first request), we only analyze 120 pre-qualified names. More tickers → more PLAY signals per day → Pro subscribers see fresh setups every session → less churn.
2. **Track Record shows only aggregate win rate** — `GET /api/admin/accuracy-report` already returns `by_pattern` breakdown. Frontend never surfaces it. Showing "Flags: 68% | Pennants: 61%" is zero-backend-cost trust proof.

---

## Top Hypothesis: H33

**US screener expansion to 200+ tickers is the highest-leverage signal volume improvement not yet built.**

- Finviz `:80` cap is artificially small. Raw results may be 100-300 stocks depending on market conditions.
- FALLBACK_US at ~120 names misses entire sectors: biotech momentum, small-cap growth, fintech
- More tickers → more daily PLAY detections → stickier Pro subscription
- Pure screener.py change. No Seb action needed.

---

## Agent Assignments

### ENGINEER (sole agent this session)

**Task 1 — H33: Screener expansion (`services/screener.py`)**

1. In `_run_finviz_query()`: `finvizfinance`'s `screener_view()` already has a `limit` parameter (default 100K rows) — the `:80` slice is our own artificial cap. Change `df["Ticker"].tolist()[:80]` → `df["Ticker"].tolist()[:200]`. Do NOT change the screener filters or add pagination — just raise the slice cap. Add `sleep_sec=1` if calling `screener_view(sleep_sec=1)` to throttle inter-page requests.
2. Expand `FALLBACK_US` from ~120 to 200+ names. Add underrepresented sectors:
   - **Biotech/Pharma momentum**: MRNA, BNTX, RXRX, EXEL, HALO, IONS, INCY, ALNY, BMRN, SRPT, ACAD, ARGX, NBIX, TGTX, RARE
   - **Small/mid-cap growth**: TMDX, IRTC, PCVX, RGEN, BFAM, MEDP, INSP, OMCL, ITCI, KRYS, NABL, CPRX, CRVS, ARWR
   - **Infrastructure/Industrial growth**: GEV, VRT, HUBB, ACLS, GTLS, AAON, ITRI, BMI, IESC, TREX, MYRG, DY
   - **Fintech/Insurance growth**: AFRM, SOFI, RYAN, KNSL, LPLA, SEIC, SMAR, RELY, NCNO, FICO
3. No changes to FALLBACK_CA — it's a curated 70+ list, correct as-is
4. Add tests in `tests/test_screener.py` (create if needed):
   - `len(FALLBACK_US) >= 200` assertion
   - `len(FALLBACK_CA) >= 60` (regression: CA universe not accidentally trimmed)
   - `_run_finviz_query` returns a list (smoke test with mock)
5. Run full suite. Must pass (858+).

**Task 2 — H34: Per-pattern win rate on Track Record (`routes/signals.py` + `app.js`)**

The `GET /api/signal-stats` endpoint is public (no auth). The `GET /api/admin/accuracy-report` requires admin JWT. Pattern breakdown is trust proof for visitors — it must be public.

1. Read the current `signal_stats` route in `src/stockcards/routes/signals.py` (or wherever `/api/signal-stats` lives)
2. Add `by_pattern: list[dict]` to the `SignalStats` response model (or inline dict with `pattern_type`, `total`, `wins`, `win_rate`, `avg_return`)
3. In the `signal_stats` route handler, add a DB query to compute per-pattern win rate (same logic as `accuracy_report` `by_pattern` section — refactor to a shared helper if clean, or duplicate the query if simpler)
4. In `frontend/app.js`, in `loadSignalStats()`: after rendering the aggregate bar, if `s.by_pattern` has 2+ entries each with `total >= 3`, render a "By Pattern" mini-row:
   ```
   Pattern Win Rates: Flag 68% (n=12) · Pennant 61% (n=8) · Sym. Triangle 55% (n=6)
   ```
   Sort by win_rate desc. Only show patterns with total >= 3 (suppress noise from 1-entry patterns).
5. Add 3 tests: `by_pattern` present in response, empty when no signals, correct win_rate math for known data
6. Run full suite. Must pass.

**Success criteria**: 858 → 868+ tests pass; FALLBACK_US >= 200; Track Record shows pattern breakdown row when data exists (hidden when empty); `/api/signal-stats` has `by_pattern` field.

---

## Competitive Intelligence (Session #12 Research)

| Competitor | Price | Canadian coverage | Signal ranking |
|---|---|---|---|
| Trade Ideas | $89–$178/mo | None | Holly AI (intraday, not swing) |
| TrendSpider | $54–$224/mo | None | None (user-configured alerts) |
| SwingTradeBot US | $20–$25/mo | None | Generic scan results |
| **SwingTradeBot Canada** | ~$20–$25/mo | TSX/TSXV/NEO | Generic scans, **no PLAY/WATCH rank** |
| Finviz Elite | $25–$40/mo | None | Screener only |

**Moat confirmed**: SwingTradeBot Canada covers TSX but has no ranked signal system, no TFSA copy, no R:R, no Kelly. StockCards' PLAY/WATCH/DECK/PASS tier + Canadian positioning is structurally uncopyable at their price point.

**Optimal signal volume**: 1–3 PLAY signals/day (3–10/week) is the retention sweet spot. Services with 30+/day get subscriber overwhelm and higher churn. Showing 0 PLAYs on bad market days with "no setups = protect your TFSA" is a feature, not a bug — validated by Wagner Daily's 20-year subscriber base.

---

## Constraints

1. `analysis.py` is PURE MATH — no yfinance, no HTTP, no side effects. Do not touch.
2. Services never import routes. One-way dependency.
3. Backend snake_case. Frontend camelCase. API responses snake_case.
4. No emojis in code or UI (except flag emojis for market toggle).
5. Do NOT gate `by_pattern` behind admin auth — it's public trust proof.
6. Known regression guards: NTR must still score PLAY, PEY must stay PASS.
7. Keep 45s Finviz timeout unchanged — it exists to prevent dashboard hangs.

---

## What Success Looks Like

1. FALLBACK_US has 200+ names covering biotech, small-cap growth, fintech sectors
2. Finviz query returns up to 200 results (not capped at 80)
3. `/api/signal-stats` returns `by_pattern` breakdown (public, no auth)
4. Track Record shows "Flag 68% | Pennant 61% | ..." row when enough data exists
5. 868+ tests pass, all existing tests still pass
