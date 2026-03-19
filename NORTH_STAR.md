# North Star

---

## The Mission

**Make traders more money, more accurately, more often — and grow the business doing it.**

Four pillars, all equal. All measured. All improving every week.

```
ACCURACY → SIGNALS → TRADES → MONEY → CUSTOMERS → REVENUE → GROWTH → repeat
```

This is the loop. Every feature, every fix, every sprint serves this loop.

---

## The Four Pillars

### 1. ACCURACY — Signal Win Rate
> The engine that makes everything else possible.

**North Star Metric**: PLAY signal win rate (% of PLAY signals that hit +5% within 20 trading days)

**Current baseline**: Not yet tracked (tracking system is backlog priority #1)

**Target**: PLAY win rate ≥ 65%, avg return per PLAY ≥ +7%

**How we grow it**:
- Tighten pattern gates — reject weak setups before they score
- Add volume confirmation — textbook pattern = volume contracts in consolidation
- Tag every signal WIN/LOSS after 20 days — build the feedback data
- Tune score weights quarterly based on outcome data
- Kill false positives relentlessly — one bad PLAY destroys trust

**Measure it**:
```bash
curl -s http://localhost:8000/api/admin/accuracy | python -c \
  "import sys,json; d=json.load(sys.stdin); print(f'PLAY win rate: {d[\"play_win_rate\"]}%')"
```

---

### 2. SIGNALS — Volume and Quality of Daily Output
> More good signals = more opportunities = more subscriber value.

**North Star Metric**: Number of PLAY signals generated per week (CA + US combined)

**Current baseline**: ~3–8 PLAY signals/week (CA only)

**Target**: 15–25 PLAY signals/week (CA + US), all scoring 70+

**How we grow it**:
- Expand US screener — Finviz pull → yfinance validation → PLAY ranking
- Run pre-market scan daily at 6am before open
- Add more CA tickers to fallback universe (currently 70+, target 120+)
- Never inflate signal count by lowering standards — quality over quantity

**Measure it**:
```bash
curl -s http://localhost:8000/api/dashboard | python -c \
  "import sys,json; d=json.load(sys.stdin); plays=[s for s in d['signals'] if s['signal']=='PLAY']; print(f'PLAY signals today: {len(plays)}')"
```

---

### 3. TRADES — Subscriber Execution and Outcomes
> A signal no one acts on is worthless. Acted signals that win = retention.

**North Star Metric**: Subscriber-reported or tracked trade outcomes (WIN/LOSS/OPEN)

**Current baseline**: Manual (tracked in IBKR/TFSA manually by founder)

**Target**: Automated outcome tracking for every signal, tied to subscriber accounts

**Verified track record (real accounts, real money)**:
- IBKR: **+112.51%**
- TFSA: **+58.56%**

**How we grow it**:
- Build WIN/LOSS tagging into the admin API
- Track: entry price at signal, exit price 20 days later, pattern type, score
- Display outcome data publicly — "this setup won X% of the time historically"
- Educate subscribers via the AI chat on exactly how to trade each signal type

**Measure it**:
```bash
curl -s http://localhost:8000/api/admin/performance | python -c \
  "import sys,json; d=json.load(sys.stdin); print(f'IBKR: +{d[\"ibkr\"]}%  TFSA: +{d[\"tfsa\"]}%')"
```

---

### 4. MONEY — Revenue and Subscriber Growth
> Accuracy earns trust. Trust earns subscribers. Subscribers earn revenue.

**North Star Metric**: Monthly Recurring Revenue (MRR)

**Current baseline**: $0 (pre-revenue, signals running internally)

**Targets**:

| Milestone       | MRR      | Paying Subscribers | Action Required              |
|-----------------|----------|-------------------|------------------------------|
| Validation      | $500     | 20                | Launch Pro tier, Stripe live |
| Traction        | $2,500   | 85                | Email alerts, US signals     |
| Growth          | $10,000  | 350               | Elite tier, win rate public  |
| Scale           | $25,000  | 850               | Hire, ads, affiliate         |

**Pricing**:
- Free: 2 signals/day, CA only, delayed — top of funnel
- Pro ($29/mo): Full feed, US + CA, real-time, email alerts
- Elite ($79/mo): All Pro + backtest reports, score breakdowns, AI chat

**Conversion lever**: The track record. +112% IBKR is the headline. Nothing converts like proof.

**Retention lever**: Accuracy. Subscribers who make money do not cancel.

**Measure it**:
```bash
# Once Stripe is live:
stripe balance retrieve --api-key $STRIPE_SECRET_KEY | python -c \
  "import sys,json; d=json.load(sys.stdin); print(f'MRR: ${d[\"available\"][0][\"amount\"]/100:.2f}')"
```

---

## The Growth Loop

```
Better accuracy
      ↓
Higher PLAY win rate
      ↓
Subscribers make more money
      ↓
More referrals + zero churn
      ↓
More subscribers
      ↓
More MRR → reinvest in data/models
      ↓
Better accuracy  ← loop restarts
```

This loop compounds. The only thing that breaks it is letting signal quality slip.

---

## Weekly Review Checklist

Every week, answer these questions. If any answer is "don't know" — that is the sprint priority.

- [ ] What was the PLAY win rate this week?
- [ ] How many PLAY signals were generated (CA + US)?
- [ ] Did any PLAY signals fail? What pattern/score? Why?
- [ ] Did any false positives sneak into PLAY tier? Fix the gate.
- [ ] What is current MRR? What changed?
- [ ] Did verified track record numbers change? Update them.
- [ ] What is the #1 thing that would improve accuracy this week?

---

## What We Never Trade Away

- Signal integrity > signal volume. Never lower PLAY threshold to inflate output.
- Proven false positives must always score below 50. No exceptions.
- Track record numbers (112.51%, 58.56%) must be real. Never estimated. Update after every closed position.
- A subscriber making money is more valuable than a subscriber who signed up.
