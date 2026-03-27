# Quant Strategy — Yield, ROI & Financial Models

When to read: tasks involving yield prediction, accuracy tracking, ROI calculations, water savings quantification, or financial projections.

Source agents: Quant Strategist

## Owns

`src/cultivos/services/intelligence/analytics.py` — cross-farm analytics, accuracy tracking
`src/cultivos/api/intel.py` — intelligence dashboard endpoints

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

## Water Savings Methodology

The 57% claim (from CONAGUA) refers to irrigation inefficiency in Jalisco:
1. Measure current irrigation volume per field (sensor data or farmer estimate)
2. Calculate optimal irrigation from: crop water needs + weather forecast + soil moisture + thermal data
3. Delta = current - optimal = waste
4. Track waste reduction over time as farmers adopt recommendations
5. Monetize: liters saved × local water cost/liter = MXN saved

## Pricing Model (from landing page)

Services are a-la-carte and seasonal packages, margins 45-70%:
- Health scan (NDVI): ~$130K MXN/year per farm
- Full package (NDVI + thermal + spray + recommendations): ~$260K MXN/year
- The $414K MXN saved claim = water savings + yield improvement + input reduction — must be validated per farm

## Intelligence Dashboard Connection

The `/api/intel/` endpoints ARE the quant strategist's output:
- `/api/intel/summary` — portfolio view across all farms
- `/api/intel/anomalies` — early warning system
- `/api/intel/treatments` — treatment effectiveness tracking (did it work?)
- `/api/intel/soil-trends` — long-term soil health trajectory
