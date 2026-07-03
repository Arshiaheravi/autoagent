"""Tests for engine/judge.py — Agent-as-Judge MVP."""
import json
import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock


@pytest.fixture
def tmp_project(tmp_path):
    """Minimal project structure for judge tests."""
    memory = tmp_path / "memory"
    memory.mkdir()
    return tmp_path


def _make_session_entry(session_id="s42", success=True, cost=0.12):
    return {
        "session": session_id,
        "type": "work",
        "success": success,
        "cost_usd": cost,
        "tests": {"before": 10, "after": 12, "status": "pass"},
    }


class TestDeterministicChecks:
    """Deterministic channel — no LLM needed."""

    def test_tests_fail_returns_reject(self, tmp_project):
        from judge import deterministic_check
        result = deterministic_check(
            tests_passed=False,
            exit_code=1,
            diff_text="some changes",
            claimed_success=True,
        )
        assert result["tests_pass"] is False
        assert result["verdict"] == "REJECT"

    def test_empty_diff_when_work_claimed_returns_reject(self, tmp_project):
        from judge import deterministic_check
        result = deterministic_check(
            tests_passed=True,
            exit_code=0,
            diff_text="",
            claimed_success=True,
        )
        assert result["diff_nonempty"] is False
        assert result["verdict"] == "REJECT"

    def test_nonzero_exit_returns_reject(self, tmp_project):
        from judge import deterministic_check
        result = deterministic_check(
            tests_passed=True,
            exit_code=1,
            diff_text="some changes",
            claimed_success=True,
        )
        assert result["exit_code"] == 1
        assert result["verdict"] == "REJECT"

    def test_all_pass_returns_pass(self, tmp_project):
        from judge import deterministic_check
        result = deterministic_check(
            tests_passed=True,
            exit_code=0,
            diff_text="some changes",
            claimed_success=True,
        )
        assert result["tests_pass"] is True
        assert result["diff_nonempty"] is True
        assert result["exit_code"] == 0
        assert result["verdict"] == "PASS"

    def test_no_tests_ran_is_not_a_reject(self, tmp_project):
        # META/BRAIN/infra sessions run no pytest suite -> tests_passed is None.
        # "No tests ran" must not be treated as "tests failed" (the false-REJECT bug).
        from judge import deterministic_check
        result = deterministic_check(
            tests_passed=None,
            exit_code=0,
            diff_text="edited PROMPT.md and a skill file",
            claimed_success=True,
        )
        assert result["tests_pass"] is None
        assert result["verdict"] == "PASS"

    def test_no_tests_but_empty_diff_still_rejects(self, tmp_project):
        # Guard the other side: no tests AND no diff while claiming success
        # is still a REJECT (nothing actually changed).
        from judge import deterministic_check
        result = deterministic_check(
            tests_passed=None,
            exit_code=0,
            diff_text="",
            claimed_success=True,
        )
        assert result["verdict"] == "REJECT"


class TestInferSessionSignals:
    """Derive judge inputs from schema-varying session.json entries."""

    def test_success_true_and_tests_pass(self):
        from judge import infer_session_signals
        sig = infer_session_signals({"success": True, "tests": {"status": "pass"}})
        assert sig == {"tests_passed": True, "exit_code": 0, "claimed_success": True}

    def test_missing_success_but_tests_pass_is_not_failure(self):
        # The real bug: some session entries omit `success` entirely. A missing
        # field must NOT be read as failure (was forcing exit_code=1 -> REJECT).
        from judge import infer_session_signals
        sig = infer_session_signals({"tests": {"status": "pass"}, "summary": "did B3"})
        assert sig["exit_code"] == 0
        assert sig["tests_passed"] is True
        assert sig["claimed_success"] is True

    def test_explicit_success_false_is_failure(self):
        from judge import infer_session_signals
        sig = infer_session_signals({"success": False, "tests": {"status": "pass"}})
        assert sig["exit_code"] == 1

    def test_failed_tests_is_failure(self):
        from judge import infer_session_signals
        sig = infer_session_signals({"tests": {"status": "fail"}})
        assert sig["exit_code"] == 1
        assert sig["tests_passed"] is False

    def test_no_tests_and_no_success_is_not_failure(self):
        # brain/infra session: no suite, no success field -> not a failure
        from judge import infer_session_signals
        sig = infer_session_signals({"type": "brain", "tests": {"status": "skip"}})
        assert sig["exit_code"] == 0
        assert sig["tests_passed"] is None


