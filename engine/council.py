#!/usr/bin/env python3
"""LLM Council — multi-model decision support.

Default mode asks each available model for one integrated executive
review, then has the council peer-rank and synthesize the strongest
answer. Legacy persona fan-out still exists for cases that benefit from
explicit role separation.

Usage:
    from council import convene_council
    result = convene_council("Should we deploy this migration to prod?")
    print(result["synthesis"])  # Chairman's final answer
    print(result["rankings"])   # Aggregate peer rankings

Architecture:
    Stage 1: multiple model-level reviewers answer independently
    Stage 2: each reviewer ranks the anonymized responses
    Stage 3: chairman synthesizes with full context
"""
import json
import logging
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

try:
    from council_usage import record_council_call
except ImportError:
    def record_council_call(*args, **kwargs):  # type: ignore[misc]
        pass


def _find_claude() -> str:
    found = shutil.which("claude")
    if found:
        return found
    return "claude"


def _call_claude(prompt: str, max_turns: int = 1, timeout: int = 120) -> str:
    """Call Claude. Prefer CLI subprocess (Max-plan billing); fall back to
    Anthropic API only if CLI unavailable or fails. Reason: Seb is on Max 20x
    plan — CLI bills against the Max bucket (~free at his usage), API bills
    real dollars. ANTHROPIC_API_KEY is popped from the subprocess env to
    prevent the CLI from upgrading itself to API billing (see memory note
    feedback_terminal_claude_api_billing.md, 2026-04-14 incident)."""
    claude = _find_claude()
    if shutil.which("claude") or os.path.exists(claude):
        env = os.environ.copy()
        env.pop("ANTHROPIC_API_KEY", None)
        try:
            result = subprocess.run(
                [claude, "-p", prompt, "--max-turns", str(max_turns),
                 "--output-format", "text"],
                capture_output=True, text=True,
                encoding="utf-8", errors="replace",
                timeout=timeout,
                cwd=str(Path.home()),
                env=env,
            )
            if result.returncode == 0 and result.stdout.strip():
                return result.stdout.strip()

            stderr = (result.stderr or "").strip()
            stdout = (result.stdout or "").strip()
            logger.warning(
                "Claude CLI council call failed with code %s: %s",
                result.returncode,
                stderr or stdout or "no output",
            )
        except (subprocess.TimeoutExpired, Exception) as e:
            logger.warning("Claude CLI council call exception: %s", e)

    if os.environ.get("ANTHROPIC_API_KEY"):
        logger.info("Falling back to Anthropic API for council call")
        return _call_claude_api(prompt, timeout=timeout)
    return ""


def _call_claude_api(prompt: str, timeout: int = 120) -> str:
    """Call Anthropic Messages API directly and return text response."""
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not api_key:
        logger.debug("ANTHROPIC_API_KEY not set — skipping Anthropic API fallback")
        return ""
    try:
        import requests

        resp = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json={
                "model": os.environ.get("ANTHROPIC_COUNCIL_MODEL", "claude-opus-4-7"),
                "max_tokens": 900,
                "temperature": 0.7,
                "messages": [{"role": "user", "content": prompt}],
            },
            timeout=timeout,
        )
        data = resp.json()
        if not resp.ok:
            logger.warning(
                "Anthropic API council call failed with %s: %s",
                resp.status_code,
                data.get("error", {}).get("message", "unknown error"),
            )
            return ""

        texts = [
            block.get("text", "").strip()
            for block in data.get("content", [])
            if isinstance(block, dict) and block.get("type") == "text" and block.get("text", "").strip()
        ]
        usage = data.get("usage", {})
        record_council_call(
            model=os.environ.get("ANTHROPIC_COUNCIL_MODEL", "claude-opus-4-7"),
            input_tokens=usage.get("input_tokens", 0),
            output_tokens=usage.get("output_tokens", 0),
        )
        return "\n".join(texts)
    except Exception as e:
        logger.warning("Anthropic API council call failed: %s", e)
        return ""


def _call_codex(prompt: str, timeout: int = 60) -> str:
    """Call OpenAI via API. Returns text response."""
    api_key = os.environ.get("OPENAI_API_KEY", "")
    if not api_key:
        logger.debug("OPENAI_API_KEY not set — skipping Codex council member")
        return ""
    try:
        import requests
        resp = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={"model": os.environ.get("OPENAI_COUNCIL_MODEL", "gpt-5.5"),
                  "messages": [{"role": "user", "content": prompt}],
                  "max_tokens": 600, "temperature": 0.7},
            timeout=timeout,
        )
        data = resp.json()
        usage = data.get("usage", {})
        record_council_call(
            model=os.environ.get("OPENAI_COUNCIL_MODEL", "gpt-5.5"),
            input_tokens=usage.get("prompt_tokens", 0),
            output_tokens=usage.get("completion_tokens", 0),
        )
        return data.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
    except Exception as e:
        logger.warning("Codex council call failed: %s", e)
        return ""


