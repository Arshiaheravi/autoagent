# Current Task: DONE — Cooperative Field Health Leaderboard (#167)
Steps: 5 total | 5 remaining

- [ ] Step 1: Write failing tests (tests/test_field_leaderboard.py)
- [ ] Step 2: Pydantic model (src/cultivos/models/field_leaderboard.py)
- [ ] Step 3: Service (src/cultivos/services/intelligence/field_leaderboard.py)
- [ ] Step 4: Route GET /api/cooperatives/{coop_id}/field-leaderboard in api/cooperatives.py
- [ ] Step 5: Run tests green, commit + push

## Spec
- GET /api/cooperatives/{coop_id}/field-leaderboard
- Flatten all fields across all member farms, get latest HealthScore per field
- Rank DESC by latest_health (nulls last)
- Returns: {cooperative_id, total_fields, fields: [{rank, farm_name, field_id, crop_type, latest_health, hectares}]}
- 404 unknown coop

## ARCH DECISION
- New service in services/intelligence/field_leaderboard.py — pure, no HTTP
- Route added to api/cooperatives.py (already exists and mounted)
- Query: CooperativeMembership → Farm → Field → latest HealthScore per field
- Nulls-last sort: sort by (latest_health IS NULL, latest_health DESC)
