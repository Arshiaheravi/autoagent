# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Token Efficiency — caveman + claude-mem

Two plugins are installed globally and active on every Claude Code session:

### caveman (output compression)
Respond terse. Drop articles, filler, pleasantries, hedging. Fragments OK. Technical terms exact. Code blocks unchanged. Pattern: `[thing] [action] [reason]. [next step].`
- **Active by default** — plugin auto-activates, ~75% output token savings
- Disable with "stop caveman" or "normal mode" if needed

### claude-mem (persistent memory)
Observations from tool-use captured automatically by claude-mem worker (port 37777), stored in `~/.claude-mem/claude-mem.db`. Avoids redundant file re-reads across sessions.
- Provider: `openrouter` with `openrouter/free` model (zero cost)
- Worker must run: `env -u ANTHROPIC_API_KEY npx claude-mem start`
- **Critical:** worker must start with `env -u ANTHROPIC_API_KEY` to prevent bad-key inheritance

---

## What This Is

AutoAgent is a self-managing autonomous AI agent framework. It runs on a schedule (default: every 2 hours), picks tasks from a backlog, builds/tests/ships code, and improves its own prompts over time. No human interaction needed during sessions.

## Running the Agent

```bash
py -X utf8 autoagent/launcher.py                # Run forever (2hr intervals)
py -X utf8 autoagent/launcher.py --once          # Single session
py -X utf8 autoagent/launcher.py --tasks 5       # N sessions then stop
py -X utf8 autoagent/launcher.py --status         # Show today's spend
py -X utf8 autoagent/launcher.py --test           # Dry run (build prompt, don't execute)
py -X utf8 autoagent/launcher.py --once --type meta   # Force META session
py -X utf8 autoagent/launcher.py --once --type brain  # Force BRAIN session
```

## Architecture

**Entry points:**
- `launcher.py` — Self-healing wrapper. Catches crashes in run.py and auto-asks Claude to fix them (up to 5 retries). You never manually fix run.py bugs.
- `run.py` — Main orchestrator (~340 lines). Loads config, determines session type, assembles the boot prompt, spawns Claude CLI as a subprocess, streams JSON events, tracks cost, generates dashboard.

**Session types** (determined by `session_num % 20`):
- **WORK** (4 out of 5) — Engineer builds features, tests, commits
- **META** (1 out of 5) — Reads last 5 sessions' failures, edits PROMPT.md/skills to prevent recurrence
- **BRAIN** (1 out of 10) — Researches web for new techniques, downloads and implements improvements
- **DEEP** (1 out of 20) — Combined BRAIN + META

**Session flow:** run.py builds a bootstrap prompt → spawns `claude -p <prompt>` → Claude reads PROMPT.md, PROJECT.md, memory files, and relevant skill files → picks a task → codes/tests/commits → logs results to memory/.

**Instruction files:**
- `PROMPT.md` — Master rules for WORK sessions (task selection, verification gates, commit rules)
- `meta/PROMPT.md` — Meta-agent rules (failure pattern diagnosis, prompt improvement)
- `meta/BRAIN_PROMPT.md` — Brain agent rules (web research, technique adoption)

**Memory system** (gitignored, agent-managed at runtime):
- `memory/backlog.md` — Prioritized task queue
- `memory/current_task.md` — In-progress work with step checklist
- `memory/activity_log.md` — Session-by-session history
- `memory/knowledge.md` — Rules learned from experience
- `memory/done.md` — Completed tasks log
- `memory/north_star.md` — Goal metric + measurement command

**Skill library** (`skills/`, 27 .md files):
- `INDEX.md` routes task types to the right skill file
- `agent-patterns.md` catalogs failure modes (Kitchen Sink, Infinite Exploration, Symptom Suppression, etc.) with prevention rules
- Domain skills: coding, testing, debugging, security, performance, playwright, xlsx, pdf, canvas-design, claude_api, etc.

**User configuration** (filled in per-project):
- `PROJECT.md` — What to build, tech stack, test command, git config, hard rules
- `NORTH_STAR.md` — The ONE metric the agent optimizes for
- `config.json` (optional) — Model choice, budget, interval, git tokens. Defaults work without it.

## Session Persistence (Memory Agent)

On **every conversation start**, check `memory/active_session.md`:
- If it has unfinished tasks (unchecked `- [ ]` items), **resume from where it left off**. Greet the user with a summary of what's pending.
- If all tasks are done or the file is empty/idle, start fresh.

When the user gives you a task list:
1. Write it to `memory/active_session.md` with status, context, and timestamps
2. Update it as you complete tasks (check boxes, add key decisions)
3. When all tasks are done, reset the file to idle state

The file is auto-committed and pushed to GitHub via a PostToolUse hook (`scripts/save_session.sh`), so it survives terminal crashes and machine restarts.

## Key Design Decisions

- The agent picks tasks by North Star impact — pure refactors/cleanup with no metric impact get skipped.
- Mandatory verification gates before every commit: self-critique, audit checklist, all tests pass, Playwright check (if UI changed), explicit READY TO COMMIT: YES/NO gate.
- `memory/knowledge.md` accumulates session-over-session learnings in ACCOMPLISHED/FAILED/RULE format. The agent reads this every session to avoid repeating mistakes.
- The meta-agent rewrites prompts and skills based on observed failures — the framework literally teaches itself.
- `sessions.json` stores per-session metadata (cost, test results, frontend status) for the HTML dashboard.
