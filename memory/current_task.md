# Current Task: Historical signal search — ticker + pattern filters on Track Record page
Steps: 6 total | 6 remaining

- [ ] Step 1: Remove "Backtesting page" and "Historical signal search" from backlog (both built/being built)
- [ ] Step 2: Add `pattern` + `conf_min` query params to signal_history route + service
- [ ] Step 3: Add ticker search input + pattern pills to index.html Track Record filters
- [ ] Step 4: Wire up `_trTicker` + `_trPattern` state in app.js initTrackRecord + loadTrackRecord
- [ ] Step 5: Run tests — all pass
- [ ] Step 6: Commit, push, update logs, clear current_task.md

Files changing:
- src/stockcards/routes/signal_history.py — add pattern, conf_min params
- src/stockcards/services/signal_history_service.py — filter by pattern, confidence
- frontend/index.html — ticker search input + pattern pills HTML
- frontend/app.js — _trTicker, _trPattern state + debounced search
- frontend/styles.css — search input styling (reuse existing input styles)
- tests/test_signal_history.py — add tests for new filters

Verification criteria:
1. GET /api/signal-history?pattern=Flag returns only Flag signals
2. GET /api/signal-history?conf_min=70 returns only signals with confidence >= 70
3. Frontend search bar filters by ticker (client-side or API-side)
4. All tests pass
