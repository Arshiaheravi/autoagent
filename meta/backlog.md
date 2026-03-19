# Meta-Agent Improvement Backlog

Auto-generated and self-managed. Meta-agent adds/removes items autonomously.

## High Priority
- [x] **[H2] Replace 10-role identity list with specialist decision procedure** — DONE Session #3: replaced with `## SPECIALIST DECISION PROCEDURE` (7 if-then routing rules). CSA 2025 — 80% multi-role agent failure rate.
- [x] **Restructure SYSTEM_PROMPT for context U-curve** — DONE Session #3: Critical Rules at TOP, FINAL CHECKLIST at BOTTOM. Research: 40-60% accuracy drop for middle instructions.
- [x] **Make QA a mandatory pre-commit gate in Phase 3** — DONE Session #2: HEALTH CHECK GATE added. `run_health_check` required before any `git commit`.
- [x] **[H-META-007] Handle quota exhaustion: detection** — DONE Session #4: added `_is_quota_error()` to all 6 agent files + run.py NorthStar loop. Sessions now label quota hits instead of silently recording them as successes.
- [x] **[H1] Context truncation to prevent quota exhaustion** — DONE Session #6: north_star (→4000), hypotheses (→3000), decisions (→2000), backlog (→3000) in orchestrator; knowledge.md (→5000) in build_context(); removed duplicate Loop Detection + Fabrication Prevention sections from SYSTEM_PROMPT bottom (~400 tokens). Root cause: files grew to 15,000+ chars with no truncation.
- [x] **[Finding 16] Fix run_health_check structural bypass** — DONE Session #7: populated knowledge.md ## Validation Commands with regex-matching test command; updated Phase 6 Step A to name sections explicitly. Root cause: health gate always returned 3/3 (green) because Validation Commands was placeholder text; pre-commit tests never ran for 9 sessions.
- [x] **[Finding 17] Add PROJECT.md truncation in orchestrator** — DONE Session #7: PROJECT.md (9.4KB, ~2350 tokens) now truncated to last 3000 chars in build_orchestrator_prompt(). Was missed in Session #6 context truncation pass.
- [x] **[Finding 19] Fix engineer front-loading anti-pattern** — DONE Session #8: added FAST-FORWARD MODE to engineer.py — when `current_task.md` has `- [ ]` steps, skips Phase 1+2 and jumps directly to implementation. Added TURN BUDGET RULE at TOP of prompt. Root cause: engineer was consuming 20-25 tool calls on research/reading already done by orchestrator, leaving insufficient budget for 9-step tasks like H36+H37.
- [x] **[Finding 21] Fix single-agent path FAST-FORWARD MODE** — DONE Session #9: `build_context()` now detects `- [ ]` in current_task.md and injects "⚡ FAST-FORWARD MODE" with SKIP instructions; SYSTEM_PROMPT Phase 1+2 made conditional. Mirrors engineer.py fix from Session #8. Root cause: single-agent path still had "ALWAYS research first" mandate.
- [x] **[Finding 22] Populate knowledge.md Project Patterns + Known Issues** — DONE Session #9: replaced placeholders (10+ sessions old) with 9 real patterns + 7 real gotchas from actual codebase knowledge. Validation Commands already fixed in Session #7; this completes all placeholder sections.
- [x] **[H-META-NEXT] Update quality dimension labels** — DONE Session #10: growth_metrics.json meta_improvements now uses "task completion rate" as the primary dimension label. Updated quality_score_history note for accuracy. LOW EFFORT, HIGH CLARITY.
- [ ] **[H-META-NEXT] Task-aware selective context loading** — Future: instead of tail-truncating all files uniformly, load only context sections relevant to the task type (engineer session → skip researcher findings; researcher session → skip code patterns). LLMLingua-style selective loading. MEDIUM IMPACT.
- [ ] **[Anthropic 2026] Tool Result Clearing** — Anthropic context engineering docs (2026): "removing redundant tool outputs from message history once they've been referenced is one of the safest lightest touch forms of compaction." Add post-read context pruning: after reading a file, mark it as read so agent doesn't re-read in same session. LOW EFFORT, MEDIUM IMPACT.
- [ ] **[Mem0] Three-tier memory architecture** — Core/Recall/Archival separation (arXiv 2504.19413: 26% accuracy boost). Currently all memory types load regardless of relevance. Implement retrieval-based archival loading in build_context() — load knowledge.md sections by keyword relevance to current task, not always-full-file. HIGH IMPACT (future session).
- [ ] **[LLMLingua] Prompt compression for retrieved context** — Microsoft LLMLingua achieves 20x compression with <5% quality loss. Apply to web search results before injecting into agent context. MEDIUM IMPACT (future session).
- [ ] **Add structured activity logging** (AutoGen Galileo): every agent action should emit structured log entry with retry_count, tool_name, success, duration_ms. Current activity_log.md is plain markdown — can't diagnose production failures.
- [ ] **Improve orchestrator diagnosis: make bottleneck detection more precise** — Add specific diagnostic questions: "Is the North Star stagnant? Is the backlog empty? Is the test suite failing? Is push failing?"
- [ ] **Verify push failure recovery is actually used** — After 5 sessions, check if `push_failed` or `pull --rebase` appear in activity_log. If not, H1 change didn't help (wrong diagnosis).
- [ ] **Add specialist: Security Auditor agent** — check for vulnerabilities in shipped code

