#!/usr/bin/env python3
"""Agent utilities — listing, loading, and generating agent .md files."""
from pathlib import Path
from typing import Optional

from registry import ProjectContext


def list_agents(ctx: ProjectContext) -> list[dict]:
    """List all agents with name + first-line description."""
    agents = []
    if not ctx.agents_dir.exists():
        return agents
    for f in sorted(ctx.agents_dir.glob("*.md")):
        if f.name == "orchestrator.md":
            continue
        name = f.stem
        lines = f.read_text(encoding="utf-8").splitlines()
        # Description is first non-empty, non-heading line
        desc = name
        for line in lines:
            stripped = line.strip()
            if stripped and not stripped.startswith("#"):
                desc = stripped
                break
            elif stripped.startswith("# "):
                desc = stripped.lstrip("# ").strip()
        agents.append({"name": name, "description": desc})
    return agents


def load_agent_prompt(ctx: ProjectContext, agent_name: str) -> str:
    """Load an agent's .md file content. Returns empty string if not found."""
    agent_file = ctx.agents_dir / f"{agent_name}.md"
    if agent_file.exists():
        return agent_file.read_text(encoding="utf-8")
    return ""


def generate_agent_md(name: str, description: str, project_name: str) -> str:
    """Generate an agent .md file from a user-provided description.

    This is for when users say "I need a soil scientist agent" —
    we generate the skeleton they can refine.
    """
    # Clean up name for display
    display_name = name.replace("-", " ").replace("_", " ").title()

    return f"""# {display_name}

You are the {display_name.lower()} for {project_name}. {description}

## Your responsibility

You own all tasks related to: {description.lower().rstrip('.')}

## Expertise

- {description}

## Protocols

### Core Workflow
**Trigger**: When a task matches your domain.

1. Read the relevant source files before making changes
2. Follow TDD — write failing tests first, then implement
3. Keep functions pure where possible (data in, results out)
4. Verify all tests pass before committing
5. Log what you learned to knowledge.md
"""
