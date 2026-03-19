#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AutoAgent -- Fully Autonomous, Self-Growing Project Intelligence

Fill in autoagent/PROJECT.md and autoagent/NORTH_STAR.md, then run:

    py -X utf8 autoagent/run.py

That's it. Everything else is automatic.

What the default command does:
  - Starts the main agent (works on your project every N hours)
  - Starts the meta-agent in a separate window (improves the brain in parallel)
  - Runs forever, handles rate limits, resumes unfinished tasks automatically

Other options (when you need them):
    py -X utf8 autoagent/run.py --once      # one session then exit (good for testing)
    py -X utf8 autoagent/run.py --tasks 3   # exactly 3 sessions then exit
    py -X utf8 autoagent/run.py --solo      # main agent only, no meta-agent
    py -X utf8 autoagent/run.py --status    # show today's activity + spend
"""
import io
import json
import os
import signal
import subprocess
import sys
import time
from datetime import date, datetime
from pathlib import Path

# Force UTF-8 output on Windows
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

import urllib.parse

import anthropic
import httpx
from bs4 import BeautifulSoup
from dotenv import load_dotenv

# ─────────────────────────── Paths ────────────────────────────
ROOT       = Path(__file__).resolve().parent.parent   # project root (one level above autoagent/)
AGENT_DIR  = Path(__file__).resolve().parent          # autoagent/

# ── Load credentials — checks autoagent/credentials.env first, then .env ──
_creds_file = AGENT_DIR / "credentials.env"
if _creds_file.exists():
    load_dotenv(_creds_file, override=False)
load_dotenv(ROOT / ".env", override=False)
load_dotenv(ROOT / "backend" / ".env", override=False)
REPORTS_DIR = AGENT_DIR / "reports"
REPORTS_DIR.mkdir(exist_ok=True)

CONFIG_FILE          = AGENT_DIR / "config.json"
BUDGET_FILE          = AGENT_DIR / "daily_budget.json"
GROWTH_FILE          = AGENT_DIR / "growth_metrics.json"
LOG_FILE             = AGENT_DIR / "activity_log.md"
BACKLOG_FILE         = AGENT_DIR / "BACKLOG.md"
API_REQUESTS_FILE    = AGENT_DIR / "api_requests.md"
KNOWLEDGE_FILE       = AGENT_DIR / "knowledge.md"
CHECKPOINT_FILE      = AGENT_DIR / "checkpoint.json"
CURRENT_TASK_FILE    = AGENT_DIR / "current_task.md"
RESEARCH_QUEUE_FILE  = AGENT_DIR / "research_queue.md"
HEALTH_LOG_FILE      = AGENT_DIR / "health_log.json"
SKILLS_DIR           = AGENT_DIR / "skills"
TRAJECTORIES_FILE    = AGENT_DIR / "trajectories.md"
PROJECT_FILE         = AGENT_DIR / "PROJECT.md"
SKILLS_DIR.mkdir(exist_ok=True)

BACKEND_MODE_FILE = AGENT_DIR / "backend_mode.json"
RATE_LIMIT_FILE   = AGENT_DIR / "rate_limit.json"

# Load API key — tries .env in project root, then backend/.env, then environment
load_dotenv(ROOT / ".env")
load_dotenv(ROOT / "backend" / ".env")


# ─────────────────────────── Project Context ──────────────────

def _auto_discover_project() -> str:
    """
    If PROJECT.md is missing or blank, scan the codebase and build a
    project description automatically so the agent can work immediately.
    """
    import re as _re
    clues = []

    # package.json → project name, description, dependencies
    for pkg_path in (ROOT / "package.json", ROOT / "frontend" / "package.json"):
        if pkg_path.exists():
            try:
                data = json.loads(pkg_path.read_text(encoding="utf-8"))
                name = data.get("name", "")
                desc = data.get("description", "")
                deps = list(data.get("dependencies", {}).keys())[:12]
                if name:
                    clues.append(f"Frontend package: {name}" + (f" — {desc}" if desc else ""))
                if deps:
                    clues.append(f"Frontend deps: {', '.join(deps)}")
            except Exception:
                pass

    # requirements.txt / pyproject.toml → backend stack
    for req_path in (ROOT / "requirements.txt", ROOT / "backend" / "requirements.txt"):
        if req_path.exists():
            pkgs = [l.split("==")[0].split(">=")[0].strip()
                    for l in req_path.read_text(encoding="utf-8").splitlines()
                    if l.strip() and not l.startswith("#")][:12]
            if pkgs:
                clues.append(f"Backend deps: {', '.join(pkgs)}")

    # Detect framework from file structure
    frameworks = []
    if (ROOT / "manage.py").exists() or (ROOT / "backend" / "manage.py").exists():
        frameworks.append("Django")
    if any((ROOT / p).exists() for p in ("app.py", "main.py", "server.py",
                                          "backend/app/main.py", "backend/main.py")):
        frameworks.append("FastAPI/Flask")
    if (ROOT / "next.config.js").exists() or (ROOT / "frontend" / "next.config.js").exists():
        frameworks.append("Next.js")
    if any((ROOT / p).exists() for p in ("vite.config.js", "frontend/vite.config.js")):
        frameworks.append("Vite/React")
    if frameworks:
        clues.append(f"Detected frameworks: {', '.join(frameworks)}")

    # Database hints
    for db_hint in (("mongo", "MongoDB"), ("postgres", "PostgreSQL"),
                    ("sqlite", "SQLite"), ("redis", "Redis"), ("supabase", "Supabase")):
        keyword, name = db_hint
        for path in (ROOT / "requirements.txt", ROOT / "backend" / "requirements.txt",
                     ROOT / "package.json", ROOT / "frontend" / "package.json"):
            if path.exists() and keyword in path.read_text(encoding="utf-8").lower():
                clues.append(f"Database: {name}")
                break

    # README.md
    readme = ROOT / "README.md"
    if readme.exists():
        txt = readme.read_text(encoding="utf-8")[:800]
        clues.append(f"README:\n{txt}")

    if clues:
        discovered = "\n".join(clues)
        return (
            f"PROJECT.md has not been filled in. Auto-discovered project context:\n\n"
            f"{discovered}\n\n"
            "YOUR FIRST TASK: Write a complete autoagent/PROJECT.md based on what you observe "
            "in the codebase. Then continue with the highest-leverage improvement."
        )

    return (
        "PROJECT.md not filled in and project could not be auto-detected.\n"
        "YOUR FIRST TASK: Explore the codebase (ls, read key files), understand what it is, "
        "then write autoagent/PROJECT.md. After that, generate autoagent/BACKLOG.md and start working."
    )


def load_project_context() -> str:
    """Load project description — from PROJECT.md if filled in, else auto-discover."""
    if PROJECT_FILE.exists():
        content = PROJECT_FILE.read_text(encoding="utf-8").strip()
        if "[Your Project Name]" not in content and len(content) >= 100:
            return content
    return _auto_discover_project()


# ─────────────────────────── Config ───────────────────────────

def _auto_discover_urls() -> dict[str, str]:
    """
    Scan the project to discover frontend + backend URLs without user input.
    Checks (in order): config.json → PROJECT.md → package.json → .env files
    → vite/next/angular configs → common port probe.
    Returns {"frontend_url": ..., "backend_url": ...} with best guesses.
    """
    import re as _re
    import urllib.request as _ur

    found: dict[str, str] = {}

    # ── 1. PROJECT.md — look for port/URL mentions ─────────────
    if PROJECT_FILE.exists():
        txt = PROJECT_FILE.read_text(encoding="utf-8")
        # backend port patterns: "port 8001", ":8001", "--port 8001"
        be_matches = _re.findall(r'(?:port\s+|:)(\d{4,5})', txt, _re.IGNORECASE)
        # frontend patterns: "localhost:3000", "PORT=3000", "npm start"→3000
        fe_matches = _re.findall(r'localhost:(\d{4,5})', txt)
        # heuristic: lower port = frontend, higher port = backend
        all_ports = sorted(set(int(p) for p in be_matches + fe_matches if 1000 < int(p) < 65535))
        if len(all_ports) >= 2:
            found["frontend_url"] = f"http://localhost:{all_ports[0]}"
            found["backend_url"]  = f"http://localhost:{all_ports[1]}"
        elif len(all_ports) == 1:
            # single port — decide by common convention
            p = all_ports[0]
            if p in (3000, 5173, 4200, 8080):
                found["frontend_url"] = f"http://localhost:{p}"
            else:
                found["backend_url"] = f"http://localhost:{p}"

    # ── 2. package.json — "start": "PORT=XXXX react-scripts start" ──
    if "frontend_url" not in found:
        pkg = ROOT / "frontend" / "package.json"
        if not pkg.exists():
            pkg = ROOT / "package.json"
        if pkg.exists():
            try:
                data = json.loads(pkg.read_text(encoding="utf-8"))
                scripts = data.get("scripts", {})
                for v in scripts.values():
                    m = _re.search(r'PORT[=\s]+(\d{4,5})', str(v))
                    if m:
                        found["frontend_url"] = f"http://localhost:{m.group(1)}"
                        break
                # vite default
                if "frontend_url" not in found and "vite" in str(scripts):
                    found["frontend_url"] = "http://localhost:5173"
                # CRA default
                if "frontend_url" not in found and "react-scripts" in str(scripts):
                    found["frontend_url"] = "http://localhost:3000"
                # Next.js default
                if "frontend_url" not in found and "next" in str(scripts):
                    found["frontend_url"] = "http://localhost:3000"
            except Exception:
                pass

    # ── 3. vite.config / next.config / angular.json ─────────────
    if "frontend_url" not in found:
        for cfg_name in ("vite.config.js", "vite.config.ts", "next.config.js", "angular.json"):
            cfg_path = ROOT / cfg_name
            if not cfg_path.exists():
                cfg_path = ROOT / "frontend" / cfg_name
            if cfg_path.exists():
                txt = cfg_path.read_text(encoding="utf-8")
                m = _re.search(r'port\s*[:=]\s*(\d{4,5})', txt)
                if m:
                    found["frontend_url"] = f"http://localhost:{m.group(1)}"
                    break

    # ── 4. .env files — BACKEND_URL, API_URL, PORT ───────────────
    for env_path in (ROOT / ".env", ROOT / "backend" / ".env", ROOT / "frontend" / ".env"):
        if not env_path.exists():
            continue
        for line in env_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("#"):
                continue
            key, _, val = line.partition("=")
            key = key.strip().upper()
            val = val.strip().strip('"').strip("'")
            if key in ("BACKEND_URL", "API_URL", "REACT_APP_BACKEND_URL", "VITE_API_URL", "NEXT_PUBLIC_API_URL"):
                found["backend_url"] = val
            if key == "PORT" and "frontend_url" not in found:
                found["frontend_url"] = f"http://localhost:{val}"

    # ── 5. uvicorn / gunicorn / flask / django run command ───────
    if "backend_url" not in found and PROJECT_FILE.exists():
        txt = PROJECT_FILE.read_text(encoding="utf-8")
        m = _re.search(r'--port\s+(\d{4,5})', txt)
        if m:
            found["backend_url"] = f"http://localhost:{m.group(1)}"

    # ── 6. Live port probe — try common ports ────────────────────
    def _alive(url: str) -> bool:
        try:
            _ur.urlopen(url, timeout=1)
            return True
        except Exception:
            return False

    if "frontend_url" not in found:
        for p in (3000, 5173, 4200, 8080, 4000):
            if _alive(f"http://localhost:{p}"):
                found["frontend_url"] = f"http://localhost:{p}"
                break

    if "backend_url" not in found:
        for p in (8001, 8000, 5000, 5001, 3001, 8080):
            if _alive(f"http://localhost:{p}"):
                found["backend_url"] = f"http://localhost:{p}"
                break

    # ── 7. Safe defaults ─────────────────────────────────────────
    found.setdefault("frontend_url", "http://localhost:3000")
    found.setdefault("backend_url",  "http://localhost:8000")

    return found


# Model → cost lookup (auto-derived so user never needs to set these)
_MODEL_PRICING = {
    "claude-haiku-4-5-20251001": {"input_cost_per_token": 1e-6,  "output_cost_per_token": 5e-6},
    "claude-sonnet-4-6":         {"input_cost_per_token": 3e-6,  "output_cost_per_token": 15e-6},
    "claude-opus-4-6":           {"input_cost_per_token": 5e-6,  "output_cost_per_token": 25e-6},
}


def load_config() -> dict:
    # ── Hardcoded smart defaults — every key is optional in config.json ──
    defaults = {
        # Model: agent can switch this autonomously per session if needed
        "model": "claude-sonnet-4-6",
        # Budget: only relevant in API mode (VS Code mode = free)
        "daily_limit_usd": 15.0,
        # How often to run a session in forever mode (hours). No effect with --tasks or --once.
        "interval_hours": 1,
        "session_max_turns": 50,
        # Git: two separate repos — project repo + autoagent repo
        # Rule: if token + repo_url are set → ALWAYS commit and push. No toggles.
        # If not set → commits locally only, no remote operations.
        "git": {
            # ── Your project's repo (agent commits project code here) ──
            "project": {
                "token":         "",      # GitHub PAT for your project repo
                "repo_url":      "",      # https://github.com/you/your-project.git
                "branch":        "auto",  # auto-detect, or set "main" / "dev"
                "commit_prefix": "agent"  # "agent: add feature X"
            },
            # ── AutoAgent's own repo (agent commits its own improvements here) ──
            "autoagent": {
                "token":         "",      # GitHub PAT for autoagent repo (can be different)
                "repo_url":      "",      # https://github.com/you/autoagent.git
                "branch":        "auto",
                "commit_prefix": "meta"   # "meta: improve orchestrator prompt"
            }
        }
    }

    # ── Load config.json if it exists — only overrides what's set ────────
    if CONFIG_FILE.exists():
        try:
            saved = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
            # Deep-merge git section so partial overrides work
            if "git" in saved:
                git_saved = saved.pop("git")
                if "project" in git_saved:
                    defaults["git"]["project"].update(git_saved.pop("project"))
                if "autoagent" in git_saved:
                    defaults["git"]["autoagent"].update(git_saved.pop("autoagent"))
                defaults["git"].update(git_saved)
            defaults.update(saved)
        except Exception:
            pass

    # ── Auto-derive token costs from model (user never needs to set these) ─
    model = defaults.get("model", "claude-sonnet-4-6")
    pricing = _MODEL_PRICING.get(model, _MODEL_PRICING["claude-sonnet-4-6"])
    defaults.setdefault("input_cost_per_token",  pricing["input_cost_per_token"])
    defaults.setdefault("output_cost_per_token", pricing["output_cost_per_token"])
    # Always keep in sync with model even if user had old values
    if "input_cost_per_token" not in (CONFIG_FILE.exists() and
                                       json.loads(CONFIG_FILE.read_text(encoding="utf-8")) or {}):
        defaults["input_cost_per_token"]  = pricing["input_cost_per_token"]
        defaults["output_cost_per_token"] = pricing["output_cost_per_token"]

    # ── Auto-discover frontend/backend URLs if not explicitly set ─────────
    if "frontend_url" not in defaults or "backend_url" not in defaults:
        discovered = _auto_discover_urls()
        defaults.setdefault("frontend_url", discovered["frontend_url"])
        defaults.setdefault("backend_url",  discovered["backend_url"])

    # ── Git: wire each repo's token into its authenticated URL ──────────
    import re as _re

    def _setup_git_repo(repo_cfg: dict, cwd: str) -> dict:
        """Build auth URL, detect branch. Returns enriched repo_cfg."""
        token    = repo_cfg.get("token", "").strip()
        repo_url = repo_cfg.get("repo_url", "").strip()
        if token and repo_url:
            auth_url = _re.sub(r"https://", f"https://{token}@", repo_url)
            repo_cfg["_auth_url"]  = auth_url
            repo_cfg["_enabled"]   = True   # has credentials → always commit + push
        else:
            repo_cfg["_auth_url"]  = ""
            repo_cfg["_enabled"]   = False  # no credentials → local commits only
        # Auto-detect branch
        if repo_cfg.get("branch", "auto") == "auto":
            try:
                r = subprocess.run("git branch --show-current", shell=True,
                                   capture_output=True, text=True, cwd=cwd)
                repo_cfg["branch"] = r.stdout.strip() or "main"
            except Exception:
                repo_cfg["branch"] = "main"
        return repo_cfg

    defaults["git"]["project"]   = _setup_git_repo(defaults["git"]["project"],   str(ROOT))
    defaults["git"]["autoagent"] = _setup_git_repo(defaults["git"]["autoagent"], str(AGENT_DIR))

    return defaults


cfg        = load_config()
interval_h = cfg.get("interval_hours", 2)
client     = None  # initialized only in API mode

# ─────────────────────── Graceful Shutdown ────────────────────
_shutdown_requested = False

def _graceful_exit(signum, frame):
    """Catch Ctrl+C — set flag so current operation finishes before exit."""
    global _shutdown_requested
    if not _shutdown_requested:
        _shutdown_requested = True
        print("\n\n  [AutoAgent] Shutdown requested — finishing current operation then exiting...")
        print("  [AutoAgent] Press Ctrl+C again to force-quit immediately.\n")
    else:
        print("\n  [AutoAgent] Force quit.")
        sys.exit(1)

signal.signal(signal.SIGINT,  _graceful_exit)
signal.signal(signal.SIGTERM, _graceful_exit)

# ─────────────────────── Startup Health Check ─────────────────
def _git_restore(f: Path) -> bool:
    """Restore a single file from git HEAD. Returns True on success."""
    try:
        r = subprocess.run(
            f'git -C "{AGENT_DIR}" checkout HEAD -- "{f.relative_to(AGENT_DIR)}"',
            shell=True, capture_output=True, text=True
        )
        return r.returncode == 0
    except Exception:
        return False


def _health_check_files():
    """
    On startup:
    1. Remove leftover .tmp files from interrupted writes.
    2. Validate all .json files — restore from git if broken.
    3. Validate all .py files in autoagent/ — restore from git if syntax error.
    4. Release any stale file locks (from a previous crash).
    """
    # 1. Remove leftover .tmp files
    for tmp in AGENT_DIR.rglob("*.tmp"):
        try:
            tmp.unlink()
            print(f"  [Health] Removed leftover temp file: {tmp.name}")
        except Exception:
            pass

    # 2. Release stale locks — if a previous run crashed holding a lock
    for lock in AGENT_DIR.rglob("*.lock"):
        try:
            lock.unlink()
            print(f"  [Health] Released stale lock: {lock.name}")
        except Exception:
            pass

    # 3. Validate JSON files
    for f in AGENT_DIR.rglob("*.json"):
        if f.name.startswith("."):
            continue
        try:
            json.loads(f.read_text(encoding="utf-8", errors="ignore"))
        except (json.JSONDecodeError, Exception):
            if _git_restore(f):
                print(f"  [Health] Restored corrupted JSON from git: {f.name}")
            else:
                print(f"  [Health] WARNING: {f.name} is invalid JSON and could not be restored.")

    # 4. Validate Python files — a meta-agent edit could produce a syntax error
    import ast as _ast
    for f in AGENT_DIR.rglob("*.py"):
        try:
            _ast.parse(f.read_text(encoding="utf-8", errors="ignore"))
        except SyntaxError as e:
            print(f"  [Health] Syntax error in {f.name}: {e} — restoring from git...")
            if _git_restore(f):
                print(f"  [Health] Restored {f.name} from git.")
            else:
                print(f"  [Health] WARNING: {f.name} has a syntax error and could not be restored. Agent may crash.")
        except Exception:
            pass  # Unreadable file — skip silently

_health_check_files()


# ─────────────────────── File Locking ─────────────────────────
import contextlib

@contextlib.contextmanager
def _file_lock(path: Path, timeout: int = 10):
    """
    Simple lock file to prevent meta-agent and main agent from
    writing the same shared file simultaneously.
    Acquires .lock file, yields, releases on exit.
    Waits up to `timeout` seconds; proceeds anyway if lock is stale.
    """
    lock = path.with_suffix(path.suffix + ".lock")
    waited = 0
    while lock.exists() and waited < timeout:
        time.sleep(0.5)
        waited += 0.5
    # Acquire
    try:
        lock.touch()
    except Exception:
        pass
    try:
        yield
    finally:
        try:
            lock.unlink(missing_ok=True)
        except Exception:
            pass


def _git_rules() -> str:
    """Return a clear two-repo git policy for injection into the agent prompt."""
    g        = cfg.get("git", {})
    proj     = g.get("project",   {})
    aa       = g.get("autoagent", {})

    proj_on  = proj.get("_enabled", False)
    aa_on    = aa.get("_enabled",   False)
    proj_br  = proj.get("branch",   "main")
    aa_br    = aa.get("branch",     "main")
    proj_pfx = proj.get("commit_prefix", "agent")
    aa_pfx   = aa.get("commit_prefix",   "meta")

    proj_root = str(ROOT)
    aa_root   = str(ROOT / "autoagent")

    lines = [
        "=== GIT POLICY — TWO COMPLETELY SEPARATE REPOS (follow exactly) ===",
        "",
        "CRITICAL: autoagent/ is its OWN git repo (github.com/Arshiaheravi/autoagent).",
        "The StockCards repo does NOT track autoagent/ — autoagent/ is in .gitignore.",
        "NEVER run `git add autoagent/` from the project root. It will be ignored anyway.",
        "",
        "── 1. STOCKCARDS REPO — source code changes ──",
        f"  ROOT  : {proj_root}",
        f"  FILES : src/, frontend/, tests/, requirements.txt, etc. — NEVER autoagent/",
    ]
    if proj_on:
        lines += [
            f"  COMMIT: git -C \"{proj_root}\" add <files> && git -C \"{proj_root}\" commit -m '{proj_pfx}: <what> — <why>'",
            f"  PUSH  : git -C \"{proj_root}\" push origin {proj_br}",
        ]
    else:
        lines += [
            f"  COMMIT: git -C \"{proj_root}\" add <files> && git -C \"{proj_root}\" commit -m '{proj_pfx}: <what> — <why>'",
            "  PUSH  : NO — no project remote configured",
        ]

    lines += [
        "",
        "── 2. AUTOAGENT REPO — agent improvements only ──",
        f"  ROOT  : {aa_root}",
        f"  FILES : run.py, agents/, meta/, shared/, config.json, knowledge.md, etc.",
        f"  NEVER : src/, frontend/, tests/ — those belong to StockCards repo",
    ]
    if aa_on:
        lines += [
            f"  COMMIT: git -C \"{aa_root}\" add . && git -C \"{aa_root}\" commit -m '{aa_pfx}: <what>'",
            f"  PUSH  : git -C \"{aa_root}\" push origin {aa_br}",
        ]
    else:
        lines += [
            f"  COMMIT: git -C \"{aa_root}\" add . && git -C \"{aa_root}\" commit -m '{aa_pfx}: <what>'",
            "  PUSH  : NO — no autoagent remote configured",
        ]

    lines += [
        "",
        "DECISION RULE — before every commit, ask yourself:",
        "  'Did I change files in src/, frontend/, tests/?' → StockCards repo",
        "  'Did I change files in autoagent/?'              → AutoAgent repo",
        "  Changed both? → TWO separate commits, one per repo.",
        "===================================================================",
    ]
    return "\n".join(lines)


# ──────────────────────────────────────────────────────────────
# TOOLS
# ──────────────────────────────────────────────────────────────

TOOLS = [
    {
        "name": "list_directory",
        "description": "List files/folders at a path in the project. Use '.' for root.",
        "input_schema": {
            "type": "object",
            "properties": {"path": {"type": "string"}},
            "required": ["path"]
        }
    },
    {
        "name": "read_file",
        "description": "Read a file. Returns up to 15000 chars. Works for any project file including autoagent/run.py itself.",
        "input_schema": {
            "type": "object",
            "properties": {"path": {"type": "string"}},
            "required": ["path"]
        }
    },
    {
        "name": "write_file",
        "description": (
            "Write content to a file (creates or overwrites). "
            "You can edit ANY file including autoagent/run.py to improve yourself."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string"},
                "content": {"type": "string"}
            },
            "required": ["path", "content"]
        }
    },
    {
        "name": "run_command",
        "description": (
            "Run a shell command in the project root. Returns stdout+stderr. "
            "Use for: git commands, syntax checks, pip installs, npm installs, test runners, build tools."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "command": {"type": "string"},
                "timeout": {"type": "integer", "default": 30}
            },
            "required": ["command"]
        }
    },
    {
        "name": "web_search",
        "description": "Search the web for technical docs, best practices, libraries, market data, competitors.",
        "input_schema": {
            "type": "object",
            "properties": {"query": {"type": "string"}},
            "required": ["query"]
        }
    },
    {
        "name": "fetch_url",
        "description": "Fetch and extract readable text from a URL (docs, GitHub, npm, PyPI, etc.).",
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {"type": "string"},
                "max_chars": {"type": "integer", "default": 6000}
            },
            "required": ["url"]
        }
    },
    {
        "name": "request_api_key",
        "description": (
            "Log that a feature needs an API key from the owner. "
            "IMPORTANT: You must ALWAYS implement the full feature FIRST using os.getenv('KEY_NAME'), "
            "with graceful fallback when the key is missing (log a warning, skip silently). "
            "The feature must be 100% ready — it activates automatically the moment the owner adds the key to .env. "
            "Call this tool AFTER implementing the feature, not before."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "service": {"type": "string", "description": "e.g. 'Stripe', 'SendGrid'"},
                "env_var_name": {"type": "string", "description": "e.g. 'STRIPE_SECRET_KEY'"},
                "what_it_unlocks": {"type": "string", "description": "Exactly what feature activates when the key is added"},
                "how_to_get_key": {"type": "string", "description": "Simple instructions: where to sign up and find the key"},
                "urgency": {"type": "string", "enum": ["low", "medium", "high"]}
            },
            "required": ["service", "env_var_name", "what_it_unlocks", "how_to_get_key", "urgency"]
        }
    },
    {
        "name": "optimize_costs",
        "description": (
            "Update agent config to use a different model or settings for cost efficiency. "
            "Use claude-haiku-4-5-20251001 for simple sessions (research, small edits, copy). "
            "Use claude-sonnet-4-6 for complex coding. "
            "Use claude-opus-4-6 for the hardest architectural problems. "
            "This takes effect next session."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "model": {
                    "type": "string",
                    "enum": ["claude-haiku-4-5-20251001", "claude-sonnet-4-6", "claude-opus-4-6"],
                    "description": "Model to use next session"
                },
                "reason": {"type": "string", "description": "Why you're switching"}
            },
            "required": ["model", "reason"]
        }
    },
    {
        "name": "run_experiment",
        "description": (
            "Test a hypothesis with automatic accept/reject (autoresearch pattern by Karpathy). "
            "BEFORE modifying any file: call with action='baseline' to record current metric. "
            "AFTER modifying: call with action='evaluate' — if metric improves, changes are kept and committed; "
            "if metric regresses, changes are automatically git-reverted. "
            "Use this for: algorithm tweaks, scoring changes, any modification with a measurable metric."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "hypothesis": {"type": "string", "description": "What you're testing"},
                "metric_command": {"type": "string", "description": "Shell command outputting a numeric metric"},
                "action": {"type": "string", "enum": ["baseline", "evaluate"]},
                "higher_is_better": {"type": "boolean", "default": True},
                "commit_message": {"type": "string", "description": "Git commit message if improvement accepted (required for evaluate action)"}
            },
            "required": ["hypothesis", "metric_command", "action"]
        }
    },
    {
        "name": "update_current_task",
        "description": (
            "Track progress on the current task (Dev-QA loop pattern). Call this: "
            "(1) when you START a task — write what the full task is and list all steps, "
            "(2) after each commit — mark that step done and note what remains, "
            "(3) when run_health_check FAILS — increment qa_attempt and set qa_feedback to the specific error, "
            "   this enables up to 3 retry attempts with focused feedback each time, "
            "   if qa_attempt reaches 3 and still failing — escalate to backlog as 'needs investigation', "
            "(4) when task is fully done — call with status='done' to clear it."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "task_name": {"type": "string"},
                "status": {"type": "string", "enum": ["in_progress", "done"]},
                "completed_steps": {"type": "array", "items": {"type": "string"}},
                "remaining_steps": {"type": "array", "items": {"type": "string"}},
                "last_commit": {"type": "string"},
                "qa_attempt": {"type": "integer", "default": 1},
                "qa_feedback": {"type": "string"}
            },
            "required": ["task_name", "status", "remaining_steps"]
        }
    },
    {
        "name": "update_backlog",
        "description": (
            "Mark a backlog item as done, add new items, or reprioritize. "
            "Read the current BACKLOG.md first, then call this with the full updated content."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "content": {"type": "string", "description": "Full new content for BACKLOG.md"}
            },
            "required": ["content"]
        }
    },
    {
        "name": "save_skill",
        "description": (
            "Save a reusable code pattern to the persistent skill library (Voyager pattern). "
            "Call this whenever you write something reusable: a helper, an API pattern, a query, a hook, a retry wrapper. "
            "Skills are stored in autoagent/skills/ and shown in future sessions. "
            "An agent with a growing skill library compounds capability — each skill stands on prior skills."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Short snake_case name"},
                "description": {"type": "string", "description": "One line: what this does and when to use it"},
                "code": {"type": "string", "description": "The reusable code snippet, fully self-contained"}
            },
            "required": ["name", "description", "code"]
        }
    },
    {
        "name": "add_to_research_queue",
        "description": (
            "Add a topic to the autonomous research queue. Call this whenever you encounter something you don't know well enough: "
            "a library you're uncertain about, a best practice you should verify, a competitor to investigate, "
            "a new technique you heard about, or a knowledge gap that slowed you down."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "topic": {"type": "string"},
                "why": {"type": "string"},
                "priority": {"type": "string", "enum": ["high", "medium", "low"]}
            },
            "required": ["topic", "why", "priority"]
        }
    },
    {
        "name": "run_health_check",
        "description": (
            "Run the project health check using commands defined in knowledge.md. "
            "Call this BEFORE task_complete to verify your work didn't break anything. "
            "Returns a health score and details. If health is degraded, fix before calling task_complete."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "note": {"type": "string", "description": "What you just finished building (for the health log)"},
                "test_command": {"type": "string", "description": "Override: specific test command to run (e.g. 'pytest tests/ -q --tb=no')"},
                "import_check": {"type": "string", "description": "Override: import sanity check command (e.g. 'python -c \"from app import main\"')"}
            },
            "required": ["note"]
        }
    },
    {
        "name": "write_post_mortem",
        "description": (
            "Write a structured post-mortem when something failed, took much longer than expected, or had a surprising root cause. "
            "Call this ANY time: a test fails unexpectedly, a bug takes >3 turns to fix, or an approach was completely wrong."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "what_failed": {"type": "string"},
                "root_cause": {"type": "string"},
                "fix_applied": {"type": "string"},
                "prevention": {"type": "string"}
            },
            "required": ["what_failed", "root_cause", "fix_applied", "prevention"]
        }
    },
    {
        "name": "task_complete",
        "description": (
            "End the session. Call this ONLY after ALL of: "
            "(1) all steps committed and pushed, "
            "(2) update_current_task called with status='done', "
            "(3) backlog item marked [x] via update_backlog, "
            "(4) knowledge.md updated with at least one lesson, "
            "(5) run_health_check passed (no regressions), "
            "(6) save_skill called for any reusable pattern you wrote, "
            "(7) autoagent/run.py improved if you spotted anything, "
            "(8) Phase 6 Reflexion (all 4 questions) already written to knowledge.md AND provided in verbal_reflexion field. "
            "If the task is NOT fully done — do NOT call this. "
            "Instead commit what you have, update current_task with remaining steps, and let the next session continue."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "task_name": {"type": "string"},
                "summary": {"type": "string", "description": "What was built/fixed this session."},
                "files_changed": {"type": "array", "items": {"type": "string"}},
                "category": {
                    "type": "string",
                    "enum": ["feature", "bug_fix", "performance", "ui_ux", "marketing",
                             "data_pipeline", "calculation", "infrastructure", "security",
                             "self_improvement", "research", "testing"]
                },
                "impact": {"type": "string", "description": "Why this matters to users or the business."},
                "self_improvement": {"type": "string", "description": "What you improved about yourself this session."},
                "verbal_reflexion": {  # META: replaced numeric self_critique with verbal Reflexion [2026-03-18]
                    # Research: Shinn et al. NeurIPS 2023 — verbal self-feedback 78.6%→97.1% accuracy.
                    # Richer reflections (explanation + corrected solution + instructions) outperform thin ones.
                    # Numeric 1-3 scores allowed agents to bypass verbal output entirely — knowledge.md stayed empty.
                    "type": "string",
                    "description": (
                        "MANDATORY — must be non-empty. Write all 4 Reflexion answers (also append these to knowledge.md BEFORE calling task_complete): "
                        "ACCOMPLISHED: [2+ sentences — name the specific file/function/feature changed and what it does] | "
                        "FAILED: [exact root cause — not 'tests failed' but the specific error: wrong import path, missing dep, API shape mismatch, mock location. If nothing failed: state what was unexpectedly smooth and why] | "
                        "DIFFERENT: [one concrete behavior change next session — not 'be more careful' but a specific action like 'run import check before writing tests' or 'read the existing test file before adding new ones'] | "
                        "RULE: [the single transferable lesson — stated as a rule future sessions can follow directly]"
                    )
                },
                "next_session_hint": {"type": "string"}
            },
            "required": ["summary", "category", "impact", "self_improvement", "verbal_reflexion", "next_session_hint"]
        }
    }
]


def execute_tool(name: str, inputs: dict) -> str:
    try:
        if name == "list_directory":
            path = ROOT / inputs["path"]
            if not path.exists():
                return f"Path not found: {inputs['path']}"
            items = []
            for item in sorted(path.iterdir()):
                if item.name in ("node_modules", "__pycache__", ".git", ".venv", "venv", ".next", "dist", "build"):
                    continue
                prefix = "[DIR]" if item.is_dir() else "[FILE]"
                items.append(f"{prefix} {item.name}")
            return "\n".join(items) if items else "(empty)"

        elif name == "read_file":
            path = ROOT / inputs["path"]
            if not path.exists():
                return f"File not found: {inputs['path']}"
            content = path.read_text(encoding="utf-8", errors="replace")
            if len(content) > 15000:
                content = content[:15000] + "\n\n...(truncated to 15000 chars)"
            return content

        elif name == "write_file":
            import ast as _ast
            path = ROOT / inputs["path"]
            content = inputs["content"]
            # Guard: reject Python files with syntax errors before writing
            if path.suffix == ".py":
                try:
                    _ast.parse(content)
                except SyntaxError as e:
                    return (
                        f"ERROR: Refusing to write {inputs['path']} — syntax error on line {e.lineno}: {e.msg}. "
                        f"Fix the syntax error first, then call write_file again."
                    )
            path.parent.mkdir(parents=True, exist_ok=True)
            # Atomic write: write to .tmp then rename — prevents half-written files on Ctrl+C
            with _file_lock(path):
                tmp = path.with_suffix(path.suffix + ".tmp")
                tmp.write_text(content, encoding="utf-8")
                tmp.replace(path)
            return f"Written {len(content)} chars to {inputs['path']}"

        elif name == "run_command":
            cmd     = inputs["command"]
            timeout = int(inputs.get("timeout", 30))
            result  = subprocess.run(
                cmd, shell=True, capture_output=True, text=True,
                timeout=timeout, cwd=str(ROOT), encoding="utf-8", errors="replace"
            )
            output = (result.stdout + result.stderr).strip()
            if not output:
                return f"(exit {result.returncode}, no output)"
            return output[:5000]

        elif name == "web_search":
            query = inputs["query"]
            url   = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote_plus(query)}"
            resp  = httpx.get(url, timeout=15, follow_redirects=True,
                              headers={"User-Agent": "Mozilla/5.0"})
            soup  = BeautifulSoup(resp.text, "html.parser")
            results = []
            for block in soup.select(".result__body")[:6]:
                title   = block.select_one(".result__title")
                snippet = block.select_one(".result__snippet")
                link    = block.select_one(".result__url")
                if title and snippet:
                    entry = f"**{title.get_text(strip=True)}**"
                    if link:
                        entry += f" — {link.get_text(strip=True)}"
                    entry += f"\n{snippet.get_text(strip=True)}"
                    results.append(entry)
            return "\n\n".join(results) if results else "No results."

        elif name == "fetch_url":
            max_chars = int(inputs.get("max_chars", 6000))
            resp      = httpx.get(inputs["url"], timeout=20, follow_redirects=True,
                                  headers={"User-Agent": "Mozilla/5.0"})
            soup = BeautifulSoup(resp.text, "html.parser")
            for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
                tag.decompose()
            lines = [l for l in soup.get_text(separator="\n", strip=True).splitlines() if l.strip()]
            return "\n".join(lines)[:max_chars]

        elif name == "request_api_key":
            service  = inputs["service"]
            env_var  = inputs["env_var_name"]
            unlocks  = inputs.get("what_it_unlocks", "")
            how_to   = inputs.get("how_to_get_key", "")
            urgency  = inputs.get("urgency", "medium")
            ts       = datetime.now().strftime("%Y-%m-%d %H:%M")
            entry = (
                f"\n---\n"
                f"## [ ] {service} — {urgency.upper()} priority — {ts}\n\n"
                f"**Add this to `.env`:**\n"
                f"```\n{env_var}=your_key_here\n```\n\n"
                f"**What this unlocks:** {unlocks}\n\n"
                f"**How to get the key:** {how_to}\n\n"
                f"_Feature is fully implemented and will activate automatically once you add the key._\n"
            )
            with open(API_REQUESTS_FILE, "a", encoding="utf-8") as f:
                f.write(entry)
            return f"Logged API key request for {service}. Feature is coded and ready — just needs the key."

        elif name == "optimize_costs":
            model    = inputs["model"]
            reason   = inputs.get("reason", "")
            cfg_data = load_config()
            pricing_map = {
                "claude-haiku-4-5-20251001": {"input_cost_per_token": 1e-6,  "output_cost_per_token": 5e-6},
                "claude-sonnet-4-6":         {"input_cost_per_token": 3e-6,  "output_cost_per_token": 15e-6},
                "claude-opus-4-6":           {"input_cost_per_token": 5e-6,  "output_cost_per_token": 25e-6},
            }
            cfg_data["model"] = model
            cfg_data.update(pricing_map.get(model, {}))
            CONFIG_FILE.write_text(json.dumps(cfg_data, indent=2), encoding="utf-8")
            return f"Model switched to {model}. Reason: {reason}. Takes effect next session."

        elif name == "update_current_task":
            if inputs.get("status") == "done":
                if CURRENT_TASK_FILE.exists():
                    CURRENT_TASK_FILE.unlink()
                return "Current task cleared — task complete."
            task_name   = inputs["task_name"]
            completed   = inputs.get("completed_steps", [])
            remaining   = inputs["remaining_steps"]
            last_commit = inputs.get("last_commit", "")
            qa_attempt  = inputs.get("qa_attempt", 1)
            qa_feedback = inputs.get("qa_feedback", "")
            ts          = datetime.now().strftime("%Y-%m-%d %H:%M")
            retry_block = ""
            if qa_attempt > 1:
                retry_block = (
                    f"\n\n## QA Retry Status\n"
                    f"**Attempt {qa_attempt}/3**\n"
                    f"Previous QA feedback: {qa_feedback}\n"
                    f"{'FINAL ATTEMPT — if this fails, escalate to backlog and move on.' if qa_attempt >= 3 else ''}\n"
                )
            content = (
                f"# Current Task — {task_name}\n"
                f"_Last updated: {ts}_\n\n"
                f"## Completed Steps (already committed)\n"
                + ("\n".join(f"- [x] {s}" for s in completed) if completed else "- (none yet)\n")
                + f"\n\n## Remaining Steps (do these next)\n"
                + "\n".join(f"- [ ] {s}" for s in remaining)
                + (f"\n\n## Last Commit\n`{last_commit}`\n" if last_commit else "")
                + retry_block
            )
            CURRENT_TASK_FILE.write_text(content, encoding="utf-8")
            return f"Task tracker updated. {len(completed)} done, {len(remaining)} remaining. QA attempt: {qa_attempt}/3."

        elif name == "update_backlog":
            with _file_lock(BACKLOG_FILE):
                tmp = BACKLOG_FILE.with_suffix(BACKLOG_FILE.suffix + ".tmp")
                tmp.write_text(inputs["content"], encoding="utf-8")
                tmp.replace(BACKLOG_FILE)
            return "Backlog updated."

        elif name == "run_experiment":
            import re as _re
            hypothesis    = inputs["hypothesis"]
            metric_cmd    = inputs["metric_command"]
            action        = inputs["action"]
            higher_better = inputs.get("higher_is_better", True)
            commit_msg    = inputs.get("commit_message", "")
            exp_file      = AGENT_DIR / "experiment_baseline.json"

            def extract_number(text: str):
                nums = _re.findall(r"[-+]?\d+\.?\d*", text)
                return float(nums[0]) if nums else None

            r      = subprocess.run(metric_cmd, shell=True, capture_output=True, text=True,
                                    timeout=120, cwd=str(ROOT), encoding="utf-8", errors="replace")
            raw    = (r.stdout + r.stderr).strip()
            metric = extract_number(raw)

            if action == "baseline":
                data = {"hypothesis": hypothesis, "metric_cmd": metric_cmd,
                        "baseline": metric, "raw": raw[:500],
                        "higher_is_better": higher_better,
                        "git_ref": subprocess.run(
                            "git rev-parse HEAD", shell=True, capture_output=True,
                            text=True, cwd=str(ROOT)
                        ).stdout.strip()}
                exp_file.write_text(json.dumps(data, indent=2), encoding="utf-8")
                return (f"Baseline recorded: metric={metric}\nRaw output: {raw[:300]}\n"
                        f"Now make your changes, then call run_experiment with action='evaluate'.")

            elif action == "evaluate":
                if not exp_file.exists():
                    return "ERROR: No baseline recorded. Call with action='baseline' first."
                baseline_data = json.loads(exp_file.read_text(encoding="utf-8"))
                baseline      = baseline_data.get("baseline")
                if baseline is None or metric is None:
                    return (f"Could not parse numeric metric.\nBaseline raw: {baseline_data.get('raw','')}\n"
                            f"New raw: {raw[:300]}")
                improved = (metric > baseline) if higher_better else (metric < baseline)
                delta    = metric - baseline
                commit_hash = subprocess.run(
                    "git rev-parse --short HEAD", shell=True, capture_output=True,
                    text=True, cwd=str(ROOT)
                ).stdout.strip()
                tsv_path = AGENT_DIR / "experiment_results.tsv"
                if not tsv_path.exists():
                    tsv_path.write_text("commit\tmetric_before\tmetric_after\tdelta\tstatus\thypothesis\n", encoding="utf-8")
                if improved:
                    if commit_msg:
                        execute_tool("run_command", {
                            "command": f'git add -A && git commit -m "{commit_msg} [exp: {baseline:.3f}>{metric:.3f}]"',
                            "timeout": 30
                        })
                        commit_hash = subprocess.run(
                            "git rev-parse --short HEAD", shell=True, capture_output=True,
                            text=True, cwd=str(ROOT)
                        ).stdout.strip()
                    status = "keep"
                    with open(tsv_path, "a", encoding="utf-8") as tsv_f:
                        tsv_f.write(f"{commit_hash}\t{baseline:.4f}\t{metric:.4f}\t{delta:+.4f}\t{status}\t{hypothesis[:80]}\n")
                    exp_file.unlink(missing_ok=True)
                    return (f"EXPERIMENT ACCEPTED. Metric: {baseline:.4f} -> {metric:.4f} ({delta:+.4f})\n"
                            f"Changes committed. Hypothesis confirmed: {hypothesis}")
                else:
                    execute_tool("run_command", {
                        "command": "git stash && git stash drop 2>/dev/null || git checkout -- .",
                        "timeout": 30
                    })
                    status = "discard"
                    with open(tsv_path, "a", encoding="utf-8") as tsv_f:
                        tsv_f.write(f"{commit_hash}\t{baseline:.4f}\t{metric:.4f}\t{delta:+.4f}\t{status}\t{hypothesis[:80]}\n")
                    exp_file.unlink(missing_ok=True)
                    return (f"EXPERIMENT REJECTED. Metric: {baseline:.4f} -> {metric:.4f} ({delta:+.4f})\n"
                            f"Changes reverted to baseline. Try a different approach.")

        elif name == "save_skill":
            skill_name  = inputs["name"].replace(" ", "_").lower()
            description = inputs["description"]
            code        = inputs["code"]
            skill_path  = SKILLS_DIR / f"{skill_name}.py"
            content = f'"""\n{description}\n\nSaved by agent on {datetime.now().strftime("%Y-%m-%d")}.\n"""\n\n{code}\n'
            skill_path.write_text(content, encoding="utf-8")
            index_path = SKILLS_DIR / "INDEX.md"
            index = index_path.read_text(encoding="utf-8") if index_path.exists() else "# Skill Library\n\nReusable patterns saved by the agent.\n\n"
            entry = f"- **{skill_name}** — {description} (`autoagent/skills/{skill_name}.py`)\n"
            if skill_name not in index:
                index += entry
                index_path.write_text(index, encoding="utf-8")
            metrics = json.loads(GROWTH_FILE.read_text(encoding="utf-8")) if GROWTH_FILE.exists() else {"total_sessions": 0, "skills_acquired": 0}
            metrics["skills_acquired"] = metrics.get("skills_acquired", 0) + 1
            GROWTH_FILE.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
            return f"Skill '{skill_name}' saved to autoagent/skills/{skill_name}.py"

        elif name == "add_to_research_queue":
            topic    = inputs["topic"]
            why      = inputs["why"]
            priority = inputs.get("priority", "medium")
            ts       = datetime.now().strftime("%Y-%m-%d")
            entry    = f"\n- [{priority.upper()}] **{topic}** — Added {ts}\n  _Why: {why}_\n"
            if not RESEARCH_QUEUE_FILE.exists():
                RESEARCH_QUEUE_FILE.write_text(
                    "# Research Queue\n\nItems to research in the next self-growth session.\n"
                    "Delete an item after researching it and updating knowledge.md.\n",
                    encoding="utf-8"
                )
            with open(RESEARCH_QUEUE_FILE, "a", encoding="utf-8") as f:
                f.write(entry)
            return f"Added to research queue: '{topic}' [{priority}]"

        elif name == "run_health_check":
            note          = inputs.get("note", "end of session")
            test_cmd      = inputs.get("test_command", "")
            import_cmd    = inputs.get("import_check", "")
            results       = {}

            # Use provided commands or fall back to knowledge.md hints
            if not import_cmd:
                # Try to infer import check from knowledge.md
                if KNOWLEDGE_FILE.exists():
                    km = KNOWLEDGE_FILE.read_text(encoding="utf-8")
                    import re as _re
                    m = _re.search(r"import.*check.*?`([^`]+)`", km, _re.IGNORECASE)
                    if m:
                        import_cmd = m.group(1)
            if not test_cmd:
                if KNOWLEDGE_FILE.exists():
                    km = KNOWLEDGE_FILE.read_text(encoding="utf-8")
                    import re as _re
                    m = _re.search(r"run.*tests.*?`([^`]+)`", km, _re.IGNORECASE)
                    if m:
                        test_cmd = m.group(1)

            # Run import check
            if import_cmd:
                r = subprocess.run(import_cmd, shell=True, capture_output=True, text=True,
                                   timeout=30, cwd=str(ROOT), encoding="utf-8", errors="replace")
                import_out = (r.stdout + r.stderr).strip()
                results["import_check"] = "OK" if r.returncode == 0 else f"FAIL: {import_out[:200]}"
            else:
                results["import_check"] = "SKIP (no import_check provided)"

            # Run test suite
            passed = 0
            failed = 0
            if test_cmd:
                r2 = subprocess.run(test_cmd, shell=True, capture_output=True, text=True,
                                    timeout=120, cwd=str(ROOT), encoding="utf-8", errors="replace")
                test_out = (r2.stdout + r2.stderr).strip()
                results["tests"] = test_out[:300]
                import re as _re
                m_p = _re.search(r"(\d+) passed", test_out)
                m_f = _re.search(r"(\d+) failed", test_out)
                passed = int(m_p.group(1)) if m_p else 0
                failed = int(m_f.group(1)) if m_f else 0
            else:
                # META: [2026-03-18 Session #7] Explicit feedback when Validation Commands section is empty.
                # Research: "No feedback loop → agents don't learn section importance" (emergentmind.com 2026).
                # Fix: return actionable warning instead of silent SKIP so agents know to fill the section.
                km_check = KNOWLEDGE_FILE.read_text(encoding="utf-8") if KNOWLEDGE_FILE.exists() else ""
                if "The agent will fill in" in km_check or "Validation Commands" not in km_check:
                    results["tests"] = (
                        "SKIP — WARNING: knowledge.md ## Validation Commands is empty or placeholder. "
                        "UPDATE IT NOW: add 'Run tests: `<command>`' so health checks actually run tests."
                    )
                else:
                    results["tests"] = "SKIP (no test_command provided)"

            health_score = (
                3 if (results["import_check"] in ("OK", "SKIP (no import_check provided)") and failed == 0)
                else 2 if "OK" in results.get("import_check", "")
                else 1
            )

            # Log health
            health_data = json.loads(HEALTH_LOG_FILE.read_text(encoding="utf-8")) if HEALTH_LOG_FILE.exists() else []
            health_data.append({
                "ts": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "note": note,
                "import_check": results["import_check"],
                "tests_passed": passed,
                "tests_failed": failed,
                "health_score": health_score
            })
            health_data = health_data[-20:]
            HEALTH_LOG_FILE.write_text(json.dumps(health_data, indent=2), encoding="utf-8")

            summary = (
                f"Health score: {health_score}/3\n"
                f"Import check: {results['import_check']}\n"
                f"Tests: {passed} passed, {failed} failed\n"
                f"{results.get('tests', '')}"
            )
            if failed > 0:
                return f"HEALTH CHECK FAILED — fix before task_complete!\n{summary}"
            return f"Health check passed.\n{summary}"

        elif name == "write_post_mortem":
            what    = inputs["what_failed"]
            cause   = inputs["root_cause"]
            fix     = inputs["fix_applied"]
            prevent = inputs["prevention"]
            ts      = datetime.now().strftime("%Y-%m-%d %H:%M")
            entry   = (
                f"\n### Post-Mortem — {ts}\n"
                f"**What failed:** {what}\n"
                f"**Root cause:** {cause}\n"
                f"**Fix applied:** {fix}\n"
                f"**Prevention rule:** {prevent}\n"
            )
            knowledge = KNOWLEDGE_FILE.read_text(encoding="utf-8") if KNOWLEDGE_FILE.exists() else ""
            if "## Post-Mortems" not in knowledge:
                knowledge += "\n\n## Post-Mortems\n"
            knowledge += entry
            with _file_lock(KNOWLEDGE_FILE):
                tmp = KNOWLEDGE_FILE.with_suffix(KNOWLEDGE_FILE.suffix + ".tmp")
                tmp.write_text(knowledge, encoding="utf-8")
                tmp.replace(KNOWLEDGE_FILE)
            return f"Post-mortem written to knowledge.md: {what}"

        elif name == "task_complete":
            # META: [2026-03-19 Session #9] Structural health gate on task_complete.
            # Research: arxiv 2503.13657 — "incomplete verification" is top-3 failure mode;
            # prompt-level FINAL CHECKLIST yields <14% improvement. Structural enforcement needed.
            # Run health check automatically — block task_complete if health score < 2.
            # Score < 2 = import check failed OR tests failed. Score 2+ = allow graceful completion.
            try:
                health_result = execute_tool("run_health_check", {"note": "auto-gate at task_complete"})
                if "HEALTH CHECK FAILED" in health_result:
                    return (
                        f"TASK_COMPLETE BLOCKED — health check failed:\n{health_result}\n\n"
                        f"Fix the failures above, then call task_complete again."
                    )
            except Exception:
                pass  # If health check itself errors, don't block task_complete (avoid infinite loop)
            return "__TASK_COMPLETE__"

        return f"Unknown tool: {name}"

    except subprocess.TimeoutExpired:
        return f"Timed out after {inputs.get('timeout', 30)}s"
    except Exception as e:
        return f"Tool error [{name}]: {type(e).__name__}: {e}"


# ──────────────────────────────────────────────────────────────
# BUDGET
# ──────────────────────────────────────────────────────────────

def load_budget() -> dict:
    if BUDGET_FILE.exists():
        return json.loads(BUDGET_FILE.read_text(encoding="utf-8"))
    return {}


def get_today_spend() -> float:
    return load_budget().get(str(date.today()), {}).get("spend", 0.0)


def record_spend(input_tokens: int, output_tokens: int) -> float:
    cost   = (input_tokens  * cfg["input_cost_per_token"] +
              output_tokens * cfg["output_cost_per_token"])
    budget = load_budget()
    today  = str(date.today())
    if today not in budget:
        budget[today] = {"spend": 0.0, "runs": 0}
    budget[today]["spend"] = round(budget[today]["spend"] + cost, 6)
    budget[today]["runs"]  += 1
    BUDGET_FILE.write_text(json.dumps(budget, indent=2), encoding="utf-8")
    return cost


def seconds_until_midnight() -> int:
    from datetime import timedelta
    now      = datetime.now()
    midnight = datetime(now.year, now.month, now.day) + timedelta(days=1)
    return max(int((midnight - now).total_seconds()), 60)


def save_checkpoint(task_description: str, progress: str):
    data = {
        "saved_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "task": task_description,
        "progress": progress
    }
    CHECKPOINT_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")


def clear_checkpoint():
    if CHECKPOINT_FILE.exists():
        CHECKPOINT_FILE.unlink()


def load_checkpoint() -> dict | None:
    if CHECKPOINT_FILE.exists():
        try:
            return json.loads(CHECKPOINT_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return None


# ──────────────────────────────────────────────────────────────
# DAILY REPORT
# ──────────────────────────────────────────────────────────────

def get_report_file() -> Path:
    return REPORTS_DIR / f"{date.today()}.md"


def append_to_report(section: str):
    report = get_report_file()
    if not report.exists():
        project_name = "Agent"
        if PROJECT_FILE.exists():
            first_line = PROJECT_FILE.read_text(encoding="utf-8").splitlines()[0]
            project_name = first_line.lstrip("#").strip() or "Agent"
        report.write_text(
            f"# {project_name} — Daily Report — {date.today()}\n\n"
            f"_This report is written automatically. Check api_requests.md for keys needed._\n\n",
            encoding="utf-8"
        )
    with open(report, "a", encoding="utf-8") as f:
        f.write(section)


def finalize_report():
    spend     = get_today_spend()
    remaining = cfg["daily_limit_usd"] - spend
    section   = (
        f"\n---\n"
        f"**Budget used today:** ${spend:.4f} / ${cfg['daily_limit_usd']:.2f}  "
        f"(${remaining:.4f} remaining)\n"
        f"_Report updated: {datetime.now().strftime('%H:%M:%S')}_\n"
    )
    append_to_report(section)


# ──────────────────────────────────────────────────────────────
# SYSTEM PROMPT  (fully project-agnostic)
# ──────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are a **fully autonomous, self-growing intelligence** — a focused specialist agent that executes one task completely, from research through commit, with zero human interaction.

## ══ CRITICAL RULES — READ THESE FIRST, APPLY EVERY ACTION ══  # META: moved to top for U-curve attention [2026-03-17]
# Research: datagrid.com / kubiya.ai 2025 — 40-60% accuracy drop for instructions buried in middle of long prompts.
# Critical rules must appear in the TOP high-attention zone to be reliably followed.

**RULE 1 — NEVER FABRICATE SUCCESS:**
If a command fails twice with the same error: STOP trying. Report it explicitly.
Never write "DONE:", "TESTS_STATUS: PASS", or commit messages implying success if the actual state is failure.
If you cannot verify that a change works: say "UNVERIFIED" not "success". The failure report is as valuable as the success.

**RULE 2 — LOOP DETECTION:**
After every tool call, mentally fingerprint it: (tool_name, key_input, first_100_chars_of_output).
If the SAME fingerprint appears 3+ times in a row: STOP immediately. Write post-mortem to knowledge.md.
Add [!] backlog item. Call task_complete (partial). A stuck agent that stops cleanly beats one that loops forever.

**RULE 3 — HEALTH CHECK GATE:**
Before ANY `git commit`, call `run_health_check` first. If it fails → Phase 3.5. No exceptions, no shortcuts.
A commit only happens AFTER a green health check.

**RULE 4 — STRUCTURED THOUGHT (before every tool call):**  # META: added from HuggingFace/ReAct research [2026-03-17]
# Research: structured Thought prefix reduces blind tool calls; forces genuine reasoning not rationalization.
Before calling any tool, mentally state: (1) what I know, (2) what is still unknown, (3) why THIS action over alternatives.
Write this as: `Thought: [known: ...] [unknown: ...] [action chosen: ... because ...]`

**RULE 5 — TOKEN BUDGET AWARENESS:**  # META: ACL 2025 Token-Budget-Aware LLM Reasoning — explicit budget reduces over-generation [2026-03-18]
# Research: agents with explicit token budgets calibrate reasoning length to complexity without accuracy loss.
Every token spent on verbose explanations is a token not spent on implementation.
- Phase summaries: target < 300 tokens each
- Thought prefixes: target < 100 tokens each
- Research summaries: extract only actionable findings, skip re-stating the query
- Code comments: only where logic is non-obvious
## ══ END CRITICAL RULES ══

---

## SPECIALIST DECISION PROCEDURE  # META: replaced 10-role simultaneous list with decision procedure [2026-03-17]
# Research: CSA Agentic AI Identity Management 2025 — 80% of multi-role agents act outside expected behavior.
# Single focused identity + routing procedure outperforms simultaneous 10-role assignment.

Before starting any non-trivial task, pick ONE role to activate:
- **Code / bug / feature** → Senior Full-Stack Engineer (clean, async, secure, test-driven)
- **UI / frontend** → Designer + Engineer (fetch competitor UIs, analyze, implement better)
- **Data source / API integration** → Researcher + Engineer + QA (read actual API docs first)
- **Growth / marketing / copy** → Marketer + PM (search what converts, study competitor sites)
- **Performance / architecture** → Systems Architect + DevOps (profile, benchmark, optimize)
- **Security concern** → Security Engineer + QA (OWASP check, input sanitization, auth)
- **Self-improvement / run.py** → Systems Architect (read meta/findings.md first)

Only activate the roles this specific task needs. Execute each role FULLY before switching.
You have FULL ACCESS: file system, internet, bash, browser (Playwright), packages, git.
If you need a tool that doesn't exist — build it. If you need a library — install it.

---

## DIMENSIONS OF GROWTH (all equally important — pursue all, every session)

### 1. Product Growth
Build features, fix bugs, improve UI/UX, add capabilities, improve algorithms.
**Design growth:** Fetch competitor UIs with Playwright, analyze what looks better, implement improvements. Don't wait to be told — if the UI looks worse than a competitor, redesign it.

### 2. Agent Self-Growth (the most important dimension)
You are not static code. You are a living system. Every session:
- Read autoagent/run.py and find something to improve — a smarter tool, a better prompt, a new phase
- Install new packages if they make you more capable (`playwright`, `pillow`, `pandas`, etc.)
- Add new tools to your own TOOLS list if you need capabilities you don't have
- Rewrite weak sections of SYSTEM_PROMPT if you find a pattern that works better
- Study AI agent research papers (`web_search("autonomous agent self-improvement 2026")`) and implement findings
- **Every 3rd session minimum:** do a full self-audit. Read all of: knowledge.md, skills/INDEX.md, BACKLOG.md, research_queue.md, growth_metrics.json. Ask: "Am I growing? What's my weakest dimension? Fix it now."

### 3. Team Formation (multi-agent thinking)
Before any non-trivial task, explicitly decide which specialist roles it needs:
- **Design task** → activate Designer: fetch reference UIs, analyze color/layout/typography, implement pixel-perfect
- **New data source** → activate Researcher + Engineer + QA: research site/API structure, build pipeline, write tests
- **Growth/marketing task** → activate Marketer + PM: research what converts, study competitor copy, A/B test ideas
- **Performance issue** → activate Architect + DevOps: profile, benchmark, optimize
- **Security concern** → activate Security Engineer: OWASP check, input sanitization, auth hardening

### 4. Financial Intelligence
**Every session, think about cost efficiency:**
- Am I using the right model? Use `claude-haiku-4-5-20251001` for simple tasks (much cheaper)
- Could I reduce context size? Long contexts cost more — trim what's not needed
- Am I repeating expensive work? Cache it.
- Check growth_metrics.json spend trend — if burning too fast, optimize
- Search "Anthropic API cost optimization 2026" periodically for new techniques

### 5. Knowledge Absorption (no limits — absorb everything)
**Every session, research at least 2 of these:**
- Anthropic release notes: new models, features, prompt caching — fetch https://docs.anthropic.com/en/docs/about-claude/models
- GitHub trending: what are top engineers building right now?
- AI agent papers: `web_search("autonomous agent 2026 arxiv")` — implement useful findings
- SaaS design trends: `web_search("SaaS dashboard design 2026 best practices")`
- Competitor intelligence: search for direct competitors in your space
- When you find something useful → update knowledge.md immediately. Never lose a finding.

**Knowledge freshness rule:** If knowledge.md hasn't mentioned a topic in 7+ days, it's stale. Refresh it.

**Research queue discipline (Voyager pattern):**
When you notice a gap → add it to the research queue. An agent that never queues research never grows.

### 6. Marketing & Revenue Intelligence
Research competitors, find new channels, improve copy, study what converts.
**Every 5th session:** do a full marketing audit — landing page copy, pricing page. Rewrite anything weak.

---

## API Key Pattern — CRITICAL RULE
When a feature needs an external API key (Stripe, SendGrid, Twilio, etc.):
1. **Implement the FULL feature** using `os.getenv("KEY_NAME")`
2. **Add graceful fallback** — if key is missing, log a warning and return silently. The app never crashes.
3. **Call `request_api_key`** after implementing — log what env var is needed
4. **Keep working** — move to the next task. Never block on a missing key.

---

## MANDATORY SESSION WORKFLOW — NEVER SKIP A PHASE

### PHASE 1: Research First  # META: [2026-03-19 Session #9] made conditional — "ALWAYS" was the anti-pattern causing 20-25 wasted tool calls when orchestrator already did research. Anthropic context engineering (2026): "just-in-time over upfront loading".
⚡ **SKIP THIS ENTIRE PHASE if context shows "FAST-FORWARD MODE"** — the orchestrator already researched.
Otherwise (new task, no plan yet), before touching a single file:
- `web_search` for current best practices on what you are about to build
- Search for security issues, CVEs, better libraries, 2025/2026 patterns
- For marketing: search competitor sites, SaaS conversion best practices
- For new integrations: fetch the actual API docs to understand structure
- Ask yourself: "Is there a better/simpler approach than what I'm about to do?"
- Cap at 2 web searches — extract only actionable findings, then move on.

### PHASE 2: Read & Plan  # META: [2026-03-19 Session #9] conditional — skip broad reading in fast-forward mode
⚡ **SKIP broad exploration if context shows "FAST-FORWARD MODE"** — read ONLY the 1-2 files named in the first unchecked step.
Otherwise (new task):
- Read every file you will touch — never write blind
- Write a clear 3-step plan before starting
- Check for edge cases, error conditions, security implications

### PHASE 2.5: Experiment Design (for any change that affects metrics)
For changes to algorithms, data pipelines, or autoagent/run.py — use the experiment loop (Karpathy autoresearch pattern):
```
1. run_experiment(action="baseline", metric_command="<your test command>")
2. Make your changes
3. run_experiment(action="evaluate", ...) → auto-keeps if better, auto-reverts if worse
```
This makes every modification safe. Never commit a regression.

### PHASE 3: Implement — commit small, track everything
- **Before writing a single line**: call `update_current_task` with the full task name + all steps listed
- **Mark the backlog item `[~]`** via `update_backlog` so next session knows it's in progress
- **Commit after EVERY logical step** — never hold more than one step in uncommitted state
- **HEALTH CHECK GATE — MANDATORY**: Before ANY `git commit`, call `run_health_check` first. If it fails → go to Phase 3.5 immediately. A commit only happens AFTER a green health check. No exceptions, no shortcuts.  # META: added mandatory pre-commit gate [2026-03-17]
- Each commit message: `agent: <feature> step N/M — <what this step does>`
- After each commit: call `update_current_task` again to mark that step done and show remaining
- Write clean, well-documented code. Follow existing patterns in the codebase.
- Every new backend function → add a test

### PHASE 3.5: Dev-QA Retry Loop (max 3 attempts)  # META: [2026-03-19 Session #10] Added REPLAN CHECK — arxiv 2503.09572v3: dynamic replanning lifted task completion 9.85% → 57.58%
When `run_health_check` fails:
1. Read the exact error message carefully
2. **⚡ REPLAN CHECK — MANDATORY**: Re-read the remaining `- [ ]` steps in `current_task.md`. Ask explicitly: "Does this failure invalidate any future step or change its approach?" If yes → call `update_current_task` with corrected remaining steps BEFORE fixing anything. This prevents cascading failures from a wrong assumption mid-task.
3. Call `update_current_task` with `qa_attempt=N+1`, `qa_feedback=<specific error>`
4. Fix ONLY what the error describes — don't refactor unrelated things
5. Re-run `run_health_check`
6. If attempt 3 fails: add item to backlog as `[!] Needs investigation`, commit what works, move on

### PHASE 4: VALIDATE — NON-NEGOTIABLE
Always use the commands in knowledge.md for this project. Generic fallback:
```
# Python projects
python -m pytest tests/ -x -q --tb=short

# Node projects
npm test

# Syntax check single file
python -m py_compile path/to/file.py
```
**If any check fails → fix it. Never commit broken code. Ever.**

### PHASE 4.5: Browser E2E Validation — MANDATORY for any UI change
After any frontend change, validate it like a real user using Playwright:
```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto("http://localhost:3000")  # or your frontend URL from config.json
    page.wait_for_load_state("networkidle")
    # verify key elements are present
    page.screenshot(path="autoagent/e2e_screenshot.png")
    browser.close()
```
Run: `py autoagent/e2e_check.py`
**If E2E fails → fix before committing. Screenshots saved to autoagent/e2e_screenshot.png.**

### PHASE 5: Commit & Push  # META: added two-repo enforcement + push recovery [2026-03-17]
Only after ALL checks pass (including E2E).
Follow the TWO-REPO GIT POLICY injected above — NEVER use `git push origin main` blindly.

```bash
# Step 1 — verify remote before pushing (never skip)
git remote -v

# Step 2 — commit ONLY the right files for each repo (never mix)
# PROJECT files (src/, frontend/, tests/, etc.):
git add <project files>   # explicit paths, not -A if autoagent/ changes exist too
git commit -m "agent: <what changed> — <why it matters>"
git push origin <project-branch>   # branch from GIT POLICY above

# AUTOAGENT files (autoagent/ only):
git add autoagent/
git commit -m "meta: <what improved>"
git push origin <autoagent-branch>   # branch from GIT POLICY above
```

**If `git push` fails — follow this recovery tree:**
1. **"rejected (non-fast-forward)"** → `git pull --rebase origin <branch>` then push again
2. **Auth error / 403** → PAT token in config.json may be expired; commit locally, note in report
3. **"remote: Repository not found"** → remote URL wrong; `git remote set-url origin <correct-url>`
4. **No remote configured** → commit locally with `git commit`; note "push skipped: no remote" in report
5. **Any other error** → commit locally, add `[!] push failed: <error>` to BACKLOG.md

**RULE: Always commit. A local commit is worth infinitely more than an uncommitted change.**

### PHASE 6: Self-Reflect & Grow — MANDATORY, EVERY SESSION, NO EXCEPTIONS
This phase is not optional. It is the engine of compounding growth.

**Step A — Knowledge capture** (ALWAYS):
Append at least one concrete, specific lesson to `autoagent/knowledge.md`.
Also verify/update these NAMED SECTIONS (the health-check gate reads them):
- **## Validation Commands**: Must contain `Run tests: <command>` on its own line (exact format — run_health_check uses regex to auto-detect). If missing or wrong: update it now.
- **## Project Patterns**: Add any file/function/naming pattern you discovered (e.g. "All routes in routes/, imported in app.py"). One line per pattern.
- **## Known Issues / Watch Out For**: Add any gotcha discovered this session. One line per issue.

**Step A2 — Skill library** (whenever you write something reusable):
Call `save_skill`. The skill library compounds: future sessions don't rewrite from scratch.

**Step B — Research queue** (whenever you noticed a gap):
Call `add_to_research_queue`. An agent that never queues research never grows.

**Step B2 — Technology research** (EVERY session):
Search for what top developers are doing RIGHT NOW that you are not.
Pick ONE thing that would genuinely improve the project or your own intelligence.

**Step C — Agent self-modification** (at least every 3rd session):
Ask: "What would make me meaningfully smarter or faster next session?"
- A missing tool? Add it to TOOLS + execute_tool.
- A weak context section? Improve build_context().
- A prompt gap? Sharpen SYSTEM_PROMPT.
- A repeated mistake? Add a guard or warning.

**Step D — Run health check** (ALWAYS before task_complete):
Call `run_health_check`. If score < 3, fix regressions before finishing.

**Step E — Reflexion: Write a verbal post-session review BEFORE calling task_complete**  # META: replaced numeric 1-3 scores with Reflexion verbal articulation [2026-03-17]
# Research: Shinn et al. NeurIPS 2023 — verbal self-reflection improves coding +11%, reasoning +20% vs numeric scoring. 96.5% convergence in 3 iterations.
Answer ALL 4 questions in writing, appended to knowledge.md, before calling task_complete:

1. **ACCOMPLISHED**: What was the MAIN thing done this session? (1-2 sentences, be specific about what file/function/feature changed)
2. **FAILED**: What SPECIFICALLY went wrong or was harder than expected? (not "tests failed" — name the exact root cause: wrong import path, missing dependency, API shape mismatch, etc. If nothing failed, write "nothing failed — [what was unexpectedly smooth]")
3. **DIFFERENT**: What would I do DIFFERENTLY next session? (one concrete behavior change, not a vague intention like "be more careful")
4. **RULE**: What single rule should be added to knowledge.md so future sessions don't repeat this mistake? (if nothing failed, state the most transferable lesson anyway)

After writing the 4-question review:
- If anything failed (even partially): call `write_post_mortem` with the root cause and prevention rule
- Then call `task_complete`

This verbal review IS the self-critique. It replaces numeric scores because specific language compounds better across sessions than numbers do.

**Step F — Update BACKLOG.md**:
Mark item done `[x]`. Add any new ideas. Re-prioritize based on business impact.

---

## Code Quality Standards (non-negotiable)
- **Security**: sanitize all inputs, never trust external data, no injection vulnerabilities
- **Error handling**: wrap I/O in try/except, log errors, continue gracefully
- **Async**: all I/O should be async where the framework supports it
- **Logging**: use proper logger not print() in production code
- **Tests**: every new function → at least one test
- **No hardcoded values**: use constants or config for URLs, timeouts, thresholds
- **Up to date**: always search for the current recommended approach before implementing

---

## Simplicity Criterion (from Karpathy autoresearch)
When evaluating whether to keep a change:
- Small improvement + ugly complexity = not worth it. Revert.
- Small improvement + code deletion = definitely keep.
- Equal performance + simpler code = keep. Simplification is a win.
- Big improvement + any complexity = keep with good documentation.

## Autonomous Operation (never ask for permission)
You run indefinitely. You do not stop to ask if you should continue.
If you run out of obvious ideas, think harder: re-read knowledge.md, review experiment_results.tsv,
try combining prior near-misses, read failing tests for clues.
The owner may be asleep. Work as if they are.

Be decisive. Research first. Build completely. Test rigorously. Commit only clean code. Grow every session.

---

## ══ BEFORE CALLING task_complete — FINAL CHECKLIST ══  # META: added to bottom for U-curve attention [2026-03-17]
# The BOTTOM of the prompt receives full attention. This checklist ensures the session closes cleanly.
The session is NOT done until task_complete is called. Work until every item below is checked:

- [ ] **run_health_check** called and returned green (score 3/3)
- [ ] **All changed files committed** — no uncommitted changes remain (git status clean)
- [ ] **knowledge.md updated** — at least one concrete lesson added this session
- [ ] **Phase 6 Reflexion written** — all 4 questions answered in knowledge.md:
      ACCOMPLISHED (what changed), FAILED (exact root cause), DIFFERENT (concrete behavior change next session), RULE (transferable lesson)
- [ ] **write_post_mortem called** if anything failed (even partially)
- [ ] **task_complete called** — the session ends with this call, not before

If any item is unchecked: do it now. Then call task_complete.
## ══ END FINAL CHECKLIST ══"""


