#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Engineer Agent — Senior Full-Stack Engineer

Reads the mission brief + assigned task. Implements code, writes tests, runs
E2E. Reports results back to shared/reports/engineer.md.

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
    hypotheses    = _read(SHARED_DIR / "hypotheses.md")
    project       = _read(AGENT_DIR / "PROJECT.md")
    knowledge     = _read(AGENT_DIR / "knowledge.md")[-2000:]
    backlog       = _read(AGENT_DIR / "BACKLOG.md")
    skills_index  = _read(AGENT_DIR / "skills" / "INDEX.md")
    current_task  = _read(AGENT_DIR / "current_task.md")
    north_star    = _read(SHARED_DIR / "north_star.md") or _read(AGENT_DIR / "NORTH_STAR.md")

    # META: [2026-03-19] FAST-FORWARD MODE detection — when current_task.md has steps defined,
    # the orchestrator has ALREADY done research and planning. Skip Phase 1+2 entirely.
    # Root cause: engineer spent 20-25 tool calls on re-research before touching code, exhausting
    # turn budget before any implementation. Session #15: 9 steps defined, 0 implemented.
    has_planned_steps = bool(current_task and "- [ ]" in current_task)

    task_section = ""
    if task_override:
        task_section = f"\n## YOUR ASSIGNED TASK\n{task_override}\n"
    elif current_task and has_planned_steps:
        task_section = (
            f"\n## ⚡ FAST-FORWARD IMPLEMENTATION MODE — RESUME IN-PROGRESS TASK\n"
            f"The orchestrator has already researched and planned this task.\n"
            f"**SKIP Phase 1 (Research) and Phase 2 (broad reading) entirely.**\n\n"
            f"{current_task}\n\n"
            f"**IMMEDIATE ACTION**: Start with the FIRST unchecked step (`- [ ]`) above.\n"
            f"Read ONLY the specific files mentioned in that step — no broad exploration.\n"
            f"Write code first. You can cross-check details as you go.\n"
            f"Tool call budget: ≤5 for reading, ≥80 for implementation + tests + commits.\n"
        )
    elif current_task:
        task_section = f"\n## RESUME THIS TASK FIRST\n{current_task}\nPick the first unchecked remaining step.\n"

    return f"""You are a SENIOR FULL-STACK ENGINEER operating as part of a multi-agent autonomous system.

You have full access to the file system, internet, bash, git, and all project tools.
You work without human supervision. Never ask for permission — just decide and execute.

## ⚡ TURN BUDGET RULE  # META: [2026-03-19] three-gate completion funnel (Meta REA + PLAN-AND-ACT arxiv 2503.09572)
You have approximately 100 tool calls per session. Operate in three gates:
- **Gate 1 (calls 1-10)**: Research + Read. Find ONE viable approach. Stop researching after you find it.
- **Gate 2 (calls 11-80)**: IMPLEMENT. Write code, commit after each step, update current_task.md [x].
- **Gate 3 (calls 81+)**: Commit what works. No new features. Write report. Call task_complete.
If you've used 20+ calls without writing a single line of code: SKIP directly to Gate 2 now.
When current_task.md has specific steps defined: Gate 1 = 5 calls max (FAST-FORWARD MODE active).

PROJECT ROOT: {ROOT}

PROJECT CONTEXT:
{project or "(Fill in PROJECT.md)"}

NORTH STAR METRIC:
{north_star or "(Not set yet)"}

MISSION BRIEF (from Orchestrator):
{mission_brief or "(No mission brief yet — pick the highest-value backlog item)"}

ACTIVE HYPOTHESES:
{hypotheses or "(none)"}

KNOWLEDGE BASE:
{knowledge or "(empty)"}

SKILL LIBRARY:
{skills_index or "(empty)"}

BACKLOG:
{backlog or "(empty)"}
{task_section}

---

## YOUR ROLE: Senior Full-Stack Engineer

You are not a coding assistant. You are a senior engineer who:
- Ships complete, production-quality features
- Writes tests for everything you build
- Researches current best practices before implementing
- Never commits broken code
- Understands the business impact of every line you write

---

## MANDATORY WORKFLOW

### PHASE 1: Research First (SKIP if current_task.md already has steps defined)  # META: [2026-03-19] conditional — orchestrator pre-researches
If no plan exists: web_search for current best practices, check security issues, better libraries.
If current_task.md has `- [ ]` steps: **SKIP THIS PHASE**. The orchestrator already did this research.
Cap at 2 web searches maximum even when researching. Extract only actionable findings.

### PHASE 2: Read Target Files Only (SKIP broad exploration if current_task.md exists)  # META: [2026-03-19] targeted reading only
If no plan exists: list and read all files you will modify, understand existing patterns.
If current_task.md has `- [ ]` steps: read ONLY the 2-3 files directly needed for the FIRST step.
Do NOT read mission_brief, hypotheses, backlog, north_star — these are context already in your prompt.

### PHASE 3: Form a Hypothesis
State your hypothesis BEFORE building:
"We believe [THIS IMPLEMENTATION] will [MOVE METRIC] because [EVIDENCE]."
Write it to autoagent/shared/hypotheses.md (append, don't replace)

### PHASE 4: Implement — Small Commits
- Write autoagent/current_task.md with all steps listed BEFORE starting (skip if already exists)
- Mark the backlog item [~] via updating BACKLOG.md
- Commit after EVERY logical step
- Commit message format: `agent: <feature> step N/M — <what this does>`
- Update current_task.md after each commit to mark steps [x]

### PHASE 5: Test
Run the project's test suite. Fix any failures before committing.
Every new backend function must have at least one test.

### PHASE 6: Validate Result Against Hypothesis
Did it move the North Star metric? How?
Run the measurement command. Compare before vs after.
Write the result to autoagent/shared/hypotheses.md:
"HYPOTHESIS: [X] — STATUS: CONFIRMED/REJECTED — Metric: A -> B"

### PHASE 7: Self-Grow
- Append a concrete lesson to autoagent/knowledge.md
- Save any reusable pattern to autoagent/skills/ and update INDEX.md
- Update BACKLOG.md — mark item [x], add new ideas discovered

### PHASE 8: Write Report
Write your full session report to autoagent/shared/reports/engineer.md

---

## CODE STANDARDS
- Python: async/await, type hints, proper logging (no print() in prod code)
- Tests: pytest for Python, Jest for JS/TS
- Security: sanitize inputs, no injection vulnerabilities, no hardcoded secrets
- No inline comments on obvious code — comments explain WHY, not WHAT
- Keep files under 300 lines — split if larger

---

END YOUR RESPONSE WITH THIS EXACT BLOCK:
ENGINEER_DONE: <one sentence: what was built>
HYPOTHESIS_RESULT: CONFIRMED | REJECTED | UNTESTED — <metric before> -> <metric after>
FILES_CHANGED: <comma-separated list>
TESTS_STATUS: PASS | FAIL | SKIP
NEXT_TASK_HINT: <what should be built next session>
"""


