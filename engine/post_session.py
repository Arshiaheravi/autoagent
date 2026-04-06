#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Post-session hooks: code review, agent memory, self-improvement, notifications."""
import logging

from registry import ProjectContext

logger = logging.getLogger(__name__)


def _log_knowledge(ctx: ProjectContext, entry: str):
    """Append a rule entry to knowledge.md."""
    kf = ctx.memory_dir / "knowledge.md"
    existing = kf.read_text(encoding="utf-8") if kf.exists() else ""
    kf.write_text(existing + entry, encoding="utf-8")


def run_post_session_hooks(ctx: ProjectContext, session_num: int,
                           session_type: str, success: bool,
                           agent_name: str = ""):
    """Run all post-session hooks: reviews, agent memory, self-improve, notify."""
    # Codex code review — independent second opinion before ship
    if success and session_type == "work":
        try:
            from council import codex_review
            codex_review(ctx, session_num, _log_knowledge)
        except Exception as e:
            logger.debug("Codex review skipped: %s", e)

    # UX review — council evaluates frontend changes
    if success and session_type == "work":
        try:
            from council import ux_review
            ux_review(ctx, session_num, _log_knowledge)
        except Exception as e:
            logger.debug("UX review skipped: %s", e)

    # Update per-agent memory and cross-agent performance
    if agent_name:
        try:
            from agent_memory import update_agent_memory, update_performance
            from agency_db import update_agent_stats, upsert_agent
            update_agent_memory(ctx, agent_name, session_num, success,
                                summary=f"{session_type} session #{session_num}")
            update_performance(ctx, agent_name, success)
            upsert_agent(ctx.name, agent_name)
            update_agent_stats(ctx.name, agent_name, success)
        except Exception:
            pass  # memory update is non-critical

    # Self-improvement: quality gate, metrics, skill generation
    try:
        from self_improve import post_session_improve
        post_session_improve(ctx)
    except Exception:
        pass

    # Notify Seb via Telegram
    try:
        from comms import session_complete
        ct = ctx.memory_dir / "current_task.md"
        _t = ct.read_text(encoding="utf-8").split("\n", 1)[0].replace("# Current Task:", "").strip() if ct.exists() else ""
        session_complete(ctx.name, session_num, session_type, success, agent=agent_name, summary=_t)
    except Exception:
        pass
