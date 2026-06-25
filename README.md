# AutoAgent Agency

Autonomous AI development teams. Bring an idea, get working software.

AutoAgent takes project ideas — even half-baked — and builds them with specialized AI agent teams that run autonomously, improve their own prompts, and show progress through a live dashboard.

## What it does

```bash
autoagent intake "organic seed marketplace"   # Describe your idea
# → Claude interviews you (8 questions)
# → Generates PROJECT.md, NORTH_STAR.md, agent team, TDD backlog

autoagent run my-project --tasks 10           # Let it rip
# → Picks tasks, writes tests FIRST, implements, verifies, commits
# → META sessions improve prompts from failures
# → BRAIN sessions research new techniques

autoagent dashboard                           # Watch it build
# → Live dashboard at localhost:8080
# → Test counts climbing, endpoints going green, sparklines
```

## Install

```bash
git clone https://github.com/Arshiaheravi/autoagent.git
cd autoagent
python3 engine/init_agency.py
export PATH="$HOME/.autoagent:$PATH"  # add to ~/.zshrc to persist
```

Requires: Python 3.11+, [Claude Code CLI](https://claude.ai/code) with a Max subscription.

## Commands

| Command | What it does |
|---|---|
| `autoagent init` | First-time setup (~/.autoagent) |
| `autoagent intake "idea"` | New project from description |
| `autoagent run <project> --once` | Single session |
| `autoagent run <project> --tasks N` | N sessions |
| `autoagent run <project>` | Run forever (1min cooldown) |
| `autoagent run <project> --type meta` | Force session type |
| `autoagent run <project> --test` | Dry run |
| `autoagent list` | All projects + session counts |
| `autoagent status <project>` | Spend + recent activity |
| `autoagent cleanup <project>` | Engineering cleanup crew scan |
| `autoagent agent list <project>` | List agent team |
| `autoagent agent create <project> <name> "desc"` | Create agent from description |
| `autoagent dashboard` | Live dashboard (localhost:8080) |
| `autoagent org [--strict]` | Show departments, agents, skills, and loops |
| `autoagent db sync [project]` | Backfill sessions.json into agency.db for routing |
| `autoagent db audit` | Check DB hygiene and routing-confidence issues |
| `autoagent db dedupe-sessions [--apply]` | Collapse duplicate DB session rows |
| `autoagent register <name> <path>` | Register existing repo |
| `autoagent migrate <v1-dir>` | Import V1 project |

## How it works

**Session types** rotate automatically:
- **WORK** (default) — pick task, write tests first, implement, verify, commit
- **META** (every 5th) — read failure logs, improve prompts and skills
- **BRAIN** (every 10th) — research web for new techniques
- **DEEP** (every 20th) — combined META + BRAIN
- **AUDIT** (every 25th) — security review and risk backlog generation
- **KNOWLEDGE** (every 50th) — compile durable project knowledge

**Agent teams** per project:
- 14 universal agent templates ship by department: Engineering, Product and Design, Growth and Communications, Research and Intelligence
- Domain agents are generated during intake or created with `autoagent agent create`
- Backlog tasks tagged with `[agent: name]` route to the right specialist
- Project-domain skills are hidden from normal prompts unless they are project-local or explicitly enabled in project config
- `autoagent org --strict` audits the department roster and fails on missing templates, duplicate templates, or bad manifest references

**Self-improvement loop:**
1. Work sessions build features with TDD
2. Meta sessions read failures → improve prompts
3. Brain sessions research techniques from the web
4. Skills get sharper → sessions get better → code quality compounds

## Architecture

```
~/.autoagent/
├── engine/              # Core Python (cli, run, registry, intake, orchestrator, dashboard)
├── templates/           # Shared prompts, department manifest, universal agent templates
├── skills/              # Shared skill library with manifest-based scoping
└── projects/            # Per-project isolated state
    └── <project>/
        ├── PROJECT.md, NORTH_STAR.md
        ├── agents/      # Domain-specific agent definitions
        ├── skills/      # Domain-specific skills
        ├── memory/      # Backlog, activity log, knowledge
        └── sessions.json
```

## Currently managing

| Project | Domain | Tests | Sessions |
|---------|--------|-------|----------|
| cultivOS | Agricultural intelligence (Jalisco) | 265+ | 40+ |
| StockCards | Fintech / trading cards | 1558+ | 3+ |
| KitchenIntelligence | Food operations | 77+ | 3+ |
| autoagent | Self-improvement | 148 | 20+ |

## Tests

```bash
cd engine && python3 -m pytest test_*.py -q
# 148 tests across 7 test files
# registry, intake, orchestrator, dashboard, packaging, integration, run
```

## Built by

- **[Arshia Heravi](https://github.com/Arshiaheravi)** — Created AutoAgent V1
- **[Seb San](https://github.com/SebSanGar)** — V2 Agency architecture

## License

MIT
