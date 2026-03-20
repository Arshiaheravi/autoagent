#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AutoAgent — Fully Autonomous, Self-Improving Project Agent

Usage:
    py -X utf8 autoagent/launcher.py              # run forever
    py -X utf8 autoagent/launcher.py --tasks 5    # run 5 work sessions then stop
    py -X utf8 autoagent/launcher.py --once       # run 1 session then stop
    py -X utf8 autoagent/launcher.py --status     # show today's spend
"""
import io, json, os, subprocess, sys, time
from datetime import date, datetime
from pathlib import Path

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

ROOT      = Path(__file__).resolve().parent.parent
AGENT_DIR = Path(__file__).resolve().parent
npm_bin   = os.path.join(os.environ.get("APPDATA", ""), "npm")
CLAUDE    = os.path.join(npm_bin, "claude.cmd")

# ── Paths ──────────────────────────────────────────────────────
PROMPT_FILE   = AGENT_DIR / "PROMPT.md"
SKILLS_DIR    = AGENT_DIR / "skills"
MEMORY_DIR    = AGENT_DIR / "memory"
META_DIR      = AGENT_DIR / "meta"
BUDGET_FILE   = AGENT_DIR / "daily_budget.json"
SKILLS_DIR.mkdir(exist_ok=True)
MEMORY_DIR.mkdir(exist_ok=True)

# ── Config ─────────────────────────────────────────────────────
def load_config() -> dict:
    defaults = {"mode": "cli", "daily_limit_usd": 15.0, "interval_hours": 2,
                "session_max_turns": 50, "model": "claude-opus-4-6",
                "git": {"project": {"token": "", "repo_url": "", "branch": "main", "commit_prefix": "agent"},
                        "autoagent": {"token": "", "repo_url": "", "branch": "main", "commit_prefix": "meta"}}}
    cfg_file = AGENT_DIR / "config.json"
    if cfg_file.exists():
        try:
            saved = json.loads(cfg_file.read_text(encoding="utf-8"))
            if "git" in saved:
                git = saved.pop("git")
                if "project" in git:   defaults["git"]["project"].update(git["project"])
                if "autoagent" in git: defaults["git"]["autoagent"].update(git["autoagent"])
            defaults.update(saved)
        except Exception: pass
    return defaults

cfg = load_config()

# ── First-run memory initialisation ────────────────────────────
_MEMORY_STARTERS = {
    "activity_log.md":  "# Agent Activity Log\n\n",
    "backlog.md":       "# Agent Backlog — Open Tasks Only\n\nCompleted tasks are moved to `autoagent/memory/done.md` — never accumulate [x] items here.\n\n---\n\n",
    "current_task.md":  "# No current task\n",
    "done.md":          "# Completed Tasks\n\n",
    "knowledge.md":     "# Agent Knowledge\n\n## Test Suite History\n| Session | Tests | Status |\n|---------|-------|--------|\n| 0       | 0     | —      |\n\n",
    "north_star.md":    "# North Star Metric History\n\n",
}

def init_memory():
    """Create missing memory files with empty starters on first run."""
    MEMORY_DIR.mkdir(exist_ok=True)
    for name, content in _MEMORY_STARTERS.items():
        f = MEMORY_DIR / name
        if not f.exists():
            f.write_text(content, encoding="utf-8")

init_memory()

# ── Auto-commit framework changes ──────────────────────────────
# These are the files that belong in the reusable autoagent template repo.
# Memory, sessions, logs, and project-specific data are gitignored.
_FRAMEWORK_FILES = [
    "run.py", "launcher.py", "PROMPT.md", "README.md",
    "NORTH_STAR.md", "PROJECT.md", "BACKLOG.md", "KEYS_NEEDED.md",
    "config.json", "dashboard.template.html", ".gitignore",
    "skills/", "meta/PROMPT.md", "meta/BRAIN_PROMPT.md",
    "meta/MISSION.md", "brain/techniques.md",
]

def auto_commit_framework():
    """Commit any changes to framework files after a session.

    Only stages files in _FRAMEWORK_FILES so project-specific memory,
    sessions, and logs are never pushed to the shared template repo.
    Pushes if a token + repo_url are configured.
    """
    try:
        def _git(*args):
            return subprocess.run(
                ["git", "-C", str(AGENT_DIR)] + list(args),
                capture_output=True, text=True, encoding="utf-8", errors="replace"
            )

        # Stage framework files only
        for f in _FRAMEWORK_FILES:
            _git("add", f)

        staged = _git("diff", "--cached", "--name-only").stdout.strip()
        if not staged:
            return  # Nothing changed in framework

        msg = f"meta: auto-commit framework changes — {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        result = _git("commit", "-m", msg)
        if result.returncode != 0:
            return

        print(f"  [AutoAgent] Framework committed: {', '.join(staged.splitlines()[:4])}")

        # Push if configured
        git_cfg = cfg.get("git", {}).get("autoagent", {})
        token   = git_cfg.get("token", "").strip()
        repo_url = git_cfg.get("repo_url", "").strip()
        if token and repo_url:
            auth_url = repo_url.replace("https://", f"https://{token}@")
            _git("push", auth_url)
        else:
            _git("push")  # uses whatever remote is configured

        print(f"  [AutoAgent] Framework pushed to autoagent repo.")
    except Exception as e:
        print(f"  [AutoAgent] auto_commit_framework: {e}")

# ── Budget ─────────────────────────────────────────────────────
def budget_ok() -> bool:
    today = str(date.today())
    if not BUDGET_FILE.exists(): return True
    try:
        data = json.loads(BUDGET_FILE.read_text())
        return data.get(today, 0.0) < cfg["daily_limit_usd"]
    except Exception: return True

def log_cost(usd: float):
    today = str(date.today())
    data = {}
    if BUDGET_FILE.exists():
        try: data = json.loads(BUDGET_FILE.read_text())
        except Exception: pass
    data[today] = round(data.get(today, 0.0) + usd, 4)
    BUDGET_FILE.write_text(json.dumps(data, indent=2))

# ── Session type ───────────────────────────────────────────────
def get_session_type(session_num: int) -> str:
    if session_num % 20 == 0: return "deep"
    if session_num % 10 == 0: return "brain"
    if session_num % 5  == 0: return "meta"
    return "work"

# ── Build prompt ───────────────────────────────────────────────
def build_prompt(session_type: str) -> str:
    def tail(path, chars=1500):
        if not Path(path).exists(): return ""
        return Path(path).read_text(encoding="utf-8", errors="replace")[-chars:]

    base = PROMPT_FILE.read_text(encoding="utf-8") if PROMPT_FILE.exists() else ""

    skills_list = ", ".join(p.name for p in SKILLS_DIR.glob("*.md")) if SKILLS_DIR.exists() else ""

    memory = (
        f"\n\n## RECENT SESSIONS\n{tail(MEMORY_DIR/'activity_log.md', 800)}"
        f"\n\n## BACKLOG\n{tail(MEMORY_DIR/'backlog.md', 1200)}"
        f"\n\n## KNOWLEDGE\n{tail(MEMORY_DIR/'knowledge.md', 1500)}"
    )

    if session_type == "work":
        skills_note = f"\nAVAILABLE SKILLS: {skills_list}\nRead relevant skill files before starting your task." if skills_list else ""
        return base + skills_note + memory

    if session_type == "meta":
        meta_prompt = (META_DIR / "PROMPT.md").read_text(encoding="utf-8") if (META_DIR / "PROMPT.md").exists() else ""
        return meta_prompt + memory

    if session_type in ("brain", "deep"):
        brain_prompt = (META_DIR / "BRAIN_PROMPT.md").read_text(encoding="utf-8") if (META_DIR / "BRAIN_PROMPT.md").exists() else ""
        meta_prompt  = (META_DIR / "PROMPT.md").read_text(encoding="utf-8") if (META_DIR / "PROMPT.md").exists() else ""
        if session_type == "deep":
            return brain_prompt + "\n\n" + meta_prompt + memory
        return brain_prompt + memory

    return base + memory

# ── Run one session ────────────────────────────────────────────
def run_session(session_type: str, session_num: int) -> bool:
    if not os.path.exists(CLAUDE):
        print("  [AutoAgent] Claude CLI not found at:", CLAUDE); return False

    print(f"\n  [AutoAgent] Session #{session_num} — {session_type.upper()} — {datetime.now().strftime('%H:%M')}")

    # Write project root to a file so Claude always knows it
    (AGENT_DIR / "memory" / "project_root.md").write_text(str(ROOT), encoding="utf-8")

    # Boot prompt — Claude reads its own instruction files.
    # PROJECT_ROOT is injected so Claude knows where the project lives.
    boot_prompt = (
        f"PROJECT_ROOT={ROOT}\n\n"
        f"Whenever you see {{PROJECT_ROOT}} in any file you read, replace it with: {ROOT}\n\n"
        f"You are a fully autonomous AI agent. Do NOT ask questions. Do NOT wait for input. "
        f"Start working immediately by reading these files right now using your Read tool:\n"
        f"1. Read autoagent/PROMPT.md — your instructions\n"
        f"2. Read autoagent/memory/current_task.md — check for in-progress work\n"
        f"3. Read autoagent/memory/backlog.md — pick the top unchecked task\n"
        f"Session type: {session_type.upper()}. "
        + (f"Also read autoagent/meta/PROMPT.md — it overrides PROMPT.md for this session. " if session_type == "meta" else "")
        + (f"Also read autoagent/meta/BRAIN_PROMPT.md — it overrides PROMPT.md for this session. " if session_type in ("brain", "deep") else "")
        + f"PROJECT_ROOT is {ROOT}. Work autonomously until the task is complete and committed."
    )
    proc = None
    try:
        # stream-json streams each event live so user sees progress in real time
        proc = subprocess.Popen(
            [CLAUDE, "-p", boot_prompt,
             "--output-format", "stream-json",
             "--verbose",
             "--dangerously-skip-permissions",
             "--max-turns", str(cfg.get("session_max_turns", 50))],
            cwd=str(ROOT),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True, encoding="utf-8", errors="replace"
        )
        import json as _json
        for raw in proc.stdout:
            raw = raw.strip()
            if not raw: continue
            try:
                ev = _json.loads(raw)
                t = ev.get("type", "")
                if t == "assistant":
                    for block in ev.get("message", {}).get("content", []):
                        if block.get("type") == "text" and block.get("text","").strip():
                            print(block["text"].strip(), flush=True)
                        elif block.get("type") == "tool_use":
                            inp = block.get("input", {})
                            name = block.get("name", "")
                            if name == "Read":
                                print(f"  → reading {inp.get('file_path','')}", flush=True)
                            elif name == "Write":
                                print(f"  → writing {inp.get('file_path','')}", flush=True)
                            elif name == "Bash":
                                print(f"  → running: {str(inp.get('command',''))[:80]}", flush=True)
                            elif name == "Edit":
                                print(f"  → editing {inp.get('file_path','')}", flush=True)
                            else:
                                print(f"  → {name}", flush=True)
                elif t == "result":
                    print(f"\n  [Session complete]", flush=True)
            except Exception:
                if raw and not raw.startswith("{"):
                    print(raw, flush=True)
        proc.wait()
        return proc.returncode == 0
    except KeyboardInterrupt:
        print("\n  [AutoAgent] Stopping session... (task steps saved in current_task.md — will resume next run)")
        if proc:
            proc.terminate()
            try: proc.wait(timeout=5)
            except: proc.kill()
        raise

# ── Dashboard ──────────────────────────────────────────────────
def generate_dashboard():
    sessions_file = AGENT_DIR / "sessions.json"
    template_file = AGENT_DIR / "dashboard.template.html"
    out_file      = AGENT_DIR / "dashboard.html"
    if not sessions_file.exists() or not template_file.exists():
        return
    try:
        sessions_data = sessions_file.read_text(encoding="utf-8")
        template = template_file.read_text(encoding="utf-8")
        out_file.write_text(template.replace("__SESSIONS_DATA__", sessions_data), encoding="utf-8")
        print(f"  [AutoAgent] Dashboard updated → autoagent/dashboard.html")
    except Exception as e:
        print(f"  [AutoAgent] Dashboard update failed: {e}")

# ── Status ─────────────────────────────────────────────────────
def show_status():
    today = str(date.today())
    spent = 0.0
    if BUDGET_FILE.exists():
        try: spent = json.loads(BUDGET_FILE.read_text()).get(today, 0.0)
        except Exception: pass
    log = MEMORY_DIR / "activity_log.md"
    print(f"\n  Today's spend: ${spent:.4f} / ${cfg['daily_limit_usd']}")
    if log.exists():
        lines = log.read_text(encoding="utf-8").splitlines()
        print("  Recent activity:")
        for l in lines[-10:]: print("   ", l)

# ── Ask mode ───────────────────────────────────────────────────
def ask_mode() -> str:
    print("\n  ┌─────────────────────────────────────┐")
    print("  │         AutoAgent — Mode Select     │")
    print("  ├─────────────────────────────────────┤")
    print("  │  1  CLI  (free, recommended)        │")
    print("  │  2  API  (paid, debug-friendly)     │")
    print("  └─────────────────────────────────────┘")
    while True:
        choice = input("  Choose [1/2]: ").strip()
        if choice == "1": return "cli"
        if choice == "2": return "api"
        print("  Please enter 1 or 2.")

# ── Main loop ──────────────────────────────────────────────────
def run():
    args = sys.argv[1:]

    if "--status" in args:
        show_status(); return

    if "--test" in args:
        print("\n  [AutoAgent] DRY RUN — building prompt without calling Claude...")
        prompt = build_prompt("work")
        print(f"  Prompt length : {len(prompt)} chars (~{len(prompt)//4} tokens)")
        print(f"  Session type  : WORK")
        print(f"  Skills found  : {', '.join(p.name for p in SKILLS_DIR.glob('*.md'))}")
        print(f"  Memory files  : {', '.join(p.name for p in MEMORY_DIR.glob('*.md'))}")
        print(f"  Claude CLI    : {'FOUND' if os.path.exists(CLAUDE) else 'NOT FOUND — install: npm install -g @anthropic-ai/claude-code'}")
        print("\n  Everything looks good. Run without --test to start.\n")
        return

    # Always ask mode at startup
    cfg["mode"] = ask_mode()
    print(f"\n  [AutoAgent] Mode: {cfg['mode'].upper()}")

    tasks_limit = None
    if "--once" in args: tasks_limit = 1
    if "--tasks" in args:
        idx = args.index("--tasks")
        if idx + 1 < len(args):
            tasks_limit = int(args[idx + 1])

    # Load session counter from budget file to persist across restarts
    counter_file = AGENT_DIR / "session_counter.json"
    session_num = 1
    if counter_file.exists():
        try: session_num = json.loads(counter_file.read_text()).get("count", 1)
        except Exception: pass

    work_done = 0

    while True:
        if tasks_limit and work_done >= tasks_limit:
            print(f"\n  [AutoAgent] Done. {work_done} work sessions completed.")
            break

        if not budget_ok():
            print(f"\n  [AutoAgent] Daily budget hit. Sleeping until tomorrow...")
            time.sleep(3600); continue

        stype = get_session_type(session_num)
        success = run_session(stype, session_num)

        if stype == "work" and success:
            work_done += 1

        # Always commit any framework changes the agent made this session.
        # This keeps the autoagent repo up-to-date and reusable across projects.
        auto_commit_framework()

        generate_dashboard()


        # Save counter
        counter_file.write_text(json.dumps({"count": session_num + 1}))
        session_num += 1

        if tasks_limit and work_done >= tasks_limit:
            print(f"\n  [AutoAgent] Done. {work_done} work sessions completed.")
            break

        try:
            if tasks_limit:
                # --tasks mode: no wait, run sessions back to back
                pass
            else:
                # forever mode: 10 min between sessions
                print(f"\n  [AutoAgent] Sleeping 10min until next session...")
                time.sleep(600)
        except KeyboardInterrupt:
            print("\n  [AutoAgent] Stopped."); break

if __name__ == "__main__":
    run()
