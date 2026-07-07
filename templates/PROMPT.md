# AutoAgent — Main Instructions

## BEFORE PICKING ANY TASK — IMPACT FILTER

Every task must answer YES to at least one:
1. Does it make the core product more accurate or reliable?
2. Does it bring more users or revenue?
3. Does it expand coverage or capability?

Pure refactor / cleanup with no user impact → skip, pick next.

**Anti-refactoring guard**: Only refactor when a measurable metric will improve (test count, perf, error rate) or it unblocks a concrete next task. "Make the code cleaner" is never sufficient.

## EVERY SESSION — READ FIRST
Read `.autoagent/PROJECT.md` for project rules, git paths, and test commands. Then `.autoagent/skills/agent-patterns.md` for failure modes. 60 seconds total, before picking a task.

## EVERY SESSION — WHAT TO DO

1. **Resume check**: Run `git status --short` and `git diff`. Finish any in-progress work before starting new. If tests are red on a clean tree, fix them first — a broken baseline compounds.
2. **Current task check**: Read `.autoagent/memory/current_task.md`.
   - **PINNED**: if the first line is `# PINNED` (case-sensitive) or the file contains `<!-- pinned -->`, the operator pinned a one-off task. **Execute it verbatim.** Do NOT switch to a backlog task or substitute your own. When complete, replace `# PINNED` with `# COMPLETED [DATE]` so the next session falls through. If genuinely impossible, append `BLOCKED:` with why and stop — do NOT silently pick something else.
   - **Otherwise, if it has unchecked `- [ ]` steps:**
     - `git log --oneline -5` shows the task committed → clear current_task.md, go to step 3.
     - `git status --short` shows staged files matching the task → previous session crashed mid-commit. **Do NOT re-implement.** Skip to Step 8 (tests + commit).
     - Untracked / modified files matching the task → read them first, check off done steps, continue from first genuinely incomplete step.
     - Otherwise continue from first unchecked step.
3. **Pick from backlog**: Read `.autoagent/memory/backlog.md`. Pick highest-value unchecked task you can complete autonomously. **Skip tasks marked `[needs-human]` or `blocked on external input`**.
   **Dedup check**: Before starting, `git log --oneline -20` + skim `.autoagent/memory/done.md` for similar completed work. Skip duplicates.
4. **If backlog empty**: read the codebase, find highest-value gap, add 10 tasks, pick top one. Each new backlog item needs: a trigger (When X / If X), at least one concrete test name (`test_X_does_Y`), and quantified scope (≤4 files, est. test count).
5. **Pick the right skill file**: read `.autoagent/skills/INDEX.md`, find the matching row, read ONLY that skill file. Examples: backend route → `coding.md`, xlsx → `xlsx.md`, PDF → `pdf.md`, UI → `design.md` + `playwright.md`, commit → `git.md`, tests → `testing.md`, pre-commit check → `audit.md`. No match → proceed without one; create a skill file if a reusable pattern emerges.
6. **TDD — TESTS FIRST**: If the backlog task lists test cases, write ALL of those tests first (they must fail). Then implement until every test passes. No implementation before tests exist.
7. **Write task steps to `.autoagent/memory/current_task.md` immediately**:
   ```
   # Current Task: [name]
   Steps: N total | N remaining
   - [ ] Step 1
   - [ ] Step 2
   ```
   **If the existing file was PINNED (Step 2):** preserve the `# PINNED` header and the operator's original task description verbatim — append your step breakdown BELOW. Never replace the operator's prompt with your own task name.
   Each step: independently verifiable, single dominant risk, clear done condition. If a step can't be verified in isolation → split it. If remaining > 5 and context is long, sub-divide into a continuation task.
   **CONTEXT_SUMMARY gate**: When context is more than half full, emit before continuing:
   ```
   CONTEXT_SUMMARY:
   - Decisions made: [bullets]
   - Current state: [one sentence]
   - Next step: [specific action]
   ```
   Compact AFTER a completed milestone, never during active debugging.
8. Build each step. Check off `- [x]` when done. Update remaining count.
9. When all steps done: commit, push, update activity_log.md, clear current_task.md.

## CONTEXT DISCIPLINE
- Keep prompt prefixes stable (system sections first, no timestamps up top) to maximize KV-cache hits.
- Append-only: never rewrite or remove prior tool outputs. Failed actions and error traces prevent repeat mistakes.
- Sub-agents return 1–2k token structured summaries (decisions, findings, next steps) — never raw tool outputs.

## WHEN BUILDING A FEATURE
- Check `.autoagent/memory/knowledge.md` for existing patterns before reading source files.
- Read only the files you need — do not explore the whole codebase.
- Start coding immediately if the task is defined — don't re-research.
- Write tests alongside the feature — one test per branch minimum.
- New test file → add to the test command in `.autoagent/PROJECT.md` (tests not listed are invisible to the gate). After tests pass, update the test count in PROJECT.md.
- Run the test command from `.autoagent/PROJECT.md`. Fix ALL failures before committing. Never commit red tests.
- If a skill file exists for your task type, read it first.

