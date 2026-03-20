#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AutoAgent — Fully Autonomous, Self-Improving Project Agent

Usage:
    py -X utf8 autoagent/launcher.py              # run forever
    py -X utf8 autoagent/launcher.py --tasks 5    # run 5 work sessions then stop
    py -X utf8 autoagent/launcher.py --once       # run 1 session then stop
    py -X utf8 autoagent/launcher.py --continue   # resume interrupted session
    py -X utf8 autoagent/launcher.py --status     # show today's spend
"""
import io, json, os, subprocess, sys, time, webbrowser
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
PROMPT_FILE        = AGENT_DIR / "PROMPT.md"
SKILLS_DIR         = AGENT_DIR / "skills"
MEMORY_DIR         = AGENT_DIR / "memory"
META_DIR           = AGENT_DIR / "meta"
BUDGET_FILE        = AGENT_DIR / "daily_budget.json"
CB_FILE            = AGENT_DIR / "meta" / "circuit_breaker.json"
SESSION_ID_FILE    = AGENT_DIR / "meta" / "session_id.json"
LAST_STATUS_FILE   = MEMORY_DIR / "last_session_status.json"
SKILLS_DIR.mkdir(exist_ok=True)
MEMORY_DIR.mkdir(exist_ok=True)
META_DIR.mkdir(exist_ok=True)

# ── Config ─────────────────────────────────────────────────────
def load_config() -> dict:
    defaults = {
        "mode": "cli",
        "daily_limit_usd": 15.0,
        "interval_hours": 2,
        "session_max_turns": 50,
        "model": "claude-opus-4-6",
        "circuit_breaker": {
            "stagnant_limit": 3,
            "half_open_pause_min": 30,
            "open_pause_min": 120
        },
        "git": {
            "project":   {"token": "", "repo_url": "", "branch": "main", "commit_prefix": "agent"},
            "autoagent": {"token": "", "repo_url": "", "branch": "main", "commit_prefix": "meta"}
        }
    }
    cfg_file = AGENT_DIR / "config.json"
    if cfg_file.exists():
        try:
            saved = json.loads(cfg_file.read_text(encoding="utf-8"))
            if "git" in saved:
                git = saved.pop("git")
                if "project" in git:   defaults["git"]["project"].update(git["project"])
                if "autoagent" in git: defaults["git"]["autoagent"].update(git["autoagent"])
            if "circuit_breaker" in saved:
                defaults["circuit_breaker"].update(saved.pop("circuit_breaker"))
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
_FRAMEWORK_FILES = [
    "run.py", "launcher.py", "PROMPT.md", "README.md",
    "NORTH_STAR.md", "PROJECT.md", "BACKLOG.md", "KEYS_NEEDED.md",
    "config.json", "dashboard.template.html", ".gitignore",
    "skills/", "meta/PROMPT.md", "meta/BRAIN_PROMPT.md",
    "meta/MISSION.md", "brain/techniques.md",
]

def auto_commit_framework():
    """Commit any changes to framework files after a session."""
    try:
        def _git(*args):
            return subprocess.run(
                ["git", "-C", str(AGENT_DIR)] + list(args),
                capture_output=True, text=True, encoding="utf-8", errors="replace"
            )

        for f in _FRAMEWORK_FILES:
            _git("add", f)

        staged = _git("diff", "--cached", "--name-only").stdout.strip()
        if not staged:
            return

        msg = f"meta: auto-commit framework changes — {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        result = _git("commit", "-m", msg)
        if result.returncode != 0:
            return

        print(f"  [AutoAgent] Framework committed: {', '.join(staged.splitlines()[:4])}")

        git_cfg = cfg.get("git", {}).get("autoagent", {})
        token    = git_cfg.get("token", "").strip()
        repo_url = git_cfg.get("repo_url", "").strip()
        if token and repo_url:
            auth_url = repo_url.replace("https://", f"https://{token}@")
            _git("push", auth_url)
        else:
            _git("push")

        print(f"  [AutoAgent] Framework pushed to autoagent repo.")
    except Exception as e:
        print(f"  [AutoAgent] auto_commit_framework: {e}")

# ── Circuit Breaker ─────────────────────────────────────────────
# States: CLOSED (normal) → HALF_OPEN (suspicious) → OPEN (paused)
# Stagnant = session produced no git diff (no real progress).
# After stagnant_limit consecutive stagnant sessions → OPEN.
# After open_pause_min of rest → HALF_OPEN (try one session).
# If that session has progress → CLOSED. If not → OPEN again.

def _cb_load() -> dict:
    if CB_FILE.exists():
        try: return json.loads(CB_FILE.read_text(encoding="utf-8"))
        except Exception: pass
    return {"state": "CLOSED", "stagnant_streak": 0, "open_since": None}

def _cb_save(data: dict):
    CB_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")

def _cb_check() -> tuple[bool, str]:
    """Returns (should_run, reason). If False, caller should sleep."""
    data = _cb_load()
    state = data.get("state", "CLOSED")
    cb_cfg = cfg.get("circuit_breaker", {})

    if state == "CLOSED":
        return True, "CLOSED"

    if state == "HALF_OPEN":
        return True, "HALF_OPEN — probe session"

    if state == "OPEN":
        pause_min = cb_cfg.get("open_pause_min", 120)
        open_since = data.get("open_since")
        if open_since:
            elapsed = (datetime.now() - datetime.fromisoformat(open_since)).total_seconds() / 60
            if elapsed >= pause_min:
                data["state"] = "HALF_OPEN"
                _cb_save(data)
                return True, f"HALF_OPEN — rested {int(elapsed)}min"
        return False, f"OPEN — paused (stagnant loop detected)"

    return True, "CLOSED"

def _cb_record(made_progress: bool):
    """Update circuit breaker state based on whether the session made progress."""
    data = _cb_load()
    cb_cfg = cfg.get("circuit_breaker", {})
    limit = cb_cfg.get("stagnant_limit", 3)
    state = data.get("state", "CLOSED")

    if made_progress:
        data["state"] = "CLOSED"
        data["stagnant_streak"] = 0
        data["open_since"] = None
    else:
        streak = data.get("stagnant_streak", 0) + 1
        data["stagnant_streak"] = streak
        if state == "HALF_OPEN":
            # Probe failed — reopen
            data["state"] = "OPEN"
            data["open_since"] = datetime.now().isoformat()
            print(f"  [CB] HALF_OPEN probe had no progress → OPEN again")
        elif streak >= limit:
            data["state"] = "OPEN"
            data["open_since"] = datetime.now().isoformat()
            print(f"  [CB] {streak} stagnant sessions → OPEN (circuit tripped)")
        else:
            print(f"  [CB] No progress — stagnant streak: {streak}/{limit}")

    _cb_save(data)

# ── Session continuity ─────────────────────────────────────────
def _load_session_id() -> str | None:
    if SESSION_ID_FILE.exists():
        try: return json.loads(SESSION_ID_FILE.read_text()).get("id")
        except Exception: pass
    return None

def _save_session_id(sid: str):
    SESSION_ID_FILE.write_text(json.dumps({"id": sid, "ts": datetime.now().isoformat()}), encoding="utf-8")

def _clear_session_id():
    if SESSION_ID_FILE.exists():
        SESSION_ID_FILE.unlink()

# ── Progress detection ─────────────────────────────────────────
def _detect_progress() -> bool:
    """Return True if the project repo has any changes since last commit."""
    try:
        result = subprocess.run(
            ["git", "-C", str(ROOT), "diff", "--name-only", "HEAD"],
            capture_output=True, text=True, encoding="utf-8"
        )
        if result.stdout.strip():
            return True
        # Also check staged changes
        result2 = subprocess.run(
            ["git", "-C", str(ROOT), "diff", "--cached", "--name-only"],
            capture_output=True, text=True, encoding="utf-8"
        )
        return bool(result2.stdout.strip())
    except Exception:
        return True  # Assume progress if we can't detect

# ── EXIT_SIGNAL parsing ────────────────────────────────────────
def _read_exit_signal() -> bool:
    """Return True if Claude explicitly set EXIT_SIGNAL: true in last_session_status.json."""
    if not LAST_STATUS_FILE.exists():
        return True  # Default: allow exit (legacy sessions without this file)
    try:
        data = json.loads(LAST_STATUS_FILE.read_text(encoding="utf-8"))
        return data.get("EXIT_SIGNAL", True)
    except Exception:
        return True

# ── Rate-limit exponential backoff ────────────────────────────
_BACKOFF_STEPS = [5 * 60, 10 * 60, 15 * 60]  # 5min, 10min, 15min

# Billing errors are non-retryable (different from rate limits even if both return 429)
_BILLING_ERROR_PATTERNS = [
    "insufficient balance", "no credits", "credits exhausted",
    "subscription expired", "payment required", "please recharge",
    "no resource package", "billing",
]

def _is_billing_error(text: str) -> bool:
    lower = text.lower()
    return any(p in lower for p in _BILLING_ERROR_PATTERNS)

def _backoff_sleep(attempt: int):
    secs = _BACKOFF_STEPS[min(attempt, len(_BACKOFF_STEPS) - 1)]
    print(f"  [AutoAgent] Rate limit — sleeping {secs//60}min (attempt {attempt+1})...")
    time.sleep(secs)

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

# ── Current task peek ──────────────────────────────────────────
def _read_remaining_steps() -> str:
    """Extract remaining step count from current_task.md for context injection."""
    f = MEMORY_DIR / "current_task.md"
    if not f.exists(): return ""
    try:
        content = f.read_text(encoding="utf-8")
        unchecked = content.count("- [ ]")
        checked   = content.count("- [x]")
        if unchecked == 0 and checked == 0: return ""
        return f"Current task: {checked} steps done, {unchecked} remaining."
    except Exception:
        return ""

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
def run_session(session_type: str, session_num: int, resume: bool = False) -> bool:
    if not os.path.exists(CLAUDE):
        print("  [AutoAgent] Claude CLI not found at:", CLAUDE); return False

    cb_data = _cb_load()
    cb_state = cb_data.get("state", "CLOSED")
    stagnant = cb_data.get("stagnant_streak", 0)
    task_ctx = _read_remaining_steps()

    print(f"\n  [AutoAgent] Session #{session_num} — {session_type.upper()} — {datetime.now().strftime('%H:%M')} | CB:{cb_state} streak:{stagnant}")

    (AGENT_DIR / "memory" / "project_root.md").write_text(str(ROOT), encoding="utf-8")

    # Boot prompt with context injection (session #, CB state, remaining steps)
    resume_note = " RESUME: You are continuing an interrupted session — read current_task.md, check what is already done, continue from first unchecked step." if resume else ""
    cb_note = f" CIRCUIT_BREAKER_STATE={cb_state} STAGNANT_STREAK={stagnant}." if cb_state != "CLOSED" else ""

    boot_prompt = (
        f"PROJECT_ROOT={ROOT}\n\n"
        f"Whenever you see {{PROJECT_ROOT}} in any file you read, replace it with: {ROOT}\n\n"
        f"SESSION_NUMBER={session_num} SESSION_TYPE={session_type.upper()}.{cb_note}\n"
        + (f"{task_ctx}\n" if task_ctx else "")
        + f"\nRead autoagent/PROMPT.md for your instructions. "
        f"Read autoagent/PROJECT.md for project-specific context and codebase rules. "
        f"Read autoagent/memory/activity_log.md, autoagent/memory/backlog.md, "
        f"autoagent/memory/knowledge.md, autoagent/memory/current_task.md for context. "
        f"Available skills: {', '.join(p.name for p in SKILLS_DIR.glob('*.md'))}. "
        f"Session type: {session_type.upper()}. "
        + ("Read autoagent/meta/PROMPT.md for this session's instructions." if session_type == "meta" else "")
        + ("Read autoagent/meta/BRAIN_PROMPT.md for this session's instructions." if session_type in ("brain", "deep") else "")
        + resume_note
        + " Follow the instructions exactly."
        + " At the end of your session, write autoagent/memory/last_session_status.json with keys: STATUS, EXIT_SIGNAL (true/false), TASKS_COMPLETED, FILES_MODIFIED, TESTS_STATUS, NEXT_ACTION."
        + " Set EXIT_SIGNAL=true only when the session goal is fully achieved and committed."
    )

    # Build --continue args if resuming
    extra_args = []
    if resume:
        sid = _load_session_id()
        if sid:
            extra_args = ["--continue", sid]
            print(f"  [AutoAgent] Resuming session ID: {sid}")

    proc = None
    try:
        args = [CLAUDE, "-p", boot_prompt,
                "--output-format", "stream-json",
                "--verbose",
                "--dangerously-skip-permissions",
                "--max-turns", str(cfg.get("session_max_turns", 50))]
        args += extra_args

        proc = subprocess.Popen(
            args,
            cwd=str(ROOT),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True, encoding="utf-8", errors="replace"
        )
        import json as _json
        session_id_captured = None
        for raw in proc.stdout:
            raw = raw.strip()
            if not raw: continue
            try:
                ev = _json.loads(raw)
                t = ev.get("type", "")

                # Capture session ID for continuity
                if t == "system" and "session_id" in ev:
                    session_id_captured = ev["session_id"]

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

        if session_id_captured:
            _save_session_id(session_id_captured)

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
    cb_data = _cb_load()
    log = MEMORY_DIR / "activity_log.md"
    print(f"\n  Today's spend : ${spent:.4f} / ${cfg['daily_limit_usd']}")
    print(f"  Circuit breaker: {cb_data.get('state','CLOSED')} (streak: {cb_data.get('stagnant_streak',0)})")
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
        cb = _cb_load()
        print(f"  Circuit breaker: {cb.get('state','CLOSED')} (streak {cb.get('stagnant_streak',0)})")
        print("\n  Everything looks good. Run without --test to start.\n")
        return

    # --continue flag: resume interrupted session
    do_resume = "--continue" in args

    # Always ask mode at startup
    cfg["mode"] = ask_mode()
    print(f"\n  [AutoAgent] Mode: {cfg['mode'].upper()}")

    tasks_limit = None
    if "--once" in args: tasks_limit = 1
    if "--tasks" in args:
        idx = args.index("--tasks")
        if idx + 1 < len(args):
            tasks_limit = int(args[idx + 1])

    counter_file = AGENT_DIR / "session_counter.json"
    session_num = 1
    if counter_file.exists():
        try: session_num = json.loads(counter_file.read_text()).get("count", 1)
        except Exception: pass

    work_done = 0
    rate_limit_attempts = 0

    while True:
        if tasks_limit and work_done >= tasks_limit:
            print(f"\n  [AutoAgent] Done. {work_done} work sessions completed.")
            break

        if not budget_ok():
            print(f"\n  [AutoAgent] Daily budget hit. Sleeping until tomorrow...")
            time.sleep(3600); continue

        # Circuit breaker check
        should_run, cb_reason = _cb_check()
        if not should_run:
            cb_cfg = cfg.get("circuit_breaker", {})
            pause_min = cb_cfg.get("open_pause_min", 120)
            print(f"\n  [CB] {cb_reason} — pausing {pause_min}min")
            time.sleep(pause_min * 60)
            continue

        stype = get_session_type(session_num)
        success = run_session(stype, session_num, resume=do_resume)
        do_resume = False  # Only resume on first session

        if not success:
            # Check stderr/stdout for billing error (non-retryable) vs rate limit (retryable)
            # Read last_session_status.json for clues if Claude wrote it
            last_status_text = ""
            if LAST_STATUS_FILE.exists():
                try: last_status_text = LAST_STATUS_FILE.read_text(encoding="utf-8")
                except Exception: pass

            if _is_billing_error(last_status_text):
                print("\n  [AutoAgent] BILLING ERROR detected — not retryable. Check your Anthropic account balance.")
                print("  Stopping until manually restarted.")
                break

            if rate_limit_attempts < len(_BACKOFF_STEPS):
                _backoff_sleep(rate_limit_attempts)
                rate_limit_attempts += 1
                continue
            else:
                rate_limit_attempts = 0  # Reset after exhausting backoff

        rate_limit_attempts = 0  # Reset on success

        if stype == "work" and success:
            work_done += 1

        # Progress detection — update circuit breaker
        made_progress = _detect_progress()
        # Also check EXIT_SIGNAL from Claude's written status
        exit_signal = _read_exit_signal()
        if exit_signal and not made_progress:
            # Claude says done but no git diff — count as stagnant
            _cb_record(False)
        elif made_progress:
            _cb_record(True)
        else:
            _cb_record(False)

        if made_progress:
            _clear_session_id()  # New session next time

        # Always commit any framework changes the agent made this session.
        auto_commit_framework()

        generate_dashboard()
        webbrowser.open(str(AGENT_DIR / "dashboard.html"))

        counter_file.write_text(json.dumps({"count": session_num + 1}))
        session_num += 1

        if tasks_limit and work_done >= tasks_limit:
            print(f"\n  [AutoAgent] Done. {work_done} work sessions completed.")
            break

        try:
            if tasks_limit:
                pass  # --tasks mode: no wait
            else:
                print(f"\n  [AutoAgent] Sleeping 10min until next session...")
                time.sleep(600)
        except KeyboardInterrupt:
            print("\n  [AutoAgent] Stopped."); break

if __name__ == "__main__":
    run()
