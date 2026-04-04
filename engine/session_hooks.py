#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Session hooks — Claude Code hooks config generation and writing.

Extracted from session_analytics.py to keep each module under 300 lines.
"""
import json
from pathlib import Path

from registry import ProjectContext


def generate_hooks_config(ctx: ProjectContext) -> dict:
    """Generate Claude Code hooks configuration for automated quality enforcement.

    Returns a dict suitable for writing to .claude/settings.local.json.
    Hooks:
      - PreToolUse (Write|Edit): Block edits to .gitignored paths
      - PreToolUse (Bash): Block dangerous commands (rm -rf, force push, drop table)
      - PostToolUse (Write|Edit): Python syntax check on .py files
      - PostToolUse (Write|Edit): Auto-run relevant pytest after .py file edits
    """
    gitignore_check = (
        "python3 -c \""
        "import sys, json, subprocess; "
        "d = json.load(sys.stdin); "
        "p = d.get('tool_input', {}).get('file_path', ''); "
        "r = subprocess.run(['git', 'check-ignore', '-q', p], capture_output=True) "
        "if p else None; "
        "sys.exit(1) if r and r.returncode == 0 else sys.exit(0)"
        "\""
    )
    # Full inspector pipeline — checks paths, commands, secrets, egress
    inspector_check = (
        "python3 -c \""
        "import sys,json,os; sys.path.insert(0,os.environ.get('PYTHONPATH','engine'));"
        "from tool_inspector import inspect_tool_call;"
        "d=json.load(sys.stdin);"
        "r=inspect_tool_call(d.get('tool_name',''),d.get('tool_input',{}));"
        "sys.exit(1) if not r.allowed else None"
        "\""
    )
    syntax_check = (
        "python3 -c \""
        "import sys, json, py_compile; "
        "d = json.load(sys.stdin); "
        "p = d.get('tool_input', {}).get('file_path', ''); "
        "py_compile.compile(p, doraise=True) if p.endswith('.py') else None"
        "\""
    )
    auto_test = (
        "python3 -c \""
        "import sys, json, subprocess, os; "
        "d = json.load(sys.stdin); "
        "p = d.get('tool_input', {}).get('file_path', ''); "
        "exit() if not p.endswith('.py') else None; "
        "d2 = os.path.dirname(p); bn = os.path.basename(p); "
        "tf = os.path.join(d2, 'test_' + bn) if not bn.startswith('test_') else p; "
        "subprocess.run(['python3', '-m', 'pytest', tf, '-x', '-q'], "
        "capture_output=True) if os.path.exists(tf) else None"
        "\""
    )

    return {
        "hooks": {
            "PreToolUse": [
                {
                    "matcher": "Write|Edit",
                    "hooks": [
                        {"type": "command", "command": gitignore_check},
                        {"type": "command", "command": inspector_check},
                    ],
                },
                {
                    "matcher": "Bash",
                    "hooks": [
                        {"type": "command", "command": inspector_check},
                    ],
                },
            ],
            "PostToolUse": [
                {
                    "matcher": "Write|Edit",
                    "hooks": [
                        {"type": "command", "command": syntax_check},
                        {"type": "command", "command": auto_test,
                         "async": True},
                    ],
                }
            ],
        }
    }


def write_hooks_config(ctx: ProjectContext):
    """Write hooks config to .claude/settings.local.json in the project root."""
    config = generate_hooks_config(ctx)
    claude_dir = ctx.project_root / ".claude"
    claude_dir.mkdir(exist_ok=True)
    settings_file = claude_dir / "settings.local.json"
    existing = {}
    if settings_file.exists():
        try:
            existing = json.loads(settings_file.read_text(encoding="utf-8"))
        except Exception:
            pass
    existing["hooks"] = config["hooks"]
    settings_file.write_text(json.dumps(existing, indent=2), encoding="utf-8")