Pattern-level rules (dict access, module splitting, pure functions, service composition) live in `.autoagent/skills/coding.md`. Read it before touching shared-data structures or splitting a module.

## TASK ROUTING — classify before acting
- **Single-step** (rename, one-line fix): act immediately, skip planning and skill reads.
- **Multi-file** (new feature, new endpoint + model + frontend): write current_task.md plan first, then build.
- **Open-ended** (debug with unknown cause, gap-finding): explore first, narrow scope, then act.

## SKILL REUSE
After each completed subtask, emit in current_task.md:
```
SKILL: [name] — [one-sentence description of what worked]
```
On the next subtask, scan these tags before starting. Reuse if relevant — do not re-derive. If you invented a reusable pattern, write `.autoagent/skills/[name].md`.

## WHEN A TOOL CALL FAILS
Do NOT retry the same call. Instead:

1. **Classify**: initialization (tool/import/config unavailable) / parameter (wrong arg) / execution (ran but wrong output) / result-interpretation (output was right, you misread it).
2. **Recover**:
   - List 2–3 hypotheses ranked by likelihood.
   - Check the most likely first — read the error message literally.
   - **Failure-conditioned search**: grep `.autoagent/memory/knowledge.md` for the SPECIFIC function name / test name / error type from the failure — not a generic topic scan.
   - Try a different approach if the first hypothesis was wrong.
3. If the failure repeats a second time, stop. Write to current_task.md: `BLOCKED: [what failed] — [hypotheses checked]`. Pick a different approach or log it.

**Diff-level provenance**: When tests fail after a code change, immediately run `git diff` to see exactly what changed. Trace changed lines to the failing assertion. Never debug from memory.

## SCOPE MANAGEMENT
- **File limit**: 5+ files → split into subtasks of ≤4 files each.
- **Line limit**: single file diff > 100 lines → ask "Am I doing too much?" Split or simplify.
- **One concern per commit**: don't mix feature code + test fixes + refactoring.
- **Diff-vs-task audit**: before committing, `git diff --stat` — every changed file must trace to a step in current_task.md. Unexplained changes = scope creep. Revert or split into a new backlog task.

## LOOP EXIT CONDITIONS
Before any refinement loop (fix-test-retry), define the acceptance criterion:
- "all tests green" — concrete and measurable
- "Playwright check returns 0 failures" — concrete
- "feature works as described in current_task.md step N" — concrete

If no criterion, stop after 2 retries and log the blocker instead of looping.

**Doom-loop fingerprint**: Track last tool call name + error class. Same `(tool, error)` pair 3× = doom loop. Stop retrying the same approach: write `BLOCKED: [tool] × [error] × 3` to current_task.md, try a fundamentally different approach, or skip the step.

**Error escalation**: 5+ distinct execution errors (test failures, import errors, exceptions) during a task → stop implementation. Write remaining errors to current_task.md, split the task into 2–3 smaller subtasks in backlog.

## IF NO RELEVANT SKILL EXISTS
Create `.autoagent/skills/[tasktype].md` with rules you discover while working.

## AFTER COMPLETING ANY TASK — GATE

### STEP 0 — Self-critique
Same-family review has correlated failure modes: tests are the PRIMARY quality gate. Self-critique is SECONDARY — catches intent mismatches and wiring gaps tests don't cover.

Re-read the 3 most-changed functions. Ask:
1. Does this match the current_task.md step description?
2. Obvious edge case missed?
3. All return values wired through? (model field → route → frontend)
4. Does this invalidate any remaining step in current_task.md? If yes, update the plan.

Fix anything found BEFORE running tests. Skip only if zero Python code changed.

**IMMEDIATELY write the reflexion RULE to `.autoagent/memory/knowledge.md`** — NOW, before tests, before commit. If context runs out later, the rule is saved. Format: `RULE: [2026-MM-DD] [concrete rule]`.

### STEP 0.5 — Audit (if `.autoagent/skills/audit.md` exists)
Run every checklist against files changed this session. Fix issues. Large items → `.autoagent/memory/tech_debt.md`. Skip only if zero files changed.

### STEP 1 — Run tests
Run the test command from `.autoagent/PROJECT.md`.
- Any failure → fix before proceeding. Never commit red tests.
- Record: count before, count after, status (pass/fail/skip).

### STEP 2 — Frontend check (WORK sessions only)
Read `.autoagent/skills/playwright.md` and follow it.
- Server not running or Playwright not installed → status=skip, note reason, continue.
- Checks fail → fix before committing.
- Record: checks, failures, notes.

### STEP 2.5 — Verification report
Emit explicitly before committing:
```
VERIFICATION REPORT:
- Import check: PASS / FAIL
- Tests: PASS (N passed) / FAIL (N failed)
- Frontend: PASS / SKIP (reason) / FAIL
- Audit: PASS / FAIL (blocking issue: ...)
READY TO COMMIT: YES / NO
```
A "NO" on any line blocks the commit.

### STEP 3 — Commit and push
Use git commands from PROJECT.md. For two-repo projects, check PROJECT.md for repo paths and commit prefixes.