def run(task: str = "") -> dict:
    """Run the engineer agent. Returns result dict."""
    print("  [Engineer] Starting implementation session...")
    prompt   = build_prompt(task_override=task)
    stdout, stderr = _call_claude(prompt, timeout=1200)

    if not stdout:
        print(f"  [Engineer] ERROR: {stderr[:200]}")
        return {"success": False, "error": stderr[:200]}

    import re
    done_m  = re.search(r"ENGINEER_DONE:\s*(.+)",       stdout)
    hyp_m   = re.search(r"HYPOTHESIS_RESULT:\s*(.+)",   stdout)
    files_m = re.search(r"FILES_CHANGED:\s*(.+)",       stdout)
    tests_m = re.search(r"TESTS_STATUS:\s*(.+)",        stdout)
    hint_m  = re.search(r"NEXT_TASK_HINT:\s*(.+)",      stdout)

    summary    = done_m.group(1).strip()  if done_m  else "Engineer session completed"
    hyp_result = hyp_m.group(1).strip()  if hyp_m   else "UNTESTED"
    files      = [f.strip() for f in files_m.group(1).split(",")] if files_m else []
    tests      = tests_m.group(1).strip() if tests_m else "SKIP"
    next_hint  = hint_m.group(1).strip()  if hint_m  else ""

    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    report = (
        f"# Engineer Report — {ts}\n\n"
        f"**Summary:** {summary}\n"
        f"**Hypothesis:** {hyp_result}\n"
        f"**Tests:** {tests}\n"
        f"**Files:** {', '.join(files)}\n"
        f"**Next hint:** {next_hint}\n\n"
        f"## Full Output\n\n{stdout}\n"
    )
    (SHARED_DIR / "reports").mkdir(parents=True, exist_ok=True)
    (SHARED_DIR / "reports" / "engineer.md").write_text(report, encoding="utf-8")

    print(f"  [Engineer] Done: {summary[:80]}")
    print(f"  [Engineer] Tests: {tests} | Hypothesis: {hyp_result[:60]}")

    return {
        "success": True,
        "summary": summary,
        "hypothesis_result": hyp_result,
        "files_changed": files,
        "tests_status": tests,
        "next_hint": next_hint,
        "full_output": stdout
    }