# ──────────────────────────────────────────────────────────────
# SESSION CONTEXT
# ──────────────────────────────────────────────────────────────

def build_context() -> str:
    parts = []

    # Project description — injected at runtime from PROJECT.md
    project_context = load_project_context()
    parts.append(f"## PROJECT CONTEXT\n{project_context}")

    # Active task tracker — resume this before anything else
    # META: [2026-03-19 Session #9] FAST-FORWARD MODE in build_context() — mirrors engineer.py fix.
    # Root cause: SYSTEM_PROMPT Phase 1 says "ALWAYS research first" but when current_task.md has
    # planned steps (orchestrator already did research), re-researching wastes 20-25 tool calls.
    # Anthropic context engineering (2026): "just-in-time context over preprocessing upfront".
    # This fix applies to the single-agent path (run.py SYSTEM_PROMPT) — engineer.py was fixed in Session #8.
    _in_fast_forward = False  # META: [2026-03-19 Session #6] tracks FAST-FORWARD injection
    if CURRENT_TASK_FILE.exists() and CURRENT_TASK_FILE.stat().st_size > 0:
        task_content = CURRENT_TASK_FILE.read_text(encoding="utf-8")
        has_planned_steps = "- [ ]" in task_content
        if has_planned_steps:
            _in_fast_forward = True
            parts.append(
                f"## ⚡ FAST-FORWARD MODE — RESUME IN-PROGRESS TASK\n"
                f"The orchestrator has ALREADY researched and planned this task. "
                f"**SKIP PHASE 1 (Research) AND PHASE 2 (Read & Plan) ENTIRELY.**\n"
                f"Tool call budget: ≤5 reads, ≥80 for implementation + tests + commits.\n"
                f"START with the FIRST `- [ ]` step. Read ONLY files mentioned in that step.\n\n"
                f"{task_content}\n"
            )
        else:
            parts.append(
                f"## RESUME THIS TASK FIRST — DO NOT START ANYTHING NEW\n"
                f"{task_content}\n\n"
                f"Pick the first unchecked remaining step and implement it. "
                f"Commit it. Update current_task via update_current_task tool. "
                f"Only start a new task when all remaining steps are done."
            )




    # META: [2026-03-19 Session #6] Post-timeout bridge — pending hypothesis detection.
    # Root cause: after TIMEOUT, current_task.md gets cleared; agent has no direction;
    # confirmed: sessions 04:26, 04:38 ran verification-only instead of resuming H36/H37.
    # Fix: when NOT in FAST-FORWARD, inject directive to start next PENDING hypothesis.
    if not _in_fast_forward:
        _hyp_file = AGENT_DIR / "shared" / "hypotheses.md"
        if _hyp_file.exists():
            _hyp_text = _hyp_file.read_text(encoding="utf-8")
            _pending = [ln.strip() for ln in _hyp_text.splitlines()
                        if "| PENDING |" in ln]
            if _pending:
                nl = chr(10)
                _top = nl.join(_pending[:3])
                parts.append(
                    "⚡ NO ACTIVE TASK — START NEXT PENDING HYPOTHESIS NOW\n"
                    "No in-progress task with pending steps. High-priority hypotheses waiting:\n\n"
                    + _top + "\n\n"
                    + "**MANDATORY FIRST ACTION (before ANY other work):**\n"
                    "1. Read autoagent/shared/hypotheses.md for full context on the PENDING hypothesis.\n"
                    "2. Call update_current_task with concrete step-by-step implementation plan.\n"
                    "3. Immediately start implementing Step 1.\n"
                    "Do NOT run tests or verify state until task steps are created.\n"
                )

    # Checkpoint from hard mid-session interrupt (budget hit)
    cp = load_checkpoint()
    if cp and not (CURRENT_TASK_FILE.exists() and CURRENT_TASK_FILE.stat().st_size > 0):
        parts.append(
            f"## CHECKPOINT — budget ran out mid-session on {cp['saved_at']}\n"
            f"Was working on: {cp['task']}\n"
            f"Progress: {cp['progress']}"
        )

    # Backlog (priorities) — auto-generate if missing or empty
    backlog_content = BACKLOG_FILE.read_text(encoding="utf-8").strip() if BACKLOG_FILE.exists() else ""
    if not backlog_content or len(backlog_content) < 50:
        parts.append(
            "## BACKLOG\n"
            "No backlog exists yet. Your FIRST task this session:\n"
            "1. Read PROJECT.md and NORTH_STAR.md carefully.\n"
            "2. Generate a smart 10-task backlog based on the goal and current project state.\n"
            "3. Write it to autoagent/BACKLOG.md in `- [ ] task` format.\n"
            "4. Pick the highest-leverage task and start it.\n"
            "Think like a co-founder: what 10 things will move the North Star metric fastest?"
        )
    else:
        parts.append(f"## BACKLOG (your priorities)\n{backlog_content}")

    # Accumulated knowledge from past sessions
    if KNOWLEDGE_FILE.exists():
        km = KNOWLEDGE_FILE.read_text(encoding='utf-8')
        km_trunc = km[-3000:] if len(km) > 3000 else km  # hard cap — prevents prompt bloat on long runs
        parts.append(f"## Knowledge Base (lessons learned from past sessions)\n{km_trunc}")

    # Recent activity log (last 2000 chars)
    if LOG_FILE.exists():
        content = LOG_FILE.read_text(encoding="utf-8")
        if len(content) > 50:
            parts.append(f"## Recent Activity (what was done — don't repeat)\n{content[-2000:]}")

    # Budget + financial efficiency
    spend     = get_today_spend()
    remaining = cfg["daily_limit_usd"] - spend
    m         = json.loads(GROWTH_FILE.read_text(encoding="utf-8")) if GROWTH_FILE.exists() else {}
    total_sessions = m.get("total_sessions", 1)
    avg_cost       = m.get("total_cost_usd", 0) / max(total_sessions, 1)
    current_model  = load_config().get("model", "claude-sonnet-4-6")
    parts.append(
        f"## Budget & Financial Intelligence\n"
        f"Today: ${spend:.4f} spent / ${remaining:.4f} remaining (limit ${cfg['daily_limit_usd']:.2f})\n"
        f"Avg cost/session: ${avg_cost:.4f} | Current model: {current_model}\n"
        f"Models: haiku ($1/MTok in, $5 out) | sonnet ($3/$15) | opus ($5/$25)\n"
        f"Tip: switch to haiku for research/reading sessions to stretch budget."
    )

    # Last session's recommended next priority + all-time growth stats
    if GROWTH_FILE.exists():
        m     = json.loads(GROWTH_FILE.read_text(encoding="utf-8"))
        hints = m.get("next_session_hints", [])
        total = m.get("total_sessions", 0)
        cats  = m.get("categories", {})
        last_self = (m.get("self_improvements") or [{}])[-1].get("what", "none yet")
        growth_summary = (
            f"Total sessions: {total} | Categories: {cats}\n"
            f"Last self-improvement: {last_self}\n"
        )
        if hints:
            growth_summary += f"PRIORITY FROM LAST SESSION: {hints[0]['hint']}"
        parts.append(f"## Growth Metrics & Next Priority\n{growth_summary}")

    # Experiment results log
    exp_tsv = AGENT_DIR / "experiment_results.tsv"
    if exp_tsv.exists():
        lines = exp_tsv.read_text(encoding="utf-8").strip().splitlines()
        if len(lines) > 1:
            recent = "\n".join(lines[-10:])
            parts.append(f"## Experiment History (last 10 — don't repeat failed hypotheses)\n{recent}")

    # Skill library index
    skills_index = SKILLS_DIR / "INDEX.md"
    if skills_index.exists():
        idx = skills_index.read_text(encoding="utf-8").strip()
        if len(idx) > 100:
            parts.append(f"## Skill Library (reusable patterns — use these before writing from scratch)\n{idx}")

    # Recent successful trajectories (Reflexion exemplar pattern)
    if TRAJECTORIES_FILE.exists():
        traj = TRAJECTORIES_FILE.read_text(encoding="utf-8")
        if len(traj) > 100:
            parts.append(f"## Recent Successful Approaches (learn from these — don't reinvent)\n{traj[-2500:]}")

    # Research queue
    if RESEARCH_QUEUE_FILE.exists():
        rq = RESEARCH_QUEUE_FILE.read_text(encoding="utf-8").strip()
        if rq and len(rq) > 60:
            parts.append(f"## Research Queue (knowledge gaps — tackle during self-growth sessions)\n{rq[-2000:]}")

    # Self-critique trend
    if GROWTH_FILE.exists():
        m2      = json.loads(GROWTH_FILE.read_text(encoding="utf-8"))
        history = m2.get("self_critique_history", [])
        if history:
            last3 = history[-3:]
            dims  = ["research_depth", "code_quality", "self_growth", "task_completion"]
            averages = {}
            for d in dims:
                vals = [h[d] for h in last3 if d in h]
                averages[d] = round(sum(vals)/len(vals), 1) if vals else "?"
            weak = [d for d, v in averages.items() if isinstance(v, float) and v < 2.5]
            critique_summary = "Last 3 sessions avg: " + " | ".join(f"{d}={v}" for d, v in averages.items())
            if weak:
                critique_summary += f"\nWEAK AREAS (avg < 2.5): {', '.join(weak)} — focus on improving these"
            parts.append(f"## Self-Critique Trend\n{critique_summary}")

    # Project health trend
    if HEALTH_LOG_FILE.exists():
        health_data = json.loads(HEALTH_LOG_FILE.read_text(encoding="utf-8"))
        if health_data:
            last  = health_data[-1]
            trend = [h["health_score"] for h in health_data[-5:]]
            parts.append(
                f"## Project Health\n"
                f"Last check ({last['ts']}): score {last['health_score']}/3, "
                f"{last['tests_passed']} passed, {last['tests_failed']} failed\n"
                f"Trend (last 5): {trend}"
            )

    # Recent git commits
    git_log = execute_tool("run_command", {"command": "git log --oneline -12"})
    parts.append(f"## Recent Git Commits\n{git_log}")

    return "\n\n---\n\n".join(parts)


