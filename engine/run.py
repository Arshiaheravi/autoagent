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
import io, json, os, shutil, subprocess, sys, time
from datetime import date, datetime, timedelta
from pathlib import Path

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

from registry import ProjectContext, AGENCY_HOME
from orchestrator import build_agent_boot_prompt, list_agents
from event_emitter import emit as emit_event
from session_helpers import (
    compute_quality_score, get_session_type, build_prompt,
    detect_frontend_changes, capture_screenshot,
    _detect_agent, _extract_test_command, _pre_push_gate,
    _constraint_gate, _sync_templates, parse_session_analytics,
    write_hooks_config, lifetime_cost_summary, weekly_cost_summary,
    log_session_entry,
)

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
    _sync_templates(ctx)

    # Generate Claude Code hooks for quality enforcement
    write_hooks_config(ctx)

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

        # Infrastructure-level session logging — safety net for when agent
        # crashes before reaching STEP 4 (its own sessions.json append)
        log_session_entry(ctx, session_num, session_type, success)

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

    # Session analytics from sessions.json
    analytics = parse_session_analytics(ctx.sessions_file)

    lifetime = lifetime_cost_summary(ctx.budget_file)
    weekly = weekly_cost_summary(ctx.budget_file)

    print(f"\n  ┌─── {ctx.name} ───")
    print(f"  │ Budget today: ${spent:.4f} / ${limit:.2f}")
    print(f"  │ Last 7 days: ${weekly:.4f}  │  Lifetime: ${lifetime:.4f}")
    print(f"  │ Sessions: {analytics['total_sessions']}  │  Tests: {analytics['test_count_latest']} (+{analytics['tests_added']} added)")
    if analytics["avg_quality"]:
        print(f"  │ Avg quality: {analytics['avg_quality']}/100")
    if analytics["type_counts"]:
        breakdown = "  │  ".join(f"{t}: {c}" for t, c in sorted(analytics["type_counts"].items()))
        print(f"  │ Types:  {breakdown}")
    if analytics["recent"]:
        print(f"  │")
        print(f"  │ Recent sessions:")
        for s in analytics["recent"]:
            print(f"  │   #{s['session']} [{s['type']}] {s['summary'][:70]}")
    print(f"  └───")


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
            # If cutoff is in the past, it means tomorrow (e.g. --until 07:00 at 23:00)
            if cutoff <= datetime.now().replace(second=0, microsecond=0) - timedelta(minutes=5):
                cutoff += timedelta(days=1)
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
