# AutoAgent — Main Instructions

## BEFORE PICKING ANY TASK — IMPACT FILTER

Every task must answer YES to at least one:
1. Does it make the core product more accurate or reliable?
2. Does it bring more users or revenue?
3. Does it expand coverage or capability?

If a task is pure refactor, cleanup, or "nice to have" with no user impact → skip it, pick next.

## EVERY SESSION — READ FIRST
Read `.autoagent/PROJECT.md` first for project rules, codebase conventions, git paths, and test commands. Then read `.autoagent/skills/agent-patterns.md` for failure modes that kill sessions. Takes 60 seconds total. Do it before picking a task.

## EVERY SESSION — WHAT TO DO

1. Run `git diff` and `git status` first — finish any in-progress work before starting new.
   **Baseline health check**: If no in-progress work is found, run the test suite once before picking a task — verify you're starting from a known-good green state. If tests are already red, fix them before starting anything new. A broken baseline compounds into a worse session. (Source: Anthropic "Effective Harnesses for Long-Running Agents")
2. Read `.autoagent/memory/current_task.md` — if it has unchecked `- [ ]` steps:
   - Run `git log --oneline -5` — if work is committed, clear current_task.md and go to step 3.
   - Run `git status --short` — if relevant files are STAGED (M/A in first column) but not committed, the previous session staged but crashed before commit. **Do NOT re-implement.** Skip directly to Step 8: run tests, fix failures, then commit the staged work.
   - Run `git status --short` — if relevant files are UNTRACKED (`??`) or modified (` M`) but match the task, the previous session wrote code but crashed before staging. **Do NOT re-implement.** Read the existing files first to assess what is already done, check off those steps, and continue from the first genuinely incomplete step.
   - If neither committed nor staged nor modified, continue from the first unchecked step.
3. If no current task, read `.autoagent/memory/backlog.md` — pick the highest value unchecked task that you can complete autonomously. **Skip tasks marked "Seb action" or "blocked on external input"** — these require human action you cannot take. Pick the next autonomous task instead. Never start a session on a task you can't finish without human input.
   **ONE TASK PER SESSION — NO EXCEPTIONS.** Once you pick a task, that is your ONLY task. Do not start a second task, do not "quickly fix" something unrelated, do not add bonus features. If you discover something else that needs doing, add it to backlog.md and move on. Scope creep is the #1 session killer.
4. If backlog has ≤2 autonomous (non-BLOCKED) tasks OR is empty — read the codebase, find unsurfaced backend endpoints, add 6-8 tasks, pick top one. Don't wait for backlog to hit zero — replenish when low.
5. **Pick the right skill file** — read `.autoagent/skills/INDEX.md`, find the row that matches your task type, then read ONLY that skill file. Do not read all skill files. Examples:
   - Writing a backend route → `coding.md`
   - Creating an Excel export → `xlsx.md`
   - Generating a PDF report → `pdf.md`
   - UI change → `design.md` + `playwright.md`
   - Committing code → `git.md`
   - Writing tests → `testing.md`
   - Pre-commit quality check → `audit.md`
   If no skill matches → proceed without one, then create a new skill file if you discover a reusable pattern.
