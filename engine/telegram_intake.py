#!/usr/bin/env python3
"""Telegram-based project intake — onboard new projects via chat.

Users message the bot with their idea. The Director walks them through
the intake questions, generates the project, and kicks off the first session.

Flow:
  1. User sends: /new "my app idea"
  2. Director asks 8 intake questions one at a time
  3. After all answers, generates PROJECT.md, NORTH_STAR.md, backlog, agents
  4. Sets up the project directory with scaffolding
  5. Runs first autonomous session
  6. Notifies user on Telegram when complete
"""
import json
import logging
import os
import shutil
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# Tech stack templates for auto-scaffolding
SCAFFOLDS = {
    "fastapi": {
        "dirs": ["src/{name}", "src/{name}/api", "src/{name}/services", "src/{name}/models",
                 "src/{name}/db", "frontend", "tests"],
        "files": {
            "src/{name}/__init__.py": "",
            "src/{name}/app.py": '''"""FastAPI application factory."""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pathlib import Path

def create_app() -> FastAPI:
    app = FastAPI(title="{display_name}", version="0.1.0")

    # Mount frontend if exists
    frontend_dir = Path(__file__).parent.parent.parent / "frontend"
    if frontend_dir.exists():
        app.mount("/static", StaticFiles(directory=str(frontend_dir)), name="static")

    @app.get("/api/health")
    async def health():
        return {{"status": "ok"}}

    return app
''',
            "src/{name}/config.py": '''"""Settings from environment variables."""
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    db_url: str = "sqlite:///./{name}.db"
    jwt_secret_key: str = "change-me"
    log_level: str = "INFO"

    class Config:
        env_file = ".env"

_settings = None
def get_settings() -> Settings:
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings
''',
            "src/{name}/db/__init__.py": "",
            "src/{name}/db/models.py": '''"""SQLAlchemy ORM models."""
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from datetime import datetime

class Base(DeclarativeBase):
    pass

# Add your models here
''',
            "src/{name}/api/__init__.py": "",
            "src/{name}/services/__init__.py": "",
            "src/{name}/models/__init__.py": "",
            "tests/__init__.py": "",
            "tests/conftest.py": '''"""Shared test fixtures."""
import pytest
from fastapi.testclient import TestClient
from {name}.app import create_app

@pytest.fixture
def client():
    app = create_app()
    return TestClient(app)
''',
            "tests/test_health.py": '''"""Smoke test — app boots and health endpoint works."""
def test_health(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"
''',
            "requirements.txt": '''fastapi>=0.110.0
uvicorn[standard]>=0.30.0
pydantic>=2.0.0
pydantic-settings>=2.0.0
sqlalchemy>=2.0.0
python-jose[cryptography]>=3.3.0
pytest>=8.0.0
httpx>=0.27.0
''',
            "run.sh": '''#!/bin/bash
pip install -r requirements.txt -q
PYTHONPATH=src uvicorn {name}.app:create_app --factory --reload --port 8000
''',
            "frontend/index.html": '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{display_name}</title>
    <style>
        body {{ font-family: system-ui; background: #0a0a0b; color: #e4e4e7; max-width: 800px; margin: 0 auto; padding: 40px; }}
        h1 {{ color: #22c55e; }}
    </style>
</head>
<body>
    <h1>{display_name}</h1>
    <p>Your app is running. Start building!</p>
</body>
</html>
''',
            ".gitignore": '''__pycache__/
*.pyc
*.db
.env
.autoagent/
venv/
node_modules/
''',
        },
    },
}


def scaffold_project(name: str, project_root: Path, tech_stack: str = "fastapi") -> bool:
    """Create project directory with boilerplate code.

    Returns True if scaffolding was created, False if directory already has code.
    """
    project_root = Path(project_root)
    display_name = name.replace("-", " ").replace("_", " ").title()
    snake_name = name.lower().replace("-", "_").replace(" ", "_")

    # Don't scaffold if project already has code
    if (project_root / "src").exists() or (project_root / "package.json").exists():
        logger.info("Project already has code, skipping scaffold")
        return False

    scaffold = SCAFFOLDS.get(tech_stack.lower().replace("/", "").replace(" ", ""), SCAFFOLDS["fastapi"])

    # Create directories
    for d in scaffold["dirs"]:
        (project_root / d.format(name=snake_name)).mkdir(parents=True, exist_ok=True)

    # Create files
    for filepath, content in scaffold["files"].items():
        fp = project_root / filepath.format(name=snake_name)
        fp.parent.mkdir(parents=True, exist_ok=True)
        fp.write_text(content.format(name=snake_name, display_name=display_name), encoding="utf-8")

    # Make run.sh executable
    run_sh = project_root / "run.sh"
    if run_sh.exists():
        os.chmod(str(run_sh), 0o755)

    # Git init
    if not (project_root / ".git").exists():
        subprocess.run(["git", "init"], cwd=str(project_root), capture_output=True)
        subprocess.run(["git", "add", "-A"], cwd=str(project_root), capture_output=True)
        subprocess.run(["git", "commit", "-m", "Initial scaffold from AutoAgent Agency"],
                       cwd=str(project_root), capture_output=True)

    logger.info("Scaffolded %s project at %s", tech_stack, project_root)
    return True


# ── Intake State Machine ──────────────────────────────────────

INTAKE_QUESTIONS = [
    "What problem does this solve? Who has this problem?",
    "What does a user DO with this product? Walk me through the core loop.",
    "What tech stack? (Python/FastAPI, React, Next.js, or 'pick for me')",
    "How will you measure success? Give me ONE metric.",
    "What domain knowledge is unique here? What do you know that a generic dev wouldn't?",
    "Do you have an existing repo? Give me the path, or say 'start fresh'.",
    "Any hard rules? Things the agent must NEVER do.",
    "Anything else I should know?",
]

# In-memory intake sessions (reset on restart — fine for now)
_active_intakes: dict[int, dict] = {}  # chat_id → intake state


def start_intake(chat_id: int, initial_description: str = "") -> str:
    """Start a new intake session. Returns the first question."""
    _active_intakes[chat_id] = {
        "answers": [],
        "current_q": 0,
        "description": initial_description,
        "started_at": datetime.now().isoformat(),
    }

    intro = "🚀 <b>New Project Intake</b>\n\n"
    if initial_description:
        intro += f"Got it: <i>{initial_description}</i>\n\n"

    return intro + f"<b>Q1/8:</b> {INTAKE_QUESTIONS[0]}"


def process_intake_answer(chat_id: int, answer: str) -> str:
    """Process an answer and return the next question or completion message."""
    state = _active_intakes.get(chat_id)
    if not state:
        return "No active intake. Send /new to start."

    state["answers"].append(answer)
    state["current_q"] += 1

    if state["current_q"] < len(INTAKE_QUESTIONS):
        q_num = state["current_q"] + 1
        return f"<b>Q{q_num}/8:</b> {INTAKE_QUESTIONS[state['current_q']]}"

    # All questions answered — generate the project
    return _finalize_intake(chat_id)


def is_intake_active(chat_id: int) -> bool:
    return chat_id in _active_intakes


def cancel_intake(chat_id: int) -> str:
    if chat_id in _active_intakes:
        del _active_intakes[chat_id]
        return "Intake cancelled."
    return "No active intake."


def _finalize_intake(chat_id: int) -> str:
    """Generate project from intake answers."""
    state = _active_intakes.pop(chat_id, None)
    if not state:
        return "Error: intake state lost."

    answers = state["answers"]
    desc = state.get("description", "")

    # Parse answers
    problem = answers[0] if len(answers) > 0 else desc
    core_loop = answers[1] if len(answers) > 1 else ""
    tech_stack = answers[2] if len(answers) > 2 else "fastapi"
    metric = answers[3] if len(answers) > 3 else "users"
    domain = answers[4] if len(answers) > 4 else ""
    repo_path = answers[5] if len(answers) > 5 else "start fresh"
    hard_rules = answers[6] if len(answers) > 6 else ""
    extra = answers[7] if len(answers) > 7 else ""

    # Normalize tech stack
    if "pick" in tech_stack.lower() or "you choose" in tech_stack.lower():
        tech_stack = "fastapi"

    # Generate project name
    name = problem.split()[0:3]
    name = "-".join(w.lower().strip(".,!?") for w in name if w.isalpha())[:30] or "new-project"

    # Determine project root
    if "fresh" in repo_path.lower() or "scratch" in repo_path.lower() or not repo_path.strip():
        project_root = Path.home() / "Documents" / name
        project_root.mkdir(parents=True, exist_ok=True)
        needs_scaffold = True
    else:
        project_root = Path(repo_path.strip())
        needs_scaffold = not project_root.exists()
        if needs_scaffold:
            project_root.mkdir(parents=True, exist_ok=True)

    try:
        # Scaffold if needed
        if needs_scaffold:
            scaffold_project(name, project_root, tech_stack)

        # Generate project files
        from intake import setup_project

        project_md = f"""# {name.replace('-', ' ').title()}

## What we're building
{problem}

## Core loop
{core_loop}

## Tech stack
{tech_stack}

## Success metric
{metric}

## Domain knowledge
{domain}

## Hard rules
{hard_rules}
- Write failing tests first (TDD)
- One task per session, no scope creep

{extra}
"""

        north_star_md = f"""# North Star

## Mission
{problem}

## Success Metric
{metric}

## Measurement
Track in sessions.json quality scores.
"""

        backlog_md = f"""# Backlog

## TDD Rules
- Write failing tests FIRST, then implement until they pass
- One task per session, no scope creep

---

### 1. Set up core data models [agent: architect]
- Define the primary entities based on: {core_loop}
- Tests: models import, basic CRUD
- Files: src/*/db/models.py, tests/test_models.py

### 2. Build core API endpoints [agent: architect]
- REST endpoints for the main user loop
- Tests: CRUD operations, validation
- Files: src/*/api/*.py, tests/test_api.py

### 3. Build frontend dashboard [agent: frontend]
- Main page showing core data
- Tests: page loads, key elements render
- Files: frontend/index.html, frontend/app.js

### 4. Add authentication [agent: infra]
- JWT auth with login/register
- Tests: register, login, protected routes
- Files: src/*/auth.py, tests/test_auth.py

### 5. Add core business logic [agent: architect]
- The main intelligence/processing based on: {domain}
- Tests: unit tests for pure functions
- Files: src/*/services/*.py, tests/test_services.py
"""

        ctx = setup_project(
            name=name,
            project_root=project_root,
            project_md=project_md,
            north_star_md=north_star_md,
            backlog_md=backlog_md,
            tech_stack=tech_stack,
            test_command=f"cd {project_root} && PYTHONPATH=src pytest tests/ -q",
        )

        # Register in agency DB
        try:
            from agency_db import upsert_project
            upsert_project(name, str(project_root))
        except Exception:
            pass

        return (
            f"✅ <b>Project '{name}' created!</b>\n\n"
            f"📁 {project_root}\n"
            f"🤖 6 universal agents + orchestrator\n"
            f"📋 5 backlog tasks ready\n"
            f"🧪 {tech_stack} scaffold with test suite\n\n"
            f"Send /run {name} to start the first session, or I'll pick it up on the next cron cycle."
        )

    except Exception as e:
        logger.error("Intake failed: %s", e)
        return f"❌ Error creating project: {e}\n\nTry again with /new"