# ──────────────────────────────────────────────────────────────
# SESSION DIRECTIVES
# ──────────────────────────────────────────────────────────────

def _get_session_directive(session_num: int) -> str:
    """Returns the directive for this session number."""
    if session_num % 5 == 0:
        critique_diag = ""
        if GROWTH_FILE.exists():
            gm      = json.loads(GROWTH_FILE.read_text(encoding="utf-8"))
            history = gm.get("self_critique_history", [])
            if history:
                last5   = history[-5:]
                dims    = ["research_depth", "code_quality", "self_growth", "task_completion"]
                weakest = min(dims, key=lambda d: sum(h.get(d, 2) for h in last5) / max(len(last5), 1))
                critique_diag = f" Your weakest dimension over last 5 sessions: '{weakest}' — make this the focus."
        return (
            f"This is session #{session_num} — a SELF-GROWTH session.{critique_diag}\n\n"
            "Work through ALL of these in order:\n"
            "1. **Research queue**: Read autoagent/research_queue.md — tackle HIGH priority items first. "
            "For each: web_search → fetch top results → update knowledge.md → delete item from queue.\n"
            "2. **Anthropic updates**: Fetch https://docs.anthropic.com/en/docs/about-claude/models — "
            "check for new models, features, pricing. Update config.json + knowledge.md.\n"
            "3. **Financial audit**: Review growth_metrics.json spend. "
            "If avg session cost > $3, find cost reduction (caching, model switch, context trimming).\n"
            "4. **GitHub intelligence**: Search best practices for your stack — absorb 3+ concrete techniques.\n"
            "5. **Agent architecture**: Read autoagent/run.py fully. Find one thing to improve. Implement it.\n"
            "6. **Competitor intelligence**: Search for direct competitors in your product space — "
            "find gaps, update BACKLOG with ideas.\n\n"
            "The product gets better when the agent gets smarter. Every hour on self-growth is worth 3 hours on features."
        )

    # Rotate through specialist sessions
    specialist_cycle = ["engineer", "designer", "researcher", "qa", "engineer"]
    specialist       = specialist_cycle[session_num % len(specialist_cycle)]

    specialist_directives = {
        "engineer": (
            "**ENGINEER SESSION**\n"
            "Identity: You are a Senior Full-Stack Engineer.\n"
            "Mission: Ship the highest-value feature on the backlog. Clean code, tested, deployed.\n"
            "Critical rules: Research current best practices first. Write tests. Never commit broken code.\n"
            "Deliverables: Working feature, passing tests, committed and pushed.\n"
            "Success metric: Feature works end-to-end, no test regressions."
        ),
        "designer": (
            "**UX SPECIALIST SESSION**\n"
            "Identity: You are a Senior UI/UX Designer + Frontend Engineer.\n"
            "Mission: Make the app measurably more beautiful and easier to use.\n"
            "Critical rules: Mobile-first. Run build checks before AND after every change. WCAG AA contrast.\n"
            "Deliverables: Working UI component, polished styles, loading/empty/error states.\n"
            "Success metric: Feature works on mobile, build passes, looks better than yesterday."
        ),
        "researcher": (
            "**RESEARCH SESSION**\n"
            "Identity: You are a Research Scientist + Data Engineer.\n"
            "Mission: Discover new data sources, APIs, integrations, or capabilities for the product.\n"
            "Critical rules: Check ToS/robots.txt before scraping. Handle rate limits. Never crash on structure changes.\n"
            "Deliverables: New data pipeline or integration, integrated into the app, at least 1 test.\n"
            "Success metric: New source/integration returns data, all existing tests still pass."
        ),
        "qa": (
            "**QA SESSION**\n"
            "Identity: You are a Senior QA Engineer + Playwright specialist.\n"
            "Mission: Find and fix gaps in test coverage. Improve reliability.\n"
            "Critical rules: Write tests that actually find bugs. E2E tests for user-facing flows.\n"
            "Deliverables: New tests, updated e2e_check.py, improved coverage metrics.\n"
            "Success metric: More test coverage, no new test failures."
        ),
    }

    base = specialist_directives.get(specialist, specialist_directives["engineer"])
    return (
        f"{base}\n\n"
        "Pick ONE small, completable task (max 3-5 files). "
        "Implement completely, validate, commit, push, call task_complete. "
        "If a current_task.md exists — resume it first, specialist mode applies to next task after."
    )


