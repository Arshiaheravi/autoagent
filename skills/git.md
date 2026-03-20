# Skill: Git

## TWO SEPARATE REPOS — CRITICAL
- Project source code → project repo at `{PROJECT_ROOT}`
- AutoAgent itself → autoagent repo at `{PROJECT_ROOT}/autoagent`
- `autoagent/` is in .gitignore of the project — NEVER `git add autoagent/` from project root

## PROJECT REPO (project code changes)
```bash
git -C "{PROJECT_ROOT}" add <files you changed>
git -C "{PROJECT_ROOT}" commit -m "agent: <what> — <why>"
git -C "{PROJECT_ROOT}" push origin main
```

## AUTOAGENT REPO (agent improvements)
```bash
git -C "{PROJECT_ROOT}/autoagent" add .
git -C "{PROJECT_ROOT}/autoagent" commit -m "meta: <what>"
git -C "{PROJECT_ROOT}/autoagent" push origin main
```

## DECISION RULE
Before every commit ask:
- Changed project source files (src/, frontend/, tests/, etc.)? → project repo
- Changed autoagent/ files? → AutoAgent repo
- Changed both? → TWO commits, one per repo

## COMMIT MESSAGE FORMAT
- Project changes: `agent: add feature X — why it matters`
- AutoAgent changes: `meta: add skill file — what failure it prevents`

## BEFORE COMMITTING
1. Run tests — they must be green
2. `git diff --stat` — confirm you changed what you intended
3. Never force push to main
4. Never commit .env files or API keys