class TestRubricScore:
    """Rubric scoring — mocked LLM call."""

    def test_low_score_returns_reject(self):
        from judge import apply_rubric
        with patch("judge._call_judge_llm", return_value={"score": 2, "reason": "no real work"}):
            result = apply_rubric(diff_text="trivial change", session_summary="did stuff")
        assert result["score"] == 2
        assert result["verdict"] == "REJECT"

    def test_borderline_returns_escalate(self):
        from judge import apply_rubric
        with patch("judge._call_judge_llm", return_value={"score": 5, "reason": "unclear value"}):
            result = apply_rubric(diff_text="medium change", session_summary="some work")
        assert result["score"] == 5
        assert result["verdict"] == "ESCALATE"

    def test_high_score_returns_accept(self):
        from judge import apply_rubric
        with patch("judge._call_judge_llm", return_value={"score": 8, "reason": "solid feature"}):
            result = apply_rubric(diff_text="good changes", session_summary="built feature X")
        assert result["score"] == 8
        assert result["verdict"] == "ACCEPT"


class TestJudgeSession:
    """Full judge_session integration — both channels combined."""

    def test_deterministic_fail_overrides_rubric(self, tmp_project):
        from judge import judge_session
        with patch("judge._call_judge_llm", return_value={"score": 9, "reason": "great"}):
            verdict = judge_session(
                session_id="s1",
                diff_text="some code",
                tests_passed=False,
                exit_code=1,
                claimed_success=True,
                session_summary="did great work",
            )
        assert verdict["verdict"] == "REJECT"
        assert verdict["disagreement"] is True  # agent claimed success but judge rejected

    def test_full_accept(self, tmp_project):
        from judge import judge_session
        with patch("judge._call_judge_llm", return_value={"score": 8, "reason": "solid"}):
            verdict = judge_session(
                session_id="s2",
                diff_text="real changes here",
                tests_passed=True,
                exit_code=0,
                claimed_success=True,
                session_summary="built feature",
            )
        assert verdict["verdict"] == "ACCEPT"
        assert verdict["disagreement"] is False

    def test_escalate_on_borderline(self, tmp_project):
        from judge import judge_session
        with patch("judge._call_judge_llm", return_value={"score": 5, "reason": "meh"}):
            verdict = judge_session(
                session_id="s3",
                diff_text="some changes",
                tests_passed=True,
                exit_code=0,
                claimed_success=True,
                session_summary="did some stuff",
            )
        assert verdict["verdict"] == "ESCALATE"

    def test_disagreement_flagged_when_agent_claims_success_but_rejected(self, tmp_project):
        from judge import judge_session
        with patch("judge._call_judge_llm", return_value={"score": 2, "reason": "nothing useful"}):
            verdict = judge_session(
                session_id="s4",
                diff_text="tiny change",
                tests_passed=True,
                exit_code=0,
                claimed_success=True,
                session_summary="completed task",
            )
        assert verdict["verdict"] == "REJECT"
        assert verdict["disagreement"] is True
        assert verdict["agent_self_claim"] is True


class TestWriteVerdict:
    """Verdict persistence to JSONL."""

    def test_write_verdict_appends_jsonl(self, tmp_path):
        from judge import write_verdict
        verdict = {
            "session_id": "s99",
            "verdict": "ACCEPT",
            "deterministic": {"tests_pass": True, "exit_code": 0, "diff_nonempty": True},
            "rubric": {"score": 8, "reason": "good"},
            "agent_self_claim": True,
            "disagreement": False,
        }
        outfile = tmp_path / "judge_verdicts.jsonl"
        write_verdict(verdict, outfile)
        lines = outfile.read_text().strip().split("\n")
        assert len(lines) == 1
        parsed = json.loads(lines[0])
        assert parsed["session_id"] == "s99"
        assert parsed["verdict"] == "ACCEPT"

        # Second write appends
        write_verdict(verdict, outfile)
        lines = outfile.read_text().strip().split("\n")
        assert len(lines) == 2