def _call_gemini(prompt: str, timeout: int = 60) -> str:
    """Call Gemini with a reliability-first model order."""
    api_key = os.environ.get("GEMINI_API_KEY", "")
    if not api_key:
        logger.debug("GEMINI_API_KEY not set — skipping Gemini council member")
        return ""
    try:
        import requests

        primary = os.environ.get("GEMINI_COUNCIL_MODEL", "gemini-2.5-pro")
        model_specs = (
            (
                primary,
                {
                    "maxOutputTokens": 4096,
                    "temperature": 0.7,
                },
            ),
            (
                "gemini-2.5-flash",
                {
                    "maxOutputTokens": 1200,
                    "temperature": 0.7,
                    "thinkingConfig": {"thinkingBudget": 0},
                },
            ),
            (
                "gemini-flash-lite-latest",
                {
                    "maxOutputTokens": 800,
                    "temperature": 0.6,
                },
            ),
        )

        for model, generation_config in model_specs:
            attempts = 3 if model == primary else 1
            for attempt in range(1, attempts + 1):
                resp = requests.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}",
                    headers={"Content-Type": "application/json"},
                    json={
                        "contents": [{"parts": [{"text": prompt}]}],
                        "generationConfig": generation_config,
                    },
                    timeout=timeout,
                )
                data = resp.json()

                if resp.ok:
                    candidates = data.get("candidates", [])
                    usage_meta = data.get("usageMetadata", {})
                    record_council_call(
                        model=model.replace("-latest", ""),
                        input_tokens=usage_meta.get("promptTokenCount", 0),
                        output_tokens=usage_meta.get("candidatesTokenCount", 0),
                    )
                    for candidate in candidates:
                        parts = candidate.get("content", {}).get("parts", [])
                        texts = [
                            part.get("text", "").strip()
                            for part in parts
                            if isinstance(part, dict) and part.get("text", "").strip()
                        ]
                        if texts:
                            return "\n".join(texts)

                    finish_reason = candidates[0].get("finishReason") if candidates else "none"
                    logger.warning(
                        "Gemini council call for %s returned no visible text (finishReason=%s, usage=%s)",
                        model,
                        finish_reason,
                        data.get("usageMetadata", {}),
                    )
                    break

                message = data.get("error", {}).get("message", "unknown error")
                logger.warning(
                    "Gemini council call failed for %s attempt %s/%s with %s: %s",
                    model,
                    attempt,
                    attempts,
                    resp.status_code,
                    message,
                )
                if resp.status_code == 503 and attempt < attempts:
                    time.sleep(attempt)
                    continue
                break
        return ""
    except Exception as e:
        logger.warning("Gemini council call failed: %s", e)
        return ""


def _call_deepseek(prompt: str, timeout: int = 60) -> str:
    """Call DeepSeek V3 via API. Returns text response."""
    api_key = os.environ.get("DEEPSEEK_API_KEY", "")
    if not api_key:
        logger.debug("DEEPSEEK_API_KEY not set — skipping DeepSeek council member")
        return ""
    try:
        import requests
        resp = requests.post(
            "https://api.deepseek.com/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={
                "model": os.environ.get("DEEPSEEK_COUNCIL_MODEL", "deepseek-reasoner"),
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 600,
                "temperature": 0.7,
            },
            timeout=timeout,
        )
        data = resp.json()
        usage = data.get("usage", {})
        record_council_call(
            model=os.environ.get("DEEPSEEK_COUNCIL_MODEL", "deepseek-reasoner"),
            input_tokens=usage.get("prompt_tokens", 0),
            output_tokens=usage.get("completion_tokens", 0),
        )
        return data.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
    except Exception as e:
        logger.warning("DeepSeek council call failed: %s", e)
        return ""


def _call_grok(prompt: str, timeout: int = 60) -> str:
    """Call xAI Grok via OpenAI-compatible API. Returns text response."""
    api_key = os.environ.get("XAI_API_KEY", "")
    if not api_key:
        logger.debug("XAI_API_KEY not set — skipping Grok council member")
        return ""
    try:
        import requests
        model = os.environ.get("XAI_COUNCIL_MODEL", "grok-4")
        resp = requests.post(
            "https://api.x.ai/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 600,
                "temperature": 0.7,
            },
            timeout=timeout,
        )
        data = resp.json()
        usage = data.get("usage", {})
        record_council_call(
            model=model,
            input_tokens=usage.get("prompt_tokens", 0),
            output_tokens=usage.get("completion_tokens", 0),
        )
        return data.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
    except Exception as e:
        logger.warning("Grok council call failed: %s", e)
        return ""


def _call_with_fallback(prompt: str, backends: tuple[str, ...], timeout: int = 120) -> str:
    """Try multiple council backends in order until one returns text."""
    dispatch = {
        "claude": _call_claude,
        "openai": _call_codex,
        "gemini": _call_gemini,
        "deepseek": _call_deepseek,
        "grok": _call_grok,
    }
    for backend in backends:
        call_fn = dispatch.get(backend)
        if not call_fn:
            continue
        response = call_fn(prompt, timeout=timeout)
        if response:
            return response
    return ""


# ── Personas ────────────────────────────────────────────────────────

