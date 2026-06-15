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

