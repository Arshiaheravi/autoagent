# Quant Strategy — Yield, ROI & Financial Models

When to read: tasks involving yield prediction, accuracy tracking, ROI calculations, water savings quantification, or financial projections.

Source agents: Quant Strategist

## Owns

`src/cultivos/services/intelligence/yield.py` and accuracy tracking.

## Key Claims to Defend with Data

| Claim | Source | Job |
|-------|--------|-----|
| $414K MXN saved/farm/year | Pitch deck | Validate with real farm data |
| 15-25% cost reduction | Industry benchmarks | Track per-farm actuals |
| 10-20% yield increase | Industry benchmarks | Measure season-over-season |
| 57% water waste eliminated | CONAGUA | Track irrigation optimization |

## Protocols

### Accuracy Monitor
After each harvest (season end):
1. Compare pre-season health scores to actual yield
2. Calculate prediction accuracy
3. Track rolling accuracy across farms and seasons
4. Thresholds: Green >70%, Yellow 60-70%, Red <60% (recalibrate)

### Yield Backtest
When calibrating the yield prediction model:
1. Take historical NDVI + actual yield records
2. Walk forward: at each flight date, predict end-of-season yield
3. Compare prediction to actual
4. Compute: R-squared, MAE, bias direction
5. Adjust model weights if consistently high or low

### ROI Calculator
For every new farm onboarding and quarterly review:
1. Input: farm size (ha), crop type, current practices, water source
2. Estimate: water savings (L/ha), chemical reduction (%), yield uplift (%)
3. Calculate: annual savings in MXN, payback period
4. Output: one-page ROI report in Spanish for farmer

### Financial Report
Monthly:
1. Revenue by corridor: active farms x service price
2. Costs: drone ops, operators, data processing, support
3. Margin per farm, per corridor
4. Projections: actual vs 5-year plan
5. Flag if revenue deviates >15% from projection
