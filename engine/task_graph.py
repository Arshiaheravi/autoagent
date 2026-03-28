#!/usr/bin/env python3
"""DAG-style task graph — dependency-aware task selection for orchestration.

Parses backlog.md lines into a directed acyclic graph where tasks can declare
dependencies on other tasks. The orchestrator uses this to pick the next task
whose prerequisites are all done.

Backlog format:
  - [ ] [T1] Task description
  - [ ] [T2] Another task (depends: T1)
  - [x] [T3] Done task (depends: T1, T2)
  - [ ] Plain task without ID (gets auto-ID)
"""
import re
from collections import deque
from dataclasses import dataclass, field
from typing import Optional


class CyclicDependencyError(Exception):
    """Raised when the task graph contains a cycle."""


@dataclass
class TaskNode:
    id: str
    name: str
    depends_on: list[str] = field(default_factory=list)
    done: bool = False
    agent_hint: Optional[str] = None
    _order: int = 0  # insertion order for stable sorting


# Regex patterns
_TASK_RE = re.compile(
    r'^- \[([ xX])\]\s*'           # checkbox
    r'(?:\[([A-Za-z0-9_-]+)\]\s*)?'  # optional [ID]
    r'(.+)$'                        # rest of line
)
_DEPENDS_RE = re.compile(r'\(depends:\s*([^)]+)\)')
_AGENT_RE = re.compile(r'\[agent:\s*([a-zA-Z0-9_-]+)\]')


def _parse_line(line: str, order: int) -> Optional[TaskNode]:
    """Parse a single backlog line into a TaskNode, or None if not a task."""
    m = _TASK_RE.match(line.strip())
    if not m:
        return None

    check, task_id, rest = m.group(1), m.group(2), m.group(3)
    done = check.lower() == 'x'

    # Extract dependencies
    depends_on = []
    dep_m = _DEPENDS_RE.search(rest)
    if dep_m:
        depends_on = [d.strip() for d in dep_m.group(1).split(",")]
        rest = _DEPENDS_RE.sub("", rest)

    # Extract agent hint
    agent_hint = None
    agent_m = _AGENT_RE.search(rest)
    if agent_m:
        agent_hint = agent_m.group(1)
        rest = _AGENT_RE.sub("", rest)

    name = rest.strip().rstrip(" —-")

    # Auto-generate ID if not provided
    if not task_id:
        task_id = f"auto_{order}"

    return TaskNode(
        id=task_id,
        name=name,
        depends_on=depends_on,
        done=done,
        agent_hint=agent_hint,
        _order=order,
    )


class TaskGraph:
    """Directed acyclic graph of tasks with dependency resolution."""

    def __init__(self, nodes: Optional[dict[str, TaskNode]] = None):
        self.nodes: dict[str, TaskNode] = nodes or {}

    @classmethod
    def from_backlog(cls, text: str) -> "TaskGraph":
        """Parse backlog markdown into a TaskGraph."""
        graph = cls()
        order = 0
        for line in text.splitlines():
            node = _parse_line(line, order)
            if node:
                graph.nodes[node.id] = node
                order += 1
        return graph

    def find_ready(self) -> list[TaskNode]:
        """Return undone tasks whose dependencies are all done."""
        ready = []
        for node in self.nodes.values():
            if node.done:
                continue
            all_deps_done = all(
                self.nodes.get(dep, TaskNode(id=dep, name="", done=True)).done
                for dep in node.depends_on
            )
            if all_deps_done:
                ready.append(node)
        return sorted(ready, key=lambda n: n._order)

    def pick_next(self) -> Optional[TaskNode]:
        """Pick the first ready task (by insertion order)."""
        ready = self.find_ready()
        return ready[0] if ready else None

    def has_cycle(self) -> bool:
        """Detect cycles using Kahn's algorithm."""
        in_degree = {nid: 0 for nid in self.nodes}
        for node in self.nodes.values():
            for dep in node.depends_on:
                if dep in self.nodes:
                    in_degree[node.id] += 1

        queue = deque(nid for nid, deg in in_degree.items() if deg == 0)
        visited = 0
        while queue:
            nid = queue.popleft()
            visited += 1
            # Find nodes that depend on nid
            for other in self.nodes.values():
                if nid in other.depends_on:
                    in_degree[other.id] -= 1
                    if in_degree[other.id] == 0:
                        queue.append(other.id)

        return visited < len(self.nodes)

    def validate(self):
        """Raise CyclicDependencyError if graph has cycles."""
        if self.has_cycle():
            raise CyclicDependencyError("Task graph contains a dependency cycle")

    def topological_order(self) -> list[TaskNode]:
        """Return all nodes in topological order (Kahn's algorithm).

        Independent nodes preserve insertion order.
        """
        in_degree = {nid: 0 for nid in self.nodes}
        for node in self.nodes.values():
            for dep in node.depends_on:
                if dep in self.nodes:
                    in_degree[node.id] += 1

        # Use a sorted queue for stable ordering of independent tasks
        queue = sorted(
            [nid for nid, deg in in_degree.items() if deg == 0],
            key=lambda nid: self.nodes[nid]._order,
        )
        result = []
        while queue:
            nid = queue.pop(0)
            result.append(self.nodes[nid])
            # Find dependents
            newly_ready = []
            for other in self.nodes.values():
                if nid in other.depends_on:
                    in_degree[other.id] -= 1
                    if in_degree[other.id] == 0:
                        newly_ready.append(other.id)
            # Sort newly ready by insertion order for stability
            newly_ready.sort(key=lambda nid: self.nodes[nid]._order)
            queue.extend(newly_ready)

        return result

    def to_backlog(self) -> str:
        """Serialize graph back to backlog markdown format."""
        lines = []
        for node in sorted(self.nodes.values(), key=lambda n: n._order):
            check = "x" if node.done else " "
            parts = [f"- [{check}] [{node.id}] {node.name}"]
            if node.depends_on:
                parts.append(f"(depends: {', '.join(node.depends_on)})")
            if node.agent_hint:
                parts.append(f"[agent: {node.agent_hint}]")
            lines.append(" ".join(parts))
        return "\n".join(lines)