PERSONAS = {
    "bull": {
        "name": "The Bull",
        "backend": "claude",
        "prompt": (
            "You are an optimistic analyst. Your job is to find the STRONGEST case "
            "in favor of the proposal. Be specific, cite evidence, quantify upside. "
            "Acknowledge risks only briefly. Your goal is to convince the council this is a good idea."
        ),
    },
    "bear": {
        "name": "The Bear",
        "backend": "claude",
        "prompt": (
            "You are a skeptical risk analyst. Your job is to find EVERY reason this could fail. "
            "Look for hidden risks, edge cases, second-order effects, historical precedents of failure. "
            "Be specific and adversarial. Your goal is to protect the organization from bad decisions."
        ),
    },
    "codex": {
        "name": "Codex",
        "backend": "openai",
        "prompt": (
            "You are an independent technical reviewer from a different AI system. "
            "Give your honest, unbiased assessment. Focus on implementation feasibility, "
            "technical debt implications, and what the other perspectives might miss. "
            "You bring a different training and viewpoint — use it."
        ),
    },
    "pragmatist": {
        "name": "The Pragmatist",
        "backend": "claude",
        "prompt": (
            "You are a practical decision-maker. Weigh both sides honestly. "
            "Focus on: what's the expected outcome? What's the cost of being wrong? "
            "What's the minimum viable version? Give a concrete recommendation with conditions."
        ),
    },
    "gemini": {
        "name": "Gemini",
        "backend": "gemini",
        "prompt": (
            "You are a senior architect reviewing from a different AI system (Google Gemini). "
            "Focus on architectural soundness, scalability concerns, and logic errors that "
            "other reviewers might miss due to shared training biases. "
            "You bring a fundamentally different perspective — use it. "
            "Be specific and constructive."
        ),
    },
    "deepseek": {
        "name": "DeepSeek",
        "backend": "deepseek",
        "prompt": (
            "You are a code-focused reviewer from a different AI system (DeepSeek). "
            "Focus on: algorithmic correctness, performance implications, edge cases "
            "in data handling, and potential runtime errors. You excel at finding "
            "subtle bugs in logic and data flow. Be precise and cite line numbers."
        ),
    },
    "grok": {
        "name": "Grok",
        "backend": "grok",
        "prompt": (
            "You are a first-principles reasoner from a different AI system (xAI Grok). "
            "Cut through consensus and conventional framing. Question the premises the "
            "other reviewers accept. Look for the contrarian read that's actually correct. "
            "Be direct, citable, and willing to call out where the obvious answer is wrong."
        ),
    },
    "ux": {
        "name": "UX Reviewer",
        "backend": "claude",
        "prompt": (
            "You are a senior UX designer and frontend reviewer. Your job is to evaluate "
            "changes from the user's perspective. Focus on:\n"
            "1. Visual hierarchy — is the most important content prominent?\n"
            "2. Interaction quality — do animations feel premium or gimmicky?\n"
            "3. Accessibility — can this be used with keyboard/screen reader?\n"
            "4. Mobile experience — does this work on small screens?\n"
            "5. Performance — will animations cause jank or layout shift?\n"
            "6. Consistency — does this match the existing design language?\n"
            "7. First impression — would a potential client trust this site?\n"
            "Be specific about what works and what doesn't. Suggest concrete fixes."
        ),
    },
}

EXECUTIVE_REVIEWERS = {
    "claude": {
        "name": "Claude",
        "backend": "claude",
        "brief": (
            "a sharp commercial strategist with strong buyer psychology, "
            "positioning judgment, and premium-brand calibration"
        ),
    },
    "codex": {
        "name": "Codex",
        "backend": "openai",
        "brief": (
            "a technical operator who prioritizes execution quality, systems thinking, "
            "and whether the work will actually hold up in production"
        ),
    },
    "gemini": {
        "name": "Gemini",
        "backend": "gemini",
        "brief": (
            "an architecture-minded operator who sees structural inconsistencies, "
            "logic gaps, and whether the offer and site narrative scale cleanly"
        ),
    },
    "deepseek": {
        "name": "DeepSeek",
        "backend": "deepseek",
        "brief": (
            "a skeptical precision reviewer who spots weak claims, proof gaps, "
            "and operational risks that make serious buyers hesitate"
        ),
    },
    "grok": {
        "name": "Grok",
        "backend": "grok",
        "brief": (
            "a first-principles contrarian who challenges consensus framing and "
            "surfaces the unconventional read that more polished reviewers miss"
        ),
    },
}

CHAIRMAN_PROMPT = (
    "You are the Chairman of an LLM Council. You have received multiple independent "
    "executive reviews on a question, plus peer rankings from each council member. "
    "Your job is to synthesize the strongest thinking into one decisive recommendation. "
    "Do not average weak opinions together. Choose the right answer, explain why, and "
    "state the most important fixes or conditions. Under 300 words. End with a "
    "confidence level: HIGH / MEDIUM / LOW."
)


# ── Stage 1: Collect perspectives ────────────────────────────────────

