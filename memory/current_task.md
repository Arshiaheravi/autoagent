# Current Task: Harvest record tracking (#127)
Steps: 6 total | 1 remaining

NOTE: Partial work found — tests/test_harvest_records.py, src/cultivos/api/harvests.py, src/cultivos/models/harvest.py all exist (untracked). src/cultivos/api/__init__.py, src/cultivos/api/farms.py, src/cultivos/app.py, src/cultivos/db/models.py are modified. Steps 2-5 appear complete. Next session: run test command IMMEDIATELY (test_harvest_records.py is untracked → go straight to tests, do not re-implement), then audit, commit, push.

- [x] Step 1: Read db/models.py, models/intel.py, api/farms.py to understand existing ORM/route patterns
- [x] Step 2: Write failing tests (test_harvest_records.py) — FILE EXISTS (untracked)
- [x] Step 3: Add HarvestRecord ORM model to db/models.py — FILE MODIFIED
- [x] Step 4: Add HarvestRecordIn/HarvestRecordOut Pydantic models to models/harvest.py — FILE EXISTS (untracked)
- [x] Step 5: Add POST + GET /api/farms/{farm_id}/fields/{field_id}/harvests routes — FILE EXISTS (untracked), __init__.py + app.py modified
- [ ] Step 6: Run tests, fix any failures, audit, commit and push

## Context notes
- PredictionSnapshot has actual_value (nullable Float) + resolved_at columns
- Route prefix pattern: "/api/farms/{farm_id}/fields/{field_id}/predictions" (field_predictions.py)
- _get_field() helper validates both farm + field; conftest uses `lambda: db`
- Test count before: 2637