- [x] **[Finding 23] Dynamic Replanning in Phase 3.5** — DONE Session #10: Added REPLAN CHECK as step 2 in Phase 3.5 — after health check fails, agent must re-read remaining current_task.md steps and ask if this failure invalidates any future step before fixing. Research: arxiv 2503.09572v3 — dynamic replanning lifted WebArena-Lite 9.85% → 57.58%.
- [x] **[Finding 24] Enforce task_complete gate structurally** — DONE Session #9: task_complete now calls run_health_check internally and BLOCKS if "HEALTH CHECK FAILED" in result (run.py lines 1120-1135). Backlog was incorrect — this was already implemented.
- [ ] **[Finding 25] Observation-only memory compression** — Strip verbose tool outputs from rolling context after they've been acted on; retain only 1-2 line observation summaries. Research: arxiv 2508.02694 — 47% token reduction, 96.7% performance retained. HIGH EFFORT, HIGH IMPACT (future session).
- [ ] **[Finding 25] Cap per-subtask turn ceiling at 8** — Current TURN BUDGET RULE is session-wide (100 calls). Research shows capping per SUBTASK at 8 steps improves cost-efficiency without accuracy loss. Add per-step counter to update_current_task tracking. MEDIUM EFFORT, MEDIUM IMPACT.
- [x] **[Finding 27] BATS Real-Time Budget Injection** — DONE Session #10: Injected `[BUDGET: N tool calls remaining]` into every tool_results turn message in run.py turn loop. Research: Google BATS (arxiv 2511.17006) — 24.6% vs 12.6% task completion (2×) from real-time budget awareness vs static. LOW EFFORT, HIGH IMPACT.

## Medium Priority
- [ ] Implement MCTS-style task selection (score tasks by expected value × confidence)
- [ ] Build prompt regression test suite (run before/after any SYSTEM_PROMPT change) — requires structured logging first
- [ ] Research: Tree of Thought (Yao et al., 2023) — multi-path reasoning for complex architectural decisions
- [ ] Add explicit debate resolution step — orchestrator must rule on any open debates before selecting agents
- [x] **Add Phase 6 verbal Reflexion** — DONE Session #2: replaced numeric 1-3 scores with 4-question Reflexion template (ACCOMPLISHED/FAILED/DIFFERENT/RULE). Shinn et al. NeurIPS 2023.
- [ ] **Difficulty-aware model routing** (arxiv 2509.11079) — route simple file edits to haiku, complex multi-file refactors to opus. Currently model is session-global.
- [x] **Enforce mandatory `Thought:` prefix** (ReAct best practice) — DONE Session #3: added as RULE 4 in CRITICAL RULES block at TOP of SYSTEM_PROMPT. Structured format: (known / unknown / why this action over alternatives). Source: HuggingFace agents course.

## Research Queue
- [x] "Reflexion" paper by Shinn et al — summarized in findings.md Research Library
- [x] "AutoGen" multi-agent framework patterns — summarized in findings.md
- [x] Karpathy's notes on autonomous agents — autoresearch + simplicity criterion already implemented
- [x] LLM agent failure modes 2025 — EmergentMind agentic upward deception, context U-curve, loop patterns
- [x] Multi-agent orchestration patterns 2025 — AgentOrchestra, hierarchical architecture, Verifier pattern
- [ ] "Constitutional AI" self-critique techniques — potential improvement to Phase 6 verbal reflection
- [ ] Latest Anthropic model card for Claude — check for new capabilities to leverage
- [ ] "Tree of Thought" paper (Yao et al., 2023) — structured multi-path reasoning for complex tasks
- [ ] LLMLOOP (ICSME 2025) — automated feedback loops for LLM-generated code

## Completed
- [x] **Benchmark SYSTEM_PROMPT Phase 5 vs two-repo git policy** — Found critical contradiction. Fixed in `run.py` with 5-point recovery tree. Session #1 — 2026-03-17.
- [x] **Research 2026 agent architectures** — Reflexion, ReAct, AutoGen, Voyager, AgentOrchestra, agentic upward deception patterns all reviewed. Findings logged in `meta/findings.md`. Session #1 — 2026-03-17.
- [x] **Initialize meta/ tracking infrastructure** — Created `benchmarks/2026-03-17.md` and `experiments/2026-03-17-git-push-recovery.md`. Session #1 — 2026-03-17.
- [x] **Add loop detection to SYSTEM_PROMPT** — Fingerprint (tool, input, output) after every call; stop + escalate at 3 repeats. Research: AutoGen/Osmani. Session #1 — 2026-03-17.
- [x] **Add fabrication prevention rule to SYSTEM_PROMPT** — Explicit rule: never write DONE or PASS if state is actually failure; always report what DID fail. Research: EmergentMind agentic upward deception. Session #1 — 2026-03-17.
