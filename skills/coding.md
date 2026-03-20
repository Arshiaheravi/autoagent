# Skill: Coding

## BEFORE WRITING ANY CODE
- Run `git diff` — check if there's in-progress work to finish first
- Check `autoagent/memory/knowledge.md` for existing patterns
- Read only files you need — don't read the whole codebase
- If current_task.md has unchecked steps, continue those — don't restart
- Read `autoagent/PROJECT.md` for project-specific file structure and route patterns

## PYTHON BACKEND PATTERNS
- Check `autoagent/PROJECT.md` → "Project Structure" section for where routes, services, and models live
- New route: create in the routes directory, register in the app factory
- New service: create in the services directory, import in the route
- New model field: add to the schema/model file, wire through route + frontend
- Services never import routes — one-way dependency only
- Python command: `py` (not python, not python3)

## FRONTEND PATTERNS
- Check `autoagent/PROJECT.md` → "Project Structure" for where frontend files live
- Follow the dark theme and UI conventions described in PROJECT.md
- API base: `http://localhost:8000`

## DICT KEY CONTRACT — CHECK ALL 3 LAYERS
When a function returns a dict with new keys:
1. Route passes ALL keys to model constructor
2. Model has fields for all keys
3. Frontend uses same key names
Missing any layer = silent bug

## IMPORT CHECK BEFORE TESTS
Run the app factory import check described in `autoagent/PROJECT.md`.
If it fails, fix imports first — pytest will fail on collection.

## AFTER WRITING CODE
- Run import check (see PROJECT.md for the exact command)
- Run tests: `py -m pytest tests/ -q --ignore=tests/test_e2e.py`
- Fix ALL failures — never commit red