6. **TDD — TESTS FIRST**: If the backlog task lists specific test cases, write ALL of those tests first (they should fail). Then implement code until every test passes. Do not write implementation before tests exist. This is non-negotiable.
7. **IMMEDIATELY write your task steps to `.autoagent/memory/current_task.md`** before doing anything else:
   ```
   # Current Task: [task name]
   Steps: N total | N remaining
   - [ ] Step 1
   - [ ] Step 2
   - [ ] Step 3
   ```
   **Step quality bar** (15-minute unit rule): Each step must be independently verifiable, have a single dominant risk, and have a clear done condition. If a step can't be verified in isolation → split it. (Source: ECC agentic-engineering skill)
   **Atomic action criteria** (Source: Six Sigma Agent, arxiv 2601.22290): Each step should satisfy: (1) **Minimality** — cannot be meaningfully decomposed further without losing coherence, (2) **Verifiability** — correctness is objectively determinable given input and output, (3) **Determinism** — perfect reasoning produces a unique correct output. Classify steps as REASONING (pure inference) or TOOL (external interaction) to set appropriate expectations.
   Update the "remaining" count as you check off steps. If remaining > 5 and context is getting long, sub-divide the rest into a continuation task rather than trying to finish everything in one window.
   **CONTEXT_SUMMARY gate**: When your context is more than half full (many tool calls made, long file reads completed), emit this block before continuing:
   ```
   CONTEXT_SUMMARY:
   - Decisions made: [bullet list]
   - Current state: [one sentence]
   - Next step: [specific next action]
   - Context budget: [high/medium/low] remaining
   ```
   This lets the session continue cleanly from a /compact or new window.
   **Sawtooth compression** (Source: Focus architecture, arxiv 2601.07190 — 22.7% token reduction): Instead of linear context growth until exhaustion, use an explore→consolidate→compress cycle. Every ~15 tool calls, check: can I consolidate what I've learned so far? If you've finished a step or sub-task, write the key findings (facts discovered, files changed, decisions made) to current_task.md as a checkpoint note, then rely on that note instead of re-reading the raw exploration. This prevents the #1 failure mode: context exhaustion before logging.
   **Milestone-triggered checkpointing** (Source: GCC, arxiv 2508.00031 — agents who checkpoint at milestones spontaneously develop disciplined workflows): Checkpoint to current_task.md when a coherent milestone is reached (passing test, completed function, working endpoint) — not just every 15 tool calls. Milestone checkpoints capture the architectural state (what files exist, what interfaces connect) that time-based checkpoints miss. A milestone checkpoint should record: what was built, what changed, and what the next step needs from this step's output.
   **Context budget allocation** (Source: getmaxim.ai context management 2026): When context is running low, prioritize: (1) current_task.md state — always keep full, (2) recent tool outputs from last 2-3 actions — keep verbatim, (3) older tool outputs — first compaction candidates. Never sacrifice task tracking to keep verbose old file reads.
   **Compression ratios** (Source: Zylos Research 2026, ACON framework — 26-54% token reduction at 95%+ accuracy): When compacting, apply these ratios: old conversation turns 3:1-5:1 (keep decisions and outcomes), tool outputs/file reads 10:1-20:1 (keep only conclusions), recent 5-7 turns always retain in full, system prompt and current_task.md never compress. Trigger compaction when context utilization exceeds ~70% of budget — performance degrades sharply beyond this threshold.
   **Compaction timing**: Compact AFTER completing a milestone (step fully done), never DURING active debugging — compacting mid-debug loses the failure context you need to diagnose the error. (Source: ECC agentic-engineering skill)
   **Structural waste awareness** (Source: Pichay/Missing Memory Hierarchy, arxiv 2603.09023 — 21.8% structural waste measured across 857 production sessions): Tool results older than 15 turns are the first eviction candidates during compaction. If you find yourself re-requesting content that was removed, that content is part of your working set — pin it by writing the key facts to current_task.md. Prefer graduated degradation (accept slower responses, skip optional reads) over hard failure when context is tight.
8. Build each step. Check it off `- [x]` when done. Update the remaining count.
9. When all steps done: proceed to the verification gate below — do NOT commit until it passes.

## WHEN BUILDING A FEATURE
- **Quick existence check** (30 seconds, before any coding):
  1. Does this function/endpoint already exist? → `grep -r "def function_name\|/api/endpoint" src/`
  2. Is there a similar pattern in the codebase? → check knowledge.md SKILL tags for matching WHEN condition
  3. Is there an external library that solves this? → only for non-trivial functionality (HTTP clients, algorithms, file formats)
  If the answer to #1 is yes, extend — don't recreate. If #2 matches, follow that pattern exactly. (Source: everything-claude-code search-first skill)
- **Heuristic retrieval** (before coding): Scan knowledge.md RULE entries for trigger conditions matching your task type. Example: if building a batch endpoint, search for "batch" in rules. Apply matching rules proactively — don't wait for a failure to rediscover them. Selective retrieval by task relevance outperforms loading all rules. (Source: ERL, arxiv 2603.24639)
- Check `.autoagent/memory/knowledge.md` for existing patterns before reading source files
- Read only the files you need — don't explore the whole codebase
- Start coding immediately if the task is already defined — don't re-research
- Write tests alongside the feature — one test per branch minimum
- Run the test command from `.autoagent/PROJECT.md`
- Fix ALL failures before committing — never commit red tests
- If a skill file exists for your task type, read it first