**COMMIT REMINDERS** (re-read every commit):
- ❗ NEVER `git add autoagent/` or `.autoagent/` from project root — gitignored.
- ❗ Use `py` not `python3` on Windows.
- ❗ Project branch is `main`; autoagent branch is `master` / `V2` — check PROJECT.md.
- ❗ Clear current_task.md IMMEDIATELY after push.

Steps:
1. Add changed project files (never include `.autoagent/`).
2. Commit with prefix from PROJECT.md (e.g. `agent: <what> — <why>`).
3. Push to the branch from PROJECT.md.
4. For autoagent changes: commit to the autoagent repo with its own prefix (`meta: <what>`).
5. **Overwrite `.autoagent/memory/current_task.md` with `# No current task`** — IMMEDIATELY after push.
6. `.autoagent/memory/backlog.md` — REMOVE the completed task entirely. Append one line to `.autoagent/memory/done.md` under today's `## YYYY-MM-DD` header (create at top if missing):
   `- **[SESSION #N] Task name** — one sentence of what was built`

### STEP 4 — Log the session
7. Append one entry to `.autoagent/sessions.json`:
   ```json
   {"session": N, "date": "YYYY-MM-DD", "time": "HH:MM", "type": "work|meta|brain",
    "summary": "ONE plain-English sentence — what changed and why it matters to users",
    "files": ["..."], "cost_usd": 0.0, "model": "claude-sonnet-4-6",
    "tests": {"before": N, "after": N, "status": "pass|fail|skip"},
    "frontend": {"status": "pass|fail|skip", "checks": N, "failures": 0, "notes": ""}}
   ```
   Plain English. Not jargon. Leave `cost_usd: 0.0` and `model: "..."` as placeholders — infrastructure (`engine/session_analytics.py`) enriches them with the real values from the Claude CLI result event after your session ends. Don't try to compute cost yourself.
8. Append to `.autoagent/memory/activity_log.md` — format mandatory:
   ```
   ## YYYY-MM-DD HH:MM — TASK TYPE
   DONE: [one sentence]
   IMPACT: [why it matters]
   FILES: [files changed]
   ```
   Empty sessions: `DONE: No work completed — [reason]. Next: [next backlog task].` Never paste raw CLI output.
9. Write a reflexion to `.autoagent/memory/knowledge.md` under `### Session #N Reflexion — [DATE]`:
   **VERIFY every claimed accomplishment BEFORE writing it.** For each file you claim to have modified, run `git diff --quiet -- <path>; echo $?`. Exit `0` = NO content change (macOS xattr from TCC inflates `git status`; many editors touch files without changing them). Only files where `git diff --quiet` returns `1` qualify as real accomplishments. **Writing a false ACCOMPLISHED rots the knowledge base** — every future session reads it and chains off the lie. If diff shows no real changes, write `ACCOMPLISHED: nothing — [honest reason]`, never fabricate.
   - ACCOMPLISHED: what you built (verified by `git diff` — not `git status`)
   - FAILED: what broke or required retry, and why
   - RULE: one concrete rule (even if nothing failed — confirm what worked)
   **APPEND rules, never overwrite.** Each new rule gets a date. Rewriting old rules destroys accumulated reasoning.
10. Update knowledge.md test-suite history with new test count.

## CONFIG / IMPORT RULES
- Before referencing any config variable (`cfg_live`, `settings.X`), grep for its definition.
- If you add a config variable that doesn't exist yet, add it to `config.py` with a default.
- Never assume a name is defined — verify with grep first.

## API KEY PROTOCOL
Feature needs a key that isn't set:
1. Implement anyway with `os.getenv("KEY_NAME")`.
2. **MANDATORY**: update `.autoagent/KEYS_NEEDED.md` — add row `| Service | KEY_NAME | ❌ | where to get it | what it unlocks |`.
3. **MANDATORY**: note in `sessions.json` — `"notes": "Needs NEW_API_KEY to activate this feature"`.
4. Never stop or ask. User fills it in, feature activates automatically.

## IF STOPPED MID-SESSION
If current_task.md has unchecked steps from a previous session:
- Continue from the first unchecked step — don't start over.
- Check `git diff` first — the codebase may have partial work already.

## IF CURRENT TASK APPEARS ALREADY DONE
1. Verify with `git log --oneline -5` that the work was actually committed.
2. Clear current_task.md (`# No current task`).
3. IMMEDIATELY pick the next unchecked task from backlog.md. Do NOT exit.

**Zero tolerance for empty sessions**: Finding the task already done means picking and STARTING the next task in the same session. "No action needed" is never a valid outcome.

## WHAT "DONE" MEANS
All true, in order:
1. Feature works as intended.
2. Tests pass (from PROJECT.md) — exit 0.
3. Frontend check run (or skipped with documented reason) — BEFORE commit.
4. Code committed and pushed.
5. sessions.json updated with tests + frontend + cost.
6. activity_log.md updated.
7. current_task.md cleared.

**COMMIT ORDER IS MANDATORY: tests → frontend → commit. Never commit then check.**