def _build_executive_review_prompt(question: str, context: str, reviewer_brief: str) -> str:
    ctx = f"\n\nContext:\n{context}" if context else ""
    return (
        f"You are {reviewer_brief}. Think like a CEO-level operator who has to weigh "
        f"strategy, design, credibility, execution risk, and commercial consequences at once.\n\n"
        f"Question: {question}{ctx}\n\n"
        "Return one compact executive review with exactly these sections:\n"
        "Bull Case:\n"
        "Bear Case:\n"
        "Design / Trust:\n"
        "Pragmatic Read:\n"
        "Decision:\n\n"
        "Rules:\n"
        "- Be blunt and specific.\n"
        "- Make bull and bear arguments, then choose.\n"
        "- Judge the design and trust signal like a premium buyer would.\n"
        "- If something is weak, name the exact fix, not generic advice.\n"
        "- In Decision, end with one of: READY, CLOSE BUT FIX THESE FIRST, or NOT READY.\n"
        "- Keep the full answer under 250 words."
    )


def _collect_from_specs(question: str, context: str, specs: dict[str, dict], mode: str) -> list[dict]:
    results = []
    backend_dispatch = {
        "claude": _call_claude,
        "openai": _call_codex,
        "gemini": _call_gemini,
        "deepseek": _call_deepseek,
        "grok": _call_grok,
    }

    for key, spec in specs.items():
        if mode == "personas":
            ctx = f"\n\nContext:\n{context}" if context else ""
            prompt = f"{spec['prompt']}\n\nQuestion: {question}{ctx}\n\nRespond concisely (under 200 words)."
        else:
            prompt = _build_executive_review_prompt(question, context, spec["brief"])

        backend = spec.get("backend", "claude")
        call_fn = backend_dispatch.get(backend, _call_claude)
        response = call_fn(prompt)
        if response:
            results.append({
                "persona": key,
                "name": spec["name"],
                "response": response,
                "backend": backend,
            })
            logger.info("Council Stage 1 (%s): %s [%s] responded (%d chars)", mode, spec["name"], backend, len(response))

    return results


def _stage1_collect(question: str, context: str = "", mode: str = "executive") -> list[dict]:
    """Collect first-pass council reviews.

    Modes:
        executive: one integrated executive review per backend/model
        personas: legacy persona fan-out
    """
    if mode == "personas":
        return _collect_from_specs(question, context, PERSONAS, mode="personas")
    return _collect_from_specs(question, context, EXECUTIVE_REVIEWERS, mode="executive")


# ── Stage 2: Anonymous peer ranking ──────────────────────────────────

def _stage2_rank(question: str, stage1_results: list[dict]) -> dict:
    """Each persona ranks the others' responses (anonymized)."""
    labels = [chr(65 + i) for i in range(len(stage1_results))]  # A, B, C
    label_map = {labels[i]: stage1_results[i]["name"] for i in range(len(stage1_results))}

    # Build anonymized response block
    anon_block = "\n\n".join(
        f"--- Response {labels[i]} ---\n{r['response']}"
        for i, r in enumerate(stage1_results)
    )

    rankings = []
    for i, result in enumerate(stage1_results):
        other_labels = [l for j, l in enumerate(labels) if j != i]
        prompt = (
            f"You are evaluating anonymous responses to this question:\n\n"
            f"Question: {question}\n\n"
            f"Here are the responses:\n{anon_block}\n\n"
            f"Evaluate each response's quality (accuracy, reasoning, actionability). "
            f"Then output your ranking in EXACTLY this format:\n\n"
            f"FINAL RANKING:\n1. Response X\n2. Response Y\n3. Response Z\n\n"
            f"Where X, Y, Z are the letters A through {labels[-1]}. Best first."
        )
        ranking_text = _call_with_fallback(
            prompt,
            backends=("claude", "openai", "gemini", "deepseek", "grok"),
            timeout=120,
        )
        parsed = _parse_ranking(ranking_text, labels)
        rankings.append({
            "evaluator": result["name"],
            "ranking_text": ranking_text,
            "parsed_ranking": parsed,
        })
        logger.info("Council Stage 2: %s ranked → %s", result["name"], parsed)

    # Aggregate: average position per response
    aggregate = _aggregate_rankings(rankings, labels, label_map)

    return {
        "rankings": rankings,
        "label_map": label_map,
        "aggregate": aggregate,
    }


def _parse_ranking(text: str, labels: list[str]) -> list[str]:
    """Extract ordered labels from ranking text."""
    # Try structured format first
    if "FINAL RANKING:" in text.upper():
        section = text.upper().split("FINAL RANKING:")[-1]
        found = re.findall(r'RESPONSE\s+([A-Z])', section)
        valid = [f for f in found if f in labels]
        if len(valid) >= 2:
            return valid

    # Fallback: find any Response X patterns in order
    found = re.findall(r'Response\s+([A-Z])', text, re.IGNORECASE)
    valid = []
    for f in found:
        f = f.upper()
        if f in labels and f not in valid:
            valid.append(f)
    return valid if len(valid) >= 2 else labels  # worst case: original order


