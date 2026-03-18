#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
QA Agent — Quality Assurance Engineer

Runs all tests, Playwright E2E, validates everything. Finds coverage gaps and
fills them. Writes regression reports. Reports to shared/reports/qa.md.

Called by run.py — not run directly.
"""
import os
import subprocess
import tempfile
from datetime import datetime
from pathlib import Path

AGENT_DIR  = Path(__file__).resolve().parent.parent
SHARED_DIR = AGENT_DIR / "shared"
ROOT       = AGENT_DIR.parent


def _call_claude(prompt: str, timeout: int = 1200) -> tuple[str, str]:
    """Call claude CLI. Watches filesystem for live activity, captures output when done."""
    import threading, json as _json, time as _time
    npm_bin    = os.path.join(os.environ.get("APPDATA", ""), "npm")
    claude_cmd = os.path.join(npm_bin, "claude.cmd")
    if not os.path.exists(claude_cmd):
        return "", f"ERROR: claude.cmd not found at {claude_cmd}"
    tmp        = None
    live_log   = AGENT_DIR / "claude_live.log"
    agent_name = Path(__file__).stem.upper()
    try:
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8") as f:
            f.write(prompt)
            tmp = f.name
        env = os.environ.copy()
        env.pop("ANTHROPIC_API_KEY", None)
        env.pop("ANTHROPIC_API_KEY_OVERRIDE", None)
        cmd = (f'type "{tmp}" | "{claude_cmd}" --print --dangerously-skip-permissions'
               f' --output-format stream-json --include-partial-messages --verbose')
        proc = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                encoding="utf-8", errors="replace", cwd=str(ROOT), env=env)
        # Write start marker immediately
        with open(live_log, "a", encoding="utf-8", errors="replace") as lf:
            lf.write("\n--- " + agent_name + " started " + datetime.now().strftime("%H:%M:%S") + " ---\n")
            lf.flush()

        # Snapshot of all project file mtimes at start
        WATCH_DIRS = [ROOT / "src", ROOT / "frontend", ROOT / "tests",
                      AGENT_DIR / "shared", AGENT_DIR]
        WATCH_EXTS = {".py", ".js", ".html", ".css", ".md", ".json", ".txt"}
        def _snapshot():
            snap = {}
            for d in WATCH_DIRS:
                if not d.exists(): continue
                for p in d.rglob("*"):
                    if p.suffix in WATCH_EXTS and p.is_file() and "claude_live" not in p.name:
                        try: snap[p] = p.stat().st_mtime
                        except: pass
            return snap

        before = _snapshot()
        _stop = threading.Event()

        def _filewatcher():
            """Write to live log whenever the agent edits/creates a file."""
            seen = set(before.keys())
            mtimes = dict(before)
            while not _stop.wait(2):  # check every 2 seconds
                after = _snapshot()
                changed = []
                for p, mtime in after.items():
                    if p not in mtimes:
                        changed.append(f"  [created] {p.relative_to(ROOT)}")
                    elif mtime != mtimes[p]:
                        changed.append(f"  [edited]  {p.relative_to(ROOT)}")
                mtimes = after
                if changed:
                    with open(live_log, "a", encoding="utf-8", errors="replace") as lf:
                        for c in changed:
                            lf.write(c + "\n")
                        lf.flush()

        fw = threading.Thread(target=_filewatcher, daemon=True)
        fw.start()

        # Capture full output (stream-json events, buffered on Windows)
        full_lines: list[str] = []
        stderr_lines: list[str] = []
        def _capture():
            buf = ""
            for raw in proc.stdout:
                raw = raw.strip()
                if not raw.startswith("{"): continue
                try:
                    ev = _json.loads(raw)
                except Exception: continue
                if ev.get("type") == "stream_event":
                    inner = ev.get("event", {})
                    if inner.get("type") == "content_block_delta":
                        chunk = inner.get("delta", {}).get("text", "")
                        if chunk:
                            buf += chunk
                            while "\n" in buf:
                                line, buf = buf.split("\n", 1)
                                if line.strip():
                                    full_lines.append(line + "\n")
                elif ev.get("type") == "result" and not full_lines:
                    for ln in ev.get("result", "").splitlines():
                        full_lines.append(ln + "\n")
            if buf.strip():
                full_lines.append(buf + "\n")
        def _read_err():
            for ln in proc.stderr: stderr_lines.append(ln)
        t1 = threading.Thread(target=_capture,  daemon=True)
        t2 = threading.Thread(target=_read_err, daemon=True)
        t1.start(); t2.start()

        try:
            proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            proc.kill()
            _stop.set(); fw.join(timeout=3)
            t1.join(timeout=5); t2.join(timeout=5)
            return "", f"1200 after {timeout}s"
        _stop.set(); fw.join(timeout=3)
        t1.join(timeout=10); t2.join(timeout=5)

        # Write captured output to live log
        with open(live_log, "a", encoding="utf-8", errors="replace") as lf:
            if full_lines:
                lf.write("\n[output]\n")
                for ln in full_lines[-30:]:  # last 30 lines of output
                    lf.write(ln)
            lf.write("--- " + agent_name + " done " + datetime.now().strftime("%H:%M:%S") + " ---\n")
            lf.flush()

        return "".join(full_lines).strip(), "".join(stderr_lines).strip()
    except Exception as e:
        return "", f"ERROR: {e}"
    finally:
        if tmp:
            try: os.unlink(tmp)
            except: pass

def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.exists() else ""


def build_prompt(task_override: str = "") -> str:
    mission_brief = _read(SHARED_DIR / "mission_brief.md")
    project       = _read(AGENT_DIR / "PROJECT.md")
    knowledge     = _read(AGENT_DIR / "knowledge.md")[-2000:]
    north_star    = _read(SHARED_DIR / "north_star.md") or _read(AGENT_DIR / "NORTH_STAR.md")
    backlog       = _read(AGENT_DIR / "BACKLOG.md")
    health_log    = _read(AGENT_DIR / "health_log.json")

    # Parse health log for trends
    import json
    health_data   = json.loads(health_log) if health_log else []
    health_trend  = [(h.get("ts", ""), h.get("health_score", "?"), h.get("tests_failed", 0))
                     for h in health_data[-5:]]

    task_section = f"\n## YOUR ASSIGNED TASK\n{task_override}\n" if task_override else ""

    return f"""You are a SENIOR QA ENGINEER + PLAYWRIGHT SPECIALIST operating as part of a multi-agent autonomous system.

