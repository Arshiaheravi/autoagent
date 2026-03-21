# Brain — Sources Already Read

Add every source you read here so you never re-read it.

## Format
- [URL or paper] — [what it covers] — read [date]

## Sources

- Shinn et al. NeurIPS 2023 (Reflexion) — verbal self-feedback improves accuracy 78.6%→97.1% — read 2026-03-17
- arxiv 2405.06682 — self-reflection improves problem-solving 9-18.5 percentage points — read 2026-03-17
- arxiv 2503.09572v3 (PLAN-AND-ACT) — dynamic replanning lifted WebArena-Lite 9.85%→57.58% — read 2026-03-19
- arxiv 2503.13657v1 (Why Multi-Agent Systems Fail) — 14 failure modes; step repetition + incomplete verification top causes — read 2026-03-19
- Google BATS arxiv 2511.17006 — real-time budget injection 24.6% vs 12.6% task completion — read 2026-03-19
- Microsoft LLMLingua 2023 — 3-20x prompt compression with <5% quality loss — read 2026-03-17
- datagrid.com — Fix AI Agents that Miss Critical Details From Context Windows (2025) — read 2026-03-17
- Liu et al. 2023 (Lost in the Middle) — LLMs attend to beginning/end, middle content 40-60% less reliable — read 2026-03-17
- HuggingFace agents course — Thought: Internal Reasoning and the ReAct Approach — read 2026-03-17
- CSA Agentic AI Identity Management Report 2025 — read 2026-03-17
- anthropic.com/engineering/effective-context-engineering-for-ai-agents — minimal tools, context-as-finite, just-in-time retrieval, compaction patterns — read 2026-03-19
- arxiv 2510.04618 (ACE) — Agentic Context Engineering: evolving playbooks via generate→reflect→curate; +10.6% agent tasks, +8.6% finance benchmarks — read 2026-03-19
- LangChain State of Agent Engineering 2026 — multi-agent write→critique→test→validate cycle; 89% have observability, only 52% have evals — read 2026-03-19
- onereach.ai/blog/best-practices-for-ai-agent-implementations — micro-specialists, minimum permissions, behavioral boundaries — read 2026-03-19
- comet.com/site/blog/few-shot-prompting — few-shot examples narrow output space, reduce hallucinated formats, cost/quality tradeoff — read 2026-03-19
- arxiv 2508.07407 (Self-Evolving AI Agents survey) — comprehensive survey of agent evolution: experience replay, reflection, domain-specific adaptation — read 2026-03-19
- blog.replit.com/decision-time-guidance — keeping coding agents reliable via explicit decision-point instructions — read 2026-03-19
- anthropic.com/engineering/demystifying-evals-for-ai-agents — evals as specifications: define success criteria before coding, not after — read 2026-03-19
- codescene.com/blog/agentic-ai-coding-best-practice-patterns — explicit measurable goals improve coding agent structured planning — read 2026-03-19
- arxiv.org/abs/2502.09601 (CoT-Valve) — parameter-space control of reasoning chain length; short reasoning for easy tasks, long for hard — read 2026-03-19
- anthropic.com/research/building-effective-agents — routing, parallelization, voting, evaluator-optimizer patterns; simplicity-first rule — read 2026-03-19
- arxiv.org/abs/2501.12599 (Kimi k1.5) — define explicit rewards first; distill winning paths into short-form after success — read 2026-03-19
- docs.anthropic.com/en/docs/build-with-claude/tool-use/best-practices — CoT gate before tool calls, strict schema conformance, tool search for large tool sets — read 2026-03-19
- blog.langchain.com/memory-for-agents — background async memory writes keep latency flat while enabling cross-session learning — read 2026-03-19
- engineering.fb.com/2026/03/17/developer-tools/ranking-engineer-agent-rea — Meta REA: hibernate-and-wake checkpoint, Validate→Combine→Exploit 3-phase plan, exploit/explore agent split — read 2026-03-20 — implemented (checkpoint pattern in PROMPT.md)
- anthropic.com/research/measuring-agent-autonomy — confidence self-reporting before irreversible actions; deployment gap (prompts overly restrictive) — read 2026-03-20 — skipped (confidence gates add overhead for this agent)
- arxiv 2510.07841 (TT-SI) — uncertain-case tagging + few-shot injection from weak-spot log; +5.48% accuracy gain on 68x fewer samples — read 2026-03-20 — skipped (requires fine-tune loop; agent is prompt-only)
- yoheinakajima.com/better-ways-to-build-self-improving-ai-agents — experience replay as prompting (successful trajectories → few-shot); ALFWorld 73%→93% — read 2026-03-20 — backlogged
- arxiv 2512.17102 (SAGE) — SKILL_LIBRARY progressive chaining: 59% fewer tokens, 26% fewer steps — read 2026-03-20 — implemented (SKILL_LIBRARY section in PROMPT.md)
- code.claude.com/docs/en/best-practices — context window degradation; CONTEXT_SUMMARY gate at half-full — read 2026-03-20 — implemented (CONTEXT_SUMMARY gate in PROMPT.md)
- promptbuilder.cc/blog/claude-prompt-engineering-best-practices-2026 — self-check block before chaining output; catches format/uncertainty/contradiction errors — read 2026-03-20 — implemented (self-check added to STEP 0)
- github.com/anthropics/skills/skills/webapp-testing/SKILL.md — Playwright reconnaisance-then-action pattern; networkidle wait; screenshot before DOM inspect — read 2026-03-20 — implemented in playwright.md
- github.com/anthropics/skills/skills/skill-creator/SKILL.md — skill creation workflow: intent→interview→write→eval (parallel subagent runs, evals.json, benchmark.json); keep SKILL.md under 500 lines — read 2026-03-20 — skipped (eval infrastructure not present)
- fastercapital.com fintech growth hacking — live signal accuracy widget drives conversion; referral-gated PLAY tier access — read 2026-03-20 — backlogged in backlog.md
- github.com/affaan-m/everything-claude-code/skills/security-review/SKILL.md — comprehensive OWASP security checklist (input validation, XSS, SQL injection, CSRF, rate limiting, sensitive log redaction) — read 2026-03-20 — implemented: merged error-message non-disclosure check into audit.md (Marcus)
- github.com/affaan-m/everything-claude-code/skills/tdd-workflow/SKILL.md — TDD workflow steps; one-assert-per-test, AAA pattern, independent tests, test user-visible behavior — read 2026-03-20 — implemented: merged AAA + one-assert rules into testing.md
- github.com/affaan-m/everything-claude-code/skills/api-design/SKILL.md — REST design: cursor vs offset pagination, 422 for semantic errors, resource naming — read 2026-03-20 — skipped (not immediately applicable; no new public APIs planned)
- claude-code-best-practices (training knowledge) — tool output validation before chaining: verify write succeeded, test passed, route exists before using output in next step — 2026-03-20 — implemented: added to PROMPT.md self-check section
- fintech-push-notification-UX (training knowledge) — push opt-in after 3+ card views; max 1 actionable push/day per user to avoid revocation — 2026-03-20 — implemented: added UX rule to VAPID backlog item
- fintech-SaaS-retention (training knowledge) — personalized weekly digest (user's watchlist changes) outperforms generic market recaps for re-engagement — 2026-03-20 — backlogged: "personalized weekly signal digest" added to backlog.md
- arxiv 2602.16666 (Science of AI Agent Reliability) — post-task confidence self-assessment: agent rates 0-100% and lists uncertain steps after consequential outputs — read 2026-03-20 — skipped (adds overhead, self-critique gate already covers intent verification)
- arxiv 2508.11126 (AI Agentic Programming Survey) — structured failure feedback: when feeding failure back, state "specific failing step + why", not raw error; also CoT selectively (doubles tokens, noise for simple tasks) — read 2026-03-20 — implemented: structured failure articulation added to PROMPT.md WHEN A TOOL CALL FAILS section
- github.com/anthropics/anthropic-cookbook — patterns/agents, extended_thinking, observability sections; tool_evaluation frameworks — read 2026-03-20 — backlogged: fetch patterns/agents for future brain session
- onereach.ai/blog/best-practices-for-ai-agent-implementations — reflection after EACH step (not just end), minimal tool sets per responsibility — read 2026-03-20 — skipped: self-critique gate already covers step-level reflection; tool sets not configurable
- fastlaunchapi.dev/blog/fastapi-best-practices-production-2026 — Gunicorn+UvicornWorker multi-process startup for production; process fault isolation + CPU parallelism — read 2026-03-20 — implemented: pattern added to coding.md; backlogged run.sh update
- zestminds.com/blog/fastapi-deployment-guide — GET /health endpoint pattern checking Redis+external APIs; returns degraded status — read 2026-03-20 — backlogged in backlog.md
- alpaca.markets/learn/how-to-fix-common-trading-api-errors — exponential backoff retry (503/504), immediate re-raise on 401/403, get_open_position before sell — read 2026-03-20 — implemented: pattern added to coding.md; alpaca-py migration backlogged
- alpaca.markets/sdks/python (alpaca-py) — migrate from deprecated alpaca-trade-api to alpaca-py (Pydantic-first) — read 2026-03-20 — backlogged
- github.com/affaan-m/everything-claude-code v1.9.0 — manifest-driven install, documentation-lookup skill, pytorch-patterns skill, SQLite state store — read 2026-03-20 — documentation-lookup backlogged; rest skipped (not applicable)
- madx.digital/learn/growth-saas — guide users to "aha moment" within first session via in-app tooltips — read 2026-03-20 — skipped (email drip already serves onboarding; in-app tooltips low priority)
- saashero.net B2B SaaS benchmarks 2026 — AI-driven personalization +25% conversion using real-time intent signals — read 2026-03-20 — skipped (no ML infra; personalized digest covers this partially)
- refontelearning.com growth hacking 2026 — double-sided referral (both parties benefit); tie to plan upgrade credit — read 2026-03-20 — backlogged: referral program in backlog.md
- github.com/affaan-m/everything-claude-code/skills/verification-loop/SKILL.md — 6-phase verification loop (Build/TypeCheck/Lint/Tests/SecurityScan/DiffReview); structured PASS/FAIL report format; READY/NOT READY gate before commit — read 2026-03-20 — implemented: condensed verification report (STEP 2.5) added to PROMPT.md commit gate
- arxiv 2512.03549 (PARC Self-Reflective Coding Agent) — 2-level self-reflection: local correctness (did step pass?) AND global consistency (is overall plan still valid?); distinct from single-level critique — read 2026-03-20 — implemented: global consistency check (question 4) added to STEP 0 self-critique
- arxiv 2601.01885 (AgeMem) — treat memory ops (store/retrieve/summarize/DISCARD) as explicit agent decisions, not passive accumulation; prevents stale-retrieval and context bloat — read 2026-03-20 — skipped (prompt-only, no active memory infrastructure; knowledge.md pruning is already manual)
- arxiv 2502.18449 (SWE-RL) — anchor error-recovery candidates to known-good solution patterns from past successes (few-shot success templates), not just absence of error — read 2026-03-20 — implemented: "scan knowledge.md for matching RULE before guessing fix" added to WHEN A TOOL CALL FAILS
- arxiv 2601.16280 (Tool Invocation Reliability Diagnostic) — typed failure taxonomy: initialization/parameter/execution/result-interpretation; each category routes to distinct recovery approach — read 2026-03-20 — implemented: 4-category taxonomy added to WHEN A TOOL CALL FAILS
- arxiv 2601.08012 (Verifiably Safe Tool Use) — multi-tool chains need explicit intermediate-result verification (bounds check) before feeding output to next tool — read 2026-03-20 — skipped: already covered by "tool output validation before chaining" in STEP 0
- arxiv 2602.07900 (Rethinking Agent-Generated Tests) — agent-written tests provide minimal value in bug-fixing agents; agents use tests for observation not validation — read 2026-03-21 — skipped: applies to patch-verification in bug-fixing agents (SWE-bench), NOT feature development; our tests are permanent fixtures not debugging tools
- arxiv 2512.12806 (Fault-Tolerant Sandboxing) — transactional filesystem snapshots wrap agent actions in atomic transactions; 100% rollback success, 14.5% overhead — read 2026-03-21 — skipped: requires sandbox infrastructure we don't have; conceptually sound but not implementable in prompt-only agent
- anthropic.com/engineering/effective-harnesses-for-long-running-agents — session initialization ritual: run e2e tests at session START to verify green baseline before picking work; separate init vs continuation prompts; feature-based task lists with passes:false — read 2026-03-21 — implemented: baseline health check added to PROMPT.md step 1
- anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills — Agent Skills: progressive disclosure (metadata→core→supporting); skills can include executable scripts run deterministically; validates our INDEX.md+skill-file architecture — read 2026-03-21 — skipped: architecture already implemented; executable scripts in skills is a future enhancement
- resources.anthropic.com/2026-agentic-coding-trends-report — 8 enterprise agentic coding trends; human-AI collaboration, multi-agent coordination, org-wide adoption — read 2026-03-21 — skipped: enterprise/team focus, no actionable single-agent rules
- zhanymkanov/fastapi-best-practices (GitHub) — dependency injection caching within request scope; error validation in dependencies not routes; custom Pydantic base model for consistent serialization — read 2026-03-21 — skipped: dependency patterns already in use (_require_admin, _require_pro); Pydantic base model would be refactor with no user impact
- github.com/affaan-m/everything-claude-code/skills/agentic-engineering/SKILL.md — 15-min unit rule (each step: independently verifiable + single risk + clear done); cost-aware model routing (Haiku/Sonnet/Opus tier escalation); compact AFTER milestone not during debugging — read 2026-03-21 — implemented: 15-min unit rule + compaction timing added to PROMPT.md
- github.com/affaan-m/everything-claude-code/skills/context-budget/SKILL.md — per-component tokenization (agent descriptions, MCP schemas ~500 tokens each); tiered classification (always/sometimes/rarely needed); prospective capacity planning before adding tools — read 2026-03-21 — skipped: MCP-focused; our skills are already loaded on-demand; no MCP servers in use
- intuitionlabs.ai/pdfs/meta-prompting-llms-crafting-enhancing-their-own-prompts.pdf — meta-prompting: after failed run, LLM critiques and revises its own system prompt; LLMs produce better prompts than humans — read 2026-03-21 — implemented: meta-prompt analysis added to BRAIN_PROMPT.md STEP 1B
- arxiv 2508.11126 (AI Agentic Programming Survey, 2nd extract) — diff-level edit provenance: when tests fail, run git diff to trace specific changed lines to failing assertion; failure-conditioned retrieval: search knowledge by specific function/error name not general scan — read 2026-03-21 — implemented: diff-level provenance + failure-conditioned search added to PROMPT.md recovery section
- arxiv 2602.16666 (Towards a Science of AI Agent Reliability) — pass@k vs pass∧k consistency split; outcome vs trajectory consistency decomposition — read 2026-03-21 — skipped: requires multi-run infrastructure; trajectory consistency is out of scope for single-context agent