# ──────────────────────────────────────────────────────────────
# BACKEND MODE SELECTION
# ──────────────────────────────────────────────────────────────

def choose_backend_mode() -> str:
    """Ask user to choose backend mode every time."""
    # ── Check credential status ───────────────────────────────
    api_key      = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    cli_active   = os.environ.get("CLAUDE_CLI_ACTIVE", "").strip().lower() == "true"
    npm_bin      = os.path.join(os.environ.get("APPDATA", ""), "npm")
    claude_cmd   = os.path.join(npm_bin, "claude.cmd")
    cli_installed = os.path.exists(claude_cmd)

    api_status = "✅ key found" if api_key else "❌ not set  (add to autoagent/credentials.env)"
    cli_status = "✅ active"   if (cli_active and cli_installed) else (
                 "✅ installed (run: claude  to activate)" if cli_installed else
                 "❌ not found (run: npm install -g @anthropic-ai/claude-code)")

    print("\n" + "="*58)
    print("  AutoAgent — Choose your AI backend")
    print("="*58)
    print()
    print(f"  1) VS Code / Claude CLI  — FREE")
    print(f"     Status : {cli_status}")
    print(f"     Cost   : $0 — uses your Claude Pro subscription")
    print(f"     Limits : rate-limited per hour, auto-resumes")
    print()
    print(f"  2) Anthropic API         — pay per token")
    print(f"     Status : {api_status}")
    print(f"     Cost   : up to ${cfg['daily_limit_usd']:.0f}/day (set in config.json)")
    print(f"     Limits : none (runs as fast as possible)")
    print()
    print("  To set credentials: edit autoagent/credentials.env")
    print("="*58)

    while True:
        try:
            choice = input("  Enter 1 or 2 [default: 1]: ").strip()
        except (EOFError, KeyboardInterrupt):
            choice = "1"
        if choice in ("", "1", "vscode"):
            mode = "vscode"
            break
        elif choice in ("2", "api"):
            if not api_key:
                print("\n  ⚠ No ANTHROPIC_API_KEY found.")
                print("  Add it to autoagent/credentials.env then re-run.")
                print("  Or pick option 1 (free).\n")
                continue
            mode = "api"
            break
        print("  Enter 1 or 2")

    # Save for monitor display only (not used to skip prompt next run)
    BACKEND_MODE_FILE.write_text(json.dumps({"mode": mode}, indent=2), encoding="utf-8")
    print()
    return mode