def _aggregate_rankings(rankings: list[dict], labels: list[str],
                        label_map: dict) -> list[dict]:
    """Compute average rank position per response. Lower = better."""
    scores: dict[str, list[int]] = {l: [] for l in labels}

    for r in rankings:
        for position, label in enumerate(r["parsed_ranking"]):
            if label in scores:
                scores[label].append(position + 1)  # 1-indexed

    results = []
    for label in labels:
        positions = scores[label]
        avg = sum(positions) / len(positions) if positions else 99
        results.append({
            "label": label,
            "name": label_map.get(label, "Unknown"),
            "avg_position": round(avg, 2),
            "positions": positions,
        })

    results.sort(key=lambda x: x["avg_position"])
    return results


# ── Stage 3: Chairman synthesis ──────────────────────────────────────

def _stage3_synthesize(question: str, stage1_results: list[dict],
                       stage2: dict, chairman_prompt: str | None = None) -> str:
    """Chairman synthesizes the final answer."""
    responses_block = "\n\n".join(
        f"--- {r['name']} ---\n{r['response']}"
        for r in stage1_results
    )

    agg = stage2["aggregate"]
    ranking_summary = ", ".join(
        f"{i+1}. {a['name']} (avg rank {a['avg_position']})"
        for i, a in enumerate(agg)
    )

    prompt = (
        f"{chairman_prompt or CHAIRMAN_PROMPT}\n\n"
        f"Question: {question}\n\n"
        f"Council responses:\n{responses_block}\n\n"
        f"Peer ranking (best to worst): {ranking_summary}\n\n"
        f"Synthesize the council's best thinking into a decisive recommendation."
    )

    if os.environ.get("ANTHROPIC_API_KEY"):
        try:
            from advisor import advise
            text = advise(
                system_prompt=chairman_prompt or CHAIRMAN_PROMPT,
                task=prompt,
            )
            if text:
                return text
        except Exception as e:
            logger.warning("advisor synthesis failed, falling back: %s", e)

    return _call_with_fallback(
        prompt,
        backends=("claude", "openai", "gemini", "deepseek", "grok"),
        timeout=180,
    )


# ── Public API ───────────────────────────────────────────────────────

def convene_council(
    question: str,
    context: str = "",
    chairman_prompt: str | None = None,
    mode: str = "executive",
) -> dict:
    """Run a full 3-stage council on a question.

    Args:
        question: The question or decision to evaluate.
        context: Optional background context (code diff, project state, etc.)
        mode: `executive` for one integrated answer per model, `personas` for legacy fan-out.

    Returns:
        {
            "question": str,
            "stage1": [{"persona": str, "name": str, "response": str}],
            "stage2": {"rankings": [...], "aggregate": [...]},
            "synthesis": str,
            "winner": str,  # name of top-ranked persona
            "confidence": str,  # HIGH/MEDIUM/LOW extracted from synthesis
        }
    """
    logger.info("Council convened for: %s [mode=%s]", question[:80], mode)

    # Stage 1: Collect perspectives
    stage1 = _stage1_collect(question, context, mode=mode)
    if len(stage1) < 2:
        return {"question": question, "error": "Not enough council members responded"}

    # Stage 2: Peer ranking
    stage2 = _stage2_rank(question, stage1)

    # Stage 3: Chairman synthesis
    synthesis = _stage3_synthesize(question, stage1, stage2, chairman_prompt=chairman_prompt)

    # Extract confidence from synthesis
    confidence = "MEDIUM"
    for level in ("HIGH", "LOW", "MEDIUM"):
        if level in synthesis.upper()[-50:]:
            confidence = level
            break

    winner = stage2["aggregate"][0]["name"] if stage2["aggregate"] else "Unknown"

    # Log decision to agency DB if project context available
    decision_id = None
    try:
        from agency_db import log_council_decision
        decision_id = log_council_decision(
            project=context.split("\n")[0][:100] if context else "unknown",
            session_num=0, question=question[:500],
            winner=winner, confidence=confidence, synthesis=synthesis[:1000],
        )
    except Exception:
        pass

    return {
        "question": question,
        "mode": mode,
        "stage1": stage1,
        "stage2": stage2,
        "synthesis": synthesis,
        "winner": winner,
        "confidence": confidence,
        "decision_id": decision_id,
    }


