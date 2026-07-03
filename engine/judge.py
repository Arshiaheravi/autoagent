"""Agent-as-Judge — external session verifier.

Two-channel verdict: deterministic checks (tests, exit code, diff) +
rubric-scored LLM review. Runs as independent evaluator with no shared
context from the session being graded.
"""
import json
import subprocess
from pathlib import Path
from typing import Any

RUBRIC_PROMPT = """You are a code review judge. Score this session diff 0-10.

Criteria:
- 0-3: No meaningful work, trivial/broken changes, or reverted commits
- 4-6: Partial work, unclear value, possible regressions
- 7-10: Clear feature/fix, tests included, production-ready

Session summary: {summary}

Diff:
```
{diff}
```

Respond with ONLY valid JSON: {{"score": N, "reason": "one sentence"}}"""


def deterministic_check(
    tests_passed: bool | None,
    exit_code: int,
    diff_text: str,
    claimed_success: bool,
) -> dict[str, Any]:
    # tests_passed is tri-state: True = ran + passed, False = ran + failed,
    # None = no test suite ran (META/BRAIN/infra sessions). Only a genuine
    # FAILURE rejects; "no tests" must not be conflated with "tests failed",
    # or every non-code session gets a false REJECT.
    diff_nonempty = bool(diff_text and diff_text.strip())
    tests_failed = tests_passed is False
    checks = {
        "tests_pass": tests_passed,
        "exit_code": exit_code,
        "diff_nonempty": diff_nonempty,
    }
    if tests_failed or exit_code != 0 or (claimed_success and not diff_nonempty):
        checks["verdict"] = "REJECT"
    else:
        checks["verdict"] = "PASS"
    return checks


def _call_judge_llm(diff_text: str, session_summary: str) -> dict[str, Any]:
    """Grade a session diff via a fresh, headless Claude CLI call.

    Mirrors the proven-working session invocation in run.py: headless `-p`
    with `--dangerously-skip-permissions`, `--output-format json`, and stdin
    closed. The `json` format is the one run.py exercises successfully in the
    real loop; the CLI *default* format was what hung until the 60s timeout, so
    every verdict fell back to borderline. `json` wraps the reply as
    `{"type":"result","result":"<text>", "is_error":bool, ...}` — we pull
    `.result` out (and tolerate a plain-text reply as a fallback).

    Fails LOUD: on any failure the REAL reason (timeout / non-zero exit +
    stderr / error-result / empty output / no-JSON / parse error) is returned
    in `reason`, so a persistent failure is diagnosable from
    judge_verdicts.jsonl instead of a single opaque string. Never swallows it.
    """
    prompt = RUBRIC_PROMPT.format(summary=session_summary, diff=diff_text[:8000])
    # timeout is generous: a nested `claude -p` spawned while the session's own
    # claude is active contends on the OAuth/token path and can idle ~2 min
    # before responding (measured ~121s). A short timeout was the original
    # silent failure. The clean fix is an SDK-based judge (no nested CLI); until
    # then, 240s lets the real call complete.
    try:
        result = subprocess.run(
            ["claude", "-p", prompt,
             "--model", "claude-sonnet-4-6",
             "--max-turns", "1",
             "--dangerously-skip-permissions",
             "--output-format", "json"],
            capture_output=True, text=True, timeout=240,
            stdin=subprocess.DEVNULL,
        )
    except subprocess.TimeoutExpired:
        return {"score": 5, "reason": "judge LLM timed out after 240s"}
    except Exception as e:  # surface, do not swallow
        return {"score": 5, "reason": f"judge LLM errored: {type(e).__name__}: {e}"}

    if result.returncode != 0:
        err = (result.stderr or result.stdout or "").strip().replace("\n", " ")
        return {"score": 5, "reason": f"judge LLM exit {result.returncode}: {err[:160] or 'no output'}"}

    raw = (result.stdout or "").strip()
    if not raw:
        return {"score": 5, "reason": "judge LLM returned empty output"}

    # Unwrap the --output-format json envelope; fall back to raw stdout if the
    # CLI ever emits the reply as plain text instead.
    reply = raw
    try:
        wrapper = json.loads(raw)
    except json.JSONDecodeError:
        wrapper = None
    if isinstance(wrapper, dict) and ("result" in wrapper or "is_error" in wrapper or "subtype" in wrapper):
        if wrapper.get("is_error") or wrapper.get("subtype") not in (None, "success"):
            detail = str(wrapper.get("result") or wrapper.get("subtype") or "error")
            return {"score": 5, "reason": f"judge LLM error result: {detail[:160]}"}
        reply = str(wrapper.get("result", raw))

    start = reply.find("{")
    end = reply.rfind("}") + 1
    if start < 0 or end <= start:
        return {"score": 5, "reason": f"judge LLM reply had no JSON: {reply[:120]}"}
    try:
        parsed = json.loads(reply[start:end])
    except json.JSONDecodeError as e:
        return {"score": 5, "reason": f"judge LLM JSON parse error: {e}"}

    try:
        score = int(parsed.get("score", 5))
    except (TypeError, ValueError):
        score = 5
    reason = str(parsed.get("reason", "")).strip() or "no reason given"
    return {"score": score, "reason": reason}