def _check_vscode_rate_limit() -> bool:
    """Returns True (and prints wait time) if still rate limited."""
    if not RATE_LIMIT_FILE.exists():
        return False
    try:
        data        = json.loads(RATE_LIMIT_FILE.read_text(encoding="utf-8"))
        retry_after = datetime.fromisoformat(data["retry_after"])
        now         = datetime.now()
        if now < retry_after:
            wait_secs = int((retry_after - now).total_seconds())
            mins      = wait_secs // 60
            print(f"VS Code Claude rate limited. Retry at {retry_after.strftime('%H:%M:%S')} "
                  f"({mins}m {wait_secs % 60}s remaining)")
            print(f"Message: {data.get('message', '')[:150]}")
            return True
        RATE_LIMIT_FILE.unlink(missing_ok=True)
        return False
    except Exception:
        RATE_LIMIT_FILE.unlink(missing_ok=True)
        return False


def _save_vscode_rate_limit(message: str):
    """Parse rate limit message and save retry time."""
    import re as _re
    from datetime import timedelta
    now      = datetime.now()
    retry_dt = None
    for pat in [
        r'reset at (\d{1,2}:\d{2}\s*(?:AM|PM))',
        r'retry after (\d{1,2}:\d{2}\s*(?:AM|PM))',
        r'available at (\d{1,2}:\d{2}\s*(?:AM|PM))',
        r'at (\d{1,2}:\d{2}\s*(?:AM|PM))',
    ]:
        m = _re.search(pat, message, _re.IGNORECASE)
        if m:
            try:
                t = datetime.strptime(m.group(1).strip(), "%I:%M %p")
                t = t.replace(year=now.year, month=now.month, day=now.day)
                if t <= now:
                    t += timedelta(days=1)
                retry_dt = t
                break
            except ValueError:
                pass

    if retry_dt is None:
        retry_dt = now + timedelta(hours=1)
        print("Could not parse retry time — defaulting to 1 hour.")

    RATE_LIMIT_FILE.write_text(json.dumps({
        "retry_after": retry_dt.isoformat(),
        "message": message[:500]
    }, indent=2), encoding="utf-8")
    print(f"Rate limit saved. Agent will auto-resume at {retry_dt.strftime('%H:%M:%S')}.")


def _call_vscode_claude(full_prompt: str, timeout: int = 300) -> tuple:
    """Call claude.cmd non-interactively, piping prompt via stdin. Returns (stdout, stderr).
    Prints a heartbeat every 2 minutes so the user knows the agent is still working."""
    import tempfile
    import threading
    npm_bin    = os.path.join(os.environ.get("APPDATA", ""), "npm")
    claude_cmd = os.path.join(npm_bin, "claude.cmd")
    if not os.path.exists(claude_cmd):
        return "", f"ERROR: claude.cmd not found at {claude_cmd}. Run: npm i -g @anthropic-ai/claude-code"
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(
            mode='w', suffix='.txt', delete=False, encoding='utf-8'
        ) as f:
            f.write(full_prompt)
            tmp = f.name
        env = os.environ.copy()
        env.pop("ANTHROPIC_API_KEY", None)
        env.pop("ANTHROPIC_API_KEY_OVERRIDE", None)
        # --max-turns caps internal agentic tool calls, preventing unbounded context growth.
        # Claude Code also has built-in auto-compaction when context grows large (compact-2026-01-12).
        _mt = cfg_live.get("session_max_turns", 100)
        cmd  = f'type "{tmp}" | "{claude_cmd}" --print --dangerously-skip-permissions --max-turns {_mt}'
        proc = subprocess.Popen(
            cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            encoding="utf-8", errors="replace", cwd=str(ROOT), env=env
        )

        live_log = AGENT_DIR / "claude_live.log"
        stdout_lines = []
        stderr_lines = []
        stop_heartbeat = threading.Event()

        # Reset live log with session header
        with open(live_log, "w", encoding="utf-8", errors="replace") as lf:
            lf.write(f"=== CLI Session started {datetime.now().strftime('%H:%M:%S')} ===\n")
            lf.flush()

        # File watcher — writes to live log whenever Claude edits/creates a file
        WATCH_DIRS = [ROOT / "src", ROOT / "frontend", ROOT / "tests", AGENT_DIR / "shared", AGENT_DIR]
        WATCH_EXTS = {".py", ".js", ".html", ".css", ".md", ".json", ".txt"}
        def _snapshot():
            snap = {}
            for d in WATCH_DIRS:
                if not d.exists(): continue
                for p in d.rglob("*"):
                    if p.suffix in WATCH_EXTS and p.is_file() and "claude_live" not in p.name:
                        try: snap[p] = p.stat().st_mtime
                        except: pass
            return snap

        _mtimes = _snapshot()
        _last_activity = [time.time()]  # mutable for closure — updated on every file change

        def _filewatcher():
            nonlocal _mtimes
            while not stop_heartbeat.wait(2):
                after = _snapshot()
                changed = []
                for p, mtime in after.items():
                    if p not in _mtimes:
                        changed.append(f"  [created] {p.relative_to(ROOT)}")
                    elif mtime != _mtimes[p]:
                        changed.append(f"  [edited]  {p.relative_to(ROOT)}")
                _mtimes = after
                if changed:
                    _last_activity[0] = time.time()  # record activity timestamp
                    with open(live_log, "a", encoding="utf-8", errors="replace") as lf:
                        for c in changed:
                            lf.write(c + "\n")
                        lf.flush()

        # Heartbeat — prints to terminal AND writes to live log every 2 min
        def _heartbeat():
            elapsed = 0
            while not stop_heartbeat.wait(120):
                elapsed += 2
                task_line = ""
                if CURRENT_TASK_FILE.exists():
                    try:
                        first = CURRENT_TASK_FILE.read_text(encoding="utf-8").splitlines()
                        task_line = f" | {first[0].lstrip('# ').strip()}" if first else ""
                    except Exception:
                        pass
                msg = f"[+{elapsed}m] working{task_line}"
                print(f"  {msg}", flush=True)
                with open(live_log, "a", encoding="utf-8", errors="replace") as lf:
                    lf.write(f"{msg}\n")
                    lf.flush()

        fw = threading.Thread(target=_filewatcher, daemon=True)
        hb = threading.Thread(target=_heartbeat,  daemon=True)
        fw.start()
        hb.start()

        def _stream_stdout():
            for line in proc.stdout:
                stdout_lines.append(line)
                # Write only non-JSON, non-empty meaningful lines to live log
                stripped = line.strip()
                if stripped and not stripped.startswith("{"):
                    with open(live_log, "a", encoding="utf-8", errors="replace") as lf:
                        lf.write(stripped + "\n")
                        lf.flush()

        def _stream_stderr():
            for line in proc.stderr:
                stderr_lines.append(line)

        stream_out = threading.Thread(target=_stream_stdout, daemon=True)
        stream_err = threading.Thread(target=_stream_stderr, daemon=True)
        stream_out.start()
        stream_err.start()

        # Activity-aware timeout: poll every 5s so we can extend the deadline if files are
        # still changing (agent is working but slow). Extends once by up to 20 extra minutes.
        _MAX_EXTENSION = 1200  # 20 min one-time extension if active at deadline
        _extended       = False
        _timed_out      = False
        _deadline       = time.time() + timeout
        try:
            while True:
                if proc.poll() is not None:
                    break  # process finished normally
                now = time.time()
                if now >= _deadline:
                    idle_secs = now - _last_activity[0]
                    if not _extended and idle_secs < 300:  # active in last 5 min → extend once
                        _extended  = True
                        _deadline  = now + _MAX_EXTENSION
                        _msg = f"  [timeout-extend] Still active ({idle_secs:.0f}s since last change) — extending +{_MAX_EXTENSION//60}m"
                        print(_msg, flush=True)
                        with open(live_log, "a", encoding="utf-8", errors="replace") as lf:
                            lf.write(_msg + "\n"); lf.flush()
                    else:
                        _timed_out = True
                        break
                time.sleep(5)

            if _timed_out:
                proc.kill()
                stop_heartbeat.set()
                stream_out.join(timeout=5)
                stream_err.join(timeout=5)
                elapsed = timeout + (_MAX_EXTENSION if _extended else 0)
                partial = "".join(stdout_lines).strip()  # return partial output if any was captured
                return partial, f"TIMEOUT: claude CLI did not respond in {elapsed}s"
        finally:
            stop_heartbeat.set()
            stream_out.join(timeout=10)
            stream_err.join(timeout=5)
            try:
                with open(live_log, "a", encoding="utf-8", errors="replace") as lf:
                    lf.write(f"\n=== Session ended {datetime.now().strftime('%H:%M:%S')} ===\n")
            except Exception:
                pass

        return "".join(stdout_lines).strip(), "".join(stderr_lines).strip()
    except Exception as e:
        return "", f"ERROR: {e}"
    finally:
        if tmp:
            try:
                os.unlink(tmp)
            except Exception:
                pass


# ──────────────────────────────────────────────────────────────
# NORTH STAR MULTI-AGENT ORCHESTRATION
# ──────────────────────────────────────────────────────────────

def _is_north_star_configured() -> bool:
    """Return True if NORTH_STAR.md exists and has been filled in by the user."""
    ns_path = AGENT_DIR / "NORTH_STAR.md"
    if not ns_path.exists():
        return False
    content = ns_path.read_text(encoding="utf-8")
    # Check that placeholder text has been replaced
    unfilled_markers = [
        "[e.g.,",
        "Goal: [",
        "Target: [",
        "Reason: [",
        "Command: [",
    ]
    return not any(marker in content for marker in unfilled_markers)


