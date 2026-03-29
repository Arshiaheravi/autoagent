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


def cmd_run(args):
    if not args:
        print("  Error: specify a project name. Run: autoagent list")
        return

    rest = list(args)

    # Parse options that don't need a project name yet
    continuous = "--continuous" in rest
    run_all = "--all" in rest
    until_time = None
    forced_type = None
    test_mode = "--test" in rest
    tasks_limit = None

    if "--until" in rest:
        idx = rest.index("--until")
        if idx + 1 < len(rest):
            until_time = rest[idx + 1]
    if "--once" in rest:
        tasks_limit = 1
    if "--tasks" in rest:
        idx = rest.index("--tasks")
        if idx + 1 < len(rest):
            tasks_limit = int(rest[idx + 1])
    if "--type" in rest:
        idx = rest.index("--type")
        if idx + 1 < len(rest):
            forced_type = rest[idx + 1]
            if forced_type not in ("work", "meta", "brain", "deep"):
                print(f"  Error: unknown session type '{forced_type}'")
                return

    # Continuous + --all mode: round-robin across all registered projects
    if continuous and run_all:
        projects = list_projects()
        if not projects:
            print("  Error: no projects registered. Run: autoagent register <name> <path>")
            return
        contexts = []
        for p in projects:
            try:
                ctx = get(p["name"])
                ctx.ensure_symlink()
                contexts.append(ctx)
            except KeyError:
                pass
        if not contexts:
            print("  Error: no valid projects found.")
            return
        run_continuous(contexts, until=until_time, forced_type=forced_type)
        return

    # Need a project name for all other modes
    project_name = args[0]
    rest_args = args[1:]

    try:
        ctx = get(project_name)
    except KeyError as e:
        print(f"  Error: {e}")
        return

    # Continuous mode for a single project
    if continuous:
        if not test_mode:
            try:
                ctx.config["mode"] = ask_mode()
            except (EOFError, KeyboardInterrupt):
                ctx.config["mode"] = "cli"
        ctx.ensure_symlink()
        run_continuous([ctx], until=until_time, forced_type=forced_type)
        return

    # Ask mode if not test
    if not test_mode:
        try:
            ctx.config["mode"] = ask_mode()
        except (EOFError, KeyboardInterrupt):
            ctx.config["mode"] = "cli"
        print(f"\n  [AutoAgent] Mode: {ctx.config['mode'].upper()}")

    ctx.ensure_symlink()
    run_project(ctx, tasks_limit=tasks_limit, forced_type=forced_type, test_mode=test_mode)


def cmd_status(args):
    if not args:
        # Show all projects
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
            # Remove --path and its value from description
            description = " ".join(a for i, a in enumerate(args) if i != idx and i != idx + 1)
    run_intake(description=description, project_path=project_path)


def cmd_agent(args):
    if not args or args[0] == "list":
        # List agents for a project
        project_name = args[1] if len(args) > 1 else None
        if not project_name:
            print("  Usage: autoagent agent list <project>")
            return
        try:
            ctx = get(project_name)
            agents = list_agents(ctx)
            if not agents:
                print(f"\n  No agents defined for {project_name}.")
                return
            print(f"\n  Agents for {project_name}:")
            print(f"  {'Name':<25} {'Description'}")
            print(f"  {'─' * 25} {'─' * 50}")
            for a in agents:
                print(f"  {a['name']:<25} {a['description'][:50]}")
            print()
        except KeyError as e:
            print(f"  Error: {e}")

    elif args[0] == "create":
        # autoagent agent create <project> <name> "description"
        if len(args) < 4:
            print("  Usage: autoagent agent create <project> <agent-name> \"description\"")
            return
        project_name, agent_name, description = args[1], args[2], " ".join(args[3:])
        try:
            ctx = get(project_name)
            content = generate_agent_md(agent_name, description, project_name)
            agent_file = ctx.agents_dir / f"{agent_name}.md"
            agent_file.write_text(content, encoding="utf-8")
            print(f"  Created agent '{agent_name}' for {project_name}")
            print(f"    → {agent_file}")
            print(f"  Edit the file to refine the agent's expertise and protocols.")
        except KeyError as e:
            print(f"  Error: {e}")
    else:
        print("  Usage: autoagent agent <list|create> ...")


def cmd_skill(args):
    if not args:
        print("  Usage: autoagent skill promote <project> <skill>")
        return
    if args[0] == "promote":
        if len(args) < 3:
            print("  Usage: autoagent skill promote <project> <skill>")
            return
        project_name, skill_name = args[1], args[2]
        try:
            promote_skill(project_name, skill_name)
            print(f"  Promoted '{skill_name}' from {project_name} → shared skills")
        except (KeyError, FileNotFoundError) as e:
            print(f"  Error: {e}")
    else:
        print(f"  Unknown skill subcommand: {args[0]}")
        print("  Usage: autoagent skill promote <project> <skill>")


def cmd_validate(args):
    if not args:
        print("  Usage: autoagent validate <project>")
        return
    try:
        ctx = get(args[0])
    except KeyError as e:
        print(f"  Error: {e}")
        return
    warnings = validate_project(ctx)
    if not warnings:
        print(f"\n  {ctx.name}: All checks passed ✓")
    else:
        print(f"\n  {ctx.name}: {len(warnings)} warning(s)")
        for w in warnings:
            print(f"    ⚠ {w}")
    print()


def cmd_logs(args):
    if not args:
        print("  Usage: autoagent logs <project> [--type work|meta|brain] [--last N] [--search \"term\"]")
        return

    project_name = args[0]
    rest = args[1:]

    try:
        ctx = get(project_name)
    except KeyError as e:
        print(f"  Error: {e}")
        return

    session_type = None
    last_n = None
    search = None

    if "--type" in rest:
        idx = rest.index("--type")
        if idx + 1 < len(rest):
            session_type = rest[idx + 1]
    if "--last" in rest:
        idx = rest.index("--last")
        if idx + 1 < len(rest):
            last_n = int(rest[idx + 1])
    if "--search" in rest:
        idx = rest.index("--search")
        if idx + 1 < len(rest):
            search = rest[idx + 1]

    sessions = filter_sessions(
        ctx.sessions_file,
        session_type=session_type,
        last_n=last_n,
        search=search,
    )

    if not sessions:
        print(f"\n  No sessions found for {project_name} with those filters.")
        return

    print(f"\n  Session logs for {project_name} ({len(sessions)} results):\n")
    for s in sessions:
        sid = s.get("session", "?")
        stype = s.get("type", "?")
        date = s.get("date", "")
        summary = s.get("summary", "")
        print(f"  #{sid:<4} [{stype:<5}] {date}  {summary}")
    print()


def cmd_remove(args):
    if not args:
        print("  Usage: autoagent remove <project>")
        return
    remove(args[0])
    print(f"  Removed '{args[0]}' from registry (files preserved)")


def main():
    args = sys.argv[1:]

    if not args or args[0] in ("-h", "--help", "help"):
        print_usage()
        return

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
    }

    if cmd in commands:
        commands[cmd]()
    else:
        print(f"  Unknown command: {cmd}")
        print_usage()


if __name__ == "__main__":
    main()
