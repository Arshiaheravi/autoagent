# Skill: Coding

## BEFORE WRITING ANY CODE
- Run `git diff` — check if there's in-progress work to finish first
- Check `autoagent/memory/knowledge.md` for existing patterns
- Read only files you need — don't read the whole codebase
- If current_task.md has unchecked steps, continue those — don't restart

## PYTHON BACKEND PATTERNS
- New route: create in `src/stockcards/routes/`, register in `src/stockcards/app.py`
- New service: create in `src/stockcards/services/`, import in the route
- New model field: add to `src/stockcards/models/signals.py`, wire through route + frontend
- Admin endpoints: use `_require_admin` dependency (see `routes/admin.py`)
- Pure functions only in `services/analysis.py` — no I/O, no HTTP, no yfinance
- Python command: `py` (not python, not python3)

## FRONTEND PATTERNS
- All JS in `frontend/app.js` — no separate files
- All CSS in `frontend/styles.css` — no separate files
- Dark theme, no emojis except flag emojis (🇺🇸 🇨🇦)
- Ticker display: never add `.TO` suffix — backend handles it
- API base: `http://localhost:8000`

## DICT KEY CONTRACT — CHECK ALL 3 LAYERS
When a function returns a dict with new keys:
1. Route passes ALL keys to model constructor
2. Model has fields for all keys
3. Frontend uses same key names
Missing any layer = silent bug

## AFTER WRITING CODE
- Import check: `py -c "from src.stockcards.app import create_app; print('OK')"`
- Run tests: `py -m pytest tests/ -q --ignore=tests/test_e2e.py`
- Fix ALL failures — never commit red
