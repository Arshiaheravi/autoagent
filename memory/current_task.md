# Current Task: Smart Money Tracker — Phase 1
NOTE: Partial work found by META session. smart_money_service.py, routes/smart_money.py, tests/test_smart_money.py already exist as untracked files. app.py, db/models.py, and frontend files are modified. Next WORK session: read existing files to assess what is complete, check off done steps, continue from first incomplete step.

Steps: 8 total | unknown remaining (check file contents first)

- [ ] Step 1: Add DB models (TrackedTrader, TraderPosition, UserFollowedTrader) to db/models.py
- [ ] Step 2: Write services/smart_money_service.py — leaderboard, profile, follow/unfollow, convergence, congress disclosure fetch
- [ ] Step 3: Write routes/smart_money.py — 5 endpoints (leaderboard, profile, follow, convergence, admin seed)
- [ ] Step 4: Register router in app.py + add require_pro_user dependency to dependencies.py
- [ ] Step 5: Write tests/test_smart_money.py — 8 tests covering happy path, gating, follow toggle, convergence
- [ ] Step 6: Add Smart Money tab to frontend (nav + /smart-money page + gated leaderboard)
- [ ] Step 7: Self-critique + audit.md check
- [ ] Step 8: Run tests, fix failures, commit + push
