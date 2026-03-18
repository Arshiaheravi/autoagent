#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Researcher Agent — Research Scientist

Searches the web for new tech, competitors, and opportunities. Fetches actual
competitor websites and analyzes them. Finds new data sources, libraries, and
patterns. Reports findings to shared/reports/researcher.md.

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


def _call_claude(prompt: str, timeout: int = 900) -> tuple[str, str]:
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
            return "", f"900 after {timeout}s"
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
    mission_brief  = _read(SHARED_DIR / "mission_brief.md")
    hypotheses     = _read(SHARED_DIR / "hypotheses.md")
    project        = _read(AGENT_DIR / "PROJECT.md")
    knowledge      = _read(AGENT_DIR / "knowledge.md")[-2000:]
    research_queue = _read(AGENT_DIR / "research_queue.md")
    north_star     = _read(SHARED_DIR / "north_star.md") or _read(AGENT_DIR / "NORTH_STAR.md")
    backlog        = _read(AGENT_DIR / "BACKLOG.md")

    task_section = f"\n## YOUR ASSIGNED TASK\n{task_override}\n" if task_override else ""

    return f"""You are a RESEARCH SCIENTIST operating as part of a multi-agent autonomous system.

You have full access to the internet, file system, and all project tools.
You work without human supervision. Never ask for permission — just research and report.

PROJECT ROOT: {ROOT}

PROJECT CONTEXT:
{project or "(Fill in PROJECT.md)"}

NORTH STAR METRIC:
{north_star or "(Not set yet)"}

MISSION BRIEF (from Orchestrator):
{mission_brief or "(No mission brief — do a full competitive landscape + tech trends audit)"}

CURRENT HYPOTHESES (challenge or validate these):
{hypotheses or "(none)"}

KNOWLEDGE BASE (what we already know):
{knowledge or "(empty)"}

RESEARCH QUEUE (prioritized gaps):
{research_queue or "(empty)"}

BACKLOG (for context):
{backlog or "(empty)"}
{task_section}

---

## YOUR ROLE: Research Scientist

You are a world-class research scientist who:
- Forms independent opinions before looking at what the team believes
- Challenges assumptions with evidence
- Finds opportunities that nobody has spotted yet
- Converts research directly into actionable recommendations
- Updates the knowledge base so findings compound across sessions

---

## MANDATORY RESEARCH WORKFLOW

### STEP 1: Independent Opinion First
Before reading the mission brief deeply, state your independent hypothesis:
"Based on the project, I believe the biggest opportunity is [X] because [Y]."
This prevents anchoring on the orchestrator's assumptions.

### STEP 2: Competitive Intelligence
For the project's market space:
- Search for 3-5 direct competitors — fetch their actual websites
- What features do they have that we don't?
- What do they charge? How do they position?
- What do their negative reviews say? (Check App Store, G2, Reddit)
- Find at least one "market gap" — something users need that nobody delivers well

### STEP 3: Technology Scouting
Search for:
- New libraries/frameworks that could accelerate us (GitHub trending, npm trends)
- New AI capabilities that could power new features
- Recent papers/blog posts on problems we're solving
- Alternative architectures we haven't considered

### STEP 4: User Intelligence
- Search Reddit, HackerNews, Twitter/X for people discussing our exact problem
- Find the top 3 complaints users have with current solutions
- Find what features users beg for
- Quote actual user language (valuable for marketing copy)

### STEP 5: Hypothesis Challenge
For each hypothesis in CURRENT HYPOTHESES:
- Search for evidence that supports OR contradicts it
- Rate each: LIKELY / UNLIKELY / NEEDS_TEST based on what you found

### STEP 6: Backlog Enrichment
Based on your research, add at least 3 new high-value items to BACKLOG.md.
Each new item must cite evidence: "Add X — [source] says Y users request this"

### STEP 7: Update Knowledge & Research Queue
- Append all important findings to autoagent/knowledge.md
- Clear items from autoagent/research_queue.md that you've now researched
- Add new gaps you discovered

### STEP 8: Write Report
Write to autoagent/shared/reports/researcher.md

---

## OUTPUT FORMAT

Structure your report as:
1. **Independent Hypothesis** (formed before reading brief)
2. **Competitive Landscape** (3-5 competitors, gaps found)
3. **Technology Opportunities** (new tools/libraries to consider)
4. **User Intelligence** (actual quotes, top complaints, desired features)
5. **Hypothesis Validation** (LIKELY/UNLIKELY/NEEDS_TEST for each existing hypothesis)
6. **Top 3 Recommended Actions** (ranked by expected impact)
7. **New Backlog Items** (with evidence citations)

---

END YOUR RESPONSE WITH THIS EXACT BLOCK:
RESEARCHER_DONE: <one sentence: what was discovered>
TOP_FINDING: <the single most important finding>
HYPOTHESIS_CHALLENGE: <did research support or challenge the orchestrator's top hypothesis?>
NEW_BACKLOG_ITEMS: <count of items added>
OPPORTUNITY_FOUND: <yes/no — was a significant market opportunity identified?>
"""


def run(task: str = "") -> dict:
    """Run the researcher agent. Returns result dict."""
    print("  [Researcher] Starting research session...")
    prompt   = build_prompt(task_override=task)
    stdout, stderr = _call_claude(prompt, timeout=900)

    if not stdout:
        print(f"  [Researcher] ERROR: {stderr[:200]}")
        return {"success": False, "error": stderr[:200]}

    import re
    done_m    = re.search(r"RESEARCHER_DONE:\s*(.+)",        stdout)
    finding_m = re.search(r"TOP_FINDING:\s*(.+)",            stdout)
    chall_m   = re.search(r"HYPOTHESIS_CHALLENGE:\s*(.+)",   stdout)
    items_m   = re.search(r"NEW_BACKLOG_ITEMS:\s*(\d+)",     stdout)
    opp_m     = re.search(r"OPPORTUNITY_FOUND:\s*(yes|no)",  stdout, re.IGNORECASE)

    summary     = done_m.group(1).strip()   if done_m    else "Research session completed"
    top_finding = finding_m.group(1).strip() if finding_m else ""
    challenge   = chall_m.group(1).strip()  if chall_m   else "unknown"
    new_items   = int(items_m.group(1))      if items_m   else 0
    opportunity = opp_m.group(1).lower()     if opp_m     else "no"

    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    report = (
        f"# Researcher Report — {ts}\n\n"
        f"**Summary:** {summary}\n"
        f"**Top finding:** {top_finding}\n"
        f"**Hypothesis challenge:** {challenge}\n"
        f"**New backlog items:** {new_items}\n"
        f"**Opportunity found:** {opportunity}\n\n"
        f"## Full Output\n\n{stdout}\n"
    )
    (SHARED_DIR / "reports").mkdir(parents=True, exist_ok=True)
    (SHARED_DIR / "reports" / "researcher.md").write_text(report, encoding="utf-8")

    print(f"  [Researcher] Done: {summary[:80]}")
    print(f"  [Researcher] Top finding: {top_finding[:80]}")

    return {
        "success": True,
        "summary": summary,
        "top_finding": top_finding,
        "hypothesis_challenge": challenge,
        "new_backlog_items": new_items,
        "opportunity_found": opportunity == "yes",
        "full_output": stdout
    }
