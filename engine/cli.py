#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AutoAgent Agency — CLI Entry Point

Usage:
    autoagent list                              # list all projects
    autoagent run cultivOS --once               # single session
    autoagent run cultivOS --tasks 6            # N sessions
    autoagent run cultivOS --once --type meta   # force session type
    autoagent run cultivOS --test               # dry run
    autoagent status cultivOS                   # show spend + recent activity
    autoagent register cultivOS /path/to/repo   # register existing project
    autoagent migrate /path/to/v1/autoagent     # import V1 project
"""
import sys
import os

# Add engine directory to path so imports work
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from registry import register, get, list_projects, remove, migrate_v1, promote_skill, extract_universal_rules, validate_project, AGENCY_HOME
from runner import run_project, run_continuous, show_status, ask_mode
from session_helpers import filter_sessions
from intake import setup_project, run_intake
from orchestrator import generate_agent_md, list_agents
from dashboard_server import serve as serve_dashboard
from init_agency import init as init_agency
from cli_commands import cmd_run, cmd_agent, cmd_skill, cmd_logs, cmd_validate


def print_usage():
    print("""
  AutoAgent Agency — Autonomous AI Development Teams

  Usage:
    autoagent init                                 First-time setup (~/.autoagent)
    autoagent intake "idea description"            Start a new project from an idea
    autoagent intake --path /repo "description"   Intake with existing repo
    autoagent list                                List all projects
    autoagent run <project> [options]             Run sessions for a project
    autoagent status <project>                    Show spend + recent activity
    autoagent register <name> <path>              Register a project
    autoagent migrate <v1-autoagent-dir> [name]   Import V1 project
    autoagent agent list <project>                 List agents for a project
    autoagent agent create <project> <name> "desc" Create a new agent from description
    autoagent skill promote <project> <skill>     Promote a project skill to shared
    autoagent dashboard                           Open live dashboard (localhost:8080)
    autoagent logs <project> [options]             Show filtered session history
    autoagent validate <project>                  Check project health
    autoagent graph <project>                     Show task dependency graph analysis
    autoagent parallel <project> [--max N]        Run parallel sessions via worktrees
    autoagent usage [project] [today|week|all]     Token usage per project
    autoagent remove <project>                    Unregister a project

  Run options:
    --once              Single session
    --tasks N           Run N sessions
    --type work|meta|brain|deep    Force session type
    --test              Dry run (build prompt, don't execute)
    --continuous        Run sessions indefinitely (Ctrl-C to stop)
    --until HH:MM       Stop at a specific time (e.g. --until 09:00)
    --all               Cycle through ALL registered projects (round-robin)
""")


def cmd_list():
    projects = list_projects()
    if not projects:
        print("\n  No projects registered. Run: autoagent register <name> <path>")
        return
    print(f"\n  {'Name':<20} {'Sessions':<10} {'Path'}")
    print(f"  {'─' * 20} {'─' * 10} {'─' * 40}")
    for p in projects:
        print(f"  {p['name']:<20} {p['sessions']:<10} {p['path']}")
    print()


def cmd_status(args):
    if not args:
        for p in list_projects():
            try:
                ctx = get(p["name"])
                show_status(ctx)
            except Exception:
                pass
        return
    try:
        ctx = get(args[0])
        show_status(ctx)
    except KeyError as e:
        print(f"  Error: {e}")


def cmd_register(args):
    if len(args) < 2:
        print("  Usage: autoagent register <name> <path>")
        return
    name, path = args[0], args[1]
    try:
        ctx = register(name, path)
        print(f"  Registered '{name}' → {ctx.project_home}")
    except Exception as e:
        print(f"  Error: {e}")


def cmd_migrate(args):
    if not args:
        print("  Usage: autoagent migrate <v1-autoagent-dir> [name]")
        return
    v1_dir = args[0]
    name = args[1] if len(args) > 1 else None
    try:
        ctx = migrate_v1(v1_dir, name)
        print(f"  Migration complete: {ctx.name}")
    except Exception as e:
        print(f"  Error: {e}")


def cmd_intake(args):
    description = " ".join(args) if args else ""
    project_path = None
    if "--path" in args:
        idx = args.index("--path")
        if idx + 1 < len(args):
            project_path = args[idx + 1]
            description = " ".join(a for i, a in enumerate(args) if i != idx and i != idx + 1)
    run_intake(description=description, project_path=project_path)


def cmd_remove(args):
    if not args:
        print("  Usage: autoagent remove <project>")
        return
    remove(args[0])
    print(f"  Removed '{args[0]}' from registry (files preserved)")


from cli_red import cmd_red  # noqa: F401, E402


def cmd_flags(args):
    """List or toggle feature flags."""
    if not args: print("  Usage: autoagent flags <project> [flag on|off]"); return
    try:
        ctx = get(args[0])
        from features import list_flags, set_flag, AVAILABLE_FLAGS
        if len(args) == 1:
            for name, on in list_flags(ctx).items(): print(f"  {'ON' if on else 'OFF':>3}  {name}")
        elif len(args) >= 3:
            flag, state = args[1], args[2].lower() in ("on", "true", "1", "yes")
            set_flag(ctx, flag, state); print(f"  {flag} → {'ON' if state else 'OFF'}")
    except KeyError as e: print(f"  Error: {e}")


def cmd_auto(args):
    """Run 1 session per project autonomously (cron-safe)."""
    from self_improve import run_autonomous
    project_names = args if args else None
    result = run_autonomous(project_names)
    import json
    print(json.dumps(result, indent=2))


def cmd_parallel(args):
    """Run parallel sessions using worktree isolation."""
    if not args:
        print("  Usage: autoagent parallel <project> [--max N]")
        return
    project_name = args[0]
    max_parallel = 2
    if "--max" in args:
        idx = args.index("--max")
        if idx + 1 < len(args):
            max_parallel = int(args[idx + 1])
    try:
        ctx = get(project_name)
        from launcher import launch_parallel
        from runner import _next_session_num
        session_num = _next_session_num(ctx)
        results = launch_parallel(ctx, session_num, max_parallel=max_parallel)
        for r in results:
            icon = "OK" if r["success"] else "FAIL"
            print(f"  [{icon}] {r['task']} (agent: {r['agent']})")
    except KeyError as e:
        print(f"  Error: {e}")


def cmd_graph(args):
    """Show task graph analysis for a project."""
    if not args:
        print("  Usage: autoagent graph <project>")
        return
    try:
        ctx = get(args[0])
        from task_graph import TaskGraph
        backlog = ctx.memory_dir / "backlog.md"
        if not backlog.exists():
            print("  No backlog found.")
            return
        graph = TaskGraph.from_backlog(backlog.read_text(encoding="utf-8"))
        s = graph.summary()
        print(f"\n  Task Graph — {ctx.name}")
        print(f"  {'─' * 40}")
        print(f"  Total tasks:      {s['total']}")
        print(f"  Completed:        {s['done']}")
        print(f"  Remaining:        {s['remaining']}")
        print(f"  Ready now:        {s['ready_now']}")
        print(f"  Blocked:          {s['blocked']}")
        print(f"  Parallel batches: {s['parallel_batches']}")
        print(f"  Critical path:    {s['critical_path_length']} steps")
        print(f"  Min sequential:   {s['min_sequential_steps']} batches")

        ready = graph.find_ready()
        if ready:
            print(f"\n  Ready tasks:")
            for t in ready[:5]:
                agent = f" [{t.agent_hint}]" if t.agent_hint else ""
                pri = f" ({t.priority})" if t.priority != "medium" else ""
                print(f"    - {t.name}{agent}{pri}")

        blocked = graph.blocked_tasks()
        if blocked:
            print(f"\n  Blocked tasks:")
            for t, blockers in blocked[:5]:
                print(f"    - {t.name} (waiting on: {', '.join(blockers)})")

        batches = graph.find_parallel_batches()
        if batches:
            print(f"\n  Next parallel batch ({len(batches[0])} tasks):")
            for t in batches[0]:
                agent = f" [{t.agent_hint}]" if t.agent_hint else ""
                print(f"    - {t.name}{agent}")
        print()
    except KeyError as e:
        print(f"  Error: {e}")


def cmd_improve(args):
    """Run self-improvement layers: share, metrics, gate, skills."""
    from self_improve import share_knowledge_across_projects, inject_production_metrics, quality_gate_check, generate_skill_from_knowledge
    if not args or args[0] == "share":
        count = share_knowledge_across_projects()
        print(f"  Shared {count} rules across projects.")
    elif args[0] == "metrics":
        name = args[1] if len(args) > 1 else list_projects()[0]["name"]
        ctx = get(name)
        print(f"  {inject_production_metrics(ctx) or 'No metrics.'}")
    elif args[0] == "gate":
        name = args[1] if len(args) > 1 else list_projects()[0]["name"]
        ctx = get(name)
        import json
        print(json.dumps(quality_gate_check(ctx), indent=2))
    elif args[0] == "skills":
        name = args[1] if len(args) > 1 else list_projects()[0]["name"]
        ctx = get(name)
        skill = generate_skill_from_knowledge(ctx)
        print(f"  Generated: {skill}" if skill else "  No patterns found.")
    else:
        print("  Usage: autoagent improve [share|metrics|gate|skills] [project]")


def cmd_usage(args):
    """Show per-project token usage."""
    from usage import show_usage, show_usage_all
    period = "today"
    project_name = None
    for a in args:
        if a in ("today", "week", "all"):
            period = a
        else:
            project_name = a
    if project_name:
        try:
            ctx = get(project_name)
            show_usage(ctx, period)
        except KeyError as e:
            print(f"  Error: {e}")
    else:
        show_usage_all(period)


def cmd_fallback(args):
    """Show fallback model status and task routing."""
    from model_fallback import get_fallback_status, TASK_ROUTING
    status = get_fallback_status()
    print("\n  Model Fallback — Task-Aware Routing")
    print("  ────────────────────────────────────")
    print("  Primary: Claude Opus (Max plan)")
    print()
    for label, info in status.items():
        icon = "●" if info["state"] == "ready" else "○"
        print(f"  {icon} {label:<18} — {info['strengths']}")
    print()
    print("  Task routing (when Claude is unavailable):")
    for task, chain in TASK_ROUTING.items():
        labels = [f"{m.split('-')[0].upper()}" for m in chain]
        print(f"    {task:<12} → {' → '.join(labels)}")
    print()
    print("  Set keys: GEMINI_API_KEY, OPENAI_API_KEY, DEEPSEEK_API_KEY")
    print()


def main():
    args = sys.argv[1:]

    if not args or args[0] in ("-h", "--help", "help"):
        print_usage(); return
    cmd = args[0]
    rest = args[1:]
    commands = {
        "list": lambda: cmd_list(),
        "run": lambda: cmd_run(rest),
        "status": lambda: cmd_status(rest),
        "register": lambda: cmd_register(rest),
        "migrate": lambda: cmd_migrate(rest),
        "remove": lambda: cmd_remove(rest),
        "intake": lambda: cmd_intake(rest),
        "agent": lambda: cmd_agent(rest),
        "skill": lambda: cmd_skill(rest),
        "logs": lambda: cmd_logs(rest),
        "validate": lambda: cmd_validate(rest),
        "dashboard": lambda: serve_dashboard(),
        "init": lambda: init_agency(AGENCY_HOME),
        "auto": lambda: cmd_auto(rest),
        "improve": lambda: cmd_improve(rest),
        "parallel": lambda: cmd_parallel(rest),
        "graph": lambda: cmd_graph(rest),
        "red": lambda: cmd_red(rest),
        "flags": lambda: cmd_flags(rest),
        "usage": lambda: cmd_usage(rest),
        "fallback": lambda: cmd_fallback(rest),
    }

    if cmd in commands:
        commands[cmd]()
    else:
        print(f"  Unknown command: {cmd}")
        print_usage()

if __name__ == "__main__":
    main()
