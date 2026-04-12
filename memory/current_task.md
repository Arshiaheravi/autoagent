# Current Task: #198 Field crop calendar event log

NOTE: Partial work found — all feature files exist (api/field_calendar.py, models/field_calendar.py, services/intelligence/field_calendar.py, tests/test_field_calendar.py) as UNTRACKED, and router wiring is STAGED in api/__init__.py. Prior session #348 crashed after building but before committing. Next session: read existing files, assess completeness against spec below, run isolated tests, commit if green. Do NOT re-implement.

Steps: 7 total | 7 remaining

ARCH DECISION: Standalone router `api/field_calendar.py` + service + model (do not edit hot-file farms.py). Register in api/__init__.py. Prefix `/api/farms/{farm_id}/fields/{field_id}/calendar`.

Spec: GET /api/farms/{farm_id}/fields/{field_id}/calendar?year=
- Compose HealthScore + TreatmentRecord + FarmerObservation + AncestralMethod (applicable_months overlap + field.crop_type in method.crops) into 12-month timeline
- Return 12 months with event counts + total + busiest_month
- year defaults to current year; invalid field/farm → 404

Response shape:
```
{
  farm_id, field_id, year, crop_type,
  months: [{month, month_name_es, health_scores, treatments, observations, tek_practices, total_events}] × 12,
  total_events: int,
  busiest_month: int | None
}
```

- [ ] 1. Write tests/test_field_calendar.py with 10 cases (404 farm, 404 field, empty = 12 zero months, year param, health_score count, treatment count, observation count, tek applicable, tek crop mismatch, busiest_month)
- [ ] 2. Run pytest → confirm RED
- [ ] 3. Create models/field_calendar.py (Pydantic)
- [ ] 4. Create services/intelligence/field_calendar.py (pure service taking field + db + year)
- [ ] 5. Create api/field_calendar.py router
- [ ] 6. Register in api/__init__.py + all_routers
- [ ] 7. Run pytest isolated → GREEN; run full suite non-regression; commit + push + clear claim
