# Current Task: TEK-sensor alignment score (#172)
Steps: 5 total | 5 remaining

- [x] Step 1: Write failing tests (TDD gate — 9 failing, 2 passing, RED confirmed)
- [x] Step 2: Pydantic model (TekAlignmentOut, PracticeAlignmentItem, SensorContext)
- [x] Step 3: Service compute_tek_alignment(field, month, db)
- [x] Step 4: Route in farms.py + import wiring
- [ ] Step 5: Run full test suite → all green → commit

ARCH DECISION: Approach A (compose existing services) — call compute_water_stress,
compute_disease_risk_assessment, query ThermalResult. No re-implementation.

Endpoint: GET /api/farms/{farm_id}/fields/{field_id}/tek-alignment?month=
Response: {field_id, month, crop_type, alignment_score_pct, sensor_context,
           practices: [{name, timing_rationale, sensor_support, evidence_es}]}

Practice support rules by practice_type:
- water_management/water_retention → sensor_support if water urgency != none
- soil_management/composting → sensor_support if disease>=25 or thermal>=40
- intercropping → sensor_support if disease>=25
- pest_control → sensor_support if disease>=40
- default → any stress present

Files to create:
- src/cultivos/models/tek_alignment.py
- src/cultivos/services/intelligence/tek_alignment.py
- tests/test_tek_alignment.py

Files to modify:
- src/cultivos/api/farms.py
