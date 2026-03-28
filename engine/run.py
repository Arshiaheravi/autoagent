#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AutoAgent Agency — Multi-Project Autonomous Agent Engine

Usage (via CLI):
    autoagent run cultivOS --once
    autoagent run cultivOS --tasks 5
    autoagent run cultivOS --once --type meta
    autoagent status cultivOS
"""
import io, json, os, re, shutil, subprocess, sys, time, webbrowser
from datetime import date, datetime
from pathlib import Path

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

from registry import ProjectContext, AGENCY_HOME
from orchestrator import build_agent_boot_prompt, parse_agent_hint, list_agents
from event_emitter import emit as emit_event
from constraint_checker import extract_constraints, extract_all_constraints, classify_constraint, check_file_constraints

# V1 launcher.py at repo root shadows engine/launcher.py — use importlib
import importlib.util as _ilu
_launcher_spec = _ilu.spec_from_file_location("launcher_v2", Path(__file__).parent / "launcher.py")
_launcher_mod = _ilu.module_from_spec(_launcher_spec)
_launcher_spec.loader.exec_module(_launcher_mod)
launch_with_retry = _launcher_mod.launch_with_retry


def _find_claude() -> str:
    found = shutil.which("claude")
    if found:
        return found
    if sys.platform == "win32":
        npm_bin = os.path.join(os.environ.get("APPDATA", ""), "npm")
        win_path = os.path.join(npm_bin, "claude.cmd")
        if os.path.exists(win_path):
            return win_path
    return "claude"

CLAUDE = _find_claude()


# ── Budget ─────────────────────────────────────────────────────
def budget_ok(ctx: ProjectContext) -> bool:
    today = str(date.today())
    limit = ctx.config.get("daily_limit_usd", 15.0)
    if not ctx.budget_file.exists():
        return True
    try:
        data = json.loads(ctx.budget_file.read_text())
        return data.get(today, 0.0) < limit
    except Exception:
        return True

def log_cost(ctx: ProjectContext, usd: float):
    today = str(date.today())
    data = {}
    if ctx.budget_file.exists():
        try: data = json.loads(ctx.budget_file.read_text())
        except Exception: pass
    data[today] = round(data.get(today, 0.0) + usd, 4)
    ctx.budget_file.write_text(json.dumps(data, indent=2))


# ── Session type ───────────────────────────────────────────────
def compute_quality_score(
    tasks_completed: int, tests_added: int, tests_broken: int, retries: int
) -> int:
    """Compute a 0-100 quality score for a session.

    Formula:
      task_pts  = 40 if tasks_completed >= 1 else 0
      test_pts  = min(tests_added * 12, 60)          # up to 60 for 5+ tests
      broken_penalty = tests_broken * 20             # -20 per broken test
      retry_penalty  = retries * 5                   # -5 per retry
      score = clamp(task_pts + test_pts - broken_penalty - retry_penalty, 0, 100)
    """
    task_pts = 40 if tasks_completed >= 1 else 0
    test_pts = min(tests_added * 12, 60)
    penalty = tests_broken * 20 + retries * 5
    return max(0, min(100, task_pts + test_pts - penalty))


def get_session_type(session_num: int) -> str:
    if session_num % 20 == 0: return "deep"
    if session_num % 10 == 0: return "brain"
    if session_num % 5  == 0: return "meta"
    return "work"


# ── Build prompt ───────────────────────────────────────────────
def build_prompt(ctx: ProjectContext, session_type: str) -> str:
    def tail(path, chars=1500):
        if not path.exists(): return ""
        return path.read_text(encoding="utf-8", errors="replace")[-chars:]

    base = ctx.prompt_file.read_text(encoding="utf-8") if ctx.prompt_file.exists() else ""
    project = ctx.project_file.read_text(encoding="utf-8") if ctx.project_file.exists() else ""

    skills_list = ", ".join(p.name for p in ctx.all_skills())

    # Quality score summary from sessions.json
    quality_summary = ""
    if ctx.sessions_file.exists():
        try:
            all_sessions = json.loads(ctx.sessions_file.read_text(encoding="utf-8"))
            scored = [s for s in all_sessions if s.get("quality", {}).get("score") is not None]
            if scored:
                last5 = scored[-5:]
                avg = round(sum(s["quality"]["score"] for s in last5) / len(last5))
                quality_summary = f"\n\n## QUALITY SCORES (last {len(last5)} sessions)\nAverage quality score: {avg}/100"
        except Exception:
            pass

    memory = (
        f"\n\n## RECENT SESSIONS\n{tail(ctx.memory_dir / 'activity_log.md', 800)}"
        f"\n\n## BACKLOG\n{tail(ctx.memory_dir / 'backlog.md', 1200)}"
        f"\n\n## KNOWLEDGE\n{tail(ctx.memory_dir / 'knowledge.md', 1500)}"
        f"{quality_summary}"
    )

    # Load project-specific prompt overlay if it exists
    overlay_file = ctx.project_home / "PROMPT_OVERLAY.md"
    overlay = overlay_file.read_text(encoding="utf-8") if overlay_file.exists() else ""

    if session_type == "work":
        skills_note = f"\nAVAILABLE SKILLS: {skills_list}\nRead relevant skill files before starting your task." if skills_list else ""
        return project + "\n\n" + base + "\n\n" + overlay + skills_note + memory

    meta_file = ctx.meta_dir / "PROMPT.md"
    brain_file = ctx.meta_dir / "BRAIN_PROMPT.md"

    if session_type == "meta":
        meta_prompt = meta_file.read_text(encoding="utf-8") if meta_file.exists() else ""
        return meta_prompt + memory

    if session_type in ("brain", "deep"):
        brain_prompt = brain_file.read_text(encoding="utf-8") if brain_file.exists() else ""
        meta_prompt = meta_file.read_text(encoding="utf-8") if meta_file.exists() else ""
        if session_type == "deep":
            return brain_prompt + "\n\n" + meta_prompt + memory
        return brain_prompt + memory

    return base + memory


def _detect_agent(ctx: ProjectContext, session_type: str) -> str | None:
    """Detect which agent should run this session from backlog hints or current_task."""
    if session_type != "work":
        return None  # meta/brain/deep don't use agent scoping

    # Check current_task first — if it has AGENT: X, use that
    ct = ctx.memory_dir / "current_task.md"
    if ct.exists():
        content = ct.read_text(encoding="utf-8")
        import re
        m = re.search(r'AGENT:\s*(\S+)', content)
        if m and m.group(1).lower() not in ("(none)", "none"):
            return m.group(1)

    # Check top backlog task for [agent: X] hint
    bl = ctx.memory_dir / "backlog.md"
    if bl.exists():
        for line in bl.read_text(encoding="utf-8").splitlines():
            hint = parse_agent_hint(line)
            if hint:
                # Verify agent exists
                agent_file = ctx.agents_dir / f"{hint}.md"
                if agent_file.exists():
                    return hint
                break  # first task hint found but agent doesn't exist — skip

    return None


# ── Frontend change detection ─────────────────────────────────
_FRONTEND_EXTENSIONS = {".html", ".js", ".css"}


def detect_frontend_changes(events_file: Path) -> bool:
    """Scan emitted events for tool_use actions targeting .html/.js/.css files.

    Returns True if any frontend file was written or edited during the session.
    """
    if not events_file or not events_file.exists():
        return False
    try:
        content = events_file.read_text(encoding="utf-8").strip()
    except Exception:
        return False
    if not content:
        return False
    for line in content.split("\n"):
        if not line.strip():
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") != "tool_use":
            continue
        action = ev.get("action", "")
        if action not in ("writing", "editing"):
            continue
        target = ev.get("target", "")
        if any(target.endswith(ext) for ext in _FRONTEND_EXTENSIONS):
            return True
    return False


# ── Screenshot capture ────────────────────────────────────────
def capture_screenshot(ctx: 'ProjectContext', session_num: int,
                       url: str | None = None) -> str | None:
    """Capture a screenshot of the project's frontend using playwright.

    Returns the screenshot path relative to project_home, or None if
    playwright is not available or the capture fails.
    """
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return None

    screenshots_dir = ctx.project_home / "screenshots"
    screenshots_dir.mkdir(exist_ok=True)
    filename = f"session_{session_num}.png"
    filepath = screenshots_dir / filename

    # Default to localhost:8080 (dashboard server) if no URL specified
    target_url = url or "http://127.0.0.1:8080"

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto(target_url, timeout=10000)
            page.screenshot(path=str(filepath))
            browser.close()
        return f"screenshots/{filename}"
    except Exception:
        return None


# ── Pre-push test gate ────────────────────────────────────────
def _extract_test_command(ctx: ProjectContext) -> str | None:
    """Parse the test command from PROJECT.md (code block under ### Test Command)."""
    if not ctx.project_file.exists():
        return None
    content = ctx.project_file.read_text(encoding="utf-8")
    m = re.search(r'###\s*Test Command\s*\n```[^\n]*\n(.+?)\n```', content, re.DOTALL)
    if not m:
        return None
    return m.group(1).strip()


def _pre_push_gate(ctx: ProjectContext, session_num: int = 0) -> bool:
    """Run the project's test suite. Return True if all tests pass, False if any fail."""
    test_cmd = _extract_test_command(ctx)
    if not test_cmd:
        return True  # no test command configured — pass by default
    try:
        result = subprocess.run(
            test_cmd, shell=True, cwd=str(ctx.project_root),
            capture_output=True, text=True, timeout=300,
        )
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        return False
    except Exception:
        return True  # gate shouldn't block on unexpected errors


def _constraint_gate(ctx: ProjectContext) -> list[dict]:
    """Extract NEVER/ALWAYS/MUST constraints from project .md files and check
    changed files against file-pattern constraints.

    Returns list of violation dicts (empty = pass).
    """
    # Collect constraints from prompt files
    all_rules = []
    for md_file in [ctx.prompt_file, ctx.project_file]:
        if md_file and md_file.exists():
            all_rules.extend(extract_constraints(md_file))

    # Also scan skills/ and meta/ directories
    skills_dir = ctx.project_home / "skills"
    if skills_dir.exists():
        all_rules.extend(extract_all_constraints(skills_dir))

    if not all_rules:
        return []

    # Classify each rule to find file-pattern constraints
    classified = [classify_constraint(r) for r in all_rules]
    file_rules = [r for r in classified if r.get("type") == "file_pattern"]

    if not file_rules:
        return []

    # Get changed files from git
    try:
        result = subprocess.run(
            ["git", "diff", "--name-only", "HEAD"],
            cwd=str(ctx.project_root), capture_output=True, text=True, timeout=30,
        )
        changed = [f.strip() for f in result.stdout.splitlines() if f.strip()]
    except Exception:
        return []  # can't determine changed files — don't block

    return check_file_constraints(file_rules, changed)


# ── Run one session ────────────────────────────────────────────
def run_session(ctx: ProjectContext, session_type: str, session_num: int) -> bool:
    if not (shutil.which(CLAUDE) or os.path.exists(CLAUDE)):
        print("  [AutoAgent] Claude CLI not found. Install: npm install -g @anthropic-ai/claude-code")
        return False

    prompt = build_prompt(ctx, session_type)

    # Detect agent from backlog hint or current_task
    agent_name = _detect_agent(ctx, session_type)
    agent_label = f" [{agent_name}]" if agent_name else ""
    print(f"\n  [AutoAgent] Session #{session_num} — {session_type.upper()}{agent_label} — {ctx.name} — {datetime.now().strftime('%H:%M')}")

    # Build agent-scoped boot prompt
    boot_prompt = build_agent_boot_prompt(ctx, agent_name, session_type)

    # Ensure PROMPT.md is accessible via symlink
    # Copy shared templates into project_home so the symlink exposes them
    _sync_templates(ctx)

    # Emit session_start event for live dashboard
    ef = ctx.events_file
    emit_event(ef, project=ctx.name, session=session_num, type="session_start",
               session_type=session_type, agent=agent_name)

    proc = None
    mode = ctx.config.get("mode", "cli")
    try:
        proc = subprocess.Popen(
            [CLAUDE, "-p", boot_prompt,
             "--output-format", "stream-json",
             "--verbose",
             "--dangerously-skip-permissions",
             "--max-turns", str(ctx.config.get("session_max_turns", 50))],
            cwd=str(ctx.project_root),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True, encoding="utf-8", errors="replace"
        )
        for raw in proc.stdout:
            raw = raw.strip()
            if not raw: continue
            try:
                ev = json.loads(raw)
                t = ev.get("type", "")
                if t == "assistant":
                    for block in ev.get("message", {}).get("content", []):
                        if block.get("type") == "text" and block.get("text", "").strip():
                            print(block["text"].strip(), flush=True)
                        elif block.get("type") == "tool_use":
                            inp = block.get("input", {})
                            name = block.get("name", "")
                            if name == "Read":
                                action, target = "reading", inp.get("file_path", "")
                                print(f"  → reading {target}", flush=True)
                            elif name == "Write":
                                action, target = "writing", inp.get("file_path", "")
                                print(f"  → writing {target}", flush=True)
                            elif name == "Bash":
                                action, target = "running", str(inp.get("command", ""))[:80]
                                print(f"  → running: {target}", flush=True)
                            elif name == "Edit":
                                action, target = "editing", inp.get("file_path", "")
                                print(f"  → editing {target}", flush=True)
                            else:
                                action, target = name.lower(), ""
                                print(f"  → {name}", flush=True)
                            emit_event(ef, project=ctx.name, session=session_num,
                                       type="tool_use", tool=name, action=action, target=target)
                elif t == "result":
                    if mode == "api":
                        cost = ev.get("cost_usd") or ev.get("total_cost_usd") or 0.0
                        if isinstance(cost, (int, float)) and cost > 0:
                            log_cost(ctx, cost)
                            print(f"\n  [Session complete] API cost: ${cost:.4f}", flush=True)
                        else:
                            print(f"\n  [Session complete]", flush=True)
                    else:
                        print(f"\n  [Session complete]", flush=True)
            except Exception:
                if raw and not raw.startswith("{"):
                    print(raw, flush=True)
        proc.wait()
        success = proc.returncode == 0

        # Pre-push gate: verify tests are green after the session
        if success and session_type == "work":
            gate_ok = _pre_push_gate(ctx, session_num)
            if not gate_ok:
                print(f"  [AutoAgent] PRE-PUSH GATE FAILED — tests are red after session #{session_num}. Code NOT pushed.")
                # Log to knowledge.md
                knowledge_file = ctx.memory_dir / "knowledge.md"
                entry = (
                    f"\nRULE: [PRE-PUSH GATE] Session #{session_num} — "
                    f"BLOCKED: tests failed. Code was NOT pushed.\n"
                )
                if knowledge_file.exists():
                    knowledge_file.write_text(
                        knowledge_file.read_text(encoding="utf-8") + entry,
                        encoding="utf-8",
                    )
                else:
                    knowledge_file.write_text(entry, encoding="utf-8")
                success = False

            # Constraint gate: check NEVER/ALWAYS/MUST rule violations
            if success:
                violations = _constraint_gate(ctx)
                if violations:
                    print(f"  [AutoAgent] CONSTRAINT GATE — {len(violations)} violation(s):")
                    for v in violations:
                        print(f"    ✗ {v['file']} violates: {v['rule']['rule']}")
                    knowledge_file = ctx.memory_dir / "knowledge.md"
                    entry = (
                        f"\nRULE: [CONSTRAINT GATE] Session #{session_num} — "
                        f"BLOCKED: {len(violations)} constraint violation(s).\n"
                    )
                    if knowledge_file.exists():
                        knowledge_file.write_text(
                            knowledge_file.read_text(encoding="utf-8") + entry,
                            encoding="utf-8",
                        )
                    else:
                        knowledge_file.write_text(entry, encoding="utf-8")
                    success = False

        emit_event(ef, project=ctx.name, session=session_num, type="session_end",
                   success=success)
        return success
    except KeyboardInterrupt:
        print("\n  [AutoAgent] Stopping session... (task steps saved in current_task.md — will resume next run)")
        if proc:
            proc.terminate()
            try: proc.wait(timeout=5)
            except: proc.kill()
        raise


def _sync_templates(ctx: ProjectContext):
    """Copy shared templates into project_home so the .autoagent symlink exposes them.
    Project-specific files always take precedence (are not overwritten)."""
    templates = ctx.agency_home / "templates"

    # PROMPT.md → project_home/PROMPT.md (only if no project-specific override)
    for fname in ["PROMPT.md"]:
        src = templates / fname
        dst = ctx.project_home / fname
        if src.exists() and not dst.exists():
            import shutil as _sh
            _sh.copy2(src, dst)

    # meta/ directory
    meta_src = templates / "meta"
    meta_dst = ctx.project_home / "meta"
    if meta_src.exists():
        meta_dst.mkdir(exist_ok=True)
        for f in meta_src.glob("*.md"):
            dst = meta_dst / f.name
            if not dst.exists():
                import shutil as _sh
                _sh.copy2(f, dst)

    # Merge skills: shared → project_home/skills/ (don't overwrite domain skills)
    shared_skills = ctx.agency_home / "skills"
    project_skills = ctx.project_home / "skills"
    project_skills.mkdir(exist_ok=True)
    if shared_skills.exists():
        for f in shared_skills.glob("*.md"):
            dst = project_skills / f.name
            if not dst.exists():
                import shutil as _sh
                _sh.copy2(f, dst)


# ── Dashboard ──────────────────────────────────────────────────
def generate_dashboard(ctx: ProjectContext):
    template_file = ctx.agency_home / "templates" / "dashboard.template.html"
    if not ctx.sessions_file.exists() or not template_file.exists():
        # Try V1 template location
        template_file = Path(__file__).parent.parent / "dashboard.template.html"
        if not template_file.exists():
            return
    try:
        sessions_data = ctx.sessions_file.read_text(encoding="utf-8")
        template = template_file.read_text(encoding="utf-8")
        ctx.dashboard_file.write_text(
            template.replace("__SESSIONS_DATA__", sessions_data), encoding="utf-8"
        )
        print(f"  [AutoAgent] Dashboard updated → {ctx.dashboard_file}")
    except Exception as e:
        print(f"  [AutoAgent] Dashboard update failed: {e}")


# ── Status ─────────────────────────────────────────────────────
def show_status(ctx: ProjectContext):
    today = str(date.today())
    spent = 0.0
    if ctx.budget_file.exists():
        try: spent = json.loads(ctx.budget_file.read_text()).get(today, 0.0)
        except Exception: pass
    limit = ctx.config.get("daily_limit_usd", 15.0)
    log = ctx.memory_dir / "activity_log.md"
    print(f"\n  [{ctx.name}] Today's spend: ${spent:.4f} / ${limit}")
    if log.exists():
        lines = log.read_text(encoding="utf-8").splitlines()
        print("  Recent activity:")
        for l in lines[-10:]:
            print("   ", l)


# ── Mode selection ─────────────────────────────────────────────
def ask_mode() -> str:
    print("\n  ┌─────────────────────────────────────┐")
    print("  │       AutoAgent Agency — Mode        │")
    print("  ├─────────────────────────────────────┤")
    print("  │  1  CLI  (free, recommended)        │")
    print("  │  2  API  (paid, debug-friendly)     │")
    print("  └─────────────────────────────────────┘")
    while True:
        try:
            choice = input("  Choose [1/2]: ").strip()
        except (EOFError, KeyboardInterrupt):
            return "cli"
        if choice == "1": return "cli"
        if choice == "2": return "api"
        print("  Please enter 1 or 2.")


# ── Continuous runner (multi-project round-robin) ─────────────
def run_continuous(contexts: list[ProjectContext], cooldown: int = 60,
                   until: str | None = None, forced_type: str | None = None):
    """Run sessions in a round-robin loop across multiple projects.

    Args:
        contexts: List of ProjectContexts to cycle through.
        cooldown: Seconds to sleep between sessions (default 60).
        until: Stop time in "HH:MM" format (e.g. "09:00"). None = run forever.
        forced_type: Force a session type for all sessions.
    """
    if not contexts:
        print("  [AutoAgent] No projects to run.")
        return

    def _past_cutoff() -> bool:
        if not until:
            return False
        try:
            hh, mm = until.split(":")
            cutoff = datetime.now().replace(hour=int(hh), minute=int(mm), second=0, microsecond=0)
            return datetime.now() >= cutoff
        except Exception:
            return False

    # Load counters for each project
    counters = {}
    for ctx in contexts:
        n = 1
        if ctx.counter_file.exists():
            try: n = json.loads(ctx.counter_file.read_text()).get("count", 1)
            except Exception: pass
        counters[ctx.name] = n

    idx = 0
    try:
        while True:
            if _past_cutoff():
                print(f"\n  [AutoAgent] Reached --until {until}. Stopping.")
                break

            ctx = contexts[idx % len(contexts)]
            session_num = counters[ctx.name]

            if not budget_ok(ctx):
                print(f"  [AutoAgent] Budget hit for {ctx.name}, skipping.")
                idx += 1
                continue

            stype = forced_type if forced_type else get_session_type(session_num)
            launch_with_retry(ctx, stype, session_num, run_fn=run_session)
            generate_dashboard(ctx)

            counters[ctx.name] = session_num + 1
            ctx.counter_file.write_text(json.dumps({"count": session_num + 1}))

            idx += 1
            time.sleep(cooldown)
    except KeyboardInterrupt:
        print(f"\n  [AutoAgent] Continuous runner stopped.")


# ── Main loop (for one project) ───────────────────────────────
def run_project(ctx: ProjectContext, tasks_limit=None, forced_type=None, test_mode=False):
    """Run the session loop for a single project."""

    if test_mode:
        print(f"\n  [AutoAgent] DRY RUN for {ctx.name}...")
        prompt = build_prompt(ctx, "work")
        print(f"  Prompt length : {len(prompt)} chars (~{len(prompt) // 4} tokens)")
        print(f"  Session type  : WORK")
        print(f"  Skills found  : {', '.join(p.name for p in ctx.all_skills())}")
        mem_files = list(ctx.memory_dir.glob("*.md"))
        print(f"  Memory files  : {', '.join(p.name for p in mem_files)}")
        print(f"  Claude CLI    : {'FOUND at ' + CLAUDE if shutil.which(CLAUDE) or os.path.exists(CLAUDE) else 'NOT FOUND'}")
        print(f"  Project root  : {ctx.project_root}")
        print(f"\n  Everything looks good. Run without --test to start.\n")
        return

    # Load session counter
    session_num = 1
    if ctx.counter_file.exists():
        try: session_num = json.loads(ctx.counter_file.read_text()).get("count", 1)
        except Exception: pass

    work_done = 0

    while True:
        if tasks_limit and work_done >= tasks_limit:
            print(f"\n  [AutoAgent] Done. {work_done} sessions completed for {ctx.name}.")
            break

        if not budget_ok(ctx):
            print(f"\n  [AutoAgent] Daily budget hit for {ctx.name}. Sleeping 1hr...")
            time.sleep(3600)
            continue

        stype = forced_type if forced_type else get_session_type(session_num)
        success = launch_with_retry(ctx, stype, session_num, run_fn=run_session)

        if stype == "work" and success:
            work_done += 1

        generate_dashboard(ctx)

        # Save counter
        ctx.counter_file.write_text(json.dumps({"count": session_num + 1}))
        session_num += 1

        if tasks_limit and work_done >= tasks_limit:
            print(f"\n  [AutoAgent] Done. {work_done} sessions completed for {ctx.name}.")
            break

        try:
            if tasks_limit:
                pass  # back-to-back
            else:
                print(f"\n  [AutoAgent] Sleeping 1min until next session...")
                time.sleep(60)
        except KeyboardInterrupt:
            print(f"\n  [AutoAgent] Stopped.")
            break
