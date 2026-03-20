# Agent Backlog — Open Tasks Only

Completed tasks are moved to `autoagent/memory/done.md` — never accumulate [x] items here.

---

## HIGH PRIORITY — Core / Revenue

- **Seed Track Record with real historical data** — Seb action: hit `POST /api/admin/signals/seed` with 20–30 real PLAY signals from IBKR/TFSA statements (ticker, entry price, entry date, pattern type, confidence score). Activates the trust loop.

---

## LOW PRIORITY — Polish & Signal Quality

- **Score weight retuning** — rebalance scoring weights based on outcome data (quarterly task, needs seeded Track Record first).

---

## AGENT SELF-GROWTH

- **Agent architecture review** — read run.py fully, find one improvement to the agent loop itself.

- **Download and integrate `everything-claude-code` repo — pick what's useful, skip the rest** — Fetch and review `https://github.com/affaan-m/everything-claude-code` (a production-grade Claude Code harness with 26 agents, 108+ skills, 57+ commands, hooks, and rules). Do NOT blindly copy everything — read each section and only pull in what directly improves how the autoagent works on StockCards. Specific things to extract and integrate:

  **Hooks** — high value, extract immediately:
  - `hooks.json` pattern: PreToolUse / PostToolUse / Stop hooks for session lifecycle
  - `session-start.js` + `session-end.js` scripts: load/save context between sessions
  - `pre-compact.js` + `suggest-compact.js`: context compaction management
  - `evaluate-session.js`: post-session quality scoring
  - `autonomous-loops` → extract any loop-control patterns useful for the session runner

  **Skills to extract** (save relevant ones to `autoagent/skills/`):
  - `security-review` → merge into `autoagent/skills/audit.md` (security checklist)
  - `tdd-workflow` → merge into `autoagent/skills/testing.md`
  - `api-design` → merge into `autoagent/skills/coding.md`
  - `backend-patterns` → merge into `autoagent/skills/coding.md`
  - `verification-loop` → extract the retry/exit-condition logic into `autoagent/PROMPT.md`
  - `search-first` → extract research-before-coding discipline into `autoagent/skills/research.md`
  - `plankton-code-quality` → extract code quality rules into `autoagent/skills/audit.md`

  Fetch raw files directly from GitHub: `https://raw.githubusercontent.com/affaan-m/everything-claude-code/main/skills/[skill-name]/SKILL.md`. No cloning needed.