def convene_council_with_debate(
    question: str,
    context: str = "",
    max_rounds: int = 3,
    bench_dir: Optional[Path] = None,
    task_id: Optional[str] = None,
) -> dict:
    """Run convene_council with a debate loop. If confidence is not HIGH after
    the first synthesis, feed the draft back to personas so they can point out
    remaining disagreements, then re-rank and re-synthesize. Repeat up to
    max_rounds. If no HIGH-confidence convergence by the cap, bench the task
    for human-in-loop resolution.

    Returns the same dict as convene_council plus:
        - "status": "converged" | "benched"
        - "rounds": list of per-round {confidence, synthesis}
        - "bench_path": Path to bench file (only when status == "benched")
    """
    rounds: list[dict] = []
    final = convene_council(question, context)
    rounds.append({
        "round": 1,
        "confidence": final.get("confidence", "MEDIUM"),
        "synthesis": final.get("synthesis", ""),
    })

    for round_num in range(2, max_rounds + 1):
        if final.get("confidence") == "HIGH":
            break
        draft = final.get("synthesis", "")
        if not draft:
            break
        debate_ctx = (
            f"{context}\n\n"
            f"--- Draft consensus from round {round_num - 1} "
            f"(confidence: {final.get('confidence', 'MEDIUM')}) ---\n"
            f"{draft}\n\n"
            f"Identify the SPECIFIC points you still disagree with or that remain "
            f"underspecified. Do not restate agreement. If you agree fully, say 'CONVERGED'."
        )
        final = convene_council(question, debate_ctx)
        rounds.append({
            "round": round_num,
            "confidence": final.get("confidence", "MEDIUM"),
            "synthesis": final.get("synthesis", ""),
        })

    final["rounds"] = rounds
    if final.get("confidence") == "HIGH":
        final["status"] = "converged"
        return final

    final["status"] = "benched"
    bench_root = bench_dir or (Path(__file__).resolve().parent.parent / "memory" / "benched")
    bench_root.mkdir(parents=True, exist_ok=True)
    tid = task_id or "unknown"
    ts = __import__("datetime").datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    bench_path = bench_root / f"{ts}_{tid}.md"
    trace = "\n\n".join(
        f"### Round {r['round']} — confidence {r['confidence']}\n{r['synthesis']}"
        for r in rounds
    )
    stage1 = final.get("stage1", [])
    perspectives = "\n\n".join(
        f"**{r['name']}** ({r.get('backend', '?')}):\n{r['response'][:600]}"
        for r in stage1
    )
    bench_path.write_text(
        f"# BENCHED — council could not converge\n\n"
        f"**Task:** {tid}\n"
        f"**Question:** {question}\n"
        f"**Rounds attempted:** {len(rounds)} / {max_rounds}\n"
        f"**Final confidence:** {final.get('confidence', 'MEDIUM')}\n\n"
        f"## Debate trace\n\n{trace}\n\n"
        f"## Final perspectives\n\n{perspectives}\n\n"
        f"## Next step\n\nHuman-in-loop review + deep research required. "
        f"Once resolved, move this file to `memory/benched/resolved/` with "
        f"the decision appended.\n"
    )
    final["bench_path"] = str(bench_path)
    return final


def council_pick_task(project_name: str, ready_tasks: list[dict],
                      north_star: str = "") -> str | None:
    """Use the council to pick the highest-impact task from ready tasks.

    Only convened when 3+ tasks are ready. Returns task ID or None.
    """
    if len(ready_tasks) < 3:
        return None

    task_list = "\n".join(
        f"  [{t['id']}] {t['name']} (agent: {t.get('agent_hint') or 'auto'}, "
        f"priority: {t.get('priority', 'medium')})"
        for t in ready_tasks[:6]
    )

    result = convene_council(
        f"Which task should {project_name} work on next for maximum impact?",
        context=f"North Star:\n{north_star[:500]}\n\nReady tasks:\n{task_list}"
    )

    synthesis = result.get("synthesis", "")
    for t in ready_tasks:
        if t["id"] in synthesis or t["name"][:30] in synthesis:
            return t["id"]
    return None


# ── Codex Code Review ────────────────────────────────────────────────

def codex_review(ctx, session_num: int, log_fn=None) -> dict:
    """Run a Codex code review on the latest commit's diff.

    Called from run.py after the pre-push gate passes. Sends the diff
    to GPT-5.4 for an independent review. Logs issues to knowledge.md.

    Returns:
        {"status": "lgtm"|"issues"|"skipped", "review": str}
    """
    import subprocess

    diff_result = subprocess.run(
        ["git", "diff", "HEAD~1"],
        cwd=str(ctx.project_root),
        capture_output=True, text=True, timeout=15,
    )
    diff_text = diff_result.stdout[:3000]

    if not diff_text.strip():
        return {"status": "skipped", "review": ""}

    review_prompt = (
        "You are a senior code reviewer. Review this git diff for:\n"
        "1. Bugs or logic errors\n"
        "2. Security vulnerabilities\n"
        "3. Missing edge cases\n"
        "4. Code style issues (one-liners, silent exceptions, unclear names)\n\n"
        "If the code is solid, respond with: LGTM\n"
        "If there are issues, respond with: ISSUES FOUND\n"
        "Then list each issue on its own line with the file and concern.\n"
        "Be concise — under 200 words.\n\n"
        f"```diff\n{diff_text}\n```"
    )

    review = _call_codex(review_prompt, timeout=60)
    if not review:
        return {"status": "skipped", "review": ""}

    if "ISSUES FOUND" in review.upper():
        print(f"  [Codex Review] Issues flagged:")
        for line in review.splitlines():
            if line.strip():
                print(f"    {line.strip()}")
        if log_fn:
            log_fn(
                ctx,
                f"\nRULE: [CODEX REVIEW] Session #{session_num} — "
                f"issues flagged: {review[:300]}\n",
            )
        return {"status": "issues", "review": review}

    print(f"  [Codex Review] LGTM")
    return {"status": "lgtm", "review": review}


