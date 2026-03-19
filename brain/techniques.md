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