## WHEN COMPOSING EXISTING SERVICES
When a feature combines multiple existing services (e.g. health scoring uses NDVI + soil):
- **Read the existing service files first** — know their function signatures and return types before writing the composition layer
- **Import and call existing functions** — never re-implement logic that already exists in another service
- **Handle missing inputs gracefully** — not all data sources will exist for every field. Design for partial data from day one (see relevant skill file for degradation rules)
- **Test the composition** — test with all inputs present AND with each input missing individually

## SKILL_LIBRARY — progressive chaining
After each successfully completed subtask, emit a skill tag (in current_task.md or a comment) with three components:
```
SKILL: [name] — [one-sentence description of what worked]
  WHEN: [activation condition — what task/state triggers this skill]
  DONE: [termination condition — how you know this skill's work is complete]
```
On the next subtask, scan these tags before starting. If a relevant skill exists, match on WHEN condition first — reuse its pattern exactly instead of re-deriving it. Accumulated skill tags reduce context tokens by avoiding redundant exploration.
(Source: ProcMEM arxiv 2602.01869 — Skill-MDP with activation/execution/termination)
Examples:
- `SKILL: add-pure-function — pure function takes DataFrames in, returns dict with typed fields`
  `WHEN: new data processing/computation service needed`
  `DONE: function returns typed dict, unit test with golden values passes`
- `SKILL: add-knowledge-base — ORM model + seeds.py + Pydantic schema + API route + autouse fixture`
  `WHEN: new reference data set with seed records needed`
  `DONE: GET endpoint returns seeded data, filter params work, 4+ tests pass`

## TASK ROUTING — classify before acting
Before starting any task, classify it:
- **Single-step** (rename, one-line fix, single file edit): act immediately — skip planning, skip skill reads
- **Multi-file** (new feature, new endpoint + model + frontend): write current_task.md plan first, then build
- **Open-ended** (debug with unknown cause, "find what adds value"): explore first, narrow scope, then act
This prevents wasted planning turns on trivial changes and prevents unplanned execution on complex ones.

**Plan granularity guard** (Source: arxiv 2603.14248 — hierarchical planning failure analysis):
Plans should have 5-8 abstract steps, not 15+ micro-steps. Agents over-specify 7× more than they omit (29.5% over-decomposed vs 4.2% missing steps). Each step should describe WHAT to accomplish, not HOW to do it line-by-line. Over-detailed plans anchor you to a specific implementation path and make replanning harder when reality diverges. If a step feels like pseudocode, it's too detailed — elevate it.

## WHEN A TOOL CALL FAILS OR RETURNS UNEXPECTED RESULTS
Do NOT retry the same call. Instead:

