# Skill: Testing

## RULES
- Write tests ALONGSIDE the feature — not after
- One test per branch (if/elif/else) minimum — penalty branches (-5, -10 pts) are most dangerous
- Run `py -m pytest tests/ --collect-only -q` first — catches import errors before full run
- Test command: `py -m pytest tests/ -q --ignore=tests/test_e2e.py`

## TEST-FIRST SPECIFICATION (evals-as-specs pattern)
Before writing any feature code, write out in plain English what the tests will verify:
```
# Tests for [feature]:
# 1. returns X when input is Y (happy path)
# 2. returns Z when edge case W occurs
# 3. does NOT return P when guard condition Q is false
```
This takes 60 seconds and catches scope drift before you write a line of production code.
The test list becomes the acceptance criteria — if all 3 pass, the feature is done.
This matters because: agents tend to implement the first interpretation of a task, not the correct one.
Writing tests first forces you to clarify intent before you lock it in code.

## PATCHING — MOST COMMON SOURCE OF FAILURES
- ALWAYS patch at the namespace where the name is looked up
- If route does `from stockcards.services.X import func` → patch `stockcards.routes.routefile.func`
- NOT `stockcards.services.X.func` — that's the wrong binding
- Patch the guard function, not the third-party symbol
  - CORRECT: patch `_get_resend_module`
  - WRONG: patch `resend.Emails.send`

## E2E TESTS
- Guard with `pytest.importorskip("selenium")` — missing selenium crashes entire collection
- E2E tests live in `tests/test_e2e.py` — always ignore with `--ignore=tests/test_e2e.py`

## WHAT "TESTS PASS" MEANS
- Zero failures in `tests/` (excluding test_e2e.py)
- No collection errors
- Same or higher test count than before your change
- Never commit if count drops — investigate why

## IMPORT CHECK BEFORE TESTS
`py -c "from src.stockcards.app import create_app; print('OK')"`
If this fails, fix imports first — pytest will fail on collection.
