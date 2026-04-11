# Current Task: #183 — Active alert summary with top action
Steps: 5 total | 5 remaining

- [x] Step 1: Write failing tests (tests/test_active_alerts_summary.py) — TDD gate (RED)
- [x] Step 2: Pydantic model (src/cultivos/models/active_alerts_summary.py)
- [x] Step 3: Service (src/cultivos/services/intelligence/active_alerts_summary.py)
- [x] Step 4: Wire GET route into src/cultivos/api/farms.py + run tests green
- [x] Step 5: Commit and update memory

ARCH DECISION: GET /api/farms/{farm_id}/active-alerts-summary
Composes per-field: detect_weather_alerts(latest WeatherRecord) + compute_disease_risk_assessment + compute_water_stress
Severity mapping:
  - weather critica → critical; weather moderada → high
  - disease risk "high" → critical; "medium" → high
  - water stress "severe" → critical; "moderate" → high
top_action_es: from most urgent signal (critical first, then high)
next_check_date: today + 1 day if critical, + 3 days if high only, + 7 days if safe
safe: True if critical_count + high_count == 0

Approach: compose existing service functions (compute_water_stress, compute_disease_risk_assessment, detect_weather_alerts)

Files to create:
- src/cultivos/models/active_alerts_summary.py
- src/cultivos/services/intelligence/active_alerts_summary.py
- tests/test_active_alerts_summary.py

Files to modify:
- src/cultivos/api/farms.py

Baseline: 3080 tests (from full suite run 2026-04-11).

NOTE: Ghost-detected: #181 (e63de51) + #182 (0c12051) already committed. Backlog already updated.
