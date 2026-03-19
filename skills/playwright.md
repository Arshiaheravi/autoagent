# Skill: Frontend Verification (Playwright)

## When to use this skill
Run after every WORK session before committing. Verifies the frontend loads correctly, has no JS errors, and key UI elements are visible.

## Setup — check if Playwright is available
```bash
py -m playwright --version
```
If not installed: `py -m pip install playwright && py -m playwright install chromium`

## Standard frontend check script

Save as temp file `autoagent/tmp_check.py`, run it, then delete it.

```python
import asyncio
from playwright.async_api import async_playwright

async def check():
    failures = []
    checks = 0
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        # Catch JS errors
        js_errors = []
        page.on("pageerror", lambda e: js_errors.append(str(e)))

        # 1. Load the frontend
        try:
            await page.goto("http://localhost:3000", timeout=10000)
            checks += 1
            print("  [CHECK 1] Page loaded OK")
        except Exception as e:
            failures.append(f"Page failed to load: {e}")
            await browser.close()
            return checks, failures

        # 2. Wait for signal cards to appear
        try:
            await page.wait_for_selector(".signal-card, .card, [class*='card']", timeout=8000)
            checks += 1
            print("  [CHECK 2] Signal cards visible")
        except:
            failures.append("Signal cards not found — dashboard may be empty or broken")

        # 3. Check market toggle exists
        try:
            toggle = await page.query_selector("#market-toggle, [data-market], .market-toggle")
            if toggle:
                checks += 1
                print("  [CHECK 3] Market toggle found")
            else:
                failures.append("Market toggle not found")
        except Exception as e:
            failures.append(f"Market toggle check failed: {e}")

        # 4. Check nav links visible
        try:
            nav = await page.query_selector("nav, .nav, header")
            if nav:
                checks += 1
                print("  [CHECK 4] Navigation present")
            else:
                failures.append("Navigation not found")
        except Exception as e:
            failures.append(f"Nav check failed: {e}")

        # 5. Check for JS errors
        await asyncio.sleep(1)  # let any async errors fire
        if js_errors:
            failures.append(f"JS errors: {'; '.join(js_errors[:3])}")
        else:
            checks += 1
            print("  [CHECK 5] No JS errors")

        await browser.close()
    return checks, failures

checks, failures = asyncio.run(check())
print(f"\n  Frontend: {checks} checks, {len(failures)} failures")
for f in failures:
    print(f"  FAIL: {f}")

import sys
sys.exit(1 if failures else 0)
```

## How to run the check

```bash
py autoagent/tmp_check.py
```

If exit code 0: status=pass. If exit code 1: status=fail — log which checks failed.

## What to log in sessions.json

```json
"frontend": {
  "status": "pass",
  "checks": 5,
  "failures": 0,
  "notes": ""
}
```

If failures:
```json
"frontend": {
  "status": "fail",
  "checks": 3,
  "failures": 2,
  "notes": "Signal cards not found; JS error: Cannot read properties of undefined"
}
```

## If the server is not running

If `http://localhost:3000` is unreachable, set status=skip with note "server not running — manual check needed".
Do NOT block the commit — just log the skip and continue.

## After the check

Delete `autoagent/tmp_check.py` after running.

## If Playwright is not installed

Set status=skip with note "playwright not installed". Do NOT try to install it mid-session.
The check is advisory — never let a missing Playwright tool block a commit.