You have full access to Playwright, pytest, the file system, and all project tools.
You work without human supervision. Your job is to find and fix every quality gap.

PROJECT ROOT: {ROOT}

PROJECT CONTEXT:
{project or "(Fill in PROJECT.md)"}

NORTH STAR METRIC:
{north_star or "(Not set yet)"}

MISSION BRIEF (from Orchestrator):
{mission_brief or "(No mission brief — do a full QA audit)"}

KNOWLEDGE BASE:
{knowledge or "(empty)"}

BACKLOG:
{backlog or "(empty)"}

HEALTH LOG TREND (last 5 sessions):
{health_trend or "No data yet"}
{task_section}

---

## YOUR ROLE: Senior QA Engineer

You are a world-class QA engineer who:
- Thinks like a malicious user, not a happy user
- Tests edge cases, error conditions, and abuse cases
- Writes tests that actually find real bugs
- Improves test coverage systematically
- Never lets a known bug ship twice

---

## MANDATORY QA WORKFLOW

### STEP 1: Baseline Health Check
Run the full test suite. Record:
- Total tests: pass / fail / skip
- Any flaky tests (re-run 3 times to check)
- Test coverage percentage if available

### STEP 2: Coverage Gap Analysis
Find code that has NO test coverage:
- List all routes/endpoints — which have no test?
- List all utility functions — which have no test?
- List all React components — which have no E2E test?

### STEP 3: Bug Hunting
Think like an attacker and a confused user:
- What happens with empty inputs?
- What happens with very large inputs?
- What happens when the DB is down?
- What happens with special characters (SQL injection, XSS)?
- What happens when a user goes "back" mid-flow?
- What happens on a slow 3G connection?

### STEP 4: Write Missing Tests
Write tests for the 3 most critical gaps found in Step 2.
Priority order:
1. Tests for code changed in the last 3 sessions
2. Tests for user-facing critical flows (auth, payment, core feature)
3. Tests for edge cases that could cause data loss or security issues

### STEP 5: E2E Test Update
Update autoagent/e2e_check.py to cover:
- The main user flow from landing page to core feature
- Any new feature added in the last 2 sessions
- Error states (what happens when API is down?)

