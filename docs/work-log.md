## 2026-07-05 — Opt-in SDK judge: skip the 117s nested-claude CLI

**Why:** the Agent-as-Judge rubric call (`engine/judge.py:_call_judge_llm`) shells
out to a nested `claude -p`. Measured 117.7s on a trivial diff — standalone, with
no concurrent session claude — so the cost is CLI cold-start + inference, NOT the
OAuth contention the old comment blamed. In the live loop the judge runs in
`post_session_improve` after the session claude has already exited, so contention
never applied. An in-process Anthropic SDK call is the only real fix.

**Changed (`engine/judge.py`):**
- `_call_judge_llm` is now a dispatcher: fast SDK path when a judge key is set,
  else the unchanged CLI path (renamed `_call_judge_llm_cli`).
- `_call_judge_llm_sdk` — `client.messages.create` on `JUDGE_MODEL`, returns the
  parsed rubric, or `None` on any infra failure (import/init/API/empty) so the
  caller falls back to CLI instead of pinning every verdict at 5.
- `_judge_api_key` — `JUDGE_ANTHROPIC_API_KEY` > `COUNCIL_ANTHROPIC_API_KEY` >
  `ANTHROPIC_API_KEY` > None. Opt-in because the SDK bills API rates while the
  session/CLI judge rides the Max plan (no env key by design).
- `_parse_rubric_reply` — single JSON-extraction path shared by SDK + CLI.

**Behavior:** zero change unless a judge key is set — the loop stays on the free
117s CLI path by default. Set `JUDGE_ANTHROPIC_API_KEY` (in `.env` or the
LaunchAgent plist) to switch the judge to a ~5-15s SDK call (trivial per-call
cost; fires only on deterministic-pass sessions).

**Verified:** `test_judge.py` 38 pass (0.47s, hermetic — +12 SDK/dispatch/key
tests, autouse fixture pins existing tests to CLI path); judge+self_improve+
post_session 68 pass. Real-SDK smoke: bad key fails fast (0.7s) → clean CLI
fallback, fail-loud logged. Valid-key SDK latency not measured — no key in env.

## 2026-06-13 — Fix hooks writepath bug: inline `--settings` delivery

**Why:** `engine/run.py` installed Claude Code quality-gate hooks by writing
`project_root/.claude/settings.local.json`. From sandboxed main-thread Claude
Code this write fails; the 2026-06-03 try/except merely swallowed it, so the
gates (gitignore/inspector/syntax/auto_test) silently vanished. Root-cause fix:
deliver hooks inline on the CLI argv, never touch the project tree.

**Changed:**
- `session_hooks.py`: + `generate_hooks_settings_json(ctx)` (= json.dumps of
  generate_hooks_config). `write_hooks_config` retained as a utility but no
  longer called in the session spawn path.
- `engine/run.py`: removed `write_hooks_config(ctx)`; added
  `--settings generate_hooks_settings_json(ctx)` to `claude_args`.
- `session_analytics.py`, `session_helpers.py`: re-export the new helper.
- `test_session_hooks.py`: +2 tests (valid JSON w/ hooks block; matches config dict).

**Verified:** 21 session_hooks + 189 changed-module tests green; CLI v2.1.177
accepts the inline 2KB hooks JSON (`claude --settings <json> mcp list` exit 0);
both engine trees compile + import. Pre-existing unrelated red:
`test_run_py_under_400_lines` (502 lines).

**Scope note:** fix covers the agency path (`autoagent run` → engine/run.py)
only. The top-level `run.py` (legacy `py launcher.py`, used by cultivOS sprints)
never wrote hooks and still runs gate-less — giving it real gates needs the hook
commands rewritten for an absolute engine path + project `PYTHONPATH`; deferred.


## 2026-07-07 — Agentric launch readiness review
Ran a 12-agent review of skills/, templates/agents/, PROMPT-*.md, meta/, docs/, and engine/ architecture against the Agentric multi-tenant launch lens. Verdict: **NOT-READY**, fixable in a focused 1–2 week strip-and-scope sprint. Full prioritized plan (8 P0 blockers incl. a security emergency, 10 P1, 7 P2, 14 quick wins) in `docs/AGENTRIC_LAUNCH_REVIEW.md`. Review only — no source changed.
Reasoning: the engine's tenancy guardrail, prompt hardening, and failure-catalog IP are sound; the blockers are almost all strip-and-scope of past-client (CultivOS/StockCards) content baked into "universal" assets, plus stale model ids and 4 runtime bypasses of the skill gate.
