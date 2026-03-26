#!/usr/bin/env python3
"""Initialize the AutoAgent Agency home directory."""
import json
import shutil
from pathlib import Path


# Source of truth for bundled assets — relative to this file's location in the repo
REPO_ROOT = Path(__file__).resolve().parent.parent


def init(agency_home: Path):
    """Create or update the agency home directory with templates and skills.

    Safe to run multiple times — preserves existing data (agency.json, projects/).
    """
    agency_home = Path(agency_home)

    # Create directory structure
    for d in ["engine", "templates/agents", "templates/meta", "templates/examples",
              "skills", "projects", "dashboard"]:
        (agency_home / d).mkdir(parents=True, exist_ok=True)

    # agency.json — create only if missing (preserves registered projects)
    agency_file = agency_home / "agency.json"
    if not agency_file.exists():
        agency_file.write_text(json.dumps({
            "projects": {},
            "defaults": {"model": "claude-opus-4-6", "session_max_turns": 50}
        }, indent=2), encoding="utf-8")

    # Copy engine files
    engine_src = REPO_ROOT / "engine"
    if engine_src.exists():
        for f in engine_src.glob("*.py"):
            if f.name.startswith("test_"):
                continue
            dst = agency_home / "engine" / f.name
            shutil.copy2(f, dst)

    # Copy templates (don't overwrite user customizations)
    _sync_dir(REPO_ROOT / "templates", agency_home / "templates")

    # Copy skills (don't overwrite user customizations)
    _sync_dir(REPO_ROOT / "skills", agency_home / "skills")

    # Copy shell wrapper
    wrapper = agency_home / "autoagent"
    wrapper.write_text(
        f"#!/bin/bash\npython3 {agency_home}/engine/cli.py \"$@\"\n",
        encoding="utf-8"
    )
    wrapper.chmod(0o755)

    print(f"  [AutoAgent Agency] Initialized at {agency_home}")
    print(f"  Run: {agency_home}/autoagent --help")


def _sync_dir(src: Path, dst: Path):
    """Copy files from src to dst, creating subdirs. Don't overwrite existing files."""
    if not src.exists():
        return
    for f in src.rglob("*"):
        if f.is_file():
            rel = f.relative_to(src)
            target = dst / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            if not target.exists():
                shutil.copy2(f, target)