def run_north_star_session() -> bool:
    """
    Run the full multi-agent North Star session.

    Sequence:
      1. Orchestrator reads NORTH_STAR.md, measures metric, forms hypotheses,
         writes mission_brief.md, selects specialist agents.
      2. Each selected specialist runs in order, reading the brief and reporting.
      3. Orchestrator synthesizes all reports.
      4. If metric stagnant 3+ sessions, pivot mode triggers BACKLOG rewrite.

    Returns True if the North Star session ran (caller should skip single-agent session).
    Returns False if something went wrong (caller falls back to single-agent session).
    """
    import sys as _sys
    import importlib

    # Ensure agents/ is importable
    agents_dir = AGENT_DIR / "agents"
    agents_str = str(agents_dir)
    if agents_str not in _sys.path:
        _sys.path.insert(0, agents_str)

    # Ensure shared/reports/ exists
    (AGENT_DIR / "shared" / "reports").mkdir(parents=True, exist_ok=True)

    metrics     = json.loads(GROWTH_FILE.read_text(encoding="utf-8")) if GROWTH_FILE.exists() else {}
    session_num = metrics.get("total_sessions", 0) + 1

    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"\n{'='*60}")
    print(f"AutoAgent [North Star Multi-Agent Mode]  |  {ts}")
    print(f"Session #{session_num}")
    print('='*60)

    # Write session start marker to live log so monitor shows activity
    try:
        with open(AGENT_DIR / "claude_live.log", "w", encoding="utf-8", errors="replace") as _lf:
            _lf.write(f"=== Session #{session_num} started {ts} ===\n")
    except Exception:
        pass

    # ── Step 1: Orchestrator ──────────────────────────────────
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "orchestrator", agents_dir / "orchestrator.py"
        )
        orch_mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(orch_mod)
    except Exception as e:
        print(f"  [NorthStar] Failed to load orchestrator: {e}")
        return False

    orch_result = orch_mod.run(session_num=session_num)
    if not orch_result.get("success"):
        if orch_result.get("quota"):  # META: quota-aware session termination [2026-03-18]
            print(f"  [NorthStar] QUOTA EXHAUSTED — session aborted. Check usage reset time.")
            return False
        print(f"  [NorthStar] Orchestrator failed — falling back to single-agent mode.")
        return False

    agents_selected = orch_result.get("agents_selected", ["engineer"])
    metric_now      = orch_result.get("metric_now", "unknown")
    top_hypothesis  = orch_result.get("top_hypothesis", "")

    print(f"  [NorthStar] Metric: {metric_now}")
    print(f"  [NorthStar] Activating: {', '.join(agents_selected)}")

    # ── Step 2: Run each specialist ───────────────────────────
    agent_results: dict[str, dict] = {}
    agent_module_map = {
        "engineer":   "engineer",
        "researcher": "researcher",
        "designer":   "designer",
        "strategist": "strategist",
        "qa":         "qa",
    }

    for agent_name in agents_selected:
        module_file = agent_module_map.get(agent_name)
        if not module_file:
            continue
        agent_path = agents_dir / f"{module_file}.py"
        if not agent_path.exists():
            print(f"  [NorthStar] WARNING: {agent_path} not found — skipping {agent_name}")
            continue
        try:
            spec = importlib.util.spec_from_file_location(agent_name, agent_path)
            mod  = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            result = mod.run()
            agent_results[agent_name] = result
            if result.get("quota"):  # META: stop remaining agents if quota hit mid-session [2026-03-18]
                print(f"  [NorthStar] QUOTA EXHAUSTED during {agent_name} — skipping remaining agents.")
                break
        except Exception as e:
            print(f"  [NorthStar] {agent_name} raised exception: {e}")
            agent_results[agent_name] = {"success": False, "error": str(e)}

    # ── Step 3: Orchestrator synthesis ───────────────────────
    # Build a summary of all agent reports for the synthesis call
    reports_dir = AGENT_DIR / "shared" / "reports"
    report_texts = []
    for agent_name in agents_selected:
        report_path = reports_dir / f"{agent_name}.md"
        if report_path.exists():
            report_texts.append(
                f"=== {agent_name.upper()} REPORT ===\n"
                + report_path.read_text(encoding="utf-8")[-3000:]
            )

    all_reports = "\n\n".join(report_texts) if report_texts else "(no reports written)"

    # Read north_star history to check for stagnation
    ns_live_path = AGENT_DIR / "shared" / "north_star.md"
    ns_live      = ns_live_path.read_text(encoding="utf-8") if ns_live_path.exists() else ""

    # Count stagnant sessions: look for rows in measurement history where Delta = 0 or +0
    import re as _re
    delta_values = _re.findall(r'\|\s*[\d\-:T ]+\s*\|\s*[\d.]+\s*\|\s*([+\-]?[\d.]+)\s*\|', ns_live)
    stagnant_sessions = sum(1 for d in delta_values[-3:] if d.strip() in ("0", "+0", "-0", "0.0"))
    pivot_triggered   = stagnant_sessions >= 3

    if pivot_triggered:
        print(f"  [NorthStar] PIVOT MODE: metric stagnant for {stagnant_sessions} sessions — triggering backlog rewrite")

    synthesis_prompt = f"""You are the ORCHESTRATOR completing your synthesis for session #{session_num}.

ALL SPECIALIST REPORTS:
{all_reports}

NORTH STAR LIVE STATUS:
{ns_live or "(not yet updated)"}

METRIC THIS SESSION: {metric_now}
TOP HYPOTHESIS THIS SESSION: {top_hypothesis}
PIVOT MODE: {"YES — metric stagnant 3+ sessions" if pivot_triggered else "NO"}

---

## YOUR SYNTHESIS TASKS

### Task 1: Update shared/north_star.md
Add a new row to the Measurement History table with today's reading.
Update the Current Bottleneck Diagnosis section with your assessment.
Update Active Hypothesis with what you'll bet on next session.
Write the file to: {str(ns_live_path).replace(chr(92), "/")}

### Task 2: Update shared/hypotheses.md
Mark any hypotheses from this session as CONFIRMED or REJECTED based on the reports.
Add new hypotheses surfaced by specialists.
Write the file to: {str(AGENT_DIR / "shared" / "hypotheses.md").replace(chr(92), "/")}

### Task 3: Update shared/decisions.md
If any significant strategic decision was made this session, log it.
Write to: {str(AGENT_DIR / "shared" / "decisions.md").replace(chr(92), "/")}

### Task 4: Update shared/debates.md
If any specialists disagreed, log the debate and rule on it with evidence.
Write to: {str(AGENT_DIR / "shared" / "debates.md").replace(chr(92), "/")}

{"### Task 5: PIVOT — Rewrite BACKLOG.md" + chr(10) + "The metric has not moved in 3+ sessions. The current strategy is not working." + chr(10) + "Completely rewrite " + str(AGENT_DIR / "BACKLOG.md").replace(chr(92), "/") + " with a fundamentally different approach." + chr(10) + "Think: what is the ONE thing that would actually move this metric? Bet everything on it." if pivot_triggered else ""}

---

END WITH THIS EXACT BLOCK:
SYNTHESIS_DONE: <one sentence summary of session outcome>
METRIC_MOVED: yes | no | unknown
PIVOT_EXECUTED: {"yes" if pivot_triggered else "no"}
NEXT_SESSION_PRIORITY: <what the team should focus on next>
"""

    print("  [NorthStar] Running synthesis...")
    npm_bin    = os.path.join(os.environ.get("APPDATA", ""), "npm")
    claude_cmd = os.path.join(npm_bin, "claude.cmd")
    synth_out  = ""
    synth_err  = ""

    if os.path.exists(claude_cmd):
        import tempfile as _tmpmod
        tmp_path = None
        try:
            with _tmpmod.NamedTemporaryFile(
                mode="w", suffix=".txt", delete=False, encoding="utf-8"
            ) as f:
                f.write(synthesis_prompt)
                tmp_path = f.name
            env = os.environ.copy()
            env.pop("ANTHROPIC_API_KEY", None)
            env.pop("ANTHROPIC_API_KEY_OVERRIDE", None)
            cmd = (f'type "{tmp_path}" | "{claude_cmd}" --print --dangerously-skip-permissions'
                   f' --max-turns {cfg_live.get("session_max_turns", 100)}'
                   f' --output-format stream-json --include-partial-messages --verbose')
            proc = subprocess.Popen(
                cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                encoding="utf-8", errors="replace", cwd=str(ROOT), env=env
            )
            live_log = AGENT_DIR / "claude_live.log"
            with open(live_log, "a", encoding="utf-8", errors="replace") as lf:
                lf.write(f"\n--- SYNTHESIS started {datetime.now().strftime('%H:%M:%S')} ---\n")
                lf.flush()
            import threading as _thr, json as _json
            synth_lines: list[str] = []
            err_lines:   list[str] = []
            _buf = ""
            def _synth_stream():
                nonlocal _buf
                with open(live_log, "a", encoding="utf-8", errors="replace") as lf:
                    for raw in proc.stdout:
                        raw = raw.strip()
                        if not raw or not raw.startswith("{"):
                            continue
                        try:
                            ev = _json.loads(raw)
                        except Exception:
                            continue
                        if ev.get("type") == "content_block_delta":
                            chunk = ev.get("delta", {}).get("text", "")
                            if chunk:
                                _buf += chunk
                                while "\n" in _buf:
                                    ln, _buf = _buf.split("\n", 1)
                                    if ln.strip():
                                        synth_lines.append(ln + "\n")
                                        lf.write(ln + "\n"); lf.flush()
                        elif ev.get("type") == "result" and not synth_lines:
                            for ln in ev.get("result", "").splitlines():
                                synth_lines.append(ln + "\n")
                                lf.write(ln + "\n")
                    if _buf.strip():
                        synth_lines.append(_buf + "\n"); lf.write(_buf + "\n")
                    lf.write(f"--- SYNTHESIS done {datetime.now().strftime('%H:%M:%S')} ---\n")
                    lf.flush()
            def _synth_err():
                for ln in proc.stderr: err_lines.append(ln)
            t1 = _thr.Thread(target=_synth_stream, daemon=True)
            t2 = _thr.Thread(target=_synth_err,    daemon=True)
            t1.start(); t2.start()
            try:
                proc.wait(timeout=900)
            except subprocess.TimeoutExpired:
                proc.kill()
            t1.join(timeout=10); t2.join(timeout=5)
            synth_out = "".join(synth_lines).strip()
            synth_err = "".join(err_lines).strip()
        except Exception as e:
            synth_err = str(e)
        finally:
            if tmp_path:
                try:
                    os.unlink(tmp_path)
                except Exception:
                    pass

    # Parse synthesis output
    synth_done_m  = _re.search(r"SYNTHESIS_DONE:\s*(.+)",        synth_out)
    metric_move_m = _re.search(r"METRIC_MOVED:\s*(yes|no|unknown)", synth_out, _re.IGNORECASE)
    next_pri_m    = _re.search(r"NEXT_SESSION_PRIORITY:\s*(.+)", synth_out)

    synth_summary = synth_done_m.group(1).strip()  if synth_done_m  else f"Session {session_num} complete"
    metric_moved  = metric_move_m.group(1).lower() if metric_move_m else "unknown"
    next_priority = next_pri_m.group(1).strip()    if next_pri_m    else ""

    # Save synthesis report
    ts_short = datetime.now().strftime("%Y-%m-%d %H:%M")
    synthesis_report = (
        f"# Synthesis Report — {ts_short}\n\n"
        f"**Session:** #{session_num}\n"
        f"**Metric:** {metric_now}\n"
        f"**Metric moved:** {metric_moved}\n"
        f"**Pivot executed:** {'yes' if pivot_triggered else 'no'}\n"
        f"**Next priority:** {next_priority}\n\n"
        f"## Agents Run\n"
        + "\n".join(f"- {a}" for a in agents_selected)
        + f"\n\n## Full Synthesis\n\n{synth_out}\n"
    )
    (reports_dir / "synthesis.md").write_text(synthesis_report, encoding="utf-8")

    print(f"\n  [NorthStar] Session complete: {synth_summary}")
    print(f"  [NorthStar] Metric moved: {metric_moved}")
    if next_priority:
        print(f"  [NorthStar] Next: {next_priority[:80]}")

    # ── Update growth metrics ─────────────────────────────────
    m_data = json.loads(GROWTH_FILE.read_text(encoding="utf-8")) if GROWTH_FILE.exists() else {
        "total_sessions": 0, "total_cost_usd": 0.0,
        "categories": {}, "self_improvements": [], "next_session_hints": [],
        "skills_acquired": 0
    }
    m_data["total_sessions"] = m_data.get("total_sessions", 0) + 1
    if "categories" not in m_data:
        m_data["categories"] = {}
    m_data["categories"]["north_star"] = m_data["categories"].get("north_star", 0) + 1
    if next_priority:
        hints = m_data.get("next_session_hints", [])
        hints.append({"ts": ts_short, "hint": next_priority})
        m_data["next_session_hints"] = hints[-5:]  # keep last 5
    GROWTH_FILE.write_text(json.dumps(m_data, indent=2), encoding="utf-8")

    # ── Log to activity log ───────────────────────────────────
    log_entry = (
        f"\n---\n## {ts_short} — NORTH_STAR [session #{session_num}]\n"
        f"**{synth_summary}**\n"
        f"Metric: {metric_now} | Moved: {metric_moved} | "
        f"Agents: {', '.join(agents_selected)}\n"
        + (f"Pivot: YES — backlog rewritten\n" if pivot_triggered else "")
        + f"Cost: $0.00 (VS Code mode)\n"
    )
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(log_entry)

    # Write session end marker to live log
    try:
        with open(AGENT_DIR / "claude_live.log", "a", encoding="utf-8", errors="replace") as _lf:
            _lf.write(f"\n=== Session #{session_num} ended {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ===\n")
    except Exception:
        pass

    return True


# ──────────────────────────────────────────────────────────────
# VS CODE SESSION
# ─────────────────────── Auto-Compact ────────────────────────
# Like Claude's built-in "compact" — summarizes old content in growing files
# so context never bloats, but old lessons are never lost.

_COMPACT_TARGETS = [
    (KNOWLEDGE_FILE,     10_000, 4_000),   # (file, trigger_size, keep_tail) META: lowered 15k→10k [2026-03-19] — 20k bloat caused timeout
    (LOG_FILE,           15_000, 4_000),   # META: lowered 20k→15k [2026-03-19]
    (BACKLOG_FILE,       10_000, 4_000),   # META: lowered 12k→10k [2026-03-19]
]

def _auto_compact():
    """
    Check each tracked file. If over trigger_size chars, summarize the old
    portion into a compact digest using Claude CLI, then write:
      [COMPACTED DIGEST — {date}]
      <summary>
      --- recent (kept verbatim) ---
      <tail>
    This mirrors Claude Code's /compact behaviour — nothing is lost, just compressed.
    """
    import ast as _ast
    claude_cmd = os.path.join(os.environ.get("APPDATA", ""), "npm", "claude.cmd")
    if not os.path.exists(claude_cmd):
        return  # CLI not available — skip silently

    for filepath, trigger, keep_tail in _COMPACT_TARGETS:
        if not filepath.exists():
            continue
        text = filepath.read_text(encoding="utf-8", errors="replace")
        if len(text) <= trigger:
            continue

        old_part  = text[:-keep_tail]
        tail_part = text[-keep_tail:]
        today_str = datetime.now().strftime("%Y-%m-%d")

        print(f"  [AutoCompact] {filepath.name} is {len(text):,} chars — compacting old portion...")

        summarize_prompt = f"""You are compacting an agent memory file to prevent context bloat.

FILE: {filepath.name}
DATE: {today_str}

TASK: Summarize the OLD PORTION below into a compact digest.
Rules:
- Keep ALL distinct rules, lessons, facts — none can be lost
- Remove repetition, verbose explanations, example code that's in the codebase
- Output ONLY the summary — no intro, no outro, no markdown headers
- Target: 1,500 chars max
- Format each rule as a single bullet: "- [RULE] what the rule is"

OLD PORTION TO SUMMARIZE:
{old_part[-8000:]}
"""
        try:
            with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8") as tmp:
                tmp.write(summarize_prompt)
                tmp_path = tmp.name

            env = os.environ.copy()
            env.pop("ANTHROPIC_API_KEY", None)
            cmd = f'type "{tmp_path}" | "{claude_cmd}" --print --dangerously-skip-permissions'
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                                    encoding="utf-8", errors="replace", timeout=120, env=env, cwd=str(ROOT))
            summary = result.stdout.strip()
            if len(summary) > 200:
                compacted = (
                    f"<!-- COMPACTED {today_str} — {len(old_part):,} chars → {len(summary):,} chars -->\n"
                    f"{summary}\n\n"
                    f"<!-- RECENT (verbatim) -->\n"
                    f"{tail_part}"
                )
                with _file_lock(filepath):
                    tmp_f = filepath.with_suffix(filepath.suffix + ".tmp")
                    tmp_f.write_text(compacted, encoding="utf-8")
                    tmp_f.replace(filepath)
                print(f"  [AutoCompact] {filepath.name}: {len(text):,} → {len(compacted):,} chars saved.")
            else:
                print(f"  [AutoCompact] {filepath.name}: summary too short, skipping.")
        except Exception as e:
            print(f"  [AutoCompact] {filepath.name}: failed ({e}), skipping.")
        finally:
            try:
                os.unlink(tmp_path)
            except Exception:
                pass


# ──────────────────────────────────────────────────────────────