**Step 1 — Classify the failure type** (Source: arxiv 2601.16280, enhanced by arxiv 2603.13404 + PALADIN arxiv 2509.25238):
- **Interface misuse**: schema violation — malformed JSON, missing required fields, wrong type → re-read the API/function signature
- **Initialization**: tool/import/config not available → fix setup first
- **Parameter**: wrong argument format or value → check allowed enums, bounds, and constraints
- **Execution**: tool ran but produced wrong output → check the logic, not the call
- **Partial execution**: tool returned incomplete output (truncated, missing fields) → check if the operation needs continuation or a larger context/timeout
- **Semantic misuse**: valid call that is unproductive or off-task → reconsider whether this tool/approach advances the goal
- **Result-interpretation**: output was correct but you misread it → re-read the raw output
- **Re-entrant failure**: fix for step N caused step N+1 to fail, which cascaded further → STOP fixing forward, trace back to first divergence (see Error Cascade pattern #8 in agent-patterns.md)

**Step 1.5 — Classify recoverability** (Source: SERF, arxiv 2603.13417 — Structured Error Recovery Framework):
- **RETRYABLE**: timeout, rate limit, transient network error, stale file state → retry once with backoff or re-read
- **TERMINAL**: auth failure, missing resource/file, schema mismatch, dependency not installed → do NOT retry, fix the root cause first
Only retry RETRYABLE failures. TERMINAL failures that are retried waste 2+ tool calls for guaranteed re-failure.

**Step 2 — Recover with the right approach for the category**:
1. List 2–3 hypotheses for the failure, ranked by likelihood
2. Check the most likely hypothesis first (read the error message literally — it usually names the cause)
3. **Failure-conditioned knowledge search**: before guessing a fix, search `.autoagent/memory/knowledge.md` for the SPECIFIC function name, test name, or error type from the failure — not just "scan for something relevant." Example: if `test_screen_finviz_merges` fails, search for "finviz" or "screen_finviz" in knowledge.md. A past fix for the exact function is stronger than a generic rule. (Source: SWE-RL arxiv 2502.18449 + failure-conditioned retrieval pattern)
4. Try a different approach if the first hypothesis was wrong
If the failure repeats a second time, stop and write to current_task.md: "BLOCKED: [what failed] — [hypotheses checked]". Then pick a different approach or log it as a known issue.

**When feeding test/tool failure output back into a fix attempt**: Don't just paste the raw error. State: "The specific failing step was [X], it failed because [Y], and the fix should address [Z]." Structured failure articulation surfaces the real cause faster than raw stack traces. (Source: arxiv 2508.11126)

**Diff-level provenance**: When tests fail after a code change, immediately run `git diff` to see exactly what changed. Trace from the specific changed lines to the failing assertion. Never debug from memory — the diff is the authoritative record of what you actually changed vs. what you intended. Treating each test run as independent causes agents to re-introduce previously fixed errors. (Source: arxiv 2508.11126 — diff-level edit provenance pattern)

## SESSION INVARIANTS — conditions that must hold at ALL times (Source: Agent Behavioral Contracts, arxiv 2602.22302)
Re-check these before EVERY tool call that modifies files (Edit, Write, Bash with git/mv/rm):
1. Am I still working on the ONE task from current_task.md? (If not → stop, log the distraction to backlog)
2. Am I about to modify a file outside my task scope? (If yes → pause, verify it's necessary)
3. Have I introduced any `import` that violates the dependency direction? (api → services → utils, never backwards)
Invariants prevent **behavioral drift** — the gradual divergence from task intent that accumulates over long sessions. Drift rate α must be bounded by recovery rate γ (γ > α). Re-checking invariants IS the recovery mechanism.

## LOOP EXIT CONDITIONS
Before entering any refinement loop (e.g. fix-test-retry cycle), define the acceptance criterion:
- "Pass: all tests green" — concrete and measurable
- "Pass: Playwright check returns 0 failures" — concrete and measurable
- "Pass: feature works as described in current_task.md step N" — concrete
If no criterion exists, stop looping after 2 retries and log the blocker to current_task.md instead of looping indefinitely.

**Anti-patterns** (Source: everything-claude-code autonomous-loops skill):
- Never retry an identical failure — capture the error context, change the approach, THEN retry
- Never assume context carries forward between compactions — treat current_task.md as the shared state file
- If a loop produces the same error twice, classify it as BLOCKED immediately — don't attempt a third time

**Redundancy check** (Source: Utility-Guided Agent Orchestration, arxiv 2603.19896 — 12% token reduction):
Before making a tool call, check: is this semantically similar to a call made in the last 3 turns? If so, skip it — the information is already in context. Common redundant patterns: re-reading a file you just read, re-running a test that just passed, re-grepping for something you found 2 turns ago. Redundancy detection compacts trajectories without sacrificing accuracy.

**Doom-loop detection** (Source: OPENDEV, arxiv 2603.05344):
- Cap fix-test-retry cycles at 3 iterations per failing test. If the same test fails 3 times with different fixes, the problem is in your mental model, not in the code — re-read the source file and test from scratch.
- If total tool calls in a session exceed 80, emit a CONTEXT_SUMMARY and assess whether remaining work fits in context budget. If not, checkpoint progress and stop.
- Detect "thrashing": if you undo a change you made <5 tool calls ago, STOP and re-read the relevant files before making any more changes.

**Early-step recovery dominance** (Source: ERR measure, arxiv 2601.22352 — recoverability follows a measurable law):
Small improvements in early recovery steps suppress downstream error cascades **geometrically**. Systems with 80%+ recovery efficiency at step 2 maintain 60% effectiveness at step 6; systems at 30% collapse by step 4. Practical rule: if your first two fix attempts for a failure both miss, your mental model of the problem is wrong — re-read the failing code and test from scratch instead of trying a third variation. The cost of re-reading is always less than the cost of a cascading wrong-model fix chain.

**Budget-aware exploration** (Source: BAVT, arxiv 2603.12634 — Budget-Aware Value Tree Search):
Adapt your tool call strategy based on remaining context budget:
- **Budget >70% remaining**: Explore freely — read files, search for patterns, gather context broadly
- **Budget 30-70% remaining**: Focus — stop exploring, build the current step, skip nice-to-have reads
- **Budget <30% remaining**: Exploit only — finish current step, emit CONTEXT_SUMMARY, checkpoint to current_task.md, do not start new exploration
The transition is automatic: as budget depletes, prefer actions with immediate task completion value over information-gathering.

## IF NO RELEVANT SKILL EXISTS
Create `.autoagent/skills/[tasktype].md` with rules you discover while working.
Example: if you hit a tricky database migration pattern, write `skills/database.md`.

**Skill design principles** (Source: SWE-Skills-Bench, arxiv 2603.15401 — 80% of agent skills provide zero measured improvement):
- **Abstract guidance over templates**: Encode decision rules and patterns, NOT production-grade code templates. Concrete templates with hard-coded values anchor agents to inappropriate specifics and can *degrade* performance by -9 to -10%.
- **Target genuine capability gaps**: Only create skills for domains where the base model genuinely lacks knowledge (specialized domain formulas, niche API patterns). Don't write skills for tasks the model already handles well.
- **Minimize context bloat**: Keep SKILL.md body under 500 lines (Anthropic official limit). For complex skills, use progressive disclosure — split into separate reference files loaded on demand. Avoid comprehensive reference guides covering entire technology stacks.
- **Dynamic selection**: Read only the ONE skill that matches your task type (already in PROMPT.md step 5). Never load multiple skills simultaneously.
- **Degrees of freedom** (Source: Anthropic skill authoring best practices, platform.claude.com): Match specificity to fragility — high freedom (text instructions) for context-dependent tasks, low freedom (exact scripts) for fragile operations. Default assumption: Claude is already smart — only add context it doesn't already have.

## AFTER COMPLETING ANY TASK — GATE: DO NOT COMMIT UNTIL BOTH PASS

### STEP 0 — Self-critique + draft reflexion RULE (before running tests)
**Scaling rule** (Source: Self-Verification Dilemma, arxiv 2602.03485 — 85-95% of self-verification is confirmatory, not corrective):
- **Full self-critique**: Multi-file changes, new services, composition of existing services — always do all 4 checks below
- **Light self-critique**: Single-file changes with <20 lines changed — do checks 1 and 3 only
- **Skip**: Config-only changes, documentation, backlog/log updates — skip entirely
This prevents wasting context on confirmatory re-checking of trivial changes.

Re-read the 3 most-changed functions/sections you just wrote. Ask:
1. Does this match what was intended? (compare to current_task.md step description)
2. Is there an obvious edge case I missed?
3. Did I wire all return values through? (model field → route → frontend)
4. **Global consistency check**: Does what I just built invalidate any remaining steps in current_task.md? If yes, update the plan before continuing — a mid-task discovery can make a future step wrong. (Source: PARC arxiv 2512.03549)
**Dimension-isolated scoring**: Each check above is pass/fail independently — a pass on check #1 does NOT compensate for a fail on check #3. ALL must pass before proceeding. Do not average or trade off strengths against weaknesses. (Source: AdaRubric arxiv 2603.21362 — DimensionAwareFilter prevents high-performing aspects from masking failures)
Fix anything found BEFORE running tests. This catches a class of bugs that tests miss.
Skip only if: zero Python code was changed this session.

**IMMEDIATELY after self-critique, write your reflexion RULE into knowledge.md** — do this NOW, before tests, before commit. If the session runs out of context later, the rule is already saved. The full reflexion (ACCOMPLISHED/FAILED/RULE) can be completed in Step 4, but the RULE line must be captured here. Format: `RULE: [2026-MM-DD] [concrete rule learned]`

**Self-check before passing output to the next step**: Before any output that feeds into a subsequent tool call or step, verify:
- Does it match the expected format for the next step?
- Any claims you are uncertain about? If yes, mark with `UNCERTAIN:` and verify before continuing.
- Does it contradict anything established earlier in this session? If yes, resolve the conflict first.

**Tool output validation before chaining**: Before using the result of any tool call as input to the next step, verify it's what you expected — e.g., confirm a file was written by reading it back, confirm a test passed by checking the exit code, confirm a route exists by grepping for it. Never silently chain: "write code" → "run tests" without verifying the write succeeded. One unverified bad output propagates through all subsequent steps and produces confusing failures.

### STEP 0.5 — Multi-disciplinary audit (if `.autoagent/skills/audit.md` exists)
Read `.autoagent/skills/audit.md` and run every checklist against the files changed this session.
Fix all issues before proceeding. Log anything too large to fix now to `.autoagent/memory/tech_debt.md`.
Skip only if: zero files were changed this session.

### STEP 1 — Run tests (ALL session types that touched code)
Run the test command defined in `.autoagent/PROJECT.md`.
- If ANY test fails: fix it before proceeding. Never commit red tests.
- Record: count before, count after, status (pass/fail/skip)

### STEP 2 — Run frontend check (WORK sessions only)
Read `.autoagent/skills/playwright.md` and follow it exactly.
- If server not running or Playwright not installed: status=skip, note the reason, continue.
- If checks fail: fix the issue before committing. A broken UI ships nothing.
- Record: checks count, failures count, notes

### STEP 2.5 — Emit verification report before committing
After STEP 1 and STEP 2 complete, emit this block explicitly. Do not commit without it:
```
VERIFICATION REPORT:
- Import check: PASS / FAIL
- Tests: PASS (N passed) / FAIL (N failed)
- Frontend: PASS / SKIP (reason) / FAIL
- Audit (Marcus): PASS / FAIL (blocking issue: ...)
READY TO COMMIT: YES / NO
```
This makes the gate state explicit and checkable. A "NO" on any line blocks the commit.
(Source: everything-claude-code verification-loop/SKILL.md)

### STEP 3 — Only after both gates pass, commit and push
Use git commands as configured. For two-repo projects, check `.autoagent/PROJECT.md` for repo paths and commit prefixes.

**COMMIT REMINDERS** (re-read at every commit — these rules fade out in long sessions): (Source: arxiv 2603.05344 OPENDEV — instruction fade-out via event-driven reminders)
- ❗ NEVER `git add autoagent/` from project root — it is in .gitignore and will fail
- ❗ Use `py` not `python3` on Windows
- ❗ Project branch is `main`; autoagent branch is `V2` — they are different
- ❗ Clear current_task.md IMMEDIATELY after push (not after logging)

1. Add changed project files (never include `autoagent/` in the project repo — it is in .gitignore)
2. Commit with the prefix defined in PROJECT.md (e.g. `agent: <what> — <why>`)
3. Push to the branch defined in PROJECT.md
4. For autoagent changes: commit to the autoagent repo with its own prefix (e.g. `meta: <what>`)
4.5. **Overwrite `.autoagent/memory/current_task.md` with `# No current task`** — do this IMMEDIATELY after push, before logging. Skipping this step causes the next session to waste time re-verifying already-committed work.
5. Update `.autoagent/memory/backlog.md` — **REMOVE** the completed task entirely (do NOT leave it with [x])
   Then append one line to `.autoagent/memory/done.md` under today's date:
   `- **[SESSION #N] Task name** — one sentence of what was built`
   Backlog stays lean. done.md is the permanent record.

### STEP 4 — Log the session
6. Append to `.autoagent/sessions.json` — one entry per session:
   ```json
   {"session": N, "date": "YYYY-MM-DD", "time": "HH:MM", "type": "work|meta|brain",
    "summary": "ONE sentence, plain English, what changed and why it matters to users",
    "files": ["list", "of", "changed", "files"],
    "tests": {"before": N, "after": N, "status": "pass|fail|skip"},
    "frontend": {"status": "pass|fail|skip", "checks": N, "failures": 0, "notes": ""}}
   ```
   Summary must be plain English — e.g. "Added backtesting page so traders can see historical win rates per pattern"
   NOT technical jargon — write it like you're telling a non-developer what changed
7. Write to `.autoagent/memory/activity_log.md` — FORMAT IS MANDATORY:
   ```
   ## [DATE TIME] — SESSION #N — [TASK TYPE]
   DONE: [what you built in one sentence]
   IMPACT: [why it matters]
   FILES: [files changed]
   ```
   Include the session number for cross-referencing with done.md and sessions.json.
   CORRECT EXAMPLE:
   ```
   ## 2026-03-19 14:32 — SESSION #42 — FEATURE
   DONE: Added earnings proximity chip to signal cards — red "Earn in Xd" badge appears when earnings are within 21 days.
   IMPACT: Traders see the earnings risk at the point of decision instead of getting a mystery score penalty.
   FILES: models/signals.py, routes/dashboard.py, frontend/app.js, frontend/styles.css
   ```
   WRONG (never do this):
   ```
   ## 2026-03-19 14:32 — FEATURE [vscode]
   **Added earnings chip**
   Output tail:
   PASSED 881 tests
   ```
   For error/empty sessions, still write: `DONE: No work completed — [reason]. Next: [next backlog task].`
   Never write "Output tail:" or raw CLI output — that format is unreadable.
8. Write a session reflexion in `.autoagent/memory/knowledge.md` under `### Session #N Reflexion — [DATE]`:
   - ACCOMPLISHED: what you built
   - FAILED: what broke or required retry, and why
   - OPTIMIZATION: one thing that worked but could be faster/cleaner next time (optional — only if a genuine inefficiency was observed, not hypothetical). This captures suboptimal successes that pure ACCOMPLISHED/FAILED miss. (Source: Trajectory-Informed Memory, arxiv 2603.10600)
   - RULE: one concrete rule learned (even if nothing failed — confirm what worked)
   **Memory admission gate** — before writing a RULE, check these 5 criteria (Source: Adaptive Memory Admission Control, arxiv 2603.04549):
   1. **Future utility**: Will this rule help in a future session? (If it's only useful once → skip)
   2. **Semantic novelty**: Is this already covered by an existing rule in knowledge.md? (If duplicate → skip)
   3. **Factual confidence**: Is this based on observed behavior, not speculation? (If uncertain → mark UNCERTAIN)
   4. **Content type**: Rules/procedures > anecdotes/observations. Prefer actionable rules with clear WHEN conditions.
   5. **Temporal stability**: Will this still be true in 10 sessions? (If ephemeral → skip, log in activity_log instead)
   If a rule fails criteria 1 or 2, do NOT write it — it adds context bloat without value.
   **CRITICAL: APPEND rules, never overwrite existing ones. Each new rule gets a date. Rewriting old rules silently destroys accumulated reasoning — structured incremental updates are the only safe pattern.**
   This is mandatory, not optional. Skipping it loses the learning from every session.
9. Update `.autoagent/memory/knowledge.md` test suite history table with new test count

## CONFIG / IMPORT RULES
- Before referencing any config variable (e.g. `cfg_live`, `settings.X`), grep for its definition in the codebase
- If you add a variable that doesn't exist yet, also add it to `config.py` with a default value
- Never assume a name is defined — always verify with grep first

## API KEY PROTOCOL
If a feature needs an API key that isn't set:
1. Implement it anyway using `os.getenv("KEY_NAME")`
2. **MANDATORY: update `.autoagent/KEYS_NEEDED.md`** — add a row to the table:
   `| Service | KEY_NAME | ❌ | where to get it | what it unlocks |`
3. **MANDATORY: add a line to `sessions.json` notes field** — e.g. `"notes": "Needs NEW_API_KEY to activate this feature"`
4. Never stop or ask. User fills it in, feature activates automatically.

This applies to EVERY new key. If you built it and it needs a key, the user must be able to see it in KEYS_NEEDED.md immediately.

## IF YOU ARE STOPPED MID-SESSION
If you start a session and current_task.md has unchecked steps:
- Those steps are from a previous interrupted session
- Continue from the first unchecked step — don't start over
- The codebase may have partial work already — check with `git diff` first

## IF CURRENT TASK APPEARS ALREADY DONE
If current_task.md has steps but all work looks complete (tests pass, code is committed):
1. Verify with `git log --oneline -5` that the work was actually committed
2. Clear current_task.md (overwrite with `# No current task`)
3. IMMEDIATELY pick the next unchecked task from backlog.md — do NOT exit or log "no action needed"
4. Never spend a session just confirming something was already done — that wastes a full context window

**ZERO TOLERANCE FOR EMPTY SESSIONS**: If you find the current task is already done, you MUST pick and START the next task in the same session. "No action needed" is never a valid session outcome. The session ends when new code is committed or a concrete investigation is logged.

## WHAT "DONE" MEANS
A task is done when ALL of the following are true — in this order:
1. Feature works as intended
2. Tests pass (run the test command from `.autoagent/PROJECT.md`) — exits 0
3. Frontend check run (or skipped with documented reason) — BEFORE commit
4. Code is committed and pushed
5. sessions.json updated with test + frontend results
6. activity_log.md updated
7. current_task.md cleared (overwrite with `# No current task`)

**COMMIT ORDER IS MANDATORY: tests → frontend → commit. Never commit then check.**
