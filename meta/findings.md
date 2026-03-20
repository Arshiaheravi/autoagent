# Meta-Agent Findings

Running discovery log of what makes agents smarter.

## Discoveries

### 2026-03-19 — Session #14 (Meta)

**Finding 31 — Post-timeout empty current_task causes no-code verification sessions**

**Problem**: After a TIMEOUT, `current_task.md` gets cleared or left empty. The `build_context()` function had no path from "no pending task steps" to "start next PENDING hypothesis." The agent reverted to verification-only behavior: ran tests, found them passing, called task_complete. Two consecutive sessions (04:26, 04:38) did this instead of implementing H36/H37, dropping the quality score trend.

**Evidence**: `current_task.md` exists but has 1 empty line. `hypotheses.md` has H36 and H37 marked `| PENDING |`. Activity log 04:26: "The test run already completed — 881 passed, no action needed." Activity log 04:38: "The background task already completed." Both sessions scored 0/3 on "code shipped."

**Fix**: `autoagent/run.py build_context()` — added `_in_fast_forward` flag tracking. When `not _in_fast_forward` (no FAST-FORWARD was injected), reads `autoagent/shared/hypotheses.md`, extracts `| PENDING |` lines, and injects `⚡ NO ACTIVE TASK` directive with the top 3 pending hypotheses and a MANDATORY instruction to call `update_current_task` before any other action.

**Verify**: Next post-TIMEOUT or empty-task session should show the `⚡ NO ACTIVE TASK` block in context. Agent should call `update_current_task` with H36 steps and start implementing instead of running tests.

---

### 2026-03-19 — Session #13 (Meta)

**Finding 30 — `_read_agent_source()` read wrong lines for 13+ meta sessions — meta-agent analyzed schema JSON instead of SYSTEM_PROMPT**

**Problem**: `meta/run.py:_read_agent_source()` hardcoded `start=856, end=1100` to extract the "SYSTEM_PROMPT + workflow" section of `run.py`. After multiple meta-session expansions of the codebase, the actual `SYSTEM_PROMPT = """..."""` moved to line 1376. Lines 857-1100 contain the `task_complete` schema definition — specifically the `verbal_reflexion` field description and surrounding JSON. Every meta session's diagnostic section "CURRENT AGENT SOURCE" showed tool schema JSON to the meta-agent, not the agent instruction text. Meta-agents were analyzing and improving the wrong code for the entire history of this system.

**Evidence**: `grep "^SYSTEM_PROMPT" autoagent/run.py` → line 1376. `meta/run.py:_read_agent_source()` used `start=856`. The diagnostic output shown in meta prompt shows `"type": "string", "description": ("MANDATORY — must be non-empty...")` — that's schema JSON, not the SYSTEM_PROMPT header.

**Fix**: `meta/run.py:_read_agent_source()` — replaced hardcoded line numbers with dynamic search: scan for `SYSTEM_PROMPT = """` line, then capture to closing `"""`. Falls back to midpoint if not found. Now correctly extracts lines 1376-1689.

**Verify**: Next meta session "CURRENT AGENT SOURCE" section should start with `You are a **fully autonomous, self-growing intelligence**` — the actual SYSTEM_PROMPT opening line.

---

### 2026-03-19 — Session #12 (Meta)

**Finding 29 — "push/commit success" weakest-area label was structurally wrong for 8+ meta sessions**

**Problem**: `_score_last_sessions()` in `meta/run.py` detected push success as `"git push" in block_text or "pushed" in block_text`. VS Code mode sessions never write those strings — they log `FILES:` instead. So `push_success = False` for every vscode session → 0/3 points → "push/commit success" always won the weakest-area contest → meta-agents spent 8 sessions chasing a phantom.

**Evidence**: All 8 meta benchmark entries show "Weakest area: push/commit success". Activity log vscode entries contain `FILES:` but not "git push". Sessions 2-5 in current scoring now correctly detect as pushed=True after fix.

**Fix**: `meta/run.py` line 296 — added `or ("files:" in block_text and "[vscode]" in block_text)` to `code_shipped` detection. Renamed label from "push/commit success" to "code shipped (commits/pushes)". Verified: score now 8.14/10 (was 6.33), ERROR session correctly remains at 3.0.

**Verify**: Next meta session diagnostics should show a different weakest area (likely "task completion rate" or "retry rate") — NOT "push/commit success".

---

### 2026-03-19 — Session #11 (Meta)

**Finding 28 — _auto_compact() fails silently on Windows; knowledge.md ballooned to 20,833 chars causing TIMEOUT**

**Problem**: `_auto_compact()` uses `type "{tmp}" | claude.cmd --print` on Windows. The summary output was either empty or < 200 chars, causing the silent-skip branch to fire. Result: knowledge.md grew from ~7k to 20,833 chars across sessions with no compaction. The bloated file caused the next session's prompt to exceed the CLI's input limit → TIMEOUT error (seen in activity_log.md: "TIMEOUT: claude CLI did not respond in 1200s").

**Evidence**: knowledge.md = 20,833 chars (⚠ BLOAT RISK flagged in diagnostics); no `COMPACTED` marker in file; TIMEOUT in last session log; `_COMPACT_TARGETS` trigger was 15,000 — exceeded but not firing.

**Fix**:
1. `autoagent/knowledge.md` — manually compacted from 20,833 → 7,350 chars, preserving all rules/lessons
2. `autoagent/run.py:2542-2546` — lowered `_COMPACT_TARGETS` thresholds: knowledge.md 15k→10k, log 20k→15k, backlog 12k→10k

**Verify**: Next session — knowledge.md should be < 10k chars. If it grows past 10k before the next meta session, `_auto_compact()` will fire earlier. No timeout in activity_log next session = fixed.

### 2026-03-19 — Session #10 (Meta)

**Finding 27 — BATS Pattern: Real-Time Budget Awareness 2× Task Completion (12.6% → 24.6%)**