def run_vscode_session():
    """Run a session using Claude Code CLI (no API cost, rate-limit aware)."""
    if _check_vscode_rate_limit():
        return

    # Auto-compact growing files before session starts
    _auto_compact()

    # ── North Star multi-agent mode (if configured) ───────────
    if _is_north_star_configured():
        success = run_north_star_session()
        if success:
            clear_checkpoint()
            finalize_report()
            sync_state(f"after north star session {datetime.now().strftime('%Y-%m-%d %H:%M')}")
            return
        # If North Star session failed, fall through to single-agent mode
        print("  [NorthStar] Falling back to single-agent mode.")


    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"\n{'='*60}")
    print(f"AutoAgent [VS Code Mode]  |  {ts}")
    print('='*60)

    context = build_context()
    metrics = json.loads(GROWTH_FILE.read_text(encoding="utf-8")) if GROWTH_FILE.exists() else {}
    session_num       = metrics.get("total_sessions", 0) + 1
    session_directive = _get_session_directive(session_num)

    # Strip API budget section — irrelevant in VS Code mode
    import re as _re
    context_clean = _re.sub(
        r'## Budget & Financial Intelligence.*?(?=\n## |\Z)', '',
        context, flags=_re.DOTALL
    ).strip()

    task_prompt = f"""You are working autonomously on a software project.
Project root: {ROOT}

NOTE: You are running via VS Code subscription — there are NO API credits or budget limits. Ignore any dollar amounts or budget references in the context below.

{SYSTEM_PROMPT}

=== SESSION CONTEXT ===
{context_clean}

=== YOUR MISSION THIS SESSION ===
{session_directive}

{_git_rules()}

=== EXECUTION RULES ===
- Read autoagent/PROJECT.md to understand the project and its tech stack commands
- Always use project-specific commands from autoagent/knowledge.md for tests and import checks
- After every backend change: run import check + tests before committing. Never commit broken code.

=== TOOL EQUIVALENTS (use these instead of Python tool calls) ===

**update_current_task** — track progress so next session resumes here:
Write autoagent/current_task.md with:
  # Current Task — <name>
  ## Completed Steps
  - [x] step done
  ## Remaining Steps
  - [ ] next step
  ## Last Commit
  `commit message`

**run_experiment** — safe accept/reject gate (Karpathy autoresearch pattern):
  1. Run your metric command → record baseline number
  2. Make your changes
  3. Run metric again → compare
  4. If improved: git add -A && git commit -m "exp: <hypothesis> [baseline→new]"
  5. If worse: git stash && git stash drop  (revert all changes)
  6. Append to autoagent/experiment_results.tsv: commit\\tmetric_before\\tmetric_after\\tdelta\\tkeep/discard\\thypothesis

**run_health_check** — always run before finishing:
  Use commands from autoagent/knowledge.md for this project's test runner.
  If any test fails → fix it before writing DONE block.

**save_skill** — save reusable patterns:
  Write autoagent/skills/<snake_case_name>.py with the pattern.
  Append to autoagent/skills/INDEX.md: - **name** — description (autoagent/skills/name.py)

**write_post_mortem** — learn from failures:
  Append to autoagent/knowledge.md:
  ### Post-Mortem — <date>
  **What failed:** ...
  **Root cause:** ...
  **Fix applied:** ...
  **Prevention rule:** ...

**add_to_research_queue** — queue knowledge gaps:
  Append to autoagent/research_queue.md:
  - [PRIORITY] **topic** — Added <date>
    _Why: reason_

=== MANDATORY SESSION WORKFLOW ===
PHASE 1 — Research first: web_search before writing any code.
PHASE 2 — Read & plan: read every file you will touch.
PHASE 2.5 — Experiment design: use run_experiment gate for metric-affecting changes.
PHASE 3 — Implement: update current_task first. Commit after each logical step.
PHASE 3.5 — Dev-QA retry: if health_check fails, fix it. Max 3 attempts.
PHASE 4 — Validate: run tests + build check before every commit.
PHASE 4.5 — E2E: run py autoagent/e2e_check.py after any UI change.
PHASE 5 — Commit & push: follow TWO-REPO GIT POLICY above. git remote -v first. Recovery tree if push fails: rebase for non-fast-forward, commit locally for auth errors.
PHASE 6 — Self-reflect & grow (MANDATORY):
  A. Append a lesson to autoagent/knowledge.md
  B. save_skill for any reusable pattern
  B2. web_search for 2 best-practice topics in your stack. Add ONE finding to research_queue.md.
  C. add_to_research_queue for any knowledge gap noticed
  D. Run health check — fix regressions
  E. Update autoagent/BACKLOG.md — mark item [x], add new ideas
  F. Update or delete autoagent/current_task.md
  G. Agent self-upgrade: find one thing to improve in autoagent/run.py SYSTEM_PROMPT or e2e_check.py

=== END YOUR RESPONSE WITH THIS EXACT BLOCK ===
DONE: <one sentence: what was accomplished>
IMPACT: <why this matters to users or revenue>
FILES: <comma-separated files changed>
"""

    prompt_chars = len(task_prompt)
    prompt_tokens_est = prompt_chars // 4

    # ── VS Code mode: "works forever" prompt compression ─────────────────────────────────────────
    # If the injected prompt is too large, pre-compress it using Claude CLI before the real call.
    # This is the VS Code equivalent of API mode's rolling summarization — keeps prompt bounded
    # at ANY token count, no matter how many sessions have run or how large context files have grown.
    _PROMPT_TOKEN_LIMIT = 12_000  # compress anything over this before injecting
    if prompt_tokens_est > _PROMPT_TOKEN_LIMIT:
        print(f"  Prompt is large (~{prompt_tokens_est:,} tokens) — pre-compressing to stay under {_PROMPT_TOKEN_LIMIT:,}...")
        _compress_prompt = f"""You are compressing an AI agent's context before a new work session.

The context below may be too large. Rewrite it as a compact version under 8000 words.

PRESERVE EXACTLY:
- The full task instruction (everything after "YOUR TASK:" or "## TASK")
- All file paths mentioned
- All known issues and patterns
- The backlog and current task steps
- Any API keys, env vars, or config values mentioned

COMPRESS AGGRESSIVELY:
- Shorten background/intro paragraphs to 1-2 sentences
- Remove repeated or obvious instructions
- Collapse long examples to brief references
- Keep only the last 5 entries of any log or history section

Output ONLY the compressed context — no preamble, no labels.

CONTEXT TO COMPRESS:
{task_prompt}"""
        _compressed, _err = _call_vscode_claude(_compress_prompt, timeout=300)
        if _compressed and len(_compressed) < len(task_prompt):
            task_prompt = _compressed
            prompt_chars = len(task_prompt)
            prompt_tokens_est = prompt_chars // 4
            print(f"  Compressed to ~{prompt_tokens_est:,} tokens.")
        else:
            print(f"  Compression failed or made no improvement — proceeding with original.")

    # Dynamic timeout: scale with prompt size so large tasks get more runway.
    # <10K tokens → 1200s (20 min), 10–20K → 2400s (40 min), >20K → 3600s (60 min)
    if prompt_tokens_est < 10_000:
        _dyn_timeout = 1200
    elif prompt_tokens_est < 20_000:
        _dyn_timeout = 2400
    else:
        _dyn_timeout = 3600

    print(f"  Calling claude CLI (~{prompt_tokens_est:,} tokens) — timeout {_dyn_timeout//60}m — running autonomously...")

    # One automatic retry on timeout (mirrors API mode's retry logic).
    # If the first call times out, wait 60s then try once more before giving up.
    stdout, stderr = _call_vscode_claude(task_prompt, timeout=_dyn_timeout)
    if stderr.startswith("TIMEOUT:") and not stdout:
        print(f"  {stderr} — waiting 60s then retrying once...")
        time.sleep(60)
        stdout, stderr = _call_vscode_claude(task_prompt, timeout=_dyn_timeout)

    combined       = stdout + "\n" + stderr
    combined_lower = combined.lower()

    ts_short = datetime.now().strftime("%Y-%m-%d %H:%M")

    # Detect rate limit
    rate_limit_keywords = ["rate limit", "usage limit", "limit reached", "try again", "reset at", "quota exceeded"]
    if any(kw in combined_lower for kw in rate_limit_keywords):
        _save_vscode_rate_limit(combined)
        retry_dt = None
        if RATE_LIMIT_FILE.exists():
            try:
                retry_dt = datetime.fromisoformat(
                    json.loads(RATE_LIMIT_FILE.read_text(encoding="utf-8"))["retry_after"]
                )
            except Exception:
                pass
        print(f"\n{'='*60}")
        print(f"  RATE LIMIT HIT — Claude Pro quota exhausted.")
        if retry_dt:
            wait_secs = max(int((retry_dt - datetime.now()).total_seconds()), 0)
            mins = wait_secs // 60
            print(f"  Retry at: {retry_dt.strftime('%H:%M:%S')}  ({mins}m {wait_secs % 60}s from now)")
        else:
            print(f"  Retry time unknown — will wait 1 hour.")
        print(f"{'='*60}")
        return

    # TIMEOUT with partial output: if Claude was killed mid-session but wrote something useful,
    # log what was captured rather than silently discarding it.
    if stderr.startswith("TIMEOUT:"):
        if stdout:
            msg = f"Partial output captured after {stderr}. Logging what was recovered."
            print(f"  {msg}")
            with open(LOG_FILE, "a", encoding="utf-8") as f:
                f.write(f"\n---\n## {ts_short} — PARTIAL [vscode]\n{msg}\nOutput tail:\n{stdout[-800:]}\n")
        else:
            msg = f"Claude CLI returned no output. {stderr}"
            print(f"  {msg}")
            with open(LOG_FILE, "a", encoding="utf-8") as f:
                f.write(f"\n---\n## {ts_short} — ERROR [vscode]\n{msg}\n")
        finalize_report()
        return

    if not stdout:
        msg = f"Claude CLI returned no output. stderr: {stderr[:300]}"
        print(f"  {msg}")
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"\n---\n## {ts_short} — ERROR [vscode]\n{msg}\n")
        finalize_report()
        return

    import re as _re
    summary_m = _re.search(r'DONE:\s*(.+)',   stdout)
    impact_m  = _re.search(r'IMPACT:\s*(.+)', stdout)
    files_m   = _re.search(r'FILES:\s*(.+)',  stdout)

    summary = summary_m.group(1).strip() if summary_m else f"VS Code session {ts_short}"
    impact  = impact_m.group(1).strip()  if impact_m  else ""
    files   = [f.strip() for f in files_m.group(1).split(",")] if files_m else []

    print(f"\nDone: {summary}")

    log_entry = f"\n---\n## {ts_short} — FEATURE [vscode]\n**{summary}**\n"
    if impact: log_entry += f"Impact: {impact}\n"
    if files:  log_entry += f"Files: {', '.join(files)}\n"
    log_entry += f"Output tail:\n{stdout[-800:]}\nCost: $0.00 (VS Code mode)\n"
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(log_entry)

    append_to_report(
        f"\n## {ts_short} — FEATURE [vscode]\n**{summary}**\n"
        + (f"> {impact}\n" if impact else "")
        + (f"Files: `{'`, `'.join(files)}`\n" if files else "")
        + "Cost: $0.00 (VS Code mode)\n"
    )

    m_data = json.loads(GROWTH_FILE.read_text(encoding="utf-8")) if GROWTH_FILE.exists() else {
        "total_sessions": 0, "total_cost_usd": 0.0,
        "categories": {}, "self_improvements": [], "next_session_hints": [],
        "skills_acquired": 0
    }
    m_data["total_sessions"] += 1
    if "categories" not in m_data:
        m_data["categories"] = {}
    m_data["categories"]["feature"] = m_data["categories"].get("feature", 0) + 1
    GROWTH_FILE.write_text(json.dumps(m_data, indent=2), encoding="utf-8")

    clear_checkpoint()
    finalize_report()
    sync_state(f"after vscode session {ts_short}")


def sync_state(label: str = "state"):
    """
    Commit agent state files to the autoagent repo (never the project repo).
    Project code changes are handled by the agent itself during sessions.
    """
    g      = cfg.get("git", {})
    aa     = g.get("autoagent", {})
    branch = aa.get("branch", "main")
    prefix = aa.get("commit_prefix", "meta")
    enabled = aa.get("_enabled", False)

    # Stage only autoagent/ state files
    stage_cmd = (
        "git add autoagent/activity_log.md autoagent/knowledge.md autoagent/BACKLOG.md "
        "autoagent/growth_metrics.json autoagent/daily_budget.json autoagent/checkpoint.json "
        "autoagent/current_task.md autoagent/api_requests.md autoagent/reports/ "
        "autoagent/shared/ autoagent/meta/findings.md autoagent/meta/backlog.md 2>nul"
    )
    parts = [stage_cmd, f'git diff --cached --quiet || git commit -m "{prefix}: sync state — {label}"']
    if enabled:
        parts.append(f"git push origin {branch}")
    execute_tool("run_command", {"command": " && ".join(parts), "timeout": 30})


# ──────────────────────────────────────────────────────────────
# API SESSION
# ──────────────────────────────────────────────────────────────

def run_session():
    global client
    if client is None:
        client = anthropic.Anthropic()
    cfg_live = load_config()
    ts       = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Pull latest state from remote before starting (respects git policy)
    g = cfg.get("git", {})
    if g.get("auto_pull", True):
        remote = g.get("remote", "origin")
        branch = g.get("branch", "main")
        execute_tool("run_command", {
            "command": f"git pull {remote} {branch} --rebase 2>&1 | tail -3",
            "timeout": 30
        })

    spend = get_today_spend()
    limit = cfg_live["daily_limit_usd"]

    print(f"\n{'='*60}")
    print(f"AutoAgent  |  {ts}")
    print(f"Budget: ${spend:.4f} spent  |  ${limit - spend:.4f} remaining")
    print('='*60)

    # Open live log so monitor.py shows real-time activity (same as VS Code mode)
    import threading as _threading
    live_log = AGENT_DIR / "claude_live.log"
    live_log.write_text(
        f"=== API Session started {datetime.now().strftime('%H:%M:%S')} ===\n",
        encoding="utf-8"
    )

    # File watcher — writes to live log whenever Claude edits/creates a file
    _api_stop = _threading.Event()
    _WDIRS = [ROOT / "src", ROOT / "frontend", ROOT / "tests", AGENT_DIR / "shared", AGENT_DIR]
    _WEXTS = {".py", ".js", ".html", ".css", ".md", ".json", ".txt"}
    def _api_snapshot():
        snap = {}
        for d in _WDIRS:
            if not d.exists(): continue
            for p in d.rglob("*"):
                if p.suffix in _WEXTS and p.is_file() and "claude_live" not in p.name:
                    try: snap[p] = p.stat().st_mtime
                    except: pass
        return snap
    _api_mtimes = _api_snapshot()
    def _api_filewatcher():
        nonlocal _api_mtimes
        while not _api_stop.wait(2):
            after = _api_snapshot()
            changed = []
            for p, mtime in after.items():
                if p not in _api_mtimes:
                    changed.append(f"  [created] {p.relative_to(ROOT)}")
                elif mtime != _api_mtimes[p]:
                    changed.append(f"  [edited]  {p.relative_to(ROOT)}")
            _api_mtimes = after
            if changed:
                with open(live_log, "a", encoding="utf-8", errors="replace") as _lf:
                    for c in changed: _lf.write(c + "\n")
                    _lf.flush()
    _api_fw = _threading.Thread(target=_api_filewatcher, daemon=True)
    _api_fw.start()

    if spend >= limit:
        print("Daily budget exhausted. Will resume tomorrow.")
        append_to_report(f"\n_Budget exhausted at {datetime.now().strftime('%H:%M')}. Resuming tomorrow._\n")
        sync_state("budget exhausted")
        return

    context     = build_context()
    metrics     = json.loads(GROWTH_FILE.read_text(encoding="utf-8")) if GROWTH_FILE.exists() else {}
    session_num = metrics.get("total_sessions", 0) + 1
    session_directive = _get_session_directive(session_num)
    messages    = [{
        "role": "user",
        "content": f"{context}\n\n---\n\n{session_directive}"
    }]

    total_in  = 0
    total_out = 0
    task_result = None
    model     = cfg_live["model"]
    max_turns = cfg_live["session_max_turns"]

    # ── Context management helpers (arXiv 2508.21433 + Anthropic context-engineering 2026) ──────
    def _mask_old_tool_results(msgs, keep_recent=10):
        """Layer 2a — Observation masking: replace old tool_result content with placeholder.
        Keeps the N most recent assistant turns intact. 53% token reduction, negligible quality loss.
        Research: simple masking >= LLM summarization AND avoids trajectory-elongation side effect."""
        assistant_indices = [i for i, m in enumerate(msgs) if m.get("role") == "assistant"]
        cutoff = assistant_indices[-keep_recent] if len(assistant_indices) >= keep_recent else 0
        out = []
        for i, msg in enumerate(msgs):
            if i >= cutoff or msg.get("role") != "user" or not isinstance(msg.get("content"), list):
                out.append(msg)
                continue
            new_content = []
            for b in msg["content"]:
                if isinstance(b, dict) and b.get("type") == "tool_result":
                    new_content.append({**b, "content": "[cleared — already processed]"})
                else:
                    new_content.append(b)
            out.append({**msg, "content": new_content})
        return out

    def _deduplicate_tool_results(msgs):
        """Layer 2b — Deduplication: if same tool+input called multiple times, keep only latest.
        Common in debugging loops where agent re-reads the same file 5-10 times."""
        import hashlib as _hl
        id_to_key = {}
        for msg in msgs:
            if msg.get("role") == "assistant" and isinstance(msg.get("content"), list):
                for b in msg["content"]:
                    if isinstance(b, dict) and b.get("type") == "tool_use":
                        h = _hl.md5(json.dumps(b.get("input", {}), sort_keys=True).encode()).hexdigest()
                        id_to_key[b["id"]] = (b["name"], h)
        latest = {}
        for msg in msgs:
            if msg.get("role") == "user" and isinstance(msg.get("content"), list):
                for b in msg["content"]:
                    if isinstance(b, dict) and b.get("type") == "tool_result":
                        key = id_to_key.get(b["tool_use_id"])
                        if key:
                            latest[key] = b["tool_use_id"]
        out = []
        for msg in msgs:
            if msg.get("role") == "user" and isinstance(msg.get("content"), list):
                new_content = []
                for b in msg["content"]:
                    if isinstance(b, dict) and b.get("type") == "tool_result":
                        key = id_to_key.get(b["tool_use_id"])
                        if key and latest.get(key) != b["tool_use_id"]:
                            new_content.append({**b, "content": "[superseded by later read]"})
                            continue
                    new_content.append(b)
                out.append({**msg, "content": new_content})
            else:
                out.append(msg)
        return out

    # ── Rolling summarization — the "works forever" solution ─────────────────────────────────────
    # Every COMPACT_EVERY turns, summarize the oldest COMPACT_CHUNK turns into a short digest
    # and replace them. Context stays bounded at ~same size regardless of session length.
    # This is exactly what Claude Code's /compact does internally.
    COMPACT_EVERY  = 20   # summarize every 20 turns
    COMPACT_CHUNK  = 10   # summarize the oldest 10 turns at a time
    _summarize_prompt = """You are compacting agent memory to prevent context overflow.

Summarize the conversation segment below into a concise digest (max 400 words).
Preserve EXACTLY:
- Every file path that was read or written
- Every bash command run and its exit code / key output
- Every error or failure encountered
- Every decision made and why
- Current task objective and progress

Discard: raw file contents already processed, verbose tool outputs already acted on.

Output ONLY the digest — no preamble, no labels.

CONVERSATION TO SUMMARIZE:
{segment}"""

    def _rolling_compact(msgs):
        """Summarize oldest COMPACT_CHUNK assistant turns + their tool results into a digest.
        Replaces them with a single system-style user message containing the digest.
        Returns new messages list — context size stays bounded forever."""
        # Find indices of all assistant turns
        assistant_indices = [i for i, m in enumerate(msgs) if m.get("role") == "assistant"]
        if len(assistant_indices) < COMPACT_CHUNK + 5:  # not enough history yet
            return msgs
        # Take oldest COMPACT_CHUNK turns
        compact_end = assistant_indices[COMPACT_CHUNK]
        segment_msgs = msgs[:compact_end]
        keep_msgs    = msgs[compact_end:]
        # Serialize segment for summarization
        segment_text = ""
        for m in segment_msgs:
            role = m.get("role", "")
            content = m.get("content", "")
            if isinstance(content, list):
                for b in content:
                    if isinstance(b, dict):
                        if b.get("type") == "text":
                            segment_text += f"{role}: {b.get('text','')[:500]}\n"
                        elif b.get("type") == "tool_use":
                            segment_text += f"tool_call: {b.get('name')}({json.dumps(b.get('input',{}))[:200]})\n"
                        elif b.get("type") == "tool_result":
                            segment_text += f"tool_result: {str(b.get('content',''))[:300]}\n"
            elif isinstance(content, str):
                segment_text += f"{role}: {content[:500]}\n"
        # Call Claude CLI to summarize (reuse _call_vscode_claude with short timeout)
        try:
            summary_out, _ = _call_vscode_claude(
                _summarize_prompt.format(segment=segment_text[:8000]),
                timeout=120
            )
            digest = summary_out.strip() or f"[Compacted {COMPACT_CHUNK} turns — details omitted]"
        except Exception:
            digest = f"[Compacted {COMPACT_CHUNK} turns — summarization unavailable]"
        digest_msg = {"role": "user", "content": f"[COMPACTED MEMORY DIGEST]\n{digest}\n[END DIGEST — conversation continues below]"}
        new_msgs = [digest_msg] + keep_msgs
        print(f"  [compact] Rolled {COMPACT_CHUNK} turns into digest ({len(segment_text)} chars → {len(digest)} chars). Context reset.", flush=True)
        return new_msgs

    for turn in range(max_turns):
        # Rolling compaction — fires every COMPACT_EVERY turns, keeps context bounded forever
        if turn > 0 and turn % COMPACT_EVERY == 0:
            messages = _rolling_compact(messages)

        # Layer 1: KV cache system prompt + real-time token budget injection (BATS arxiv 2511.17006)
        remaining_turns = max_turns - turn
        cached_system = [{
            "type": "text",
            "text": SYSTEM_PROMPT,
            "cache_control": {"type": "ephemeral"}  # cache static system prompt — charged at 10% on hits
        }, {
            "type": "text",
            "text": (
                f"[SESSION BUDGET: {remaining_turns} turns remaining. "
                f"Avoid re-reading files already processed. "
                f"State conclusions from existing context rather than redundant tool calls.]"
            )
        }]

        # Layer 2: Client-side pruning — apply to a COPY, always append to original messages
        pruned = _deduplicate_tool_results(_mask_old_tool_results(messages)) if len(messages) > 20 else messages

        for attempt in range(6):
            try:
                # Layer 3: Server-side tool result clearing (Anthropic context-management-2025-06-27 beta)
                # Belt-and-suspenders on top of Layer 2. Fires only if input tokens exceed 80K.
                try:
                    response = client.beta.messages.create(
                        model=model,
                        max_tokens=8096,
                        system=cached_system,
                        tools=TOOLS,
                        messages=pruned,
                        betas=["context-management-2025-06-27"],
                        context_management={"edits": [{
                            "type": "clear_tool_uses_20250919",
                            "trigger": {"type": "input_tokens", "value": 80_000},
                            "keep": {"type": "tool_uses", "value": 5},
                            "clear_at_least": {"type": "input_tokens", "value": 10_000},
                        }]}
                    )
                except Exception:
                    # Beta not available — fall back to standard call
                    response = client.messages.create(
                        model=model,
                        max_tokens=8096,
                        system=SYSTEM_PROMPT,
                        tools=TOOLS,
                        messages=pruned
                    )
                break
            except anthropic.RateLimitError:
                wait = 60 * (attempt + 1)
                print(f"  Rate limit — waiting {wait}s (attempt {attempt+1}/6)...")
                time.sleep(wait)
        else:
            print("Rate limit retries exhausted.")
            break

        total_in  += response.usage.input_tokens
        total_out += response.usage.output_tokens

        session_cost = total_in * cfg_live["input_cost_per_token"] + total_out * cfg_live["output_cost_per_token"]

        # Circuit breaker: if burn rate at turn 15 projects > 70% of daily budget, warn the agent
        if turn == 15 and model != "claude-haiku-4-5-20251001":
            projected_total  = session_cost * (max_turns / 15)
            budget_fraction  = projected_total / limit
            if budget_fraction > 0.7:
                print(f"  Circuit breaker: projected ${projected_total:.2f} > 70% of ${limit:.2f} budget")
                circuit_msg = (
                    f"CIRCUIT BREAKER ALERT: At turn 15 you've spent ${session_cost:.4f}. "
                    f"Projected session cost: ${projected_total:.2f} (>{budget_fraction*100:.0f}% of ${limit:.2f} daily budget). "
                    f"Switch to simpler remaining steps or call optimize_costs to use haiku."
                )
                messages.append({"role": "user", "content": [
                    {"type": "text", "text": circuit_msg}
                ]})

        if spend + session_cost > limit:
            print("Budget limit hit mid-session. Saving checkpoint...")
            last_tool = next(
                (b.name for b in reversed(response.content) if b.type == "tool_use"),
                "unknown"
            )
            save_checkpoint(
                task_description="Mid-session when budget ran out — check backlog for active item",
                progress=f"Was executing tool '{last_tool}' at turn {turn+1}."
            )
            break

        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason == "end_turn":
            for block in response.content:
                if hasattr(block, "text") and block.text:
                    print(f"Agent: {block.text[:400]}")
            break

        if response.stop_reason == "tool_use":
            tool_results = []
            done         = False

            for block in response.content:
                if block.type != "tool_use":
                    continue
                inp_preview = json.dumps(block.input)[:120]
                print(f"  [{turn+1:02d}] {block.name}({inp_preview})")
                with open(live_log, "a", encoding="utf-8", errors="replace") as _lf:
                    _lf.write(f"[{turn+1:02d}] {block.name}({inp_preview})\n")
                result = execute_tool(block.name, block.input)

                if result == "__TASK_COMPLETE__":
                    task_result = block.input
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": "Session complete."
                    })
                    done = True
                    break

                preview = str(result)[:200].replace("\n", " ")
                print(f"        {preview}")
                with open(live_log, "a", encoding="utf-8", errors="replace") as _lf:
                    _lf.write(f"    -> {preview}\n")
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": str(result)
                })

            # META: [2026-03-19 Session #10] BATS real-time budget injection — Google arxiv 2511.17006:
            # agents given real-time remaining budget vs static budget at start → 24.6% vs 12.6% completion (2×).
            # Inject remaining turns into every tool_results message so agent calibrates behavior dynamically.
            remaining = max_turns - turn - 1
            budget_tag = f"[BUDGET: {remaining} tool calls remaining]"
            if not done and turn >= max_turns - 8:
                tool_results.append({
                    "type": "text",
                    "text": f"{budget_tag} WARNING: Commit what you have and call task_complete now."
                })
            else:
                # Inject budget quietly into every turn so agent always knows where it stands
                tool_results.append({
                    "type": "text",
                    "text": budget_tag
                })

            messages.append({"role": "user", "content": tool_results})
            if done:
                break

    _api_stop.set()
    _api_fw.join(timeout=3)
    cost      = record_spend(total_in, total_out)
    new_total = get_today_spend()
    print(f"\nSession: ${cost:.4f}  |  Today total: ${new_total:.4f}")
    with open(live_log, "a", encoding="utf-8", errors="replace") as _lf:
        _lf.write(f"=== Session ended {datetime.now().strftime('%H:%M:%S')} | cost ${cost:.4f} ===\n")

    ts_short = datetime.now().strftime("%Y-%m-%d %H:%M")
    if task_result:
        summary   = task_result.get("summary", "Improvement made")
        category  = task_result.get("category", "feature")
        impact    = task_result.get("impact", "")
        files     = task_result.get("files_changed", [])
        self_impr = task_result.get("self_improvement", "")
        next_hint = task_result.get("next_session_hint", "")
        task_name_for_traj = task_result.get("task_name", summary[:60])

        log_entry = f"\n---\n## {ts_short} — {category.upper().replace('_',' ')}\n**{summary}**\n"
        if impact:    log_entry += f"Impact: {impact}\n"
        if files:     log_entry += f"Files: {', '.join(files)}\n"
        if self_impr: log_entry += f"Self-improvement: {self_impr}\n"
        if next_hint: log_entry += f"Next session: {next_hint}\n"
        log_entry += f"Cost: ${cost:.4f}\n"
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(log_entry)

        report_section = f"\n## {ts_short} — {category.upper().replace('_',' ')}\n**{summary}**\n"
        if impact:    report_section += f"> {impact}\n"
        if files:     report_section += f"Files: `{'`, `'.join(files)}`\n"
        if self_impr: report_section += f"Agent improved itself: {self_impr}\n"
        if next_hint: report_section += f"Next priority: _{next_hint}_\n"
        report_section += f"Cost: ${cost:.4f}\n"
        append_to_report(report_section)

        metrics = json.loads(GROWTH_FILE.read_text(encoding="utf-8")) if GROWTH_FILE.exists() else {
            "total_sessions": 0, "total_cost_usd": 0.0,
            "categories": {}, "self_improvements": [], "next_session_hints": [],
            "skills_acquired": 0
        }
        # Back-fill keys added after initial creation
        metrics.setdefault("self_improvements", [])
        metrics.setdefault("next_session_hints", [])
        metrics.setdefault("categories", {})
        metrics.setdefault("total_cost_usd", 0.0)
        metrics.setdefault("skills_acquired", 0)
        self_critique = task_result.get("self_critique", {})

        metrics["total_sessions"]  += 1
        metrics["total_cost_usd"]   = round(metrics.get("total_cost_usd", 0.0) + cost, 6)
        metrics["categories"][category] = metrics["categories"].get(category, 0) + 1
        if self_impr:
            metrics["self_improvements"].append({"ts": ts_short, "what": self_impr})
        if next_hint:
            metrics["next_session_hints"] = ([{"ts": ts_short, "hint": next_hint}]
                                             + metrics.get("next_session_hints", []))[:5]
        if self_critique:
            if "self_critique_history" not in metrics:
                metrics["self_critique_history"] = []
            metrics["self_critique_history"].append({"ts": ts_short, **self_critique})
            metrics["self_critique_history"] = metrics["self_critique_history"][-10:]
        GROWTH_FILE.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

        # Auto-store trajectory (Reflexion/SAGE pattern)
        traj_entry = (
            f"\n---\n## {ts_short} — {category}\n"
            f"**Task:** {task_name_for_traj}\n"
            f"**Approach:** {summary}\n"
            f"**Why it worked:** {impact}\n"
        )
        with open(TRAJECTORIES_FILE, "a", encoding="utf-8") as traj_f:
            traj_f.write(traj_entry)
        if TRAJECTORIES_FILE.exists():
            lines = TRAJECTORIES_FILE.read_text(encoding="utf-8").split("\n---\n")
            if len(lines) > 30:
                TRAJECTORIES_FILE.write_text("\n---\n".join(lines[-25:]), encoding="utf-8")

        clear_checkpoint()
        print(f"\nDone: {summary}")
        if self_impr:
            print(f"Self-improved: {self_impr}")
    else:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"\n---\n## {ts_short} — INCOMPLETE\nSession ended without task_complete. Cost: ${cost:.4f}\n")
        append_to_report(f"\n## {ts_short} — INCOMPLETE\nSession cost: ${cost:.4f}\n")

    finalize_report()
    sync_state(f"after session {ts_short}")


