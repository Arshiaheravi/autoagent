# KILLED: MiroFish Integration Plan

**Killed:** 2026-04-14
**Why preserved:** Same pattern will recur. Future-me needs the lesson, not just the deletion.

## What was proposed

3-phase port of MiroFish (open-source multi-agent swarm sim engine) into autoagency:
1. Zep + GraphRAG memory substrate for personas
2. Pre-mortem simulator as a sibling service
3. OASIS substrate swap for large-N agent scaling

Plus a 5-scenario benchmark suite to measure Phase 1.

## Why it was killed

**Autoagency was already ahead of MiroFish on every axis the plan tried to upgrade:**

1. **Persona memory already exists** — `engine/agent_memory.py` (256 lines), plus `memory/knowledge.md`, `memory/activity_log.md`, `memory/backlog.md`. Gap was ~30 lines wiring `load_agent_memory(ctx, persona_key)` into the stage-1 prompt in `council.py`. Not a Zep/GraphRAG dep.

2. **Pre-mortem / risk prediction already exists** — `engine/cost_predictor.py`, `engine/constraint_checker.py`, `engine/failure_patterns.py`, `engine/empathy_sim.py`. Plan was going to build a `simulator/` subpackage that duplicated 4 existing modules.

3. **Multi-model deliberation already exists, and it's stronger than MiroFish's** — autoagency's 4-brain council (Claude Opus + GPT-4o + Gemini + DeepSeek) is multi-provider cross-model deliberation. MiroFish/OASIS is single-backend agents-in-a-loop. Stacking MiroFish on autoagency would be a downgrade of the deliberation substrate.

4. **Scale wasn't a real requirement** — Phase 3 (OASIS substrate swap) was in service of scaling to 100+ agents, which autoagency doesn't need and doesn't want.

5. **Upstream risk** — MiroFish is a student project (~829-line main file, a few months old). Near-certain abandonment risk for a dep that deep in the stack.

6. **Opportunity cost** — Plan ate 3–6 weeks of runway during the FODECIJAL sprint (cultivOS deadline May 14, 2026).

7. **The benchmark was self-fulfilling** — Scenarios 1–4 measured "did the council follow rules written into CLAUDE.md," not "did memory help." Scenario 5 tested prompt caching, not memory retention.

## The actual useful takeaway (not killed)

**One chore, 2–3 hours, post-FODECIJAL (after May 14):**
Pipe `load_agent_memory(ctx, persona_key)["recent_sessions"][-3:]` into each persona's stage-1 prompt in `council.py`, and have the chairman log its decision back via `save_agent_memory`. Zero new deps. Captures 80% of the real benefit of "persona memory."

That's it. No phases, no substrate swap, no benchmark suite, no GraphRAG.

## The meta-lesson

When Seb brings an exciting new open-source find:
- **Default assumption: autoagency is already ahead.** Multi-brain council + persona memory + cost predictor + failure patterns + empathy sim already cover most pitches. Check the existing `engine/` modules BEFORE proposing integration.
- **Job is to extract 1–2 tactical insights, not propose architecture ports.** "What's the single sharpest idea in this repo that we don't already do?" — not "how do we rebuild our system around it?"
- **Shiny-object detection:** if the pitch requires 3+ phases, a new subpackage, and a new benchmark suite, it's probably a detour from a sprint, not a real upgrade.
- **Read the repo you're proposing to port BEFORE writing the plan.** This plan was built on a WebSearch summary. Unacceptable.