def apply_rubric(diff_text: str, session_summary: str) -> dict[str, Any]:
    llm_result = _call_judge_llm(diff_text, session_summary)
    score = llm_result.get("score", 5)
    reason = llm_result.get("reason", "")
    if score < 4:
        verdict = "REJECT"
    elif score <= 6:
        verdict = "ESCALATE"
    else:
        verdict = "ACCEPT"
    return {"score": score, "reason": reason, "verdict": verdict}


def infer_session_signals(session_entry: dict[str, Any]) -> dict[str, Any]:
    """Derive judge inputs from a sessions.json entry whose schema VARIES.

    Some entries omit `success` entirely (brain/infra runs) and some run no
    test suite (`status` = "skip"/absent). The absence of a field is NEVER a
    failure signal — only an explicit `success is False` or a failed suite
    (`status == "fail"`) counts as failure. Reading a missing `success` as
    failure was making the judge REJECT legit sessions at the deterministic
    stage, short-circuiting the rubric so the LLM channel never ran.

    Returns the tri-state tests_passed (True/False/None), an exit_code that is
    1 only on a real failure signal, and a claimed_success flag.
    """
    tests_status = (session_entry.get("tests") or {}).get("status")
    tests_passed = (
        True if tests_status == "pass"
        else False if tests_status == "fail"
        else None
    )
    success = session_entry.get("success")
    failed = (success is False) or (tests_status == "fail")
    claimed = bool(success) if success is not None else (tests_passed is True)
    return {
        "tests_passed": tests_passed,
        "exit_code": 1 if failed else 0,
        "claimed_success": claimed,
    }


def judge_session(
    session_id: str,
    diff_text: str,
    tests_passed: bool,
    exit_code: int,
    claimed_success: bool,
    session_summary: str,
) -> dict[str, Any]:
    det = deterministic_check(tests_passed, exit_code, diff_text, claimed_success)

    if det["verdict"] == "REJECT":
        final_verdict = "REJECT"
        rubric = {"score": 0, "reason": "deterministic check failed", "verdict": "REJECT"}
    else:
        rubric = apply_rubric(diff_text, session_summary)
        final_verdict = rubric["verdict"]

    disagreement = (claimed_success and final_verdict == "REJECT") or \
                   (not claimed_success and final_verdict == "ACCEPT")

    return {
        "session_id": session_id,
        "deterministic": {k: v for k, v in det.items() if k != "verdict"},
        "rubric": {k: v for k, v in rubric.items() if k != "verdict"},
        "verdict": final_verdict,
        "agent_self_claim": claimed_success,
        "disagreement": disagreement,
    }


def write_verdict(verdict: dict[str, Any], outfile: Path) -> None:
    outfile.parent.mkdir(parents=True, exist_ok=True)
    with outfile.open("a", encoding="utf-8") as f:
        f.write(json.dumps(verdict) + "\n")