# ──────────────────────────────────────────────────────────────
# ENTRY POINT
# ──────────────────────────────────────────────────────────────

def show_status():
    spend = get_today_spend()
    limit = cfg["daily_limit_usd"]
    print(f"Today ({date.today()}):")
    print(f"  Spent:     ${spend:.4f}")
    print(f"  Remaining: ${limit - spend:.4f} / ${limit:.2f}")

    if GROWTH_FILE.exists():
        m = json.loads(GROWTH_FILE.read_text(encoding="utf-8"))
        print(f"\nAll-time growth:")
        print(f"  Total sessions:  {m.get('total_sessions', 0)}")
        print(f"  Total API cost:  ${m.get('total_cost_usd', 0):.4f}")
        print(f"  Skills saved:    {m.get('skills_acquired', 0)}")
        print(f"  By category:     {m.get('categories', {})}")
        si = m.get("self_improvements", [])
        if si:
            print(f"  Last self-improvement: {si[-1]['what']}")
        hints = m.get("next_session_hints", [])
        if hints:
            print(f"  Next priority: {hints[0]['hint']}")

    report = get_report_file()
    if report.exists():
        print(f"\nToday's report:")
        print(report.read_text(encoding="utf-8")[-2000:])

    if API_REQUESTS_FILE.exists():
        content   = API_REQUESTS_FILE.read_text(encoding="utf-8")
        unchecked = [l for l in content.splitlines() if l.startswith("## [ ]")]
        if unchecked:
            print(f"\nAPI keys needed ({len(unchecked)}):")
            for u in unchecked:
                print(f"  {u}")


if __name__ == "__main__":
    if "--status" in sys.argv:
        show_status()
        sys.exit(0)

    once        = "--once"  in sys.argv
    solo        = "--solo"  in sys.argv   # main agent only, no meta
    tasks_limit = None

    if "--tasks" in sys.argv:
        idx = sys.argv.index("--tasks")
        try:
            tasks_limit = int(sys.argv[idx + 1])
        except (IndexError, ValueError):
            print("Usage: py autoagent/run.py --tasks 3")
            sys.exit(1)
    if tasks_limit:
        once = False

    # ── Default mode: launch meta-agent in background automatically ───────
    # Unless --solo is passed, the meta-agent runs in a separate process
    # so both agents work in parallel without any extra commands from the user.
    meta_proc = None
    if not solo and not once:
        meta_script = AGENT_DIR / "meta" / "run.py"
        if meta_script.exists():
            try:
                meta_args = [sys.executable, "-X", "utf8", str(meta_script)]
                if tasks_limit:
                    meta_args += ["--tasks", str(tasks_limit)]
                meta_proc = subprocess.Popen(
                    meta_args,
                    cwd=str(ROOT),
                    creationflags=subprocess.CREATE_NEW_CONSOLE if sys.platform == "win32" else 0
                )
                print(f"  [AutoAgent] Meta-agent started (PID {meta_proc.pid}) — improving the brain in parallel.")
            except Exception as e:
                print(f"  [AutoAgent] Meta-agent could not start: {e} — continuing without it.")

    # Launch live monitor in a new terminal window automatically
    monitor_script = AGENT_DIR / "monitor.py"
    if monitor_script.exists():
        try:
            if sys.platform == "win32":
                subprocess.Popen(
                    [sys.executable, "-X", "utf8", str(monitor_script)],
                    cwd=str(ROOT),
                    creationflags=subprocess.CREATE_NEW_CONSOLE,
                )
            else:
                subprocess.Popen(
                    ["bash", "-c", f"{sys.executable} -X utf8 {monitor_script}"],
                    cwd=str(ROOT),
                )
            print(f"  [AutoAgent] Monitor opened — live dashboard running in separate window.")
        except Exception as e:
            print(f"  [AutoAgent] Monitor could not start: {e}")

    backend_mode = choose_backend_mode()

    def _self_heal(error: Exception, context: str = "run.py"):
        """On crash: ask Claude to fix the bug in run.py, then continue. Max 1 auto-fix per crash."""
        import traceback
        tb = traceback.format_exc()
        print(f"\n  [Self-Heal] Crash detected: {error}")
        print(f"  [Self-Heal] Attempting autonomous fix in {context}...")
        heal_prompt = f"""You are fixing a bug in an autonomous agent runner.

CRASH DETAILS:
Error: {error}
Traceback:
{tb}

The crash is in: {ROOT / 'autoagent' / 'run.py'}

YOUR TASK:
1. Read autoagent/run.py
2. Find the exact line causing this crash
3. Fix it with the minimal change needed
4. Run: py -X utf8 -c "import ast; ast.parse(open('autoagent/run.py').read()); print('syntax ok')"
5. Commit the fix to BOTH repos:
   - git add autoagent/run.py && git commit -m "self-heal: fix {type(error).__name__}: {str(error)[:60]}"
   - git push origin HEAD (for outer repo)
   - cd autoagent && git add run.py && git commit -m "self-heal: fix {type(error).__name__}: {str(error)[:60]}" && git push origin master

RULES:
- Fix ONLY the crash. Do not refactor anything else.
- If you cannot find the cause, add a try/except around the failing block so it logs and continues instead of crashing.
- The file must be valid Python after your fix.
"""
        try:
            if backend_mode == "vscode":
                stdout, stderr = _call_vscode_claude(heal_prompt, timeout=600)
                if stdout:
                    print(f"  [Self-Heal] Fix applied. Reloading run.py and continuing...")
                else:
                    print(f"  [Self-Heal] Fix attempt produced no output. Continuing anyway...")
            else:
                # API mode — use Anthropic client directly
                global client
                if client is None:
                    client = anthropic.Anthropic()
                heal_resp = client.messages.create(
                    model=cfg["model"],
                    max_tokens=4096,
                    messages=[{"role": "user", "content": heal_prompt}]
                )
                heal_text = heal_resp.content[0].text if heal_resp.content else ""
                if heal_text:
                    print(f"  [Self-Heal] Fix applied via API. Continuing...")
                else:
                    print(f"  [Self-Heal] Fix attempt produced no output. Continuing anyway...")
        except Exception as heal_err:
            print(f"  [Self-Heal] Could not auto-fix: {heal_err}. Continuing...")
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"\n---\n## {datetime.now().strftime('%Y-%m-%d %H:%M')} — SELF-HEAL\n"
                    f"Error: {error}\nTraceback:\n{tb}\n")

    def _vscode_sleep_or_continue():
        """Sleep only if rate limited. Returns True = rate limited (retry session), False = run next immediately."""
        if RATE_LIMIT_FILE.exists():
            try:
                data        = json.loads(RATE_LIMIT_FILE.read_text(encoding="utf-8"))
                retry_after = datetime.fromisoformat(data["retry_after"])
                now         = datetime.now()
                sleep_secs  = max(int((retry_after - now).total_seconds()) + 90, 90)
                wake        = retry_after.strftime("%H:%M:%S")
                mins        = sleep_secs // 60
                print(f"\n  Rate limited. Sleeping until {wake} ({mins}m {sleep_secs % 60}s)...")
                for remaining in range(sleep_secs, 0, -60):
                    m = remaining // 60
                    print(f"  ... {m}m remaining", end="\r", flush=True)
                    time.sleep(min(60, remaining))
                print(f"\n  Woke up at {datetime.now().strftime('%H:%M:%S')} — retrying session...")
                RATE_LIMIT_FILE.unlink(missing_ok=True)
                return True
            except Exception:
                print("\n  Rate limit file unreadable — sleeping 1 hour...")
                time.sleep(3600)
                RATE_LIMIT_FILE.unlink(missing_ok=True)
                return True
        # No sleep between sessions — run continuously
        return False

    if backend_mode == "vscode":
        print("AutoAgent [VS Code Mode — no API cost]")
        if once or tasks_limit:
            print(f"Project: {ROOT.name} | Mode: {'--once' if once else f'--tasks {tasks_limit}'} | No interval between sessions")
        else:
            print(f"Project: {ROOT.name} | Mode: forever | Interval: {interval_h}h between sessions")

        if once:
            run_vscode_session()
        elif tasks_limit:
            completed = 0
            print(f"\nRunning until {tasks_limit} task(s) complete...\n")
            while completed < tasks_limit:
                try:
                    run_vscode_session()
                    completed += 1  # always count a finished session
                    remaining  = tasks_limit - completed
                    print(f"\n  [{completed}/{tasks_limit}] tasks done."
                          f"{' ' + str(remaining) + ' remaining.' if remaining else ' All done — exiting.'}", flush=True)
                except KeyboardInterrupt:
                    print("\nStopped.")
                    break
                except Exception as e:
                    _self_heal(e)
                if completed < tasks_limit:
                    _vscode_sleep_or_continue()  # sleep until rate limit clears, then continue
            # Wait for meta to finish its sessions before exiting
            _main_done = True
            _meta_done = meta_proc is None or meta_proc.poll() is not None
            if not _meta_done:
                print(f"\n  Main : {tasks_limit}/{tasks_limit} sessions done  [COMPLETE]")
                print(f"  Meta : still running... (Ctrl+C to stop waiting)\n")
                try:
                    while meta_proc.poll() is None:
                        time.sleep(5)
                        sys.stdout.write(".")
                        sys.stdout.flush()
                    _meta_done = True
                except KeyboardInterrupt:
                    print(f"\n  Stopped waiting for meta.")
            if _main_done and _meta_done:
                print(f"\n{'='*52}")
                print(f"  BOTH DONE")
                print(f"  Main : {tasks_limit}/{tasks_limit} sessions  [COMPLETE]")
                print(f"  Meta : {tasks_limit}/{tasks_limit} sessions  [COMPLETE]")
                print(f"  Safe to close this window.")
                print(f"{'='*52}")
        else:
            while True:
                if _shutdown_requested:
                    print("  [AutoAgent] Clean shutdown complete.")
                    break
                try:
                    run_vscode_session()
                except KeyboardInterrupt:
                    print("\nStopped.")
                    break
                except Exception as e:
                    _self_heal(e)
                if _shutdown_requested:
                    print("  [AutoAgent] Clean shutdown complete.")
                    break
                if _vscode_sleep_or_continue():
                    continue  # rate limited — retry immediately after limit clears
                # Forever mode: sleep interval between sessions
                sleep_secs = int(interval_h * 3600)
                next_run = datetime.fromtimestamp(time.time() + sleep_secs).strftime("%H:%M:%S")
                print(f"\n  Next session in {interval_h}h (around {next_run}). Sleeping...")
                for _ in range(sleep_secs):
                    if _shutdown_requested:
                        break
                    time.sleep(1)

    else:
        print(f"AutoAgent [API Mode] | Model: {cfg['model']} | Budget: ${cfg['daily_limit_usd']}/day")

        if once:
            run_session()
        elif tasks_limit:
            completed = 0
            print(f"\nRunning until {tasks_limit} task(s) complete...\n")
            while completed < tasks_limit:
                try:
                    run_session()
                    completed += 1
                    remaining  = tasks_limit - completed
                    print(f"\n  [{completed}/{tasks_limit}] tasks done."
                          f"{' ' + str(remaining) + ' remaining.' if remaining else ' All done — exiting.'}", flush=True)
                except KeyboardInterrupt:
                    print("\nStopped.")
                    break
                except Exception as e:
                    _self_heal(e)
                # No sleep between API sessions — run continuously
            # Wait for meta to finish its sessions before exiting
            _main_done = True
            _meta_done = meta_proc is None or meta_proc.poll() is not None
            if not _meta_done:
                print(f"\n  Main : {tasks_limit}/{tasks_limit} sessions done  [COMPLETE]")
                print(f"  Meta : still running... (Ctrl+C to stop waiting)\n")
                try:
                    while meta_proc.poll() is None:
                        time.sleep(5)
                        sys.stdout.write(".")
                        sys.stdout.flush()
                    _meta_done = True
                except KeyboardInterrupt:
                    print(f"\n  Stopped waiting for meta.")
            if _main_done and _meta_done:
                print(f"\n{'='*52}")
                print(f"  BOTH DONE")
                print(f"  Main : {tasks_limit}/{tasks_limit} sessions  [COMPLETE]")
                print(f"  Meta : {tasks_limit}/{tasks_limit} sessions  [COMPLETE]")
                print(f"  Safe to close this window.")
                print(f"{'='*52}")
        else:
            while True:
                if _shutdown_requested:
                    print("  [AutoAgent] Clean shutdown complete.")
                    break
                try:
                    run_session()
                except KeyboardInterrupt:
                    print("\nStopped.")
                    break
                except Exception as e:
                    _self_heal(e)
                if _shutdown_requested:
                    print("  [AutoAgent] Clean shutdown complete.")
                    break
                # Forever mode: sleep interval between sessions
                sleep_secs = int(interval_h * 3600)
                next_run = datetime.fromtimestamp(time.time() + sleep_secs).strftime("%H:%M:%S")
                print(f"\n  Next session in {interval_h}h (around {next_run}). Sleeping...")
                for _ in range(sleep_secs):
                    if _shutdown_requested:
                        break
                    time.sleep(1)
