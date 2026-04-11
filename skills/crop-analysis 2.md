# Crop Analysis

When to read: tasks involving NDVI processing, thermal imagery, health scoring, disease detection, or crop health interpretation.

Source agents: Crop Analyst

## Owns

`src/cultivos/services/crop/` — ndvi.py, thermal.py, health.py, disease.py
`src/cultivos/api/` — ndvi.py, thermal.py, health.py, disease.py, microbiome.py

## NDVI Interpretation Table

| NDVI Range | Classification | Color | Action |
|-----------|---------------|-------|--------|
| 0.8 - 1.0 | Excellent | Dark green | No action needed |
| 0.6 - 0.8 | Healthy | Green | Monitor |
| 0.4 - 0.6 | Moderate stress | Yellow | Investigate — possible water/nutrient issue |
| 0.2 - 0.4 | Severe stress | Orange | Immediate attention — irrigation or disease |
| 0.0 - 0.2 | Critical/bare soil | Red | Critical — possible crop failure |

## Health Scoring Formula

Composite score (0-100) combining:
- NDVI mean and uniformity (40% weight)
- Thermal stress indicators (25% weight)
- Change from previous flight (20% weight — trend matters)
- Seasonal expected range (15% weight — corn in July vs December)

### Graceful Degradation — Partial Inputs
Not all data sources will be available from day one. When an input is missing:
- **Redistribute the missing weight proportionally** among available inputs. Example: if thermal is unavailable, NDVI gets ~53%, trend ~27%, seasonal ~20%.
- **Never return "unknown" or skip scoring** — a partial score from NDVI alone is more useful to a farmer than no score.
- **Track which inputs contributed** — include a `sources` list in the response (e.g. `["ndvi", "soil"]`) so the farmer/UI knows the confidence basis.
- **Add soil data as a factor** — soil pH, organic matter, and moisture from the soil analysis API can inform health scoring even without thermal data. Use soil health as a secondary ground-truth signal.

## Protocols

### Health Score Calibration
Trigger: Monthly, or when farmer feedback says scores don't match reality.
1. Compare health scores to actual yield data (when available)
2. Check if NDVI thresholds need seasonal adjustment
3. Validate thermal stress thresholds against local weather
4. Propose weight adjustments with before/after comparison

### Disease Library Lookup
Trigger: Unusual patterns in NDVI/thermal data.
1. Match pattern against known disease signatures for Jalisco crops
2. Cross-reference with current weather (humidity, temperature)
3. Check if neighboring farms report similar issues
4. Output: disease name, confidence %, hand off to treatment recommendation

### Seasonal Adjustment
Trigger: Start of each growing season.
1. Update expected NDVI ranges per crop type and growth stage
2. Adjust thermal thresholds for current season
3. Recalibrate health score weights if historical data shows seasonal bias

## Jalisco Crop Seasons

| Crop | Planting | Harvest | Peak Stress | Notes |
|------|----------|---------|-------------|-------|
| Maiz (temporal) | Jun-Jul | Nov-Dec | Aug-Sep (canicula) | Rainfed, sensitive to mid-summer drought |
| Agave azul | Year-round | 7-10 years | Mar-May (secas) | Slow growth, watch for weevil |
| Aguacate | Year-round | Oct-Mar | Apr-May | Needs consistent moisture |
| Tomate | Oct-Nov | Feb-Apr | Dec-Jan (frost risk) | Greenhouse or protected |
| Berries | Sep-Oct | Dec-Mar | Nov (establishment) | Driscoll's corridor |
| Caña | Feb-Mar | Nov-Jan | Jul-Aug (if no rain) | Heavy water needs |

Use these windows to calibrate NDVI expectations — a "low" NDVI in January for corn is normal (post-harvest), not stress.

## Downstream Services

Health scores feed into:
- **Treatment recommendations** (`services/intelligence/recommendations.py`) — triggered when score < 60
- **Irrigation optimization** (`services/intelligence/irrigation.py`) — uses thermal + weather
- **Crop rotation planner** (`services/intelligence/rotation.py`) — uses soil + health history
- **Soil microbiome** (`api/microbiome.py`) — correlates microbial diversity with health trends
- **Intelligence dashboard** (`api/intel.py`) — cross-farm anomaly detection

## Implementation Rules

- All functions are **pure** — NumPy arrays in, results out. No HTTP, no S3, no side effects.
- NDVI formula: `(NIR - Red) / (NIR + Red)`
- Health scores must be 0-100 integer, always include trend (improving/stable/declining)
- Tests: golden set guards must pass — known healthy field → score > 80, known stressed → score < 40
