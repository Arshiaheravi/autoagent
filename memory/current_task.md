# Current Task: Ghost recovery — commit orphan #191 coop_treatment_effectiveness

NOTE: Partial work found from session #333 (still orphan after 1+ sessions). Next WORK session: adopt these files, run tests, fix if red, commit. DO NOT re-implement — files already exist.

Orphan files (git status at 2026-04-11 META):
- ` M src/cultivos/api/cooperatives.py`
- `?? src/cultivos/models/coop_treatment_effectiveness.py`
- `?? src/cultivos/services/intelligence/coop_treatment_effectiveness.py`
- `?? tests/test_coop_treatment_effectiveness.py`

Steps: 4 total | 4 remaining
- [ ] Read the 3 untracked files to understand what was built
- [ ] Run `cd /Users/SebSan/Documents/cultivOS && PYTHONPATH="$PWD/src" pytest tests/test_coop_treatment_effectiveness.py -q` — expect green (files were written by a prior session that crashed before commit)
- [ ] If red: fix failures. If green: stage `src/cultivos/api/cooperatives.py src/cultivos/models/coop_treatment_effectiveness.py src/cultivos/services/intelligence/coop_treatment_effectiveness.py tests/test_coop_treatment_effectiveness.py` and commit with `agent: Add cooperative treatment effectiveness aggregate (#191) — FODECIJAL ghost recovery`
- [ ] Log recovery in activity_log.md and remove/mark #191 in backlog.md
