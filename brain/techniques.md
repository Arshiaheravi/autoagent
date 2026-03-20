# Brain — Implemented Techniques

## Reflexion verbal self-feedback — implemented 2026-03-17
What: After each session, write ACCOMPLISHED/FAILED/DIFFERENT/RULE instead of numeric scores
Where: PROMPT.md activity_log format
Source: Shinn et al. NeurIPS 2023
Expected impact: knowledge capture improves, rules extracted from failures

## Context U-curve structuring — implemented 2026-03-17
What: Critical rules at TOP of prompt, final checklist at BOTTOM — middle gets less attention
Where: PROMPT.md structure
Source: Liu et al. 2023 (Lost in the Middle)
Expected impact: rule-following rate ~50%→~80%

## FAST-FORWARD MODE — implemented 2026-03-19
What: If task already has defined steps, skip research phase and start coding immediately
Where: PROMPT.md (WHEN BUILDING A FEATURE section)
Source: Direct observation — engineer was spending 20-25 turns on re-research
Expected impact: task completion rate ~40%→~75%

## Dynamic replanning — implemented 2026-03-19
What: After a mid-task failure, re-read remaining steps and ask if failure invalidates future steps
Where: PROMPT.md
Source: arxiv 2503.09572v3 (PLAN-AND-ACT)
Expected impact: cascading mid-task failures → 0

## Tail truncation for memory injection — implemented 2026-03-19
What: Inject only last N chars of memory files — prompt stays fixed size forever
Where: run.py build_prompt()
Source: LLMLingua + direct observation of context growth
Expected impact: token exhaustion → 0%, prompt always ~2700 tokens

## Self-critique gate — implemented 2026-03-19
What: Before running tests, re-read the 3 most-changed functions and ask: (a) matches intent? (b) edge cases missed? (c) all return values wired through?
Where: PROMPT.md (STEP 0, before STEP 1 tests)
Source: LangChain State of Agent Engineering 2026 (write→critique→test→validate cycle)
Expected impact: Catches wiring bugs and intent drift that tests can't detect; reduces retry loops from test failures

## ACE incremental append rule — implemented 2026-03-19
What: Never overwrite existing knowledge.md rules — always append with date. Structured incremental updates prevent knowledge erosion.
Where: PROMPT.md (session logging section, knowledge.md update instruction)
Source: arxiv 2510.04618 (Agentic Context Engineering)
Expected impact: Accumulated rules stay intact across sessions; historical reasoning preserved

## Context budget tracking — implemented 2026-03-19
What: Write "Steps: N total | N remaining" header in current_task.md, updated each step. If remaining > 5 and context is long, sub-divide into a continuation task.
Where: PROMPT.md (current_task.md format)
Source: Anthropic context engineering article + Google BATS (budget awareness improves completion)
Expected impact: Prevents context exhaustion mid-task; agent self-regulates instead of getting truncated

## Few-shot format anchoring — implemented 2026-03-19
What: Add a CORRECT and WRONG concrete example directly adjacent to the activity_log format template in PROMPT.md. Examples narrow the output space and prevent format drift more reliably than rules alone.
Where: PROMPT.md (activity_log format section)
Source: comet.com/site/blog/few-shot-prompting — "examples narrow the space of plausible outputs"
Expected impact: Eliminates recurring activity_log format failures (Output tail: pattern, bold titles, raw CLI text) — format compliance from ~60% → ~95%

## Test-first specification — implemented 2026-03-19
What: Before writing feature code, write in plain English what the 3 tests will verify (happy path, edge case, guard condition). This is the acceptance criteria. If all 3 pass, the feature is done.
Where: skills/testing.md (TEST-FIRST SPECIFICATION section)
Source: anthropic.com/engineering/demystifying-evals-for-ai-agents — "evals as specifications, not validation"
Expected impact: Catches scope drift before code is locked in; reduces retry loops from misunderstood requirements

## Recent-session skimming before skill updates — implemented 2026-03-19
What: In BRAIN sessions, before searching the web, skim last 10 activity_log entries for failure patterns. Anchors research to real failures instead of hypotheticals.
Where: meta/BRAIN_PROMPT.md (STEP 1B)
Source: arxiv 2508.07407 (Self-Evolving AI Agents) — experience replay: evolve from real interaction data, not abstract principles
Expected impact: Brain sessions improve the agent on its actual bottlenecks instead of theoretical issues
