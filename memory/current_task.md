# Current Task: Signal score history sparkline
Steps: 8 total | 0 remaining — ALL CODE STAGED, NOT COMMITTED

NOTE: All 8 steps were implemented and staged by a previous WORK session that crashed before commit.
Next WORK session: run tests (`py -m pytest tests/ -q --ignore=tests/test_e2e.py`), fix any failures, then commit the staged work.
DO NOT re-implement — all files already staged:
  - src/stockcards/db/models.py (DailyScore table)
  - src/stockcards/services/daily_score_service.py (new)
  - src/stockcards/services/leaderboard_service.py (hook)
  - src/stockcards/models/signals.py (score_history field)
  - src/stockcards/routes/dashboard.py (batch fetch)
  - frontend/app.js + styles.css (sparkline render)
  - tests/test_daily_score.py (new)

- [x] Step 1: Add DailyScore table to db/models.py
- [x] Step 2: Create services/daily_score_service.py (save_daily_scores, get_score_history)
- [x] Step 3: Hook save_daily_scores into leaderboard_service.py after main scan
- [x] Step 4: Add score_history: list[int] to StockSignal model
- [x] Step 5: Wire score_history in dashboard.py — batch fetch after analyze_stock
- [x] Step 6: Render 5-bar sparkline in app.js + styles.css
- [x] Step 7: Add tests (DailyScore save/query, sparkline rendering paths)
- [ ] Step 8: Run tests, self-critique, commit
