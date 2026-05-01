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
    tests_passed: bool,
    exit_code: int,
    diff_text: str,
    claimed_success: bool,
) -> dict[str, Any]:
    diff_nonempty = bool(diff_text and diff_text.strip())
    checks = {
        "tests_pass": tests_passed,
        "exit_code": exit_code,
        "diff_nonempty": diff_nonempty,
    }
    if not tests_passed or exit_code != 0 or (claimed_success and not diff_nonempty):
        checks["verdict"] = "REJECT"
    else:
        checks["verdict"] = "PASS"
    return checks


def _call_judge_llm(diff_text: str, session_summary: str) -> dict[str, Any]:
    prompt = RUBRIC_PROMPT.format(summary=session_summary, diff=diff_text[:8000])
    try:
        result = subprocess.run(
            ["claude", "-p", prompt, "--model", "claude-sonnet-4-6", "--max-turns", "1"],
            capture_output=True, text=True, timeout=60,
        )
        text = result.stdout.strip()
        start = text.find("{")
        end = text.rfind("}") + 1
        if start >= 0 and end > start:
            return json.loads(text[start:end])
    except Exception:
        pass
    return {"score": 5, "reason": "judge LLM call failed — defaulting to borderline"}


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
