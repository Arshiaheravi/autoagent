#!/usr/bin/env python3
"""AutoAgent MCP server — Tier 1 (bounded, synchronous) surface.

Exposes the agency's reusable bounded operations as MCP tools so any
MCP client (Claude Code, desktop, cron agents, other repos) can call the
council reviews, the advisor pattern, and usage/cost queries directly —
no shelling out to the CLI, no parsing stdout.

Scope (Tier 1 ONLY):
    - advisor_consult   advise()                  advisor.py
    - codex_review      codex_review()            council/reviews.py
    - ux_review         ux_review()               council/reviews.py
    - design_review     design_council()          council/reviews.py
    - usage_summary     get_*_usage()             usage.py
    - predict_cost      predict_session_cost()    cost_predictor.py
    - council_spend     get_provider_spending()   council_usage.py

NOT in scope (deliberately):
    - convene_council / debate  → Tier 2, needs async job-id + polling
      (single call is 5-40 min; known 12-min hang risk). Add in phase 2.
    - run_session / run_continuous / supervisors → Tier 3, stay on
      LaunchAgents (continuous push loops, must outlive any client).

Run:
    python3 mcp_server.py            # stdio transport (default for Claude Code)

Wire into Claude Code (.mcp.json or `claude mcp add`):
    {
      "mcpServers": {
        "autoagent": {
          "command": "python3",
          "args": ["/Users/SebSan/Documents/autoagent/mcp_server.py"]
        }
      }
    }
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

# Engine modules use bare imports (`import registry`, `from council.reviews ...`),
# so engine/ must be on sys.path before importing them.
_ENGINE = Path(__file__).resolve().parent / "engine"
sys.path.insert(0, str(_ENGINE))

import registry            # noqa: E402
import usage               # noqa: E402
import advisor             # noqa: E402
import council_usage       # noqa: E402
import cost_predictor      # noqa: E402
from council.reviews import codex_review as _codex_review        # noqa: E402
from council.reviews import ux_review as _ux_review              # noqa: E402
from council.reviews import design_council as _design_council    # noqa: E402

from mcp.server.fastmcp import FastMCP  # noqa: E402

mcp = FastMCP("autoagent")


def _ctx(project: str):
    """Load a ProjectContext by registered name. Raises KeyError if unknown."""
    return registry.get(project)


def _session_num(ctx) -> int:
    """Best-effort current session counter for review logging. 0 if absent."""
    cf = ctx.counter_file
    if cf.exists():
        try:
            return json.loads(cf.read_text(encoding="utf-8")).get("count", 0)
        except Exception:
            return 0
    return 0


@mcp.tool()
def list_projects() -> list[dict]:
    """List registered agency projects (name, path, session count)."""
    return registry.list_projects()


@mcp.tool()
def advisor_consult(task: str, system_prompt: str = "You are a senior staff engineer advising on a decision.") -> str:
    """Run the Advisor pattern (Sonnet executor + Opus advisor) on a task.

    Single deliberation turn. Returns the executor's final text. Requires
    ANTHROPIC_API_KEY — bills API rates, not Max. Use for hard judgment
    calls, not routine work.
    """
    return advisor.advise(system_prompt=system_prompt, task=task)


@mcp.tool()
def codex_review(project: str) -> dict:
    """Codex code review of the project's latest commit diff (HEAD~1).

    Returns {"status": "lgtm"|"issues"|"skipped", "review": str}. 60s cap.
    """
    ctx = _ctx(project)
    return _codex_review(ctx, _session_num(ctx))


@mcp.tool()
def ux_review(project: str) -> dict:
    """UX-focused council review of frontend changes in the latest diff.

    Skips if no frontend files changed. 120s cap.
    Returns {"status": "pass"|"issues"|"skipped", "review": str}.
    """
    ctx = _ctx(project)
    return _ux_review(ctx, _session_num(ctx))


@mcp.tool()
def design_review(project: str, screenshot_path: str | None = None) -> dict:
    """Multi-model design council (GPT + Gemini vision) on a screenshot.

    Returns {"status", "score", "reviews", "synthesis"}. 120s per model.
    """
    ctx = _ctx(project)
    return _design_council(ctx, _session_num(ctx), screenshot_path=screenshot_path)


@mcp.tool()
def usage_summary(project: str, period: str = "today") -> dict:
    """Token + cost usage for a project. period = today | week | all."""
    ctx = _ctx(project)
    if period == "week":
        return usage.get_weekly_usage(ctx)
    if period == "all":
        return usage.get_all_time_usage(ctx)
    return usage.get_today_usage(ctx)


@mcp.tool()
def predict_cost(project: str, session_type: str = "work") -> dict:
    """Forecast the cost of the next session from this project's history."""
    ctx = _ctx(project)
    return cost_predictor.predict_session_cost(ctx, session_type)


@mcp.tool()
def council_spend(period: str = "month") -> dict:
    """Council API spend bucketed by provider. period = week | month | all."""
    return council_usage.get_provider_spending(period=period)


if __name__ == "__main__":
    mcp.run()
