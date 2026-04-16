# Brain Techniques — Implemented Improvements

Track what was implemented and where, so it's never re-done.

---

## Cross-cutting assertion gate — generalized consumer-test rule — implemented 2026-04-12 (BRAIN session post-#394)
What: Promoted knowledge.md:196 into PROMPT.md "WHEN BUILDING A FEATURE" as a sibling bullet to the seed consumer-test gate. Rule: whenever a task introduces a NEW tagged APIRouter, Pydantic response model, or ORM+route pair, run `pytest tests/test_openapi_docs.py` (+ any `test_*docs*`/`test_*openapi*`/`test_*routes*`) alongside the feature's own test file BEFORE commit. Frontend FileResponse routes are exempt (knowledge.md:7). MCE crossover: same shape as seed consumer-test gate (#386) — classify your change and run the cross-cutting test files that exercise it from a dimension the feature test doesn't.
Where: autoagent/PROMPT.md (WHEN BUILDING A FEATURE, new bullet right after the seed gate)
Source: session #391 (3ea4f23 shipped red) + session #392 (bf3ce7c hotfix). Rule previously sat in knowledge.md:196 + knowledge.md:522 — long-file low-visibility. Meta-prompt analysis (STEP 1B): the rule EXISTED but was not prominent enough — PROMPT.md is read every session, knowledge.md rules are retrieved by grep. Promotion fixes the visibility gap.
Expected impact: Eliminates the new-router openapi-regression window (one-off 5-min red main per incident). The BRAIN-session MCE synthesis here is that the seed gate and the new-router gate have the SAME STRUCTURE — both are "run the cross-cutting test file that exercises your change from a dimension your isolated test doesn't." Encoding both in PROMPT.md establishes the general pattern so future change classes (new migrations, new middleware, new settings keys) can adopt the same gate shape without a bespoke META fix each time.

---