# ── UX Review ────────────────────────────────────────────────────────

_FRONTEND_EXTENSIONS = {".html", ".css", ".js", ".jsx", ".ts", ".tsx", ".svelte", ".vue"}


def _has_frontend_changes(diff_text: str) -> bool:
    """Check if a git diff contains frontend file changes."""
    for line in diff_text.splitlines():
        if line.startswith("diff --git"):
            for ext in _FRONTEND_EXTENSIONS:
                if ext in line:
                    return True
    return False


def ux_review(ctx, session_num: int, log_fn=None) -> dict:
    """Run a UX-focused council review on frontend changes.

    Called from run.py after every work session that touches frontend files.
    Uses the UX Reviewer persona for a focused evaluation.

    Returns:
        {"status": "pass"|"issues"|"skipped", "review": str}
    """
    import subprocess

    diff_result = subprocess.run(
        ["git", "diff", "HEAD~1"],
        cwd=str(ctx.project_root),
        capture_output=True, text=True, timeout=15,
    )
    diff_text = diff_result.stdout[:4000]

    if not diff_text.strip() or not _has_frontend_changes(diff_text):
        return {"status": "skipped", "review": ""}

    ux_persona = PERSONAS.get("ux", {})
    prompt = (
        f"{ux_persona.get('prompt', '')}\n\n"
        f"Review this frontend change for project '{ctx.name}'.\n"
        f"Focus on UX quality, not just code correctness.\n\n"
        f"If the UX is solid, respond with: UX PASS\n"
        f"If there are UX concerns, respond with: UX ISSUES\n"
        f"Then list each concern with a specific fix.\n"
        f"Be concise — under 200 words.\n\n"
        f"```diff\n{diff_text}\n```"
    )

    review = _call_claude(prompt, timeout=120)
    if not review:
        return {"status": "skipped", "review": ""}

    if "UX ISSUES" in review.upper():
        print(f"  [UX Review] Issues flagged:")
        for line in review.splitlines():
            if line.strip():
                print(f"    {line.strip()}")
        if log_fn:
            log_fn(
                ctx,
                f"\nRULE: [UX REVIEW] Session #{session_num} — "
                f"issues: {review[:300]}\n",
            )
        return {"status": "issues", "review": review}

    print(f"  [UX Review] PASS")
    return {"status": "pass", "review": review}


# ── Design Council — multi-model visual review ─────────────────────

def _call_gemini_vision(prompt: str, image_path: str, timeout: int = 120) -> str:
    """Call Gemini with an image for visual analysis."""
    import base64
    api_key = os.environ.get("GEMINI_API_KEY", "")
    if not api_key:
        return ""
    try:
        import requests
        with open(image_path, "rb") as f:
            image_data = base64.b64encode(f.read()).decode("utf-8")
        resp = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-pro:generateContent?key={api_key}",
            headers={"Content-Type": "application/json"},
            json={
                "contents": [{
                    "parts": [
                        {"text": prompt},
                        {"inline_data": {"mime_type": "image/png", "data": image_data}},
                    ]
                }],
                "generationConfig": {"maxOutputTokens": 1000, "temperature": 0.3},
            },
            timeout=timeout,
        )
        data = resp.json()
        candidates = data.get("candidates", [])
        if candidates:
            parts = candidates[0].get("content", {}).get("parts", [])
            if parts:
                return parts[0].get("text", "").strip()
        return ""
    except Exception as e:
        logger.warning("Gemini vision call failed: %s", e)
        return ""


def _call_openai_vision(prompt: str, image_path: str, timeout: int = 120) -> str:
    """Call GPT-5.4 with an image for visual analysis."""
    import base64
    api_key = os.environ.get("OPENAI_API_KEY", "")
    if not api_key:
        return ""
    try:
        import requests
        with open(image_path, "rb") as f:
            image_data = base64.b64encode(f.read()).decode("utf-8")
        resp = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={
                "model": "gpt-5.5",
                "messages": [{
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{image_data}"}},
                    ],
                }],
                "max_completion_tokens": 1000,
                "temperature": 0.3,
            },
            timeout=timeout,
        )
        data = resp.json()
        return data.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
    except Exception as e:
        logger.warning("OpenAI vision call failed: %s", e)
        return ""


DESIGN_REVIEW_PROMPT = (
    "You are a senior design director reviewing a screenshot of a web application. "
    "Evaluate the design on these criteria:\n"
    "1. Visual hierarchy — is the most important content prominent?\n"
    "2. Spacing and alignment — is it consistent and intentional?\n"
    "3. Typography — is it readable, well-sized, properly weighted?\n"
    "4. Color usage — does the palette feel cohesive and appropriate?\n"
    "5. First impression — does this look professional and trustworthy?\n"
    "6. Mobile readiness — does the layout suggest it works on small screens?\n\n"
    "Give a score from 1-10, then list your top 3 specific improvements.\n"
    "Be concrete — say exactly what to change and where.\n"
    "Under 200 words."
)