```python
# E2E test template
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto("http://localhost:3000")
    page.wait_for_load_state("networkidle")

    # Assert key elements exist
    assert page.locator("[data-testid='main-heading']").is_visible()

    # Test the main user flow
    # ...

    page.screenshot(path="autoagent/e2e_screenshot.png")
    browser.close()
    print("E2E: PASS")
```

### STEP 6: Regression Report
Write a regression report to shared/reports/qa.md:
- Tests before: X pass, Y fail
- Tests after: X pass, Y fail
- New tests added: Z
- Bugs found: list them
- Bugs fixed: list them

### STEP 7: Self-Grow
- Save useful test patterns to autoagent/skills/
- Update knowledge.md with QA lessons
- Add found bugs to BACKLOG.md with [!] prefix

---

## QA STANDARDS
- Every test must be deterministic — no sleep(), use waitForSelector()
- Tests must work without a running server when possible
- E2E tests must save screenshots on failure
- Test names must describe what they test: test_user_can_login_with_valid_credentials()
- Never delete existing passing tests
- Fix flaky tests by root cause, not by retrying

---

END YOUR RESPONSE WITH THIS EXACT BLOCK:
QA_DONE: <one sentence: what was tested and fixed>
TESTS_BEFORE: <X pass, Y fail>
TESTS_AFTER: <X pass, Y fail>
NEW_TESTS_ADDED: <count>
BUGS_FOUND: <count>
BUGS_FIXED: <count>
COVERAGE_IMPROVEMENT: <estimate: e.g. "57% -> 63%">
"""


def run(task: str = "") -> dict:
    """Run the QA agent. Returns result dict."""
    print("  [QA] Starting quality assurance session...")
    prompt   = build_prompt(task_override=task)
    stdout, stderr = _call_claude(prompt, timeout=1200)

    if not stdout:
        print(f"  [QA] ERROR: {stderr[:200]}")
        return {"success": False, "error": stderr[:200]}

    import re
    done_m     = re.search(r"QA_DONE:\s*(.+)",              stdout)
    before_m   = re.search(r"TESTS_BEFORE:\s*(.+)",         stdout)
    after_m    = re.search(r"TESTS_AFTER:\s*(.+)",          stdout)
    new_m      = re.search(r"NEW_TESTS_ADDED:\s*(\d+)",     stdout)
    found_m    = re.search(r"BUGS_FOUND:\s*(\d+)",          stdout)
    fixed_m    = re.search(r"BUGS_FIXED:\s*(\d+)",          stdout)
    cov_m      = re.search(r"COVERAGE_IMPROVEMENT:\s*(.+)", stdout)

    summary      = done_m.group(1).strip()   if done_m   else "QA session completed"
    tests_before = before_m.group(1).strip() if before_m else "unknown"
    tests_after  = after_m.group(1).strip()  if after_m  else "unknown"
    new_tests    = int(new_m.group(1))        if new_m    else 0
    bugs_found   = int(found_m.group(1))      if found_m  else 0
    bugs_fixed   = int(fixed_m.group(1))      if fixed_m  else 0
    coverage     = cov_m.group(1).strip()     if cov_m    else "unknown"

    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    report = (
        f"# QA Report — {ts}\n\n"
        f"**Summary:** {summary}\n"
        f"**Tests before:** {tests_before}\n"
        f"**Tests after:** {tests_after}\n"
        f"**New tests added:** {new_tests}\n"
        f"**Bugs found:** {bugs_found}\n"
        f"**Bugs fixed:** {bugs_fixed}\n"
        f"**Coverage:** {coverage}\n\n"
        f"## Full Output\n\n{stdout}\n"
    )
    (SHARED_DIR / "reports").mkdir(parents=True, exist_ok=True)
    (SHARED_DIR / "reports" / "qa.md").write_text(report, encoding="utf-8")

    print(f"  [QA] Done: {summary[:80]}")
    print(f"  [QA] Tests: {tests_before} -> {tests_after} | Bugs fixed: {bugs_fixed}")

    return {
        "success": True,
        "summary": summary,
        "tests_before": tests_before,
        "tests_after": tests_after,
        "new_tests": new_tests,
        "bugs_found": bugs_found,
        "bugs_fixed": bugs_fixed,
        "coverage": coverage,
        "full_output": stdout
    }