## Write-ahead log (WAL) marker for ghost-commit prevention — implemented 2026-04-12 (BRAIN session)
What: New step 3.0 in PROMPT.md — sessions now append a `SESSION #N — PENDING` entry to `activity_log.md` BEFORE running `git commit` on the project repo, with task name, files, and test count pre-filled. Step 4.55 finalizes the entry (replacing PENDING with session type, writing the commit SHA) immediately after push. Step 1.5 ghost-detection gains a WAL fast-path: grep for PENDING, cross-reference with `git log`; if commit exists → finalize marker in 2 tool calls; if no commit → delete the PENDING line (abandoned attempt).
Where: autoagent/PROMPT.md (STEP 3 new sub-step 0, new sub-step 4.55, STEP 1.5 WAL fast-path paragraph)
Source: Classic database write-ahead logging (PostgreSQL WAL, ARIES) — adapted from two-phase commit recovery to the two-repo (cultivos + autoagent) transactionality gap. Ghost commits happen because `git commit` lands in cultivos but the log-update target is autoagent — a crash between the two steps leaves a commit with no log. A local-file marker written BEFORE the commit eliminates the window.
Expected impact: Ghost-commit incidents go to zero-cost recovery. Prior cost per ghost: ~15 tool calls backfilling from `git show --stat` + guessing test counts. New cost: ~2 tool calls (finalize the pre-existing marker). Evidence of need: 6+ incidents in activity_log (#294, #296, #297, #363, #369, #371, #386-24d548d). The marker also makes "crash before commit" vs "crash after commit" trivially distinguishable, which the current ghost-detection rule cannot do. Zero extra calls on the happy path — step 4.55 is one Edit.

---

## Claim-pruning safety: 15-min hold-off + banned placeholder timestamps — implemented 2026-04-12 (DEEP session #374)
What: Strengthened the `active_claims.md` stale-claim pruning protocol with three new rules. (1) Minimum 15-minute hold-off — no claim may be pruned until it is at least 15 min old, regardless of other signals, because a session legitimately has zero files written during its read/plan phase. "Zero files written" is NOT independent crash evidence inside that window. (2) `T00:00` and placeholder timestamps are banned at claim-write time; PROMPT.md step 3 now mandates `date -u +%Y-%m-%dT%H:%M` wall-clock capture. When encountering legacy `T00:00` claims, prune protocol forbids interpreting them as "12h old" — use file mtime of `active_claims.md` itself instead. (3) Explicit prune-decision hierarchy: when signals conflict, bias toward NOT pruning (asymmetric downside — missed prune costs zero, wrong prune costs an entire session).
Where: autoagent/memory/active_claims.md (rules 4-7 of pruning protocol) + autoagent/PROMPT.md (STEP 3 claim-write "Wall-clock capture" paragraph)
Source: session #370 incident 2026-04-12 — a racing sibling pruned a <2-min-old claim with reason "12h old, zero files written, no orphans". The claim was a fresh one whose author used `T00:00` as a placeholder; the sibling misread it as a 12-hour-old leftover and invoked the stale-crash rule. The claimer's plan was clobbered mid-session and the session exited as no-op. #367's optimistic write-verify rule handles self-race detection but does not prevent being pruned by a sibling's bad heuristic.
Expected impact: Eliminates the sibling-pruning misjudgment failure mode. Two concrete mechanisms: prevention (wall-clock capture at write time — ambiguous placeholder never exists) + defense (hold-off + hierarchy — even if a legacy placeholder appears, the pruner has hard rules). Combined cost: one `date -u` call at claim time + ~4 extra lines read by DEEP/META sessions during prune decisions. Saves ~25 tool calls per clobbered session per incident (session #370 burned that much).

---

## Optimistic write-verify claim (TOCTOU closure) — implemented 2026-04-12 (BRAIN session #367)
What: PROMPT.md step 3 concurrent session guard now mandates a post-write re-read + `git fetch`/recent-commit scan before starting any file edits. After appending to active_claims.md: re-read the file, fetch, check for sibling claims touching the same task_id/files or fresh contest commits. Later-timestamp sibling (you) exits via concurrent-wake rule. Closes the TOCTOU hole in the previous "append-then-proceed" flow where two sessions could both believe they owned the same task if they appended milliseconds apart.
Where: autoagent/PROMPT.md (STEP 3 concurrent session guard, after the existing remove-line-after-commit rule)
Source: CodeCRDT (arxiv 2510.18893) — 4-step claim protocol: scan → optimistic write → wait for convergence → re-read verify. Validated lock-free "at most one agent per task" mechanism.
Expected impact: Eliminates the claim-race window between active_claims.md append and first edit. Current concurrent-wake exit rule handles the case where current_task.md is overwritten; this rule handles the more subtle case where two sessions both wrote claims in the same ~1-second window and neither exits because neither re-read. Evidence precedent: sessions #337-#340 4/5 collisions (guard wasn't added yet), #348/#355/#358 races all happened because claim was trusted without post-write verification.

---

## Concurrent-wake exit rule — implemented 2026-04-12 (BRAIN session #356)
What: PROMPT.md step 3 now requires an EXIT (not pivot) when current_task.md was idle on read but has been overwritten by another concurrent session before the claim, OR HEAD has gained a commit covering the planned task. current_task.md is treated as a single-slot resource: when N>1 sessions race, only one wins; the others must exit, not pick a third task.
Where: autoagent/PROMPT.md (STEP 3, immediately after SESSION STOP after commit rule)
Source: session #355 cultivOS incident (three sessions raced into the same idle state, #355 burned ~5 min before exiting correctly) + arxiv 2603.05344 OpenDev (write tools serialized; only one mutator per shared resource at a time)
Expected impact: Eliminates the second-most-common waste pattern of the day after orphan sweeps. Saves ~5 min / 25 tool calls per concurrent-race no-op session. The launcher currently has no stagger so multi-session wakes will keep occurring; this rule keeps each one cheap.

---

## No-substitute rule — implemented 2026-04-12
What: PROMPT.md existence check now explicitly bans silent substitution of similarly-named alternatives when a grep returns nothing. Fuzzy substitution masquerading as success is classified as a distinct failure mode from a missing grep.
Where: autoagent/PROMPT.md (WHEN BUILDING A FEATURE — Quick existence check section)
Source: arxiv 2512.07497 (wrong-adaptation-to-missing-values) + session #269 cultivOS incident (WhatsApp simulator duplicate)
Expected impact: Catches the one distinct failure mode the orphan sweep + pre-pick grep don't cover — the agent finds nothing, then acts on a nearby lookalike artifact. Cheap rule, concrete precedent.

## Verbatim recall for load-bearing rules — implemented 2026-04-12
What: PROMPT.md heuristic retrieval now requires quoting a rule VERBATIM from the source file before acting on it when the rule decides an action (ORM column, endpoint path, formula threshold, file path). Paraphrased recall from memory is prohibited for load-bearing claims.
Where: autoagent/PROMPT.md (WHEN BUILDING A FEATURE — after Heuristic retrieval bullet)
Source: arxiv 2604.01599 (ByteRover semantic drift — curator/reasoner mismatch)
Expected impact: Complements the stale-spec check (codebase drift) with the retrieval-side counterpart (memory drift). One grep is cheaper than debugging a misremembered threshold.

## Skill file decontamination — implemented 2026-03-26
What: Replaced all stockcards/fintech references in coding.md, testing.md, agent-patterns.md, audit.md with cultivOS-specific patterns
Where: autoagent/skills/coding.md, testing.md, agent-patterns.md, audit.md
Source: Internal audit — found stale project references from previous project
Expected impact: Agent follows correct import paths, test commands, and domain-specific review criteria

## Agriculture-adapted audit team — implemented 2026-03-26
What: Replaced fintech audit personas (Jordan growth marketer, Chen compliance officer) with agriculture personas (Diego agronomist, Elena rural UX specialist)
Where: autoagent/skills/audit.md
Source: Internal audit — audit team was reviewing for SaaS conversion funnels instead of regenerative agriculture accuracy
Expected impact: Code reviews catch agronomic accuracy issues (wrong thresholds, synthetic recommendations) and rural UX problems (language complexity, phone-first design)

## Security scan in verification pipeline — implemented 2026-03-26
What: Added STEP 1.5 security scan (grep for hardcoded secrets + innerHTML) to the pre-commit verification pipeline, and added security scan line to verification report template
Where: autoagent/PROMPT.md (STEP 1.5 + STEP 2.5 verification report)
Source: everything-claude-code verification-loop/SKILL.md — Phase 5 security scan pattern
Expected impact: Catches hardcoded API keys and XSS vectors before commit, prevents Marcus (security) audit failures

## Backlog enrichment from agriculture research — implemented 2026-03-26
What: Added 3 new tasks to backlog: crop rotation planner (regenerative), irrigation optimization (drought-critical), global error middleware (production readiness). Removed duplicate Dashboard API entry. Renumbered all tasks.
Where: autoagent/memory/backlog.md
Source: WEF regenerative agriculture report, Agmatix AgTech trends 2025, FastAPI production patterns 2026
Expected impact: Next 3 sessions after dashboard work have clear, research-backed tasks that advance both regenerative intelligence and production readiness

## Strategic compaction decision table — implemented 2026-03-26
What: Added compaction decision table to PROMPT.md showing when to compact (research→planning, planning→implementation, implementation→testing, failed approach→new approach) and when NOT to (debugging→fix). Also documented what survives vs what is lost during compaction.
Where: autoagent/PROMPT.md (under CONTEXT_SUMMARY gate section)
Source: everything-claude-code strategic-compact/SKILL.md
Expected impact: Agents compact at the right phase boundaries instead of arbitrary points, preserving critical debugging context while freeing space after completed phases

## ACE curation cycle + brevity bias guard — implemented 2026-03-26
What: Added knowledge.md curation rule (every 10 sessions: merge duplicates, mark superseded, group by topic) with explicit brevity bias guard that preserves domain-specific thresholds/formulas during curation. Added delta update rule for reflexion writing.
Where: autoagent/PROMPT.md (STEP 4 section 8, STEP 0 section)
Source: ACE (Agentic Context Engineering) ICLR 2026 — arxiv 2510.04618
Expected impact: knowledge.md stays lean and organized without losing calibration data (thermal thresholds, drainage multipliers, etc.). Prevents context collapse from iterative rewrites.

## Test impact awareness — implemented 2026-03-26
What: Added note to PROMPT.md STEP 1 about identifying impacted test files before running full suite. Currently informational (cultivOS suite runs <10s) but prepares for future scaling.
Where: autoagent/PROMPT.md (STEP 1)
Source: TDAD (Test-Driven Agentic Development) arxiv 2603.17973
Expected impact: When test suite grows beyond 30s, agents will already know to run targeted tests first for faster feedback.

## Observation masking + context isolation — implemented 2026-03-26
What: Added two context management rules to agent-patterns.md: (1) observation masking — keep last 10 turns intact, old tool outputs are first compaction candidates; (2) multi-agent context isolation — narrow focused prompts for subagents, don't dump full context.
Where: autoagent/skills/agent-patterns.md (CONTEXT MANAGEMENT section)
Source: JetBrains Research blog "Cutting Through the Noise" (Dec 2025)
Expected impact: Sessions maintain reasoning clarity longer by prioritizing recent actions over verbose old tool outputs.

## Knowledge drift failure mode — implemented 2026-03-26
What: Added failure mode #8 "Knowledge Drift" to agent-patterns.md — warns agents to verify knowledge.md rules against current codebase before applying them, since the code may have changed since the rule was written.
Where: autoagent/skills/agent-patterns.md (FAILURE MODES section)
Source: ACE ICLR 2026 (context collapse pattern) + observed risk from 17-session knowledge accumulation
Expected impact: Prevents agents from following stale rules that reference renamed/removed functions or deprecated patterns.

## Backlog enrichment — soil microbiome + ancestral methods + API standardization — implemented 2026-03-26
What: Added 3 new tasks: #7 API response standardization (absorbs old #6), #8 soil microbiome indicators (Nature Food research), #9 ancestral farming methods knowledge base (WEF + traditional Mexican agriculture). Renumbered WhatsApp/voice tasks to #10/#11.
Where: autoagent/memory/backlog.md
Source: Nature Food 2024 (soil microbiome), WEF 2025 (regenerative agriculture), API Design best practices (everything-claude-code api-design skill)
Expected impact: Next sessions have clear, research-backed tasks advancing both regenerative intelligence (North Star pillars 3-4) and API quality.

## Error cascade prevention pattern — implemented 2026-03-27
What: Added failure mode #8 "Error Cascade" to agent-patterns.md with 4-category root cause classification (memory/planning/action/system) and "stop fixing forward, trace back to first divergence" rule.
Where: autoagent/skills/agent-patterns.md (FAILURE MODES section, new #8)
Source: AgentDebug framework (arxiv 2509.25370) — 26% improvement in task success with structured error classification
Expected impact: Prevents wasted cycles patching downstream symptoms when the root cause is an earlier step. Agents now have a concrete taxonomy for classifying errors before attempting fixes.

## Disease detection + anomaly detection backlog tasks — implemented 2026-03-27
What: Added 2 new backlog tasks: #9 disease/pest risk identification from NDVI anomalies, #10 automated field health anomaly alerts. Both with TDD test cases.
Where: autoagent/memory/backlog.md
Source: Frontiers in Plant Science 2024 (UAV disease detection), Nature Scientific Reports 2025 (AgroVisionNet), AgentDebug failure patterns (proactive monitoring)
Expected impact: Strengthens FODECIJAL Cerebro application by demonstrating AI anomaly detection capabilities. Backlog now has 8 autonomous tasks.

## Skill design principles from SWE-Skills-Bench — implemented 2026-03-27
What: Added evidence-based skill design rules to PROMPT.md: abstract guidance over templates, target genuine capability gaps, minimize context bloat (<150 lines), dynamic single-skill selection. Based on finding that 80% of skills provide zero improvement and 3 skills actually degraded performance by -9 to -10%.
Where: autoagent/PROMPT.md (under IF NO RELEVANT SKILL EXISTS)
Source: SWE-Skills-Bench (arxiv 2603.15401) — 49 skills evaluated, only 7 helped
Expected impact: Future skill files will be leaner and more abstract, avoiding the template-anchoring anti-pattern that caused performance degradation in the benchmark.

## Verification scaling rule — implemented 2026-03-27
What: Added tiered self-critique intensity to PROMPT.md Step 0: full (multi-file), light (single-file <20 lines, checks 1+3 only), skip (config/docs). Based on finding that 85-95% of self-verification is confirmatory (not corrective), wasting tokens.
Where: autoagent/PROMPT.md (STEP 0)
Source: Self-Verification Dilemma (arxiv 2602.03485) — EDS framework reduces tokens 9-20.3%
Expected impact: Trivial changes skip unnecessary re-reading, saving 2-5 tool calls per session on simple tasks. Complex changes still get full review.

## Doom-loop detection + stale-read prevention — implemented 2026-03-27
What: (1) Added doom-loop detection to PROMPT.md loop exit conditions: 3-iteration cap per test, 80-tool-call session checkpoint, thrashing detection (undo within 5 calls). (2) Added stale-read failure mode #10 to agent-patterns.md: re-read files if >10 tool calls since last read.
Where: autoagent/PROMPT.md (LOOP EXIT CONDITIONS), autoagent/skills/agent-patterns.md (FAILURE MODES #10)
Source: OPENDEV (arxiv 2603.05344) — stale-read detection + doom-loop cap patterns
Expected impact: Prevents the two most context-wasteful failure modes: infinite fix-retry loops and edits based on stale file state.

## Soil carbon MRV backlog task — implemented 2026-03-27
What: Added backlog task #13: soil carbon tracking with SOC estimation from soil organic matter %, carbon trend computation, Spanish-language report. Lightweight MRV-lite approach using existing soil data.
Where: autoagent/memory/backlog.md
Source: Regrow, Boomitra, InSoil MRV platforms (competitors charging $10-50k). cultivOS can estimate SOC from existing soil analyses at zero marginal cost.
Expected impact: Adds regenerative impact measurement to FODECIJAL application — proves interventions measurably improve soil carbon.

## Memory admission gate — implemented 2026-03-27
What: Added 5-factor admission criteria (future utility, semantic novelty, factual confidence, content type, temporal stability) as a gate before writing RULE entries to knowledge.md. Rules failing criteria 1 (no future utility) or 2 (duplicate) are rejected.
Where: autoagent/PROMPT.md (step 8, reflexion section)
Source: Adaptive Memory Admission Control (arxiv 2603.04549) — 5 complementary factors with content type prior as most influential
Expected impact: Reduces knowledge.md bloat by filtering out one-off observations and duplicate rules. knowledge.md currently has 355 lines — without admission control, it will hit context limits within ~20 more sessions.

## Farmer.Chat WhatsApp reference architecture — implemented 2026-03-27
What: Added Farmer.Chat architecture patterns (RAG + LLM + Whisper voice pipeline + progressive onboarding) to knowledge.md competitor intelligence section. Enriched WhatsApp MVP backlog task (#11) with specific implementation guidance.
Where: autoagent/memory/knowledge.md (WhatsApp Reference Architecture section), autoagent/memory/backlog.md (task #11)
Source: Farmer.Chat paper (arxiv 2409.08916v2) — 830K users, $0.35/farmer, 75% answer rate, 9s response time
Expected impact: When WhatsApp API token becomes available, the build session has a proven architecture to follow instead of designing from scratch. Key insight: translate-process-translate-back outperforms direct multilingual generation.

## Sawtooth context compression — implemented 2026-03-27
What: Replaced linear context growth pattern with explore→consolidate→compress cycle. Every ~15 tool calls, checkpoint findings to current_task.md instead of relying on raw tool outputs in context. Added concrete compression ratios (tool outputs 10:1-20:1, old turns 3:1-5:1, 70% threshold trigger).
Where: autoagent/PROMPT.md (CONTEXT_SUMMARY gate section)
Source: Focus architecture (arxiv 2601.07190) — 22.7% token reduction; Zylos Research 2026 — 26-54% reduction via ACON; SWE-Pruner (arxiv 2601.16746) — 23-38% reduction
Expected impact: Directly addresses context exhaustion before logging — the only recurring failure mode across 54 sessions. Agents now have concrete guidance on when to compress (70% budget, ~15 tool calls) and what to keep vs discard.

## Goal-hint file reading — implemented 2026-03-27
What: Added rule to state reading purpose in one sentence before reading any file, plus use offset+limit to target relevant sections.
Where: autoagent/skills/agent-patterns.md (CONTEXT MANAGEMENT section)
Source: SWE-Pruner (arxiv 2601.16746) — goal hints guide task-specific pruning, 23-38% token reduction
Expected impact: Reduces unnecessary context absorption from large files. Agents read 20 lines instead of 500 when they know what they're looking for.

## Plan granularity guard + over-specification prevention — implemented 2026-03-28
What: Added plan granularity guard to PROMPT.md (5-8 abstract steps, not 15+ micro-steps) and failure mode #11 to agent-patterns.md. Based on finding that agents over-specify 7× more than they omit.
Where: autoagent/PROMPT.md (TASK ROUTING section), autoagent/skills/agent-patterns.md (FAILURE MODES #11)
Source: arxiv 2603.14248 — Why Do LLM Web Agents Fail (hierarchical planning perspective)
Expected impact: Prevents over-detailed plans that anchor implementation and make replanning worse. Plans stay abstract enough to adapt when reality diverges.

## Redundancy check for tool calls — implemented 2026-03-28
What: Added redundancy detection rule to PROMPT.md loop exit conditions: before making a tool call, check if it's semantically similar to one in the last 3 turns. Common patterns: re-reading files, re-running passed tests, re-grepping known results.
Where: autoagent/PROMPT.md (LOOP EXIT CONDITIONS section)
Source: arxiv 2603.19896 — Utility-Guided Agent Orchestration (12% token reduction from redundancy elimination)
Expected impact: Reduces wasted tool calls in exploration and debugging phases. 12% token savings means more context budget for actual implementation.

## Enhanced failure taxonomy — implemented 2026-03-28
What: Added interface misuse and semantic misuse categories to the failure classification in PROMPT.md. Interface misuse = schema violations (malformed JSON, missing fields). Semantic misuse = valid but unproductive calls.
Where: autoagent/PROMPT.md (WHEN A TOOL CALL FAILS section)
Source: arxiv 2603.13404 — Schema First Tool APIs for LLM Agents
Expected impact: More precise failure classification leads to faster recovery. Semantic misuse category catches the common failure mode of making valid but pointless tool calls.

## Verification completeness scoring — implemented 2026-03-27
What: Added 3-level verification assessment (complete/partial/incomplete) with stop conditions (80% completeness, <5% improvement, max 3 cycles) to the verification contract.
Where: autoagent/skills/agent-patterns.md (VERIFICATION CONTRACT section)
Source: Plan-Execute-Verify-Replan (arxiv 2603.11445) — verification gates prevent premature conclusion
Expected impact: Prevents both over-verification (retrying when already done) and under-verification (committing when gaps remain). Stop conditions prevent infinite verify-fix loops.

## Optimization tip category in reflexion — implemented 2026-03-28
What: Added OPTIMIZATION line to reflexion format capturing suboptimal successes — things that worked but could be faster/cleaner. Three tip types (strategy from successes, recovery from failures, optimization from inefficient successes) give complete trajectory coverage.
Where: autoagent/PROMPT.md (step 8, reflexion format)
Source: Trajectory-Informed Memory Generation (arxiv 2603.10600)
Expected impact: Captures a class of lessons currently lost — sessions that succeed but waste time on suboptimal approaches. Rules from optimization tips prevent repeating slow patterns.

## Heuristic-driven rule retrieval — implemented 2026-03-28
What: Added proactive rule scanning before task start — search knowledge.md RULE entries for trigger conditions matching current task type. Selective retrieval by relevance outperforms loading all rules.
Where: autoagent/PROMPT.md (WHEN BUILDING A FEATURE section)
Source: Experiential Reflective Learning (arxiv 2603.24639) — LLM-based heuristic scoring > embedding for retrieval, k=20 optimal
Expected impact: Proactively applies past lessons instead of rediscovering them after a failure. Reduces retry cycles by front-loading relevant knowledge.

## Precision ag competitive positioning — implemented 2026-03-28
What: Added InsideClimateNews criticism analysis to knowledge.md — conventional precision ag hasn't proven environmental benefits, cultivOS's regenerative-first approach is the counter-narrative for FODECIJAL.
Where: autoagent/memory/knowledge.md (competitive intelligence section)
Source: InsideClimateNews (Feb 2026) + Nature portfolio study
Expected impact: Strengthens FODECIJAL grant narrative — cultivOS positions as the antidote to corporate precision ag criticism.

## Atomic action criteria for step quality — implemented 2026-03-28
What: Enhanced step quality bar with 3 formal criteria from Six Sigma Agent: minimality (can't decompose further), verifiability (correctness objectively determinable), determinism (unique correct output). Plus REASONING vs TOOL classification.
Where: autoagent/PROMPT.md (step quality bar section)
Source: Six Sigma Agent (arxiv 2601.22290) — enterprise-grade reliability through decomposed execution
Expected impact: Steps that meet all 3 criteria are more reliably executable. Classification helps set expectations (TOOL steps may fail due to external factors; REASONING steps should be deterministic).

## Red-flag output detection — implemented 2026-03-28
What: Added failure mode #12 to agent-patterns.md: when a step produces unexpectedly long output (>700 tokens) or format violations, discard and re-attempt rather than repair. Long outputs correlate with confusion.
Where: autoagent/skills/agent-patterns.md (FAILURE MODES #12)
Source: MAKER (arxiv 2511.09030) — million-step zero-error framework with red-flagging
Expected impact: Catches confused agent state early. Instead of building on a confused output, forces a clean restart of the step — preventing error cascades from propagating.

## Session invariants for behavioral drift prevention — implemented 2026-03-28
What: Added SESSION INVARIANTS section to PROMPT.md with 3 invariant checks (task scope, file scope, import direction) that must hold before every file-modifying tool call. Based on ABC framework's P,I,G,R structure where invariants (I) bound behavioral drift D* = α/γ.
Where: autoagent/PROMPT.md (new section before LOOP EXIT CONDITIONS)
Source: Agent Behavioral Contracts (arxiv 2602.22302) — formal specification and runtime enforcement for reliable AI agents
Expected impact: Prevents the gradual scope creep and task drift that accumulates in long sessions. The 3 invariants catch the most common drift patterns: starting side tasks, modifying unrelated files, and violating dependency direction.

## Mexico water efficiency data for FODECIJAL — implemented 2026-03-28
What: Added CARLOTA platform data (700 devices, 25,820 ha, 18.7M m³ water saved), CONAGUA precision ag messaging, and Mexico aquifer overexploitation stats (115/653) to knowledge.md competitive intelligence section.
Where: autoagent/memory/knowledge.md (FODECIJAL positioning section)
Source: Yucatan Times (World Water Day 2026), Mexico News Daily (water crisis article)
Expected impact: Strengthens FODECIJAL grant narrative with concrete Mexican water efficiency data. cultivOS positioned as accessible alternative to hardware-heavy corporate solutions like CARLOTA/Bayer.

## DRV function-level security focus — implemented 2026-03-28
What: Added rule to audit.md Marcus checklist: security checks should analyze at function-level scope (individual route handlers, service functions), not broad project-level sweeps. Function-level prompts produce more actionable findings.
Where: autoagent/skills/audit.md (Marcus checklist)
Source: Detect-Repair-Verify (arxiv 2603.00897) — function-level prompts outperform project-level for security detection
Expected impact: Reduces false positives in security audits and produces more targeted, actionable findings. Prevents the "spurious findings prompt unnecessary edits" anti-pattern.

## SERF retryable vs terminal error classification — implemented 2026-03-28
What: Added Step 1.5 to PROMPT.md error handling: classify failures as RETRYABLE (timeout, rate limit, transient) or TERMINAL (auth, missing resource, schema mismatch) before attempting recovery. Only retry retryable failures.
Where: autoagent/PROMPT.md (WHEN A TOOL CALL FAILS section, new Step 1.5)
Source: SERF — Structured Error Recovery Framework (arxiv 2603.13417) — machine-readable error semantics for deterministic self-correction
Expected impact: Prevents wasting 2+ tool calls retrying terminal failures. Agents now have a binary gate before deciding to retry vs fix root cause.

## Budget-aware exploration strategy — implemented 2026-03-28
What: Added budget-aware tool call strategy to PROMPT.md: >70% remaining = explore freely, 30-70% = focus on building, <30% = exploit only (finish current step, checkpoint, stop exploring). Transition from exploration to exploitation as budget depletes.
Where: autoagent/PROMPT.md (after doom-loop detection section)
Source: BAVT — Budget-Aware Value Tree Search (arxiv 2603.12634) — remaining resource ratio as scaling exponent over node values
Expected impact: Prevents context exhaustion by making budget awareness explicit. Agents shift from gathering information to completing tasks as context fills up — the #1 failure mode in long sessions.

## ERR early-step recovery dominance — implemented 2026-03-28
What: Added quantitative rule to doom-loop detection: recovery efficiency at step 2 determines downstream cascade severity (80%+ ES = 60% at step 6, 30% = collapse by step 4). If first 2 fix attempts miss, mental model is wrong — re-read from scratch.
Where: autoagent/PROMPT.md (doom-loop detection section)
Source: ERR measure (arxiv 2601.22352) — Expected Recovery Regret follows a measurable law
Expected impact: Stronger justification for the "stop after 2 failed fixes" rule. Agents now have a quantitative reason (geometric cascade) not just a heuristic.

## PALADIN failure taxonomy expansion — implemented 2026-03-28
What: Added 2 missing failure categories to PROMPT.md: "partial execution" (incomplete outputs needing continuation) and "re-entrant failures" (cascading across turns, references Error Cascade pattern #8). PALADIN achieves 89.68% recovery rate vs 32.76% baseline with 7-category taxonomy.
Where: autoagent/PROMPT.md (failure classification Step 1)
Source: PALADIN (arxiv 2509.25238) — ToolScan 7-category taxonomy
Expected impact: More precise failure classification catches two common patterns that were unnamed: truncated tool outputs and cascading fix failures.

## GCC milestone-triggered checkpointing — implemented 2026-03-28
What: Added milestone-triggered checkpoint rule alongside time-based (every 15 calls) sawtooth compression. Milestone checkpoints capture architectural state (what files exist, what interfaces connect) that time-based checkpoints miss. Agents who checkpoint at milestones develop more disciplined workflows.
Where: autoagent/PROMPT.md (sawtooth compression section)
Source: Git Context Controller (arxiv 2508.00031) — COMMIT/BRANCH/MERGE for LLM agent context
Expected impact: Better session resumption — milestone checkpoints carry more semantic meaning than "here's what happened in the last 15 tool calls."

## Anthropic skill quality standard — implemented 2026-03-28
What: Updated PROMPT.md skill design section with Anthropic's official 500-line SKILL.md limit (up from 150 lines), progressive disclosure for complex skills, and degrees-of-freedom matching (high/medium/low specificity matched to task fragility).
Where: autoagent/PROMPT.md (IF NO RELEVANT SKILL EXISTS section)
Source: Anthropic official skill authoring best practices (platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
Expected impact: Skill files now follow Anthropic's validated guidelines. Progressive disclosure pattern enables complex skills without context bloat. Degrees-of-freedom matching prevents over-specification of flexible tasks and under-specification of fragile ones.

## File-pattern trigger table for automatic skill routing — implemented 2026-03-28
What: Added file-pattern-to-skill mapping table in INDEX.md that routes editing of specific file patterns (e.g. `src/cultivos/api/*.py` → `coding.md` + `security.md`) to the correct skill files automatically, eliminating manual skill selection.
Where: autoagent/skills/INDEX.md (new "File-pattern triggers" section)
Source: Codified Context (arxiv 2602.20478) — trigger tables for automatic agent routing, three-tier knowledge architecture
Expected impact: Agents automatically know which skill to load based on which files they're editing, reducing wrong-skill-selection errors and saving 1-2 tool calls per session on skill lookup.

## Agriculture AI reference architectures — implemented 2026-03-28
What: Added AgriRegion (region-aware RAG) and AgriGPT (Tri-RAG ecosystem) as reference architectures to knowledge.md competitive intelligence section. Added backlog task #27 for region-aware recommendations.
Where: autoagent/memory/knowledge.md (Agriculture AI Reference Architectures section), autoagent/memory/backlog.md (task #27)
Source: AgriRegion (arxiv 2512.10114), AgriGPT (arxiv 2508.08632)
Expected impact: When building multi-region recommendation engine or WhatsApp RAG pipeline, sessions have proven architecture patterns to follow. Region-aware recommendations strengthen FODECIJAL application by showing regional intelligence.

## Observation masking empirical validation — implemented 2026-03-28
What: Added empirical backing to observation masking rule in agent-patterns.md: M=10 observation masking achieves 54.8% solve rate at 52.7% cost reduction vs raw baseline. Added explicit warning against LLM summarization — causes "trajectory elongation" where agents explore unproductive paths longer.
Where: autoagent/skills/agent-patterns.md (CONTEXT MANAGEMENT section)
Source: The Complexity Trap (arxiv 2508.21433) — Qwen3-Coder 480B on SWE-bench Verified
Expected impact: Stronger justification for simple masking over complex summarization. Prevents future sessions from implementing expensive LLM-based context compression that doesn't actually help.

## Single-round reflection rule — implemented 2026-03-28
What: Added rule that one self-critique cycle captures ~90% of repair value. Multi-round reflection has diminishing returns. Do critique once (PROMPT.md Step 0), fix, then move to tests.
Where: autoagent/skills/agent-patterns.md (VERIFICATION CONTRACT section)
Source: Reflection-Driven Control (arxiv 2512.21354) — 9.3% security improvement with single-round reflection
Expected impact: Prevents wasting 2-3 tool calls on redundant re-critique cycles. Agents do one focused critique pass, then trust the tests to catch anything else.

## Backlog enrichment — field-level carbon, rotation, irrigation, comparison widgets — implemented 2026-03-28
What: Added 5 new backlog tasks (#32-#36): soil carbon widget, crop rotation widget, irrigation schedule widget, multi-field comparison view, farm-level carbon summary. All surface existing backend APIs in the frontend.
Where: autoagent/memory/backlog.md
Source: Internal audit — field.js fetches carbon/rotation/irrigation but doesn't render dedicated widgets; farm dashboard lacks field comparison view
Expected impact: Next 5+ sessions have clear frontend integration tasks that demonstrate deeper Cerebro intelligence on the field detail page for FODECIJAL reviewers.

## Dimension-isolated self-critique — implemented 2026-03-29
What: Added DimensionAwareFilter rule to PROMPT.md Step 0: each self-critique check is pass/fail independently — a pass on one does NOT compensate for a fail on another. Prevents high-performing aspects from masking failures.
Where: autoagent/PROMPT.md (STEP 0 self-critique section)
Source: AdaRubric (arxiv 2603.21362) — DimensionAwareFilter achieves r=0.79 human correlation by treating dimensions independently
Expected impact: Self-critique catches failures that would otherwise be hidden by passing dimensions. Prevents the "code works but edge cases are broken" pattern.

## Structural waste awareness + graduated degradation — implemented 2026-03-29
What: Added evict-by-staleness rule to context management: tool results >15 turns old are first eviction candidates. If re-requested content was removed, pin it by writing to current_task.md. Prefer graduated degradation over hard failure. 21.8% structural waste measured in production sessions.
Where: autoagent/PROMPT.md (sawtooth compression section)
Source: Pichay/Missing Memory Hierarchy (arxiv 2603.09023) — demand paging system, 93% context reduction, 0.0254% fault rate
Expected impact: More precise eviction decisions during compaction. "Graduated degradation" mindset prevents sessions from crashing when context is tight.

## Test resilience under code evolution — implemented 2026-03-29
What: Added test resilience rules to testing.md: run existing tests before writing new ones when modifying code, prefer behavioral assertions over syntactic, keep stable baseline tests, verify regression awareness. Based on finding that LLM-generated tests drop to 66% pass rate when code changes.
Where: autoagent/skills/testing.md (new TEST RESILIENCE section)
Source: arxiv 2603.23443 — Evaluating LLM-Based Test Generation Under Software Evolution (66% pass rate, >99% of failures are pattern-matching, not semantic)
Expected impact: Tests survive refactors better. Agents check existing tests first before writing new ones, catching regressions earlier.

## Logical context poisoning failure mode — implemented 2026-03-29
What: Added failure mode #13 to agent-patterns.md: "Logical Context Poisoning" — when topically distinct steps bleed into current reasoning. Fix: when switching subtasks, re-read current_task.md and relevant files for the NEW subtask instead of carrying assumptions.
Where: autoagent/skills/agent-patterns.md (FAILURE MODES section, new #13)
Source: Conversation Tree Architecture (arxiv 2603.21278) — context accumulation degrades response quality progressively
Expected impact: Prevents the subtle bug where debugging context from Step 3 contaminates implementation of Step 4. Agents reset context explicitly when switching subtask types.

## Reasoning-execution gap prevention — implemented 2026-04-08
What: Added session invariant #4 to PROMPT.md: verify current action matches current_task.md plan before executing. Agents that write correct plans but ignore them during execution fail 47% more often.
Where: autoagent/PROMPT.md (SESSION INVARIANTS section, new invariant #4)
Source: YC-Bench (arxiv 2604.01212) — benchmarking AI agents for long-term planning and consistent execution
Expected impact: Catches plan-execution divergence before it compounds. Top performers in YC-Bench maintained strict plan-action alignment.

## Tool necessity gate — implemented 2026-04-08
What: Added "Is this call necessary to advance the current step?" micro-check before every tool call. "More tool use is always beneficial" is empirically false — unnecessary calls waste context.
Where: autoagent/PROMPT.md (LOOP EXIT CONDITIONS section, before redundancy check)
Source: Agentic Tool Use in Large Language Models (arxiv 2604.00835) — comprehensive survey of tool use patterns
Expected impact: Reduces wasted tool calls by prompting necessity assessment before invocation. Complements existing redundancy check (which catches duplicates but not unnecessary-but-novel calls).

## Checkpoint density target — implemented 2026-04-08
What: Added quantified checkpoint density target (5-11 entries per 100 tool calls) to PROMPT.md milestone checkpointing rule. Agents at this density significantly outperform minimal-note agents.
Where: autoagent/PROMPT.md (checkpoint at milestones section)
Source: YC-Bench (arxiv 2604.01212) — scratchpad dominance correlates with task success
Expected impact: Provides a concrete measurable target for checkpointing frequency. Previous rule ("every ~15 tool calls") was approximate; this gives a validated density range.

## Emergency commit rule — implemented 2026-04-08
What: Added "EMERGENCY COMMIT" rule to PROMPT.md: when budget <30% and tests pass, commit immediately without waiting for full verification gate, frontend check, or logging. Ghost detection (step 1.5) backfills missing logs next session.
Where: autoagent/PROMPT.md (budget-aware exploration section)
Source: Internal analysis of sessions #219-#243 (persistent ghost session pattern) + COLLAPSE.md specification (85% threshold)
Expected impact: Directly prevents the #1 reliability problem: sessions completing work but crashing before commit+log. Code committed late > code never committed.

## Failure trajectory elongation detection — implemented 2026-04-08
What: Added failure mode #14 to agent-patterns.md: at 60 tool calls, assess forward progress; failing attempts use 4× resources and produce 12-82% longer trajectories. Emergency-commit if last 10 calls produced no green tests.
Where: autoagent/skills/agent-patterns.md (FAILURE MODES section, new #14)
Source: Inside the Scaffold (arxiv 2604.03515) — source-code taxonomy of 13 coding agent architectures
Expected impact: Earlier detection of failure trajectories. Combined with emergency commit rule, agents exit bad trajectories by committing what works rather than continuing to struggle.

## Test-gating per step — implemented 2026-04-08
What: Added rule to test after each function/route handler, not after all code. Scaffold-level test gating is the primary reliability lever — prompt interventions alone change outcomes by at most 2.6pp.
Where: autoagent/PROMPT.md (WHEN BUILDING A FEATURE section)
Source: Inside the Scaffold (arxiv 2604.03515) — scaffold architecture determines behavior more than prompt engineering
Expected impact: Earlier test feedback catches bugs before they compound. Moves testing from "gate at the end" to "feedback after each step."

## Pre-task backlog duplicate grep gate — implemented 2026-04-10
What: Added mandatory 30-second grep check to PROMPT.md step 3 before committing to any backlog task — grep endpoint path AND 2-3 keywords; if found mark as duplicate and pick next task
Where: autoagent/PROMPT.md (step 3, after "never start a session on a task you can't finish")
Source: Sessions #258 failure pattern (3 duplicate backlog tasks found mid-session) — rule was only in knowledge.md reflexion, not canonical step
Expected impact: Prevents wasted sessions on already-implemented features. 30-second grep at task selection prevents a full context window of re-implementation.

## Spec formula alignment test — implemented 2026-04-10
What: Added rule to PROMPT.md WHEN BUILDING A FEATURE: when spec lists explicit numeric values (point thresholds, weights, formulas), write a test assertion using those EXACT literal numbers BEFORE any implementation
Where: autoagent/PROMPT.md (WHEN BUILDING A FEATURE, after quick existence check)
Source: Session #259 failure (weighted fraction vs direct-point spec mismatch) + arxiv 2604.04226 (100% failure rate from API/type signature mismatch)
Expected impact: Catches formula mismatches at TDD stage, before implementation is written. The literal-value test fails immediately if the formula doesn't match the spec.

## Fail-before verification (TDD mandatory step) — implemented 2026-04-10
What: Added explicit rule to testing.md: after writing tests and BEFORE writing implementation, run pytest to confirm tests FAIL. Unexpected passes before implementation = feature exists or test logic error.
Where: autoagent/skills/testing.md (new section before VERIFICATION CONTRACT)
Source: arxiv 2604.05100 (Edit, But Verify — fail-before/pass-after validation essential for reliable TDD)
Expected impact: Catches tests that pass vacuously (always-true assertions, or feature already implemented). One test run at the right moment prevents submitting useless tests.

## Claude Managed Agents tier + Compaction — implemented 2026-04-10
What: Added Managed Agents (Beta) surface to claude_api.md with code pattern, tutorial notebook links, anthropic>=0.91.0 requirement. Added Server-Side Compaction section. Fixed stale StockCards project reference.
Where: autoagent/skills/claude_api.md (SURFACE SELECTION + new sections)
Source: Anthropic Cookbook managed_agents/ (April 8, 2026) + anthropics/skills claude-api SKILL.md update
Expected impact: When building WhatsApp chatbot or stateful agents, agent has correct architecture tier guidance and code pattern. Prevents using deprecated `budget_tokens` on new models.

## MCE crossover step in BRAIN sessions — implemented 2026-04-10
What: Added Step 1C to BRAIN_PROMPT.md: before searching the web, scan techniques.md for cross-pollination opportunities between existing techniques. Combines two existing rules into a compound rule where the synthesis is more powerful than either alone.
Where: autoagent/meta/BRAIN_PROMPT.md (new Step 1C between Step 1 and Step 1B)
Source: Meta Context Engineering via Agentic Skill Evolution (arxiv 2601.21557) — 5.6-53.8% relative improvement (mean 16.9%) from co-evolving CE skills via agentic crossover
Expected impact: BRAIN sessions become self-compounding — each session can improve the quality of future BRAIN sessions by synthesizing existing techniques, not just adding new ones.

## Two-tier emergency commit (Tier 2 for untested code) — implemented 2026-04-10
What: Added Tier 2 emergency commit to PROMPT.md: when budget <20% and tests haven't been run, stage+commit with "PARTIAL:" prefix instead of letting context die. Tier 1 remains for tested code at <30%.
Where: autoagent/PROMPT.md (EMERGENCY COMMIT section)
Source: Internal META analysis — sessions #249, #253, #259 all crashed BEFORE test-run step; Tier 1 trigger (<30% budget + tests passing) never fired because tests were never run. Root cause: code writing takes too long without test-gating per step.
Expected impact: Partial commits are recoverable by next session's ghost detection. Zero ghost sessions where code is completely lost (only untested code gets PARTIAL prefix).

## Skill decontamination (coding.md + audit.md) — implemented 2026-04-10 (second attempt)
What: Replaced all StockCards/fintech references in coding.md (backend patterns, Alpaca API, 8-step wiring chain) with cultivOS-specific equivalents. Replaced fintech audit personas (Priya/Jordan/Chen) with agriculture personas (Diego agronomist, Elena rural UX, Ana FODECIJAL compliance). Added agent code churn check to Nina checklist.
Where: autoagent/skills/coding.md (full rewrite), autoagent/skills/audit.md (team members 4-6, Nina churn check)
Source: Internal knowledge drift check — March 26 decontamination claimed as implemented but files showed stale references. Rest of World 2026 (AI churn data).
Expected impact: Agent uses correct paths, patterns, and personas when reviewing cultivOS code. Eliminates hallucinated routes/patterns inherited from StockCards project.

## Local agricultural AI FODECIJAL positioning — implemented 2026-04-10
What: Added hyperlocal agriculture principle and Western AI failure data to knowledge.md competitive intelligence. Added Jalisco crop variety knowledge base task to backlog.
Where: autoagent/memory/knowledge.md (Competitive Intelligence section), autoagent/memory/backlog.md (task #126)
Source: Rest of World (Apr 2026) — Western AI models fail because crop recognition data is North American. Rikin Gandhi/FarmerChat: "agriculture is hyperlocal."
Expected impact: FODECIJAL pitch has stronger differentiation: cultivOS built on Mexican/LATAM data from day one. Task #126 makes this concrete.

## FastAPI async SQLAlchemy production rules — implemented 2026-04-10
What: Added three critical async production rules to coding.md: expire_on_commit=False, asyncpg URL scheme warning, connection pool sizing (pool_size=20 + max_overflow=10 per worker).
Where: autoagent/skills/coding.md (new SQLALCHEMY + FASTAPI PATTERNS section)
Source: FastAPI Best Practices Production 2026 (fastlaunchapi.dev)
Expected impact: Prevents silent event loop blocking from wrong asyncpg URL scheme. Prevents connection exhaustion from default pool_size=5 under concurrent load.

## Key-schema assertion before service implementation — implemented 2026-04-11
What: Added rule to PROMPT.md WHEN BUILDING A FEATURE: when a service returns a dict, write an assertion for EXACT key names as the first test before implementing. MCE crossover of "spec formula alignment" + "fail-before verification".
Where: autoagent/PROMPT.md (WHEN BUILDING A FEATURE, after spec formula alignment)
Source: Session #265 incident (service returned `health_delta`, route read `delta` — undetected until runtime) + MCE crossover
Expected impact: Catches service/consumer key mismatch at TDD stage, before any implementation is written. Zero cost: one-line key-presence assertion takes 30 seconds to write.

## Budget-aware checkpoint density increase — implemented 2026-04-11
What: When budget <30%, raise checkpoint density target from 5-11 to 8-11 per 100 calls. Higher density near exhaustion means cleaner compaction recovery. MCE crossover of "budget-aware exploration" + "checkpoint density target".
Where: autoagent/PROMPT.md (Checkpoint at milestones section)
Source: MCE crossover (arxiv 2601.21557 + arxiv 2604.01212)
Expected impact: Sessions near context limit leave better breadcrumbs for next session. The combination makes budget awareness and checkpointing mutually reinforcing.

## Memory stratification rule — implemented 2026-04-11
What: Added explicit memory stratification rule to PROMPT.md context budget section: current_task.md=working, activity_log=episodic, knowledge.md=semantic, backlog/done=operational. Write to the RIGHT store, not the convenient one.
Where: autoagent/PROMPT.md (Context budget section, step 7)
Source: Externalization in LLM Agents: A Unified Review (arxiv 2604.08224) — memory stratification with distinct retention policies
Expected impact: Prevents rules from being buried in activity_log where they won't be retrieved. Prevents task state from polluting knowledge.md with ephemeral facts.

## Collapse prevention thresholds — implemented 2026-04-08
What: Added concrete collapse thresholds to agent-patterns.md context management: 85% = imminent collapse (stop, checkpoint, emergency commit), 70% = build-only mode, >20% output repetition = early collapse signal.
Where: autoagent/skills/agent-patterns.md (CONTEXT MANAGEMENT section)
Source: COLLAPSE.md specification — AI Agent Context Collapse Prevention
Expected impact: Converts vague "context is getting low" to measurable triggers with prescribed actions. Prevents the slow degradation that precedes ghost sessions.

## MCE crossover: budget-adaptive retry cap — implemented 2026-04-11
What: Added budget-adaptive rule to doom-loop detection: when budget <30%, reduce per-test retry cap from 3 to 1. At low budget, first failure → single best-hypothesis fix → emergency commit if still failing.
Where: autoagent/PROMPT.md (LOOP EXIT CONDITIONS, Doom-loop detection section)
Source: MCE crossover — "budget-aware exploration (<30% = exploit only)" + "doom-loop cap (3 iterations)" → combined: exploit constraint applies to retry count too, not just exploration breadth
Expected impact: Prevents the failure mode where an agent at 25% budget burns remaining context on 3 retry attempts for a single test instead of emergency-committing the partial work.

## MCE crossover: file existence check for ghost detection — implemented 2026-04-11
What: Added file existence check step to ghost session detection in PROMPT.md step 2: before concluding "not started yet", check if the task's target files actually exist (using ls or Glob). Files that exist but aren't in git status = untracked code = treat as ghost.
Where: autoagent/PROMPT.md (step 2, ghost detection block)
Source: MCE crossover — "sub-task isolation (treat each step as fresh)" + "ghost session detection" → combining: sub-task isolation means verifying file STATE independently of step checklist state. Sessions #267-#268 had code exist but ghost detection missed it.
Expected impact: Prevents re-implementing code that already exists but wasn't staged. Closes the gap where git status shows "clean" but files were written to non-tracked paths.

## AgentDevel non-regression gate — implemented 2026-04-11
What: Added non-regression gate to PROMPT.md STEP 1: if test count drops after changes (count_after < count_before), treat it as a BLOCKER equivalent to failing tests. A feature that adds 5 tests but loses 3 is net -3 coverage.
Where: autoagent/PROMPT.md (STEP 1 — Run tests, verification gate)
Source: AgentDevel (arxiv 2601.04620) — flip-centered gating treats pass→fail regressions as first-class failures, not side effects. Release engineering discipline applied to agent outputs.
Expected impact: Catches test deletions and silent test collapses (test file refactored away). Ensures every session increases test count monotonically.

## MCE crossover: step-1 fast-fail — implemented 2026-04-11
What: Added rule to PROMPT.md doom-loop section: if the FIRST step of a task fails twice, treat it as BLOCKED immediately (not after 3 retries). Step-1 failures mean the mental model was wrong before starting — the 3-retry cap doesn't apply. Re-read task definition + grep target files from scratch.
Where: autoagent/PROMPT.md (LOOP EXIT CONDITIONS, after Early-step recovery)
Source: MCE crossover — "doom-loop cap (3 retries)" + "early-step recovery (2 misses = wrong model)" → at step 1, there is no "partial progress" to protect, so the threshold collapses to 2. Also: XAI Coding Failures (arxiv 2603.05941) — 43.8% of planning failures preventable by re-grounding before implementation.
Expected impact: Prevents burning 3+ retry attempts on a step-1 assumption failure that already proved wrong after attempt 2. Faster recovery path for the most expensive class of errors.

## MCE crossover: per-step knowledge scan — implemented 2026-04-11
What: Added rule to PROMPT.md WHEN BUILDING A FEATURE: before starting EACH STEP (not just the task), scan knowledge.md for rules matching the step's domain keyword ("ORM", "route", "seed", "service", "test"). Task-level heuristic retrieval misses step-specific constraints.
Where: autoagent/PROMPT.md (WHEN BUILDING A FEATURE, after Heuristic retrieval)
Source: MCE crossover — "heuristic rule retrieval before task" + "sub-task isolation (treat each step fresh)" → apply the heuristic retrieval pattern at step granularity, not just task granularity. MAST FM-2.6: reasoning-action mismatch when agents apply reasoning from task start but miss step-specific constraints.
Expected impact: Catches step-specific rules (e.g., "when adding a seed: always call seeder in app.py startup") that task-level scans miss. One grep per step, 10 seconds each.

## MAST FM-3.1 premature termination guard — implemented 2026-04-11
What: Added premature termination guard to PROMPT.md step 9 (when all steps done): count `- [ ]` items in current_task.md before proceeding to verification. Added as failure mode #13 in agent-patterns.md with grep detection command.
Where: autoagent/PROMPT.md (step 9), autoagent/skills/agent-patterns.md (FAILURE MODES #13)
Source: MAST taxonomy (arxiv 2503.13657) — FM-3.1 premature termination accounts for 8% of all multi-agent system failures. 3rd most common termination failure across 14 failure modes.
Expected impact: Prevents the "task looks done after main implementation but one step (wiring route, seeding data) was skipped" class of bugs. The grep check takes 5 seconds and catches it every time.

## Stale spec detection on task resume — implemented 2026-04-11
What: Added stale spec check to PROMPT.md step 2 (task resume logic): when resuming a task after 1+ sessions, grep for 2-3 key identifiers (ORM class names, route paths, function names) from current_task.md to verify they still exist in the codebase before proceeding.
Where: autoagent/PROMPT.md (step 2, task resume block)
Source: Codified Context (arxiv 2602.20478) — two documented incidents of agents wiring through deprecated code paths due to stale specs. "Treat specifications as load-bearing" — agents trust documentation absolutely.
Expected impact: Catches the "current_task.md references FooModel but it was renamed BarModel last session" failure. Prevents silent errors where code is syntactically correct but semantically wired to deprecated paths.

## Farmer vocabulary backlog task — implemented 2026-04-11
What: Added backlog task #137: Jalisco farmer vocabulary database with 30+ colloquial phrases mapping to formal agricultural terms + recommended actions. GET /api/knowledge/farmer-vocabulary?crop=&symptom=
Where: autoagent/memory/backlog.md (task #137)
Source: Rest of World 2026 (restofworld.org/2026/ai-agriculture-local-data/) — FarmerChat succeeded by training on how farmers "actually speak" (120K+ queries); Western models trained on formal terminology fail in field
Expected impact: Strengthens FODECIJAL demo — cultivOS understands Jalisco colloquial farming language ("se está petateando", "le falta agua", "tiene plaga") that generic Western AI models don't know.

## MCE crossover: budget-gated necessity — implemented 2026-04-11
What: Added 3-tier budget-gated necessity gate to PROMPT.md, combining "tool necessity gate" and "budget-aware exploration": >70% = standard gate, 30-70% = justify in ≤5 words, <30% = SKIP unless directly produces step's done-condition.
Where: autoagent/PROMPT.md (LOOP EXIT CONDITIONS section, after tool necessity gate)
Source: arxiv 2604.02547 behavioral drivers + existing budget-aware exploration pattern (MCE crossover)
Expected impact: Prevents wasted informational reads at low budget, which is the #1 ghost-session enabler.

## Trajectory structure over length — implemented 2026-04-11
What: Added rule to PROMPT.md: agent success is driven by gather→build→validate structure, not by minimizing tool call count. Never sacrifice the three-phase sequence to reduce calls.
Where: autoagent/PROMPT.md (Budget-aware exploration section)
Source: arxiv 2604.02547 — "Trajectory structure over length" as key behavioral differentiator
Expected impact: Prevents sessions that rush implementation without adequate context-gathering, which correlates with higher failure rates.

## AGENTS.md minimalism gate for META sessions — implemented 2026-04-11
What: Added minimalism gate to meta/PROMPT.md "Fix PROMPT.md rules" section: before adding any rule, ask "Would a session DEFINITELY fail without this?" Only add rules with documented failure evidence.
Where: autoagent/meta/PROMPT.md (Fix PROMPT.md rules section)
Source: arxiv 2602.11988 — comprehensive AGENTS.md files reduce success rates and increase cost 20%+; minimal context files consistently outperform comprehensive ones
Expected impact: META sessions stop adding speculative rules that inflate PROMPT.md without improving outcomes. Prevents context overhead accumulation.

## MCE crossover: termination guard + non-regression — implemented 2026-04-11
What: Added combined "done" condition to PROMPT.md step 9: BOTH (a) zero unchecked steps AND (b) test count_after ≥ count_before must hold. If STEP 1 reveals a count drop, re-open the task with a new unchecked step "Fix dropped test(s)".
Where: autoagent/PROMPT.md (step 9, premature termination guard)
Source: MCE synthesis — arxiv 2503.13657 (MAST FM-3.1) + arxiv 2601.04620 (AgentDevel non-regression). These two guards were logically adjacent but not cross-referenced.
Expected impact: Prevents the failure mode where all implementation steps are checked off but a test was silently deleted — the combined gate catches it before commit.

## MCE crossover: pre-step dual-grep — implemented 2026-04-11
What: Added rule to PROMPT.md WHEN BUILDING A FEATURE: before each step, run two greps in one pass — (a) knowledge.md for domain keywords, (b) codebase for class/function/path names named in this step's description. Same time cost as one grep.
Where: autoagent/PROMPT.md (WHEN BUILDING A FEATURE section, after per-step knowledge scan)
Source: MCE synthesis — "per-step knowledge scan" (heuristic retrieval + sub-task isolation) + "stale spec detection on resume". Sessions #267-#268 showed stale spec was only checked at task-start, missing step-level drift.
Expected impact: Catches step-specific stale spec bugs (renamed model, moved function) that a task-level scan misses. Prevents re-implementing already-existing code.

## MCE crossover: budget-depleted test failure → PARTIAL commit — implemented 2026-04-11
What: Added escalation rule to doom-loop detection: at budget <20%, if single retry also fails — stage+commit as PARTIAL with test name in commit message. No third attempt.
Where: autoagent/PROMPT.md (LOOP EXIT CONDITIONS, budget-adaptive retry cap)
Source: MCE synthesis — "budget-adaptive retry cap (<30% → cap=1)" + "Tier 2 emergency commit (<20% → PARTIAL)". The missing link: what to do when the retry also fails at low budget.
Expected impact: Prevents debugging with exhausted context (high confidence wrong hypotheses). Converts a likely-ghost-session into a recoverable PARTIAL commit.

## Vibe-architecting prevention (ARCH DECISION rule) — implemented 2026-04-11
What: Added rule to PROMPT.md WHEN BUILDING A FEATURE: before creating any new ORM model, route shape, or service boundary, add `ARCH DECISION: [what] — [why]` to current_task.md. Explicit decisions resist implicit drift.
Where: autoagent/PROMPT.md (WHEN BUILDING A FEATURE section, after pre-step dual-grep)
Source: arxiv 2604.04990 "Architecture Without Architects: How AI Coding Agents Shape Software Architecture" — prompt wording alone produces structurally different systems. Governance recommendation: decision records.
Expected impact: Future sessions can see WHY an ORM had a particular schema, preventing silent redesigns that break compatibility with existing data.

## LensAgent candidate approach selection — implemented 2026-04-11
What: Added rule to PROMPT.md WHEN BUILDING A FEATURE: before implementing any new service/endpoint, mentally generate 2 alternative approaches (compose-existing vs write-from-scratch) and pick the one with fewer new functions and simpler data flow. Record in current_task.md.
Where: autoagent/PROMPT.md (WHEN BUILDING A FEATURE, after explicit architecture decisions)
Source: LensAgent (arxiv 2604.03691) — forced divergence from local optima improves sampling efficiency
Expected impact: Prevents anchoring to the first idea. Finds simpler composition paths (reusing existing services) instead of rebuilding from scratch, reducing implementation surface and test burden.

## MCE crossover: scale checks together — implemented 2026-04-11
What: Added rule to PROMPT.md: when a change qualifies for "light" or "skip" self-critique, ALSO skip the redundancy check. Both checks scale to the same change scope — one scope assessment waives both.
Where: autoagent/PROMPT.md (LOOP EXIT CONDITIONS, after Redundancy check)
Source: MCE crossover — "verification scaling rule (arxiv 2602.03485)" + "redundancy check (arxiv 2603.19896)" → scope assessment already done for verification, applying it to redundancy check is zero additional cost
Expected impact: Saves 1-2 "is this redundant?" deliberation steps on small changes. Agents don't waste tokens asking both "should I verify?" and "is this redundant?" for a 3-line config edit.

## Memory pruning protocol — implemented 2026-04-11
What: Added periodic pruning rules to PROMPT.md memory admission gate: (a) remove RULE entries older than 30 sessions that haven't been triggered, (b) merge near-duplicates, (c) archive superseded rules to knowledge_archive.md. History-based deletion for rules read 5+ times but never useful. Key finding: indiscriminate memory addition DEGRADES agent performance — smaller curated memory consistently outperforms larger noisy collections.
Where: autoagent/PROMPT.md (step 8, after memory admission gate)
Source: arxiv 2505.16067 — How Memory Management Impacts LLM Agents (experience-following behavior study)
Expected impact: Prevents knowledge.md from growing unboundedly. At 355+ lines, knowledge.md is approaching context limits — pruning protocol gives META sessions concrete guidance on what to remove vs keep.

## Sparse revision validation — implemented 2026-04-11
What: Added quantitative backing to verification scaling rule: "structural mechanisms (checklists, gates, file checkpoints) carry more weight than continuous LLM self-critique" + "conditional revision at ~5% of turns is optimal." Strengthens existing light/skip tiers with empirical evidence.
Where: autoagent/PROMPT.md (STEP 0 scaling rule)
Source: arxiv 2604.07236 — How Much LLM Does a Self-Revising Agent Actually Need? (declared reflective runtime protocol; LLM revision at ~4.3% of turns yields only small non-monotonic change)
Expected impact: Agents spend less time on redundant self-critique. The quantitative backing ("4.3% of turns") gives concrete justification for light/skip tiers rather than relying on heuristic judgment.

## Tool overlap minimization — implemented 2026-04-11
What: Added rule to skill design principles: minimize functional overlap between skill files. If a human can't definitively choose between two skills, neither can the agent. Overlapping skills create ambiguous decision points and waste context.
Where: autoagent/PROMPT.md (IF NO RELEVANT SKILL EXISTS, skill design principles)
Source: Anthropic context engineering guide (anthropic.com/engineering/effective-context-engineering-for-ai-agents) — "curating a minimal viable set improves context management"
Expected impact: Prevents skill file proliferation that leads to wrong-skill-selection errors. Forces skill authors to sharpen WHEN conditions or merge overlapping skills.

## MCE crossover: SERF + ERR linked — implemented 2026-04-11
What: Linked SERF error recoverability classification (retryable vs terminal) with ERR early-step recovery dominance rule. RETRYABLE errors get 2-attempt max with geometric cascade warning. TERMINAL errors get zero retries — immediate root cause fix. Previously these were separate, unlinked rules in PROMPT.md.
Where: autoagent/PROMPT.md (Step 1.5 — Classify recoverability)
Source: MCE synthesis — SERF (arxiv 2603.13417) + ERR (arxiv 2601.22352) → recoverability classification determines retry budget, not just retry/don't-retry binary
Expected impact: More precise retry budgeting. RETRYABLE errors no longer get unbounded retries (capped at 2 with geometric decay reasoning). TERMINAL errors no longer waste even 1 retry attempt.

## Specification failure dominance rule — implemented 2026-04-11 (session #328)
What: Added rule to PROMPT.md spec-formula section noting that 41.8% of autonomous coding agent failures are specification failures (wrong understanding of what to build). Elevates ARCH DECISION + literal-value tests from "nice to have" to #1 failure-prevention lever.
Where: autoagent/PROMPT.md (WHEN BUILDING A FEATURE section, after spec formula alignment rule)
Source: arxiv 2508.00083 — Survey on Code Generation with LLM-based Agents (306 practitioner study)
Expected impact: Reduces the single largest failure class. Forces agent to copy backlog spec verbatim + extract literal assertions BEFORE coding, not after spec drift.

## Quantitative signal extraction for META sessions — implemented 2026-04-11 (session #328)
What: META sessions now extract NUMBERS from activity_log, not just narrative (count of ghost recoveries, tests-run-before-commit ratio, tool calls per task, repeated file reads). A trend you can number is a trend you can fix.
Where: autoagent/meta/PROMPT.md (STEP 1)
Source: ARTEMIS (arxiv 2512.09108) — execution log signal extraction principle
Expected impact: META diagnosis moves from subjective ("repeated failures") to measurable thresholds. Future sessions can compare session N against session N-5 quantitatively.

## Code churn monitor for META sessions — implemented 2026-04-11 (session #328)
What: META sessions run `git log --since=7days` + `diff --stat HEAD~20 HEAD` on agent commits. If >60% of agent-committed files have been re-modified within 7 days, spec specificity is too low → tighten backlog task template (return shape, key names, edge cases) before next WORK session.
Where: autoagent/meta/PROMPT.md (STEP 1)
Source: Investigating Autonomous Agent Contributions in the Wild (arxiv 2604.00917) — agent survival rate < human baseline at 3 days, >60% churn = reassess prompts
Expected impact: Detects the "agent writes code nobody keeps" failure mode early, turns it into a backlog quality signal.

## Regenerative chatbot competitor update — implemented 2026-04-11 (session #328)
What: Added FieldLark (Advancing Eco Agriculture, 19 years of soil-biology data, regenerative-first AI) and Darli (multi-language small-farmer chatbot) to competitor intelligence section. Refined cultivOS differentiator claim: Jalisco-specific TEK + sensor validation is the unique edge, not generic "regenerative AI chatbot".
Where: autoagent/memory/knowledge.md (Competitor Intelligence section)
Source: CropLife (FieldLark announcement 2026), BIS Research (Darli profile)
Expected impact: Audit sessions review recommendations against "what would FieldLark/Darli also ship?" — forces TEK-sensor fusion and Jalisco specificity into feature design instead of generic organic advice.

## Compression paradox — implemented 2026-04-11 (session #331)
What: Added rule to PROMPT.md step 7 (memory stratification block) declaring compression = EVICTION (drop + pin 1-2 line checkpoint), never ABBREVIATION (paraphrase into shorter-but-obscure form). Contradicts the intuitive "shrink to keep" approach. MCE crossover: strengthens sawtooth compression by defining the LEGAL compaction operation.
Where: autoagent/PROMPT.md (step 7, after Structural waste)
Source: arxiv 2604.07502 — Beyond Human-Readable: Rethinking SE Conventions for the Agentic Development Era. Measured: 17.1% input-token reduction via log compression produced a 67.2% net session cost INCREASE because session-to-file ratio grew from 2.3× to 4.7× (model spends reasoning tokens decoding abbreviations on every turn).
Expected impact: Prevents the anti-pattern where agents "save context" by rewriting tool outputs into terse codes that inflate every subsequent turn's reasoning budget. Shifts the optimization target from input-token count to total session cost.

## CLEAR contrastive retrieval — implemented 2026-04-11 (session #331)
What: Added contrastive retrieval rule to PROMPT.md WHEN BUILDING A FEATURE: when scanning knowledge.md / activity_log for a task type, retrieve BOTH the last success AND the last failure on the same task type. The delta is the actionable guidance — a RULE alone is weaker than "what worked vs what failed." Falls back to success-only if no failure example exists.
Where: autoagent/PROMPT.md (WHEN BUILDING A FEATURE, after Heuristic retrieval)
Source: arxiv 2604.07487 — CLEAR: Context Augmentation from Contrastive Learning of Experience via Agentic Reflection. Measured: +8.53pp on AppWorld (72.62% → 81.15%), +8.9% reward on WebShop-40k, via contrastive analysis across m=6 trajectories per task.
Expected impact: Proactively surfaces the specific pitfalls that previously killed similar task types, instead of discovering them mid-session. Strongest on task types with both a prior success and a prior ghost/failure in activity_log (e.g. cooperative endpoints, ghost recovery, seeded knowledge bases).

## Expanded commit message format — implemented 2026-04-11 (session #331)
What: Rewrote skills/git.md commit-message format from 1-line summary to required structure (what+why subject line, 1-2 sentences on decision + rejected alternatives, 1 sentence on constraints/assumptions, test count delta). Also decontaminated git.md stale StockCards references (project path, V2 branch, prefix).
Where: autoagent/skills/git.md (full rewrite)
Source: arxiv 2604.07502 — *commit messages are cheap persistent context for the NEXT session's ghost-recovery and debugging agents*. The 50-char convention was written for humans scanning `git log`; agents can afford to read 5-10 lines and benefit from seeing rejected alternatives without re-running analysis.
Expected impact: Ghost-recovery sessions can identify the task from commit subject alone (faster cross-reference against activity_log); debugging sessions can see WHICH approach was picked and WHY without re-deriving. Also closes the git.md decontamination gap (previous sessions claimed cleanup but git.md still referenced StockCards path).

## Per-session pytest basetemp isolation — implemented 2026-04-11 (session #343 DEEP)
What: Added mandatory `--basetemp=/tmp/pytest-$$` suffix to the test command in skills/testing.md. Concurrent sessions running pytest against the same project previously competed for `.pytest_cache` and the default tmpdir, cascading into flaky fixtures — session #340 explicitly cited "pytest thrashing" as the reason for skipping the non-regression gate, silently disabling one of two mandatory commit checks. Session #342 used `--basetemp=/tmp/pytest-342` as a one-off fix; this makes it standard.
Where: autoagent/skills/testing.md (RULES section test command)
Source: Session #341 META follow-up + session #342 #343 observed failures. No external paper — concrete incident-driven rule. Validated against Agentic Property-Based Testing (arxiv 2510.09907) which isolates 20 concurrent agent workdirs as standard practice.
Expected impact: Zero-cost elimination of the "pytest thrashing → skip non-regression gate" failure chain. Every session runs full suite cleanly under concurrency. Reinstates the AgentDevel non-regression gate as unconditional.

## Stale-claim pruning protocol — implemented 2026-04-11 (session #343 DEEP)
What: Added explicit META/DEEP session pruning protocol to active_claims.md header: for each claim, grep recent commits for task number (committed → prune); if no commit AND >60 min old (crashed → prune + orphan sweep files); never prune claims <45 min old without crash evidence. Previous rule said "can be pruned by any META session" with no HOW — so stale claims accumulated (found: SESSION #343 TASK #200 claim with no commit, ambiguous whether running or crashed).
Where: autoagent/memory/active_claims.md (Rules section)
Source: Session #343 observation — file contained a stale claim with no protocol for when/how to clean it.
Expected impact: active_claims.md stays truthful. Next DEEP session has concrete steps instead of judgment calls, and the orphan sweep gets invoked on the crashed session's files. Closes the loop that #341 META opened (guard prevents collisions; this prunes expired guards).

## Worktree isolation for concurrent WORK sessions — backlogged 2026-04-11 (session #343 DEEP)
What: Backlogged as a future framework change — migrate cultivOS WORK sessions to `git worktree add /tmp/cultivos-<session_N> origin/main` so each session has an isolated working tree, eliminating shared-file races entirely. active_claims.md becomes informational only; the filesystem enforces exclusion. Merge back with a fast-forward push from the worktree, delete worktree on completion.
Where: autoagent/brain/sources.md (backlogged), NOT implemented (requires launcher.py changes to spawn in worktree + cleanup hook)
Source: Citadel harness (github.com/SethGammon/Citadel) — production pattern for concurrent Claude Code agent orchestration. Also validated by Agentic Property-Based Testing (arxiv 2510.09907) at 20 concurrent instances. Our bookkeeping approach (active_claims.md) works but is a weaker proxy — a session that forgets to write its claim still collides.
Expected impact (when implemented): Drop concurrent-collision rate from 4/5 (session #341) and ~0/5 (session #342 after guard) to literal zero. Eliminates the orphan-ghost file class entirely because no two sessions touch the same inode. Enables true parallel throughput.

## MCE crossover: compound pre-claim integrity scan — implemented 2026-04-12 (session #382 DEEP)
What: Collapsed 4 separate sequential claim-time checks (backlog-existence, pre-pick codebase existence, concurrent session guard, recent-commit contest) into ONE compound bash block at PROMPT.md step 3. Template uses `{ ... }` grouping with `---` delimiters so output is one tool call. Structurally prevents the "I skipped the inconvenient check" failure mode that produced sessions #373/#378 phantom task claims, #269 no-substitute, and the #366/#370 TOCTOU incidents.
Where: autoagent/PROMPT.md (step 3, after Backlog-existence check rule)
Source: MCE synthesis — four pre-existing rules were logically adjacent but implemented as separate steps, allowing partial execution. Collapsing eliminates the skip path.
Expected impact: Phantom task claims and stale-task re-implementation go to zero at zero additional cost. One compound tool call replaces 4 sequential calls, cutting pre-claim cost from ~4 calls to 1.

## Router-disjoint replenishment quota — implemented 2026-04-12 (session #382 DEEP)
What: Added mandatory rule to meta/PROMPT.md STEP 3 (Reorder backlog): at every backlog replenishment, verify ≥2 of top-5 unclaimed tasks do NOT touch hot files (api/__init__.py, api/farms.py, api/cooperatives.py, db/models.py). If fewer than 2 router-disjoint tasks exist, META MUST add standalone-router/frontend-only/data-seed/pure-service-refactor tasks before finishing the session. Tag cohort with `REPLENISHMENT-CHECKED [DATE]`.
Where: autoagent/meta/PROMPT.md (STEP 3, after Reorder backlog)
Source: sessions #375/#376/#378/#379 — four consecutive WORK no-ops blocked on identical api/__init__.py 4-way race. Root cause was backlog composition (100% of autonomous tasks required the same hot file), not coordination protocol. Reactive fix by META #380 shipped tasks #213-#218; this rule makes the check proactive.
Expected impact: Zero concurrent-wake no-op cascades >2 in a row. META sessions catch the backlog composition problem BEFORE the WORK cascade occurs. Prevents the documented 4-session-wasted pattern from recurring.

## Compound stage+commit for orphan adoption — implemented 2026-04-12 (session #403 DEEP)
What: Added rule to skills/git.md: for orphan adoption / ghost recovery, collapse `git add`, `git commit`, `git push` into a single `&&`-chained bash call. Closes the sub-5-second race window where a sibling session adopts the same orphan files.
Where: autoagent/skills/git.md (COMPOUND STAGE+COMMIT section)
Source: Session #395 activity_log LESSON — session #395 staged #210 orphans and was racing #397 for the same files; split `add`/`commit` tool calls allowed #397 to commit first in the gap, #395's commit failed "nothing added", wasted entire run.
Expected impact: Orphan-adoption no-op races drop from ~1 per 10 sessions to ~0. Cost: zero — a compound command is cheaper than sequential calls.

## Git Context Controller validation — noted 2026-04-12 (session #403 DEEP)
What: Validated our current_task.md (working) + knowledge.md (semantic) + activity_log.md (episodic) + done.md + sawtooth compaction + milestone checkpoint density already matches the explicit-operation approach described in arxiv 2508.00031 (Git Context Controller: Manage Context like Git). The paper's three primitives — milestone checkpointing, isolated exploration branches, hierarchical retrieval — map 1:1 to our existing patterns (checkpoints → current_task.md write, branches → the Citadel worktree proposal already backlogged from session #343, retrieval → knowledge.md grep). No new edit required; treat as confirmation that the existing stratification is on the arxiv-state-of-the-art path, and resist speculative restructuring.
Where: No file edit — noted here to prevent future BRAIN sessions from re-reading and proposing restructure.
Source: arxiv 2508.00031
Expected impact: Prevents speculative rewrite of the memory stratification. Future BRAIN sessions reading this paper will see this note and skip it.

## Claude Code v2.1.100 features — noted 2026-04-12 (session #403 DEEP)
What: Surveyed April 2026 Claude Code changelog. Most relevant for our harness: (a) `MCP_CONNECTION_NONBLOCKING=true` for -p mode skips the MCP connection wait (would help session startup if launcher.py used MCP — verified via grep that launcher.py/run.py do NOT reference MCP, so this is a noop for us). (b) Fixed --resume chain recovery bridging into unrelated subagent conversations (we don't use subagents in autoagent, so noop). (c) `defer` permission decision for PreToolUse headless pause/resume — would let auto-sessions pause on ambiguous decisions but requires launcher refactor, not a minimum-viable change. Conclusion: no actionable changes for this DEEP session; rechecking changelog every BRAIN session remains worthwhile.
Where: No file edit — noted here for next BRAIN session.
Source: Claude Code v2.1.100 changelog
Expected impact: Prevents re-evaluation of the same changelog next BRAIN session. The actionable-when-launched-refactored items (defer, MCP nonblocking) are parked until launcher.py gets a major revision.

---

## Periodic plan reminder — implemented 2026-04-16 (BRAIN session #422)
What: Added periodic plan re-read rule to PROMPT.md checkpoint section: every ~15 tool calls, re-read current_task.md to refresh the plan in working memory. Without periodic reminders, agents revert to internalized training workflows and deviate from stated plans. Suboptimal plans harm more than no plan — if plan feels wrong, update it first. Combines with session invariant #4 (per-action alignment check) — the invariant checks each action, this rule refreshes the full plan context periodically.
Where: autoagent/PROMPT.md (checkpoint section, new "Periodic plan reminder" paragraph after milestone checkpointing)
Source: arxiv 2604.12147 — "From Plan to Action: How Well Do Agents Follow the Plan?" (16,991 trajectories from SWE-agent across 4 LLMs on SWE-bench Verified + Pro)
Expected impact: Reduces plan deviation in long sessions. The paper found periodic reminders specifically mitigate plan violations. Our sessions average ~60 tool calls — this means ~4 plan refreshes per session, each costing one Read call (~0.5s). The combination with invariant #4 creates a two-level compliance check: continuous (invariant) + periodic (full re-read).

---

## MCE crossover: per-step non-regression count — implemented 2026-04-16 (BRAIN session #422)
What: Added per-step non-regression count check to the "test after each function" rule in PROMPT.md. Before each step, note test count; after running tests, verify count_after >= count_before. If count dropped mid-session (test silently deleted or broken), treat as BLOCKER before continuing. Previously non-regression was only checked at final STEP 1 verification gate — catching it at step granularity prevents building on a silently degraded test suite.
Where: autoagent/PROMPT.md (WHEN BUILDING A FEATURE, appended to "Test after each function" bullet)
Source: MCE crossover — "test-gating per step" (arxiv 2604.03515) + "AgentDevel non-regression gate" (arxiv 2601.04620) → apply the non-regression count check at per-step test runs, not just session-end. The two rules were logically adjacent but operated at different granularities.
Expected impact: Catches mid-session test count drops before they compound. Zero additional tool calls — the count is visible in pytest output already being read. Closes the gap between per-step test-gating (which checked pass/fail but not count) and non-regression (which checked count but only at the end).

---

## Claude Code v2.1.108 prompt caching — backlogged 2026-04-16 (BRAIN session #422)
What: Claude Code v2.1.108 (Apr 14, 2026) added `ENABLE_PROMPT_CACHING_1H` env var to extend prompt cache TTL from 5 minutes to 1 hour. Our sessions run every 2 hours with large boot prompts (~30K tokens). Setting this env var before spawning `claude -p` in run.py would keep the boot prompt cached across concurrent session spawns and close-together reruns.
Where: Backlogged as task #245 in autoagent/memory/backlog.md (requires run.py change)
Source: Claude Code v2.1.108 changelog (releasebot.io/updates/anthropic/claude-code)
Expected impact: Reduced input token cost for the bootstrap prompt on overlapping/concurrent sessions. One-line change in run.py but needs version verification first.
