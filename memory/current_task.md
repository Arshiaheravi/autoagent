# Current Task: Public win rate display on hero/landing
- [ ] Add hero-stats-strip HTML below hero in index.html (hidden by default)
- [ ] Add CSS for hero-stats-strip in styles.css
- [ ] Add loadHeroStats() in app.js — fetches /api/signal-stats, shows strip only if play_total >= 10
- [ ] Call loadHeroStats() during dashboard page init (alongside existing hero perf load)
- [ ] Run tests: py -m pytest tests/ -q --ignore=tests/test_e2e.py
- [ ] Commit, push, update logs