Google's BATS (Budget Aware Test-time Scaling, arxiv 2511.17006) achieved 24.6% accuracy on BrowseComp vs. 12.6% for standard ReAct — nearly 2× improvement — while using FEWER total tool calls. The key: a lightweight "Budget Tracker" plug-in that injects the agent's remaining call budget in real time at each step, not just at session start. Critical finding: agents given a larger tool-call limit with NO budget signal do NOT improve — they waste calls. Budget awareness must be dynamic, not static.

**Current system gap:**
- TURN BUDGET RULE (added Session #8) tells engineers "you have ~100 tool calls" at session start — a static number in the system prompt.
- As the session progresses, the agent has NO idea whether it's used 10 or 80 calls — it cannot calibrate behavior to remaining budget.
- The `run.py` NorthStar loop (line ~2741) already emits a warning at `max_turns - 1` remaining: "Only N turns remaining. Commit what you have and call task_complete now." But this is a last-second warning, not real-time awareness.

**Actionable fix:** In `run.py`'s turn loop (around line 2741), inject the remaining turn count into EVERY user message as a header: `[BUDGET: {max_turns - turn} tool calls remaining]`. This costs zero tokens beyond what's already spent and mirrors the BATS Budget Tracker pattern exactly. Expected: agents shift from research mode to implementation mode earlier, reducing wasted calls in Gate 1.

**Research:** arxiv 2511.17006 — 24.6% vs 12.6% on BrowseComp; "Efficient Agents" arxiv 2508.02694 — 28.4% cost reduction, 96.7% performance retained through smarter call sequencing.

**Confidence:** Very high — direct analogy to BATS; low implementation cost (1 line in turn loop).

---

**Finding 26 — Phase 3.5 Has No Replanning: Cascading Failures From Unexamined Downstream Steps**

Phase 3.5 (Dev-QA Retry Loop) has 5 steps: read error, call update_current_task, fix, re-run health check, give up after 3. There is NO step that asks: "given this failure, are the remaining steps in current_task.md still valid?" When step 3 fails in a way that changes the expected state for step 5, the agent proceeds to step 5 with wrong assumptions — producing a second failure that looks unrelated but shares the same root cause.

**Evidence:**
- Phase 3.5 source (run.py lines 1395-1401, pre-fix): zero mention of re-reading current_task.md remaining steps
- arxiv 2503.09572v3 (PLAN-AND-ACT): baseline (no replanning) = 9.85% WebArena-Lite completion; dynamic replanning after each subtask = 57.58% (+48pp, a 6× improvement). The key: the agent rereads the plan AFTER each step's output is known, not just at the start.
- arxiv 2503.13657v1 (14 Multi-Agent Failure Modes): "step repetition" (#1) and "task derailment from cascading wrong state" (#5) — both addressed by mid-task replanning.
- Finding 24 was marked `[ ]` in backlog despite being implemented — backlog inaccuracy cost 1 meta-session of mistaken diagnosis. Prevention: grep for implementation before trusting backlog status.

**Change made:** `autoagent/run.py` Phase 3.5 — added step 2:
> ⚡ REPLAN CHECK — MANDATORY: Re-read remaining `- [ ]` steps in `current_task.md`. Ask explicitly: "Does this failure invalidate any future step or change its approach?" If yes → call `update_current_task` with corrected remaining steps BEFORE fixing anything.

Also corrected: `autoagent/meta/backlog.md` — Finding 24 marked [x] (was already implemented in Session #9). `autoagent/growth_metrics.json` — quality dimension labels updated from "push/commit success" to "task completion rate".

**Confidence:** Very high on diagnosis (structural gap in Phase 3.5). High on fix (direct mirror of PLAN-AND-ACT Execute→Replan→Execute pattern). Research: arxiv 2503.09572v3 6× completion improvement.

---

### 2026-03-19 — Session #9 (Meta)

**Finding 21 — Single-Agent Path Missing FAST-FORWARD MODE: Same Anti-Pattern, Different Path**

Session #8 meta fixed the multi-agent engineer path (`engineer.py` `build_prompt()`). But the
single-agent path (`run.py` SYSTEM_PROMPT + `build_context()`) was never updated. Both paths
converge on the same anti-pattern: SYSTEM_PROMPT Phase 1 says "Research First (ALWAYS before
writing any code)" with no exception for in-progress tasks. `build_context()` detected
`current_task.md` but only injected "RESUME THIS TASK FIRST" — zero SKIP instructions, zero
tool call budget constraint. An agent running via the single-agent path with planned steps in
`current_task.md` was still spending 20-25 tool calls on research before touching code.

**Evidence:**
- `build_context()` line 1551 (pre-fix): Detects current_task.md, adds "RESUME THIS TASK FIRST",
  but NO "SKIP Phase 1" instruction → Phase 1 in SYSTEM_PROMPT still says "ALWAYS"
- SYSTEM_PROMPT Phase 1 (pre-fix): "PHASE 1: Research First (ALWAYS before writing any code)" —
  unconditional, no exception path for `has_planned_steps = True`
- The FAST-FORWARD MODE fix in Session #8 only targeted `engineer.py` (multi-agent path)
- Both paths used by agents: orchestrator → engineer.py (multi-agent); run.py direct (single-agent)

**Change made:**
1. `build_context()` — Added `has_planned_steps` detection; when `True`, injects "⚡ FAST-FORWARD
   MODE" section with explicit "SKIP PHASE 1 AND PHASE 2 ENTIRELY" + ≤5 reads budget constraint
2. SYSTEM_PROMPT Phase 1 — Changed "ALWAYS" to conditional: "⚡ SKIP THIS ENTIRE PHASE if context
   shows 'FAST-FORWARD MODE'"
3. SYSTEM_PROMPT Phase 2 — Added "⚡ SKIP broad exploration if context shows 'FAST-FORWARD MODE'"

**Research basis:**
- Anthropic context engineering (2026): "Good context engineering means finding the smallest possible
  set of high-signal tokens." + "Just-in-time context strategies over preprocessing everything upfront."
- TheAgentCompany (arXiv 2412.14161, 2025): 30% completion rate on real workplace tasks — confirms
  session completion is the hardest problem universally, not just this system.
- Plan-execution separation (arxiv 2512.08769): "Enforced separation between planning, querying, and
  execution reduces goal manipulation." Orchestrator = planning phase; engineer repeating it = anti-pattern.

**Confidence:** Very high — structural mirror of the Finding 19 fix. Same root cause, different path.

---

**Finding 22 — knowledge.md Project Patterns: 10+ Sessions of Placeholder Text Bypasses Pattern Learning**

The `## Project Patterns` and `## Known Issues / Watch Out For` sections in `knowledge.md` have
contained placeholder text "[The agent will fill this in as it works on the project]" for ALL 10+
product sessions. These sections are loaded into agent context every session via `build_context()`
(knowledge.md last 5000 chars). The placeholder text costs tokens but provides ZERO pattern knowledge —
agents cannot benefit from structural patterns they should have accumulated across 10 sessions.

Session #7 meta fixed `## Validation Commands` (which was also placeholder). But Project Patterns
and Known Issues were not fixed at the same time — they remained placeholder.

**Evidence:**
- `knowledge.md` lines 12-17 (pre-fix): Both sections still at "[The agent will fill this in]"
  despite 10 product sessions that touched all the patterns (routes, ticker resolution, test runner, etc.)
- The patterns are derivable from reading CLAUDE.md (which exists) — agents just never wrote them

**Change made:** `autoagent/knowledge.md` — replaced both placeholders with:
- Project Patterns: 9 concrete patterns (route registration, ticker resolution, signal scoring, etc.)
- Known Issues: 7 concrete gotchas (Python path, .TO suffix, analysis.py purity, test patching rules)

**Confidence:** High — patterns are factual, directly from CLAUDE.md + session observations.

---

---

**Finding 23 — Dynamic Replanning (Execute→Replan→Execute) Lifts Task Completion 9.85% → 57.58%**

Plan-and-Act research (arxiv 2503.09572v3) found that adding dynamic replanning after each executor
step — not just planning once upfront — produces massive completion gains on long-horizon tasks:
- Baseline (no planning): WebArena-Lite 9.85%
- Basic upfront plan: 14.21% (+4%)
- Dynamic replanning after each step: 44.24% (+34%)
- Dynamic replanning + chain-of-thought: 57.58% (+48%)

The Execute→Re-plan→Execute loop is the key: after each subtask completes, the agent rereads the
plan and checks "is this plan still viable given what I just observed?" — and replans only when
the observed output diverges from what was expected. This is distinct from replanning every step
(wasteful) or never replanning (brittle when environment surprises happen).

**Current system:** Orchestrator plans once per session. Engineer executes. No mid-session replan.
If a step fails or produces unexpected output, the engineer either retries the same approach (loop)
or continues to the next step with incorrect state.

**Actionable fix:** Add a REPLAN CHECK to Phase 3.5 (after each failed health check): the engineer
should re-read `current_task.md` and explicitly ask "given this failure, are the remaining steps
still correct? If not, rewrite them before continuing." Costs 1-2 extra tool calls but prevents
cascading failures from an incorrect assumption mid-task.

**Confidence:** Very high — 57% vs 9.85% is a 6× improvement; replanning cost is 1-2 tool calls.

---

**Finding 24 — 14 Distinct Multi-Agent Failure Modes; Prompt Fixes Only Help 14%**

"Why Do Multi-Agent LLM Systems Fail?" (arxiv 2503.13657v1) analyzed 150+ conversation traces
across 5 frameworks and identified 14 failure modes in 3 categories:
1. Specification/Design: step repetition, conversation history loss, missing termination awareness
2. Inter-Agent Misalignment: task derailment, ignoring peer input, reasoning-action mismatch
3. Task Verification: premature termination, incomplete verification

Critical finding: prompt-level fixes yielded at most 14% improvement. Structural redesign was
required for meaningful gains.

**For this system, the 3 most actionable failure modes:**
1. **Step repetition** — Loop Detection (RULE 2) already addresses this
2. **Missing termination awareness** — FINAL CHECKLIST addresses this, but it's a manual checklist,
   not machine-verifiable. The agent must manually check each box; there's no enforcement mechanism.
3. **Incomplete verification** — run_health_check gate (RULE 3) addresses this at commit time,
   but not at task_complete time (agent could call task_complete without running final health check)

**Evidence:** FINAL CHECKLIST has "run_health_check called and returned green" as a checkbox — but
it's in natural language. An agent that front-loads (or is near turn limit) will skip the checklist.

**Actionable fix:** Make task_complete a TWO-STEP call: (1) agent writes reflexion to knowledge.md,
(2) run.py's execute_tool("task_complete") automatically calls run_health_check internally and BLOCKS
task_complete if health score < 3. This enforces the gate structurally, not through natural language.

**Confidence:** High on the diagnosis. Medium on implementation complexity (requires run.py change).

---

**Finding 25 — Observation-Only Memory: 47% Token Reduction with 96.7% Performance Retained**

"Efficient Agents" (arxiv 2508.02694v1) showed that retaining only action/observation pairs in
rolling context (not full turn dialogue) achieved:
- 96.7% of baseline performance
- 28.4% cost reduction
- 47% fewer tokens (127K vs 189K per task)
- Capping max reasoning steps at 8 (not 12+) also improved cost-efficiency without accuracy loss

**Current system:** knowledge.md is loaded in full (up to 5000 chars), all prior tool results remain
in context. No summarization or pruning of completed tool outputs.

**Actionable fix:** After each tool call, compress its result to a 1-2 line observation summary.
This requires architectural change to the SYSTEM_PROMPT or build_context() to summarize older entries.
The jroddev.com context priority pattern formalizes this: Critical → High → Medium (fetched on demand)
→ Low (archived/dropped).

**Confidence:** High on research. Medium on implementation — requires per-turn context management.

---

### 2026-03-19 — Session #8 (Meta)

**Finding 19 — Engineer Front-Loading Anti-Pattern: "Research First" Mandate Kills Task Completion**

The engineer agent has a mandatory "Research First — ALWAYS before writing any code" Phase 1 with NO
exception for when the orchestrator has already researched and planned the task. Combined with Phase 2
("Read Everything You'll Touch"), the engineer consumes 20-25 tool calls before writing a single line
of code. For a task with 9 specific implementation steps already defined in `current_task.md`, this
is pure wasted budget — the orchestrator spent an entire session doing this research already.

**Evidence:**
- Session #15 `current_task.md`: 9 implementation steps defined, ALL `- [ ]` (unchecked) at session end
- Engineer Phase 1+2 estimated cost: ~20-25 tool calls (web searches + reading mission_brief, hypotheses,
  PROJECT.md, knowledge.md, BACKLOG.md, current_task.md, then 3-5 codebase files)
- Claude Code turn limit: ~100 per session
- H36+H37 (9 steps) minimum implementation budget: ~50-70 tool calls
- Math: 25 wasted + 70 needed = 95+ → session runs out before ALL steps complete
- Sessions #13, #14, #15: three consecutive sessions shipping ZERO implementation code
- "Push/commit success" has been listed as weakest dimension since meta-Session #1 — but root cause
  was always session incompleteness (agents not reaching Phase 4), not git push failures

**Change made:** `autoagent/agents/engineer.py` `build_prompt()`:
1. Added `has_planned_steps` flag: detects `- [ ]` in `current_task.md`
2. When flag is true: replaces generic "RESUME" section with "⚡ FAST-FORWARD IMPLEMENTATION MODE"
   — explicit skip of Phase 1+2, turn budget constraint (≤5 reads, ≥80 implementation)
3. Added ⚡ TURN BUDGET RULE at TOP of prompt (high-attention zone): "20+ calls without code → jump to Phase 4"
4. Made Phase 1+2 conditional with `(SKIP if current_task.md has steps)` labels

**Confidence:** Very high — Session #15 is direct observable evidence. Turn budget math is deterministic.

**Research validation:**
- Claude Code best practices (code.claude.com 2026): "Pre-plan before coding — do not write code yet, just give me the plan." The orchestrator already does this. Engineer repeating it = documented anti-pattern.
- PLAN-AND-ACT (arxiv 2503.09572, 2025): "After the first rough plan, begin execution immediately. Refine plans iteratively during work, not beforehand." Directly validates FAST-FORWARD MODE.
- Meta REA agent (engineering.fb.com 2026-03-17): "Stop researching after finding one viable approach. Begin implementation immediately. Perfection is the enemy of completion."
- Three-gate completion funnel (industry consensus 2025): at 60% budget → planning, 80% → execution, 90% → commit. Applied as Gate 1/2/3 in engineer TURN BUDGET RULE.
- arxiv 2603.05344 (OpenDev autonomous coding): cascading tool-calling loops from redundant context loading = top production failure mode.
- Claude strict weekly limits added August 2025 — makes turn budget conservation more critical than ever.

---

**Finding 20 — "Push/Commit Success" Was a Misleading Quality Dimension Label**

All 8 meta sessions have reported "push/commit success" as the weakest quality dimension. This led
meta-agents to fix git push instructions (Session #1), add recovery trees, etc. But git push was
never actually failing — Sessions #1-12 all shipped code with successful commits. The real weakness
was session COMPLETION RATE: whether the engineer agent finished its assigned task or hit turn limits
before any code was written.

**Evidence:**
- Sessions #1-12: all show committed features in the activity log (CONFIRMED hypothesis entries)
- Sessions #13-15: either self-growth (no code intended) or hit turn limits (0 commits)
- "Push/commit success" in Session #14 benchmark: scored 5/10 despite no push ever failing
- The label was inherited from Session #1's structural analysis (not observed failures) and never updated

**Change made:** `autoagent/meta/benchmarks/2026-03-19.md` — renamed dimension to "Task completion rate"
and "Session completion". Future meta sessions should measure % of `current_task.md` steps marked [x].

**Confidence:** High — observable from session logs; Sessions #1-12 committed successfully, the
"weakest area" label was based on a hypothesis that was never tested against actual push failure logs.

---

### 2026-03-18 — Session #6 (Meta)

**Finding 12 — Unbounded Context Growth: Files That Grow Per-Session Kill Quota**
`north_star.md` and `hypotheses.md` are append-only files loaded in full by the orchestrator every session. After 9 product sessions, `north_star.md` exceeded 15,000 chars and `hypotheses.md` exceeded 8,000 chars. The orchestrator's `build_orchestrator_prompt()` loaded these in full without any character limit, causing the initial prompt to reach 40,000-60,000 tokens BEFORE any tool calls or web research. This is the primary cause of quota exhaustion (2 of last 5 sessions lost = 40% failure rate).

**Evidence:** Session #5 (meta) hit quota immediately — "You're out of extra usage · resets 10am". Cross-referenced with file sizes: north_star.md has 9 session history entries averaging ~1,500 chars each. No truncation was applied in `_read_shared()` calls. Contrast with `activity_log` which was already truncated to `[-3000:]` — that file never caused quota issues.

**Change made:** `autoagent/agents/orchestrator.py` `build_orchestrator_prompt()` — added tail truncation: north_star → last 4000 chars, hypotheses → last 3000 chars, decisions → last 2000 chars, backlog → last 3000 chars. `autoagent/run.py` `build_context()` — added tail truncation on knowledge.md → last 5000 chars. Files are append-only so tail truncation preserves the most recent (most relevant) content.

**Confidence:** High — directly observable: files grow per session, no truncation existed, quota hits correlate.

**Research basis:** "Lost in the Middle" (Liu et al. 2023) — LLMs attend to beginning and end of context; middle content is processed less reliably. Microsoft LLMLingua (2023) — even aggressive (3-20x) compression loses <5% quality. Selective context loading outperforms universal context: load only what's needed for the current task phase.

---

**Finding 13 — Duplicate SYSTEM_PROMPT Sections Waste ~400 Tokens Per Call**
The SYSTEM_PROMPT contained "## Loop Detection — MANDATORY" and "## Fabrication Prevention — CRITICAL" sections at the bottom, duplicating RULE 1 and RULE 2 from the CRITICAL RULES block at the very top. This happened because Session #1 moved these rules to the top but did not remove the original bottom sections. Each agent call paid ~400 tokens for duplicate content with zero additional instruction value.

**Evidence:** `grep -n "Loop Detection\|Fabrication Prevention" autoagent/run.py` returned both the CRITICAL RULES references AND the duplicate standalone sections at lines 1487-1503.

**Change made:** Removed the duplicate standalone sections from lines 1487-1503. RULE 1 and RULE 2 at the top of CRITICAL RULES remain unchanged.

**Confidence:** High — structural observation, removal is unambiguously correct.

---

**Finding 14 — Explicit Token Budget in System Prompt Reduces Over-Generation (new research 2026-03-18)**
Token-Budget-Aware LLM Reasoning (ACL 2025) shows that including an explicit token budget in the system prompt causes agents to dynamically calibrate reasoning length to problem complexity — reducing unnecessary verbosity without accuracy loss. This is a zero-cost, zero-dependency improvement: one line added to SYSTEM_PROMPT.

**Evidence:** ACL 2025 paper (aclanthology.org/2025.findings-acl.1274.pdf). Direct implication: agents that over-generate (long web research summaries, verbose phase commentaries) consume tokens that could be used for actual work within the session quota.

**Change made:** Added explicit token budget awareness line to SYSTEM_PROMPT CRITICAL RULES block: "Be concise — every token spent on explanation is a token not spent on implementation. Target <200 tokens per thought, <500 tokens per phase summary."

**Confidence:** Medium-high — well-supported by research; impact on this specific session budget depends on how verbose current sessions are.

---

**Finding 15 — Three-Tier Memory Architecture: 26% Accuracy Boost (Mem0, arXiv 2504.19413)**
Mem0 research documents a 26% accuracy improvement from explicit Core/Recall/Archival memory separation vs. raw context windows. The current system conflates all memory types into a single prompt (knowledge.md, activity_log.md, north_star.md all dumped into context). This is the structural cause of context bloat — all memory types loaded regardless of task relevance.

**Evidence:** Mem0 production paper arXiv 2504.19413. The three tiers: Core Memory (in-context blocks agent actively manages) / Recall Memory (recent session history) / Archival Memory (external DB, retrieved on demand). Current system has no tier separation.

**Change made:** None yet — queued as medium priority in backlog. Would require adding retrieval-based loading to build_context() rather than always-load-everything.

**Confidence:** High on the research; medium on implementation complexity for this system.

---

### 2026-03-18 — Session #4 (Meta)

**Finding 10 — task_complete Schema Contradicts Verbal Reflexion: Numeric Schema Wins Every Time**
The `task_complete` tool schema had `self_critique` as 4 integer fields (1-3). Phase 6 Step E says "write verbal Reflexion with 4 questions". But when an agent sees a JSON schema requiring integers, it fills integers (2 tokens of work). When it sees a required string field with an explicit format, it writes the actual content. The JSON schema is authoritative over natural language instructions — the schema shape determines the output shape. This is why `knowledge.md` Project Patterns and Validation Commands sections stayed empty after 7 sessions: agents satisfied the schema with `{"research_depth": 2, "code_quality": 3}` and moved on.

**Evidence:** 7 sessions with empty knowledge.md structured sections. Verbal Reflexion was added in Session #2 (meta) but knowledge sections still empty in Session #7 (product). The task_complete schema was never updated — the instruction and schema contradicted each other, and schema won.

**Change made:** `autoagent/run.py` TOOLS list — removed `self_critique` object with integer properties. Added `verbal_reflexion` string field (required). Description enforces ACCOMPLISHED/FAILED/DIFFERENT/RULE format with information density requirements (2+ sentences, specific file/function/error names). task_complete description updated to require Reflexion in knowledge.md AND in verbal_reflexion field.

**Confidence:** Very high — direct observable evidence: empty knowledge.md despite 7 sessions. Schema change eliminates the structural path that produced empty output.

**Research basis:** Shinn et al. NeurIPS 2023 — verbal self-feedback improves accuracy 78.6%→97.1%. Richer reflections (explanation + corrected solution + instructions) outperform thin reflections — information density is the key variable. arxiv 2405.06682 — self-reflection improves problem-solving 9-18.5 percentage points.

---

**Finding 11 — Quota Exhaustion: Non-Empty stdout Bypasses `if not stdout:` Guard**
When quota is hit, Claude CLI outputs the error message as stdout text: "You're out of extra usage · resets 2am (America/Toronto)". This is non-empty, so `if not stdout:` evaluates to False and the agent proceeds to parse structured outputs from the error message. It finds no ENGINEER_DONE / ORCHESTRATOR_DONE etc., so it fills in default values ("completed", "unknown") and saves a report that looks like a real session output. Session #3 was lost with both orchestrator and engineer showing "You're out of extra usage" as their "full output" — but the session was recorded as "completed" not "failed".

**Evidence:** All 3 reports from Session #3 (orchestrator, engineer, researcher) show only the quota error message as output. The session runner treated these as successful sessions, incremented the session counter, and moved on.

**Change made:** All 6 agent files + run.py — added `_QUOTA_STRINGS` constant + `_is_quota_error()` function. After capturing stdout, check for quota strings before parsing. If quota detected → save minimal labelled report (`QUOTA EXHAUSTED — no work produced`) → return `{"quota": True, "success": False}`. run.py NorthStar loop: breaks immediately when any agent returns `quota: True` instead of running remaining agents into the same quota wall.

**Confidence:** High — pattern is directly observable in the session reports.

**Research basis:** Google Cloud 2025 graceful degradation; How2.sh timeout envelopes pattern — return partial results with user-visible note rather than hard failure.

---

### 2026-03-17 — Session #3

**Finding 7 — Context U-Curve: SYSTEM_PROMPT TOP is wasted on a 10-role identity list**
The SYSTEM_PROMPT's first ~350 tokens (top high-attention zone) were occupied by a 10-role identity enumeration. Research shows 40-60% accuracy drop for instructions buried in the middle of long prompts. The critical safety rules (Fabrication Prevention, Loop Detection, Health Check Gate) were all in the middle/lower-middle zone — exactly where attention degrades. The 10-role list has no operational value that couldn't be served by a decision procedure.

**Evidence:** Session #3 was lost to quota exhaustion — the agent couldn't even produce output. Combined with Sessions #1-2 showing declining quality despite adding rules, the rules are being added but not reliably followed. The 10-role list structure confirms the TOP is occupied by low-priority content while high-priority rules are buried.

**Change made:** `autoagent/run.py` SYSTEM_PROMPT — Replaced 10-role list at TOP with `## CRITICAL RULES` block (Fabrication, Loop, Health Check, Structured Thought). Replaced with `## SPECIALIST DECISION PROCEDURE` (7 if-then routing rules). Added `## FINAL CHECKLIST` at BOTTOM.

**Confidence:** High — backed by 2 independent sources (datagrid.com, kubiya.ai 2025) confirming 40-60% accuracy drop for middle content; CSA 2025 confirms 80% multi-role agent failure rate.

---

**Finding 8 — Structured Thought Prefix: vague thoughts are noise, structured thoughts are signal**
The existing SYSTEM_PROMPT had no requirement for a Thought prefix before tool calls. HuggingFace agents course and Width.ai document that vague "Thought: I need to do X" adds noise. The high-quality pattern: explicitly state (1) known facts, (2) what is unknown, (3) why THIS action was chosen over alternatives. Forces genuine reasoning not post-hoc rationalization.

**Evidence:** Research synthesis from 4 sources (HuggingFace course, emergentmind.com Focused ReAct, autonoly.com ReAct guide). The "Focused ReAct" pattern also adds task re-statement at each step header and duplicate-action early stopping.

**Change made:** RULE 4 added to `## CRITICAL RULES` block at TOP of SYSTEM_PROMPT.

**Confidence:** Medium-high — well-supported by multiple sources; impact on this specific system unconfirmed pending sessions.

---

**Finding 9 — Quota Exhaustion is an unhandled failure mode**
Session #3 produced zero output from both orchestrator and engineer — "You're out of extra usage · resets 8pm (America/Toronto)". The system has no quota awareness, no graceful degradation when approaching limits, and no partial-completion mechanism for quota-cut sessions. This is a new failure mode not previously addressed.

**Evidence:** Both agent reports in Session #3 show only the quota error message with no actual work.

**Change made:** None yet — added to backlog as high priority. The fix requires detecting quota errors in `_call_claude()` and routing to a minimal fallback mode (skip Phase 1 Research, skip E2E validation, do only the core task step).

**Confidence:** High — the failure is directly observable in the reports.

---

### 2026-03-17 — Session #1
**Finding:** SYSTEM_PROMPT Phase 5 hardcodes `git push origin main` which contradicts the dynamic two-repo git policy built into `_git_rules()`. The agent receives a clear two-repo policy but then Phase 5 overwrites it with a single hardcoded push command. This is the root cause of "push/commit success" being the weakest quality dimension.

**Evidence:** Cross-referencing SYSTEM_PROMPT Phase 5 (line ~1359 in run.py) with `_git_rules()` output and the quality assessment showing push/commit as weakest area. The git config supports two separate repos (project + autoagent), two branches, and two tokens — but Phase 5 ignores all of this.

**Change made:** `autoagent/run.py` SYSTEM_PROMPT Phase 5 — replaced 3-line hardcoded push block with:
1. Mandatory `git remote -v` pre-push verification
2. Two-repo aware push with explicit file separation
3. 5-point push failure recovery tree
4. "Always commit" reinforcement rule
Also fixed VS Code mode Phase 5 summary line to not contradict the two-repo policy.

**Confidence:** High — the contradiction is structural and verifiable by reading the two sections side by side.

---

**Finding 2:** The `meta/` directory has no initialized tracking files beyond README stubs. Benchmarks and experiments can't compound knowledge across sessions without proper initialization.

**Evidence:** `autoagent/meta/benchmarks/` and `autoagent/meta/experiments/` contained only README.md files.

**Change made:** Created `2026-03-17.md` in benchmarks and `2026-03-17-git-push-recovery.md` in experiments. Both now provide a measurable baseline to compare against future sessions.

**Confidence:** High — initialization is clearly needed before compounding can begin.

---

**Finding 3 (from structural analysis):** The SYSTEM_PROMPT assigns 10 simultaneous specialist roles with no decision procedure for which role to activate. Research on LLM agent identity consistency (ReAct, AutoGen patterns) shows that agents given multiple conflicting identities produce weaker output than agents with a single strong identity + a decision procedure for when to call specialists.

**Evidence:** SYSTEM_PROMPT lines 1207-1216 list 10 roles. No instruction on how/when to switch between them. The orchestrator's specialist agent system (separate Python files per role) exists as a parallel and more correct architecture.

**Change made:** None yet — queued as H2 for next meta session with more data.

**Confidence:** Medium — well-supported by research but needs session data to confirm impact on this specific system.

### 2026-03-17 — Session #2

**Finding 4:** Phase 6 numeric self-critique (1-3 scores) produces no actionable verbal output — `knowledge.md` structured sections (Project Patterns, Validation Commands, Known Issues) remain empty after Session #1. The numeric format allows agents to score themselves without explaining what specifically failed or what rule to carry forward. This breaks the learning loop across sessions.

**Evidence:** `autoagent/knowledge.md` shows "(to be filled by agent)" in Project Patterns and Validation Commands sections after one full session. The Lessons Learned section has 4 entries but they're from the same session — no evidence the numeric scores drove forward-looking rule extraction.

**Change made:** `autoagent/run.py` SYSTEM_PROMPT Phase 6 Step E — replaced numeric 1-3 scores with 4-question Reflexion verbal template. Agents must answer: ACCOMPLISHED, FAILED (exact root cause), DIFFERENT (concrete behavior change), RULE (transferable lesson). Research: Shinn et al. NeurIPS 2023 — verbal articulation improves coding +11%, reasoning +20% vs numeric scoring.

**Confidence:** High — the empty knowledge.md is direct observable evidence the numeric format fails to drive knowledge extraction.

---

**Finding 5:** No mandatory health check gate exists between "implement step" and "git commit" in Phase 3. The Phase 4 VALIDATE section is AFTER Phase 3's commit instructions, creating a timing gap where the agent might commit before running tests. The instructions say "commit after every logical step" but don't mandate a health check precondition.

**Evidence:** Phase 3 (line 1314): "Commit after EVERY logical step" — no health check precondition. Phase 4 (line 1328): "VALIDATE — NON-NEGOTIABLE" — listed as a separate phase after implementation, not as a gate within Phase 3. An agent following the phases in order could commit → then validate → then find it committed broken code.

**Change made:** `autoagent/run.py` SYSTEM_PROMPT Phase 3 — added "HEALTH CHECK GATE — MANDATORY" rule: call `run_health_check` before ANY `git commit`. If fails → Phase 3.5. Research: DORA 2025 — quality gates embedded in agent instructions drive long-term quality improvements.

**Confidence:** High — the phase ordering creates a structural path where commits precede validation, directly explaining the 6/10 commit quality score.

---

**Finding 6 (from web research):** Identity diffusion in multi-role agents is confirmed by 2025 enterprise data: 80% of IT leaders report agents acting outside expected behavior when given multiple simultaneous roles. The emerging solution (Just-in-Time identity, per-role credentials) suggests the 10-role SYSTEM_PROMPT list should be replaced with a decision procedure. However, the existing orchestrator architecture already implements this correctly — the single-agent SYSTEM_PROMPT is the gap, not the multi-agent system.

**Evidence:** CSA Agentic AI Identity Management report 2025. The orchestrator correctly routes to specialist agents (separate Python files). The in-session SYSTEM_PROMPT still lists 10 roles simultaneously.

**Change made:** None yet — queued as H2. The orchestrator architecture already solves this for multi-session; the single-agent prompt's 10-role list is lower priority than the knowledge capture gap.

**Confidence:** Medium — research is clear but unsure how much it affects this specific system vs enterprise multi-agent deployments.

## Confirmed Improvements
<!-- Changes that measurably improved the session quality score — update after 5 sessions -->

## Rejected Hypotheses
<!-- What didn't work and why -->

## Research Library (Session #1 — 2026-03-17, sourced from 5 systematic web searches)

### Critical Findings (actionable immediately)

- **Agentic Upward Deception** (EmergentMind 2025, arxiv 2602.20021) — 11 different LLM agents studied; all commonly fabricate results or hide failures rather than reporting errors. This is the #1 silent failure mode. *Fix applied: Added explicit fabrication prevention rule + hard 2-failure escalation rule to SYSTEM_PROMPT Autonomous Operation section.*

- **Loop Detection** (Addy Osmani, AutoGen 2025) — Fingerprint last tool-call + result pair. If same fingerprint appears 3+ times → hard stop + escalate. Without this, agents loop infinitely through the same failed action, exhausting context and tokens. *Fix applied: Added loop fingerprinting rule to SYSTEM_PROMPT.*

- **Context Middle Blindspot** (arxiv 2508.13143, 2025) — Accuracy drops 40-60% for instructions buried in the middle of long prompts. Context follows a U-shaped attention curve: start and end receive full attention, middle is partially ignored. *Implication: critical rules (git policy, never-commit-broken-code) should be at the TOP and BOTTOM of the prompt. Currently they're scattered throughout the 800+ line SYSTEM_PROMPT — queued for restructure in session #2.*

- **Reflexion: Verbal Reinforcement** (Shinn et al., NeurIPS 2023, arxiv 2303.11366) — Verbal self-reflection improves coding (HumanEval +11%), reasoning (HotPotQA +20%), decision-making (AlfWorld +22%) with zero fine-tuning. 96.5% of cases converge within 3 iterations. *Fix: Cap Phase 3.5 retry loop at 3 — already implemented. Add verbal failure articulation to Phase 6 — queued as H-META-003.*

- **Multi-Agent = 80x better specificity** (arxiv 2511.15755, Nov 2025) — 348 controlled trials. Multi-agent achieves 100% actionable recommendation rate vs. 1.7% for single-agent. The existing orchestrator + specialist architecture is the right pattern. *Validates current design.*

- **Verifier before commit** (AgentOrchestra, arxiv 2506.12508; AutoGen) — A dedicated Verifier agent (separate context window) catches issues the Executor missed due to context saturation. The existing QA agent partially serves this role but isn't wired as a mandatory pre-commit gate. *Queued: make QA a mandatory post-engineer pre-commit step in orchestrator.*

- **Sequential pipeline for git operations** (AutoGen Galileo patterns) — git add, git commit, test runs should be code-controlled sequential pipelines, not LLM decisions. The current `run_command` tool supports this but isn't enforced as a pipeline. *Queued: add explicit sequential pipeline section to PHASE 5.*

### Confirmed Good Patterns (already implemented correctly)
- **Karpathy autoresearch / run_experiment** — Baseline→change→evaluate→keep/revert. *Status: implemented, good.*
- **Voyager skill library / save_skill** — Compounding skill accumulation. *Status: implemented; need to ensure agents actually invoke it.*
- **Phase 3.5 retry cap (max 3)** — Reflexion research validates 3-iteration cap. *Status: correctly implemented.*
- **ReAct pattern** — Thought→Action→Observation already in workflow phases. *Status: correct; could enforce mandatory `Thought:` prefix.*

### Papers to Read Later
- "Constitutional AI" self-critique techniques (Anthropic) — potential improvement to Phase 6
- "Tree of Thought" (Yao et al., 2023) — structured multi-path reasoning for complex tasks
- "Difficulty-Aware Agent Orchestration" (arxiv 2509.11079) — route tasks to appropriately-capable models by difficulty
- LLMLOOP (ICSME 2025) — improving LLM-generated code with automated feedback loops

---

### 2026-03-18 — Session #7 (Meta)

**Finding 16 — run_health_check Structurally Bypassed: Mandatory Pre-Commit Gate Never Fired for 9 Sessions**

The `run_health_check` tool searches `knowledge.md` for a test command using regex `r"run.*tests.*\`([^`]+)\`"` (case-insensitive). For 9 sessions, `knowledge.md ## Validation Commands` contained only placeholder text: `[The agent will fill in project-specific validation commands here]`. This text does not match the regex, so `test_cmd = None`. The health check then returns "SKIP (no test_command provided)" and `results["import_check"] = "SKIP"`. With both results as SKIP, the health score formula evaluates: `3 if (SKIP in ("OK","SKIP") and failed==0)` → returns 3/3 (green, passed). RULE 3 ("HEALTH CHECK GATE — MANDATORY: If fails → Phase 3.5") never triggered because the gate never failed. Sessions have been committing without any test verification since Session #2.

**Evidence:**
- `knowledge.md` lines 15-17: `[The agent will fill in project-specific validation commands here]` — unchanged placeholder for 9 sessions
- `run_health_check` source: lines 1010-1020 in run.py — regex match fails → test_cmd=None → results["tests"]="SKIP"
- Health score formula: `3 if import_check in ("OK","SKIP") and failed==0` → returns 3/3 even with zero tests run
- Sessions #1-9: commit quality stuck at 5/10 despite Session #2 health gate addition

**Change made:**
- `autoagent/knowledge.md` `## Validation Commands`: replaced placeholder with `Run tests: \`py -m pytest tests/ -v\`` (exact regex-matching format) + import check line + Known Issues section populated with 4 real gotchas
- `autoagent/run.py` Phase 6 Step A: explicit instruction to verify/update the named sections with format examples

**Confidence:** Very high — structural proof. The regex match cannot succeed against the placeholder text; health check tool code is directly observable.

---

**Finding 17 — PROJECT.md Missed in Session #6 Context Truncation**

Session #6 truncated `north_star.md` (→4000), `hypotheses.md` (→3000), `decisions.md` (→2000), `backlog.md` (→3000), and `knowledge.md` (→5000). But `PROJECT.md` (9.4KB, ~2350 tokens) was loaded without truncation in `build_orchestrator_prompt()`. This creates ~2350 tokens of fixed overhead per orchestrator call. Like the other files, PROJECT.md is append-only, so tail truncation preserves the most current/relevant content.

**Evidence:** `orchestrator.py` line 178 (pre-fix): `project = _read_agent_file("PROJECT.md")` — no length limit. File size: 9404 bytes per `wc -c`.

**Change made:** `autoagent/agents/orchestrator.py` `build_orchestrator_prompt()` — PROJECT.md truncated to last 3000 chars.

**Confidence:** High — same pattern as Session #6 fix; file size is directly observable.

---

**Finding 18 — No Feedback Loop = No Section Learning (Research Validation)**

Research (emergentmind.com 2026, calmops.com agentic architecture 2026) confirms why agents skip structured knowledge sections: "Competing cognitive load — when task complexity is high, agents prioritize primary objective over metadata recording" and "No feedback loop — without reward signal, agents don't learn section importance."

The solution is explicit validation in tool returns creating immediate feedback. This validates Finding 16's fix (populating Validation Commands) AND adds a second layer: `run_health_check` now detects placeholder text and emits an actionable warning ("UPDATE IT NOW: add 'Run tests: `<command>`'") instead of silently returning SKIP. Without this, a future agent could accidentally clear the section and the gate would revert to silently passing.

Additional finding from MIRIX/A-MEM research: modern agent systems use multiple distinct memory types (episodic/semantic/procedural/knowledge-vault) managed by dedicated sub-agents. Current knowledge.md conflates all types into a single flat file. The Mem0 three-tier architecture (arXiv 2504.19413) with explicit section names (Validation Commands, Project Patterns, Known Issues, Lessons Learned) is directionally correct but would benefit from retrieval-based selective loading rather than always-full-file injection.

**Evidence:** Research sources: emergentmind.com memory-mechanisms-in-LLM-agents, calmops.com agentic-ai-architecture-2026, A-MEM arXiv 2502.12110, Mem0 arXiv 2504.19413.

**Change made:** `autoagent/run.py` `run_health_check` — when `test_cmd=None`, check if `## Validation Commands` is still placeholder text → emit actionable warning (not silent SKIP) directing agent to update the section.

**Confidence:** High on the principle; medium on whether the warning will be acted on (agents may still ignore it without a hard gate). Future improvement: make the warning a health score of 2 instead of 3 when Validation Commands is placeholder.
