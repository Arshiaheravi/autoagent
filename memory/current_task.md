# Current Task: Region profile endpoint at GET /api/regions/{region}
Steps: 6 total | 4 remaining

NOTE: Partial work found — src/cultivos/api/regions.py, src/cultivos/models/region.py, tests/test_region_profile.py exist (untracked). src/cultivos/api/__init__.py and src/cultivos/app.py are modified. Next session: DO NOT re-implement. Run the test command FIRST to see where things stand, fix any failures, then audit + commit.

- [x] Write failing tests in tests/test_region_profile.py
- [x] Add Pydantic RegionProfileOut to models/region.py
- [x] Add api/regions.py route (GET /api/regions/{region}, optional GET /api/regions for listing)
- [x] Register router in app.py
- [ ] Run tests until green
- [ ] Verification gate + commit