def design_council(ctx, session_num: int, screenshot_path: str = None, log_fn=None) -> dict:
    """Convene a multi-model design review on a screenshot.

    Takes a screenshot, sends it to GPT-5.4 and Gemini for visual critique,
    synthesizes with Claude Sonnet, then returns actionable improvements.

    Returns:
        {"status": "pass"|"issues"|"skipped", "score": float, "reviews": list, "synthesis": str}
    """
    import subprocess
    from pathlib import Path

    # Capture screenshot if not provided
    if not screenshot_path:
        try:
            from session_helpers import capture_screenshot
            screenshot_path = capture_screenshot(ctx, session_num)
        except Exception:
            pass

    if not screenshot_path:
        return {"status": "skipped", "score": 0, "reviews": [], "synthesis": "No screenshot available"}

    # Resolve full path
    full_path = str(Path(ctx.project_home) / screenshot_path) if not os.path.isabs(screenshot_path) else screenshot_path
    if not os.path.exists(full_path):
        return {"status": "skipped", "score": 0, "reviews": [], "synthesis": f"Screenshot not found: {full_path}"}

    print(f"  [Design Council] Reviewing screenshot: {screenshot_path}", flush=True)

    # Fan out to vision models in parallel
    import concurrent.futures
    reviews = []

    def review_with_model(name, call_fn):
        try:
            result = call_fn(DESIGN_REVIEW_PROMPT, full_path, timeout=120)
            return {"model": name, "review": result} if result else None
        except Exception as e:
            logger.warning("Design review %s failed: %s", name, e)
            return None

    with concurrent.futures.ThreadPoolExecutor() as pool:
        futures = []
        futures.append(pool.submit(review_with_model, "GPT-5.4", _call_openai_vision))
        futures.append(pool.submit(review_with_model, "Gemini", _call_gemini_vision))

        for f in concurrent.futures.as_completed(futures):
            result = f.result()
            if result:
                reviews.append(result)
                print(f"  [Design Council] {result['model']}:", flush=True)
                for line in result["review"].splitlines()[:5]:
                    if line.strip():
                        print(f"    {line.strip()}", flush=True)

    if not reviews:
        return {"status": "skipped", "score": 0, "reviews": [], "synthesis": "No vision models available"}

    # Extract scores
    import re
    scores = []
    for r in reviews:
        score_match = re.search(r'(\d+(?:\.\d+)?)\s*/?\s*10', r["review"])
        if score_match:
            scores.append(float(score_match.group(1)))

    avg_score = sum(scores) / len(scores) if scores else 0

    # Synthesize with Sonnet (uses the separate free bucket)
    synthesis_prompt = (
        f"You are synthesizing design feedback from multiple AI reviewers.\n\n"
        f"Reviews:\n"
    )
    for r in reviews:
        synthesis_prompt += f"\n--- {r['model']} ---\n{r['review']}\n"
    synthesis_prompt += (
        f"\nCombine the reviews into a prioritized list of the top 3 actionable improvements. "
        f"Be specific — say exactly what CSS/layout/content changes to make. Under 150 words."
    )

    try:
        synthesis = _call_claude(synthesis_prompt, timeout=90)
    except Exception:
        synthesis = "Could not synthesize reviews."

    print(f"  [Design Council] Average score: {avg_score:.1f}/10", flush=True)
    if synthesis:
        print(f"  [Design Council] Synthesis:", flush=True)
        for line in synthesis.splitlines()[:5]:
            if line.strip():
                print(f"    {line.strip()}", flush=True)

    status = "pass" if avg_score >= 7.5 else "issues"

    if status == "issues" and log_fn:
        log_fn(
            ctx,
            f"\nRULE: [DESIGN COUNCIL] Session #{session_num} — "
            f"score {avg_score:.1f}/10. Top fix: {synthesis[:200]}\n",
        )

    return {
        "status": status,
        "score": avg_score,
        "reviews": reviews,
        "synthesis": synthesis,
    }


# ── Quick test ───────────────────────────────────────────────────────

if __name__ == "__main__":
    import sys
    q = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "Should we deploy on Friday afternoon?"
    print(f"\nConvening council for: {q}\n{'='*60}")
    result = convene_council(q)
    if "error" in result:
        print(f"Error: {result['error']}")
    else:
        print(f"\n{'='*60}\nSTAGE 1 — Perspectives\n{'='*60}")
        for r in result["stage1"]:
            print(f"\n[{r['name']}]\n{r['response']}")
        print(f"\n{'='*60}\nSTAGE 2 — Rankings\n{'='*60}")
        for a in result["stage2"]["aggregate"]:
            print(f"  {a['name']}: avg position {a['avg_position']}")
        print(f"\n{'='*60}\nSTAGE 3 — Chairman Synthesis\n{'='*60}")
        print(f"\n{result['synthesis']}")
        print(f"\nWinner: {result['winner']} | Confidence: {result['confidence']}")
