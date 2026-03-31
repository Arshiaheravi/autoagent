#!/usr/bin/env python3
"""Agency Database — persistent state for the entire agency.

Replaces fragile JSON/markdown files with a real SQLite database.
Stores sessions, agents, knowledge, tasks, communications, and metrics.

Location: ~/.autoagent/agency.db
"""
import json
import logging
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

logger = logging.getLogger(__name__)

_DB_PATH = Path.home() / ".autoagent" / "agency.db"
_local = threading.local()


def _get_conn() -> sqlite3.Connection:
    """Get thread-local database connection."""
    if not hasattr(_local, "conn") or _local.conn is None:
        _DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        _local.conn = sqlite3.connect(str(_DB_PATH), check_same_thread=False)
        _local.conn.row_factory = sqlite3.Row
        _local.conn.execute("PRAGMA journal_mode=WAL")
        _local.conn.execute("PRAGMA foreign_keys=ON")
        _init_schema(_local.conn)
    return _local.conn


def _init_schema(conn: sqlite3.Connection):
    """Create tables if they don't exist."""
    conn.executescript("""
        -- Projects registered in the agency
        CREATE TABLE IF NOT EXISTS projects (
            name TEXT PRIMARY KEY,
            path TEXT NOT NULL,
            created_at TEXT DEFAULT (datetime('now')),
            config TEXT DEFAULT '{}'
        );

        -- Session history across all projects
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project TEXT NOT NULL REFERENCES projects(name),
            session_num INTEGER NOT NULL,
            session_type TEXT NOT NULL,  -- work, meta, brain, deep
            agent TEXT,                  -- agent name or NULL for generic
            success INTEGER NOT NULL DEFAULT 0,
            started_at TEXT DEFAULT (datetime('now')),
            finished_at TEXT,
            tests_before INTEGER DEFAULT 0,
            tests_after INTEGER DEFAULT 0,
            files_changed TEXT DEFAULT '[]',  -- JSON array
            summary TEXT DEFAULT '',
            cost_usd REAL DEFAULT 0.0,
            quality_score INTEGER DEFAULT 0
        );

        -- Agent registry and performance
        CREATE TABLE IF NOT EXISTS agents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project TEXT NOT NULL REFERENCES projects(name),
            name TEXT NOT NULL,
            display_name TEXT,
            total_sessions INTEGER DEFAULT 0,
            successful INTEGER DEFAULT 0,
            failed INTEGER DEFAULT 0,
            avg_quality REAL DEFAULT 0.0,
            last_session_at TEXT,
            keywords TEXT DEFAULT '[]',     -- JSON array
            owned_files TEXT DEFAULT '[]',  -- JSON array
            UNIQUE(project, name)
        );

        -- Knowledge rules (replaces knowledge.md)
        CREATE TABLE IF NOT EXISTS knowledge (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project TEXT NOT NULL REFERENCES projects(name),
            rule TEXT NOT NULL,
            source TEXT DEFAULT '',          -- which session/agent created it
            created_at TEXT DEFAULT (datetime('now')),
            last_used_at TEXT,
            use_count INTEGER DEFAULT 0,
            score REAL DEFAULT 1.0,         -- relevance score for pruning
            is_universal INTEGER DEFAULT 0  -- shared across projects
        );

        -- Task backlog (replaces backlog.md)
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project TEXT NOT NULL REFERENCES projects(name),
            title TEXT NOT NULL,
            description TEXT DEFAULT '',
            agent_hint TEXT,                -- [agent: name] hint
            status TEXT DEFAULT 'pending',  -- pending, in_progress, done, blocked
            priority INTEGER DEFAULT 0,     -- higher = more important
            depends_on TEXT DEFAULT '[]',   -- JSON array of task IDs
            created_at TEXT DEFAULT (datetime('now')),
            completed_at TEXT,
            session_id INTEGER REFERENCES sessions(id)
        );

        -- Communications log (Telegram messages)
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            direction TEXT NOT NULL,        -- 'outbound' or 'inbound'
            message_type TEXT DEFAULT 'notify',  -- notify, ask, escalate, insight, reply
            project TEXT,
            agent TEXT,
            content TEXT NOT NULL,
            reply_to INTEGER REFERENCES messages(id),
            telegram_msg_id INTEGER,
            created_at TEXT DEFAULT (datetime('now'))
        );

        -- Metrics time series
        CREATE TABLE IF NOT EXISTS metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project TEXT NOT NULL REFERENCES projects(name),
            metric_name TEXT NOT NULL,      -- test_count, success_rate, etc.
            value REAL NOT NULL,
            recorded_at TEXT DEFAULT (datetime('now'))
        );

        -- Indexes for common queries
        CREATE INDEX IF NOT EXISTS idx_sessions_project ON sessions(project, started_at);
        CREATE INDEX IF NOT EXISTS idx_sessions_agent ON sessions(agent);
        CREATE INDEX IF NOT EXISTS idx_knowledge_project ON knowledge(project, score);
        CREATE INDEX IF NOT EXISTS idx_tasks_project_status ON tasks(project, status);
        CREATE INDEX IF NOT EXISTS idx_metrics_project ON metrics(project, metric_name, recorded_at);
    """)
    conn.commit()


# ══════════════════════════════════════════════════════════════════
# PROJECTS
# ══════════════════════════════════════════════════════════════════

def upsert_project(name: str, path: str, config: Optional[dict] = None):
    conn = _get_conn()
    conn.execute(
        "INSERT INTO projects (name, path, config) VALUES (?, ?, ?) "
        "ON CONFLICT(name) DO UPDATE SET path=excluded.path, config=excluded.config",
        (name, path, json.dumps(config or {}))
    )
    conn.commit()


def get_projects() -> list[dict]:
    conn = _get_conn()
    rows = conn.execute("SELECT * FROM projects ORDER BY name").fetchall()
    return [dict(r) for r in rows]


# ══════════════════════════════════════════════════════════════════
# SESSIONS
# ══════════════════════════════════════════════════════════════════

def log_session(project: str, session_num: int, session_type: str,
                agent: Optional[str] = None, success: bool = False,
                tests_before: int = 0, tests_after: int = 0,
                files_changed: Optional[list] = None, summary: str = "",
                cost_usd: float = 0.0, quality_score: int = 0) -> int:
    conn = _get_conn()
    cur = conn.execute(
        """INSERT INTO sessions (project, session_num, session_type, agent, success,
           tests_before, tests_after, files_changed, summary, cost_usd, quality_score,
           finished_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))""",
        (project, session_num, session_type, agent, int(success),
         tests_before, tests_after, json.dumps(files_changed or []),
         summary, cost_usd, quality_score)
    )
    conn.commit()
    return cur.lastrowid


def get_recent_sessions(project: Optional[str] = None, limit: int = 20) -> list[dict]:
    conn = _get_conn()
    if project:
        rows = conn.execute(
            "SELECT * FROM sessions WHERE project=? ORDER BY id DESC LIMIT ?",
            (project, limit)
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM sessions ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(r) for r in rows]


def get_session_stats(project: Optional[str] = None) -> dict:
    conn = _get_conn()
    where = "WHERE project=?" if project else ""
    params = (project,) if project else ()
    row = conn.execute(
        f"SELECT COUNT(*) as total, SUM(success) as successes, "
        f"AVG(quality_score) as avg_quality, SUM(cost_usd) as total_cost "
        f"FROM sessions {where}", params
    ).fetchone()
    return dict(row) if row else {}


# ══════════════════════════════════════════════════════════════════
# AGENTS
# ══════════════════════════════════════════════════════════════════

def upsert_agent(project: str, name: str, display_name: str = "",
                 keywords: Optional[list] = None, owned_files: Optional[list] = None):
    conn = _get_conn()
    conn.execute(
        """INSERT INTO agents (project, name, display_name, keywords, owned_files)
           VALUES (?, ?, ?, ?, ?)
           ON CONFLICT(project, name) DO UPDATE SET
           display_name=excluded.display_name, keywords=excluded.keywords,
           owned_files=excluded.owned_files""",
        (project, name, display_name or name, json.dumps(keywords or []),
         json.dumps(owned_files or []))
    )
    conn.commit()


def update_agent_stats(project: str, name: str, success: bool, quality: int = 0):
    conn = _get_conn()
    conn.execute(
        """UPDATE agents SET
           total_sessions = total_sessions + 1,
           successful = successful + ?,
           failed = failed + ?,
           last_session_at = datetime('now')
           WHERE project=? AND name=?""",
        (int(success), int(not success), project, name)
    )
    conn.commit()


def get_agents(project: str) -> list[dict]:
    conn = _get_conn()
    rows = conn.execute(
        "SELECT * FROM agents WHERE project=? ORDER BY total_sessions DESC", (project,)
    ).fetchall()
    return [dict(r) for r in rows]


def get_top_agents(limit: int = 10) -> list[dict]:
    conn = _get_conn()
    rows = conn.execute(
        """SELECT project, name, total_sessions, successful, failed,
           CASE WHEN total_sessions > 0 THEN ROUND(1.0 * successful / total_sessions, 2) ELSE 0 END as success_rate
           FROM agents WHERE total_sessions > 0
           ORDER BY success_rate DESC, total_sessions DESC LIMIT ?""",
        (limit,)
    ).fetchall()
    return [dict(r) for r in rows]


# ══════════════════════════════════════════════════════════════════
# KNOWLEDGE
# ══════════════════════════════════════════════════════════════════

def add_knowledge(project: str, rule: str, source: str = "",
                  is_universal: bool = False) -> int:
    conn = _get_conn()
    # Check for duplicate
    existing = conn.execute(
        "SELECT id FROM knowledge WHERE project=? AND rule=?", (project, rule)
    ).fetchone()
    if existing:
        conn.execute("UPDATE knowledge SET use_count=use_count+1, last_used_at=datetime('now') WHERE id=?",
                     (existing["id"],))
        conn.commit()
        return existing["id"]
    cur = conn.execute(
        "INSERT INTO knowledge (project, rule, source, is_universal) VALUES (?, ?, ?, ?)",
        (project, rule, source, int(is_universal))
    )
    conn.commit()
    return cur.lastrowid


def get_knowledge(project: str, limit: int = 50, min_score: float = 0.0) -> list[dict]:
    conn = _get_conn()
    rows = conn.execute(
        "SELECT * FROM knowledge WHERE project=? AND score>=? ORDER BY score DESC, use_count DESC LIMIT ?",
        (project, min_score, limit)
    ).fetchall()
    return [dict(r) for r in rows]


def prune_knowledge(project: str, keep_top: int = 50) -> int:
    """Intelligently prune low-value knowledge rules."""
    conn = _get_conn()
    # Calculate score based on recency, frequency, and universality
    conn.execute("""
        UPDATE knowledge SET score =
            (CASE WHEN is_universal THEN 2.0 ELSE 1.0 END) *
            (0.5 + 0.5 * MIN(use_count, 10) / 10.0) *
            (CASE WHEN last_used_at IS NOT NULL
                  THEN MAX(0.1, 1.0 - (julianday('now') - julianday(last_used_at)) / 30.0)
                  ELSE 0.3 END)
        WHERE project=?
    """, (project,))

    # Delete lowest-scored rules beyond the keep limit
    deleted = conn.execute("""
        DELETE FROM knowledge WHERE project=? AND id NOT IN (
            SELECT id FROM knowledge WHERE project=? ORDER BY score DESC LIMIT ?
        )
    """, (project, project, keep_top)).rowcount
    conn.commit()
    return deleted


# ══════════════════════════════════════════════════════════════════
# TASKS
# ══════════════════════════════════════════════════════════════════

def add_task(project: str, title: str, description: str = "",
             agent_hint: str = "", priority: int = 0) -> int:
    conn = _get_conn()
    cur = conn.execute(
        "INSERT INTO tasks (project, title, description, agent_hint, priority) VALUES (?, ?, ?, ?, ?)",
        (project, title, description, agent_hint, priority)
    )
    conn.commit()
    return cur.lastrowid


def get_tasks(project: str, status: str = "pending") -> list[dict]:
    conn = _get_conn()
    rows = conn.execute(
        "SELECT * FROM tasks WHERE project=? AND status=? ORDER BY priority DESC, id",
        (project, status)
    ).fetchall()
    return [dict(r) for r in rows]


def update_task(task_id: int, status: str, session_id: Optional[int] = None):
    conn = _get_conn()
    if status == "done":
        conn.execute("UPDATE tasks SET status=?, completed_at=datetime('now'), session_id=? WHERE id=?",
                     (status, session_id, task_id))
    else:
        conn.execute("UPDATE tasks SET status=? WHERE id=?", (status, task_id))
    conn.commit()


# ══════════════════════════════════════════════════════════════════
# MESSAGES
# ══════════════════════════════════════════════════════════════════

def log_message(direction: str, content: str, message_type: str = "notify",
                project: str = "", agent: str = "", reply_to: Optional[int] = None) -> int:
    conn = _get_conn()
    cur = conn.execute(
        """INSERT INTO messages (direction, content, message_type, project, agent, reply_to)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (direction, content, message_type, project, agent, reply_to)
    )
    conn.commit()
    return cur.lastrowid


def get_messages(limit: int = 50, project: Optional[str] = None) -> list[dict]:
    conn = _get_conn()
    if project:
        rows = conn.execute(
            "SELECT * FROM messages WHERE project=? ORDER BY id DESC LIMIT ?", (project, limit)
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM messages ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(r) for r in rows]


# ══════════════════════════════════════════════════════════════════
# METRICS
# ══════════════════════════════════════════════════════════════════

def record_metric(project: str, metric_name: str, value: float):
    conn = _get_conn()
    conn.execute(
        "INSERT INTO metrics (project, metric_name, value) VALUES (?, ?, ?)",
        (project, metric_name, value)
    )
    conn.commit()


def get_metrics(project: str, metric_name: str, limit: int = 30) -> list[dict]:
    conn = _get_conn()
    rows = conn.execute(
        "SELECT * FROM metrics WHERE project=? AND metric_name=? ORDER BY recorded_at DESC LIMIT ?",
        (project, metric_name, limit)
    ).fetchall()
    return [dict(r) for r in rows]


# ══════════════════════════════════════════════════════════════════
# AGENCY-WIDE QUERIES
# ══════════════════════════════════════════════════════════════════

def agency_summary() -> dict:
    """Get a high-level summary of the entire agency."""
    conn = _get_conn()
    projects = conn.execute("SELECT COUNT(*) as c FROM projects").fetchone()["c"]
    sessions = conn.execute("SELECT COUNT(*) as c FROM sessions").fetchone()["c"]
    agents = conn.execute("SELECT COUNT(*) as c FROM agents").fetchone()["c"]
    knowledge = conn.execute("SELECT COUNT(*) as c FROM knowledge").fetchone()["c"]
    tasks_pending = conn.execute("SELECT COUNT(*) as c FROM tasks WHERE status='pending'").fetchone()["c"]
    tasks_done = conn.execute("SELECT COUNT(*) as c FROM tasks WHERE status='done'").fetchone()["c"]
    messages = conn.execute("SELECT COUNT(*) as c FROM messages").fetchone()["c"]

    success_rate = 0
    row = conn.execute("SELECT AVG(success) as sr FROM sessions").fetchone()
    if row and row["sr"] is not None:
        success_rate = round(row["sr"] * 100)

    return {
        "projects": projects,
        "total_sessions": sessions,
        "agents": agents,
        "knowledge_rules": knowledge,
        "tasks_pending": tasks_pending,
        "tasks_done": tasks_done,
        "messages": messages,
        "success_rate_pct": success_rate,
    }


# ══════════════════════════════════════════════════════════════════
# MIGRATION — Import existing file-based data
# ══════════════════════════════════════════════════════════════════

def migrate_from_files():
    """Import existing sessions.json and knowledge.md into the database."""
    from registry import list_projects, get

    for p in list_projects():
        try:
            ctx = get(p["name"])
            upsert_project(p["name"], str(ctx.project_root))

            # Import sessions.json
            if ctx.sessions_file.exists():
                try:
                    sessions = json.loads(ctx.sessions_file.read_text(encoding="utf-8"))
                    for s in sessions:
                        snum = s.get("session", 0)
                        stype = s.get("type", "work")
                        success = s.get("success", False)
                        agent = s.get("agent")
                        q = s.get("quality", {})
                        tests = q.get("tests_after", 0) if isinstance(q, dict) else 0
                        if not isinstance(tests, (int, float)):
                            tests = 0
                        log_session(p["name"], snum, stype, agent=agent,
                                    success=bool(success), tests_after=int(tests))
                    logger.info("Migrated %d sessions for %s", len(sessions), p["name"])
                except Exception as e:
                    logger.warning("Failed to migrate sessions for %s: %s", p["name"], e)

            # Import knowledge.md
            kf = ctx.memory_dir / "knowledge.md"
            if kf.exists():
                try:
                    count = 0
                    for line in kf.read_text(encoding="utf-8").splitlines():
                        stripped = line.strip()
                        if stripped.startswith("RULE:") or stripped.startswith("SKILL:"):
                            add_knowledge(p["name"], stripped)
                            count += 1
                    logger.info("Migrated %d knowledge rules for %s", count, p["name"])
                except Exception as e:
                    logger.warning("Failed to migrate knowledge for %s: %s", p["name"], e)

            # Import agents
            if ctx.agents_dir.exists():
                for f in ctx.agents_dir.glob("*.md"):
                    if f.name.startswith("."):
                        continue
                    upsert_agent(p["name"], f.stem)
                logger.info("Migrated agents for %s", p["name"])

        except Exception as e:
            logger.warning("Migration failed for %s: %s", p["name"], e)

    logger.info("Migration complete. DB: %s", _DB_PATH)


# ══════════════════════════════════════════════════════════════════
# CLI
# ══════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import sys
    logging.basicConfig(level=logging.INFO)

    args = sys.argv[1:]
    if not args or args[0] == "help":
        print("""
  Agency Database

  Usage:
    python3 engine/agency_db.py migrate    Import file-based data into DB
    python3 engine/agency_db.py summary    Show agency summary
    python3 engine/agency_db.py sessions   Show recent sessions
    python3 engine/agency_db.py agents     Show top agents
    python3 engine/agency_db.py prune      Prune low-value knowledge
""")
        sys.exit(0)

    cmd = args[0]

    if cmd == "migrate":
        migrate_from_files()
        s = agency_summary()
        print(json.dumps(s, indent=2))

    elif cmd == "summary":
        s = agency_summary()
        print(json.dumps(s, indent=2))

    elif cmd == "sessions":
        project = args[1] if len(args) > 1 else None
        for s in get_recent_sessions(project, limit=10):
            icon = "OK" if s["success"] else "FAIL"
            print(f"  #{s['session_num']} [{icon}] {s['project']} ({s['session_type']}) {s['agent'] or 'generic'}")

    elif cmd == "agents":
        for a in get_top_agents():
            print(f"  {a['project']}/{a['name']}: {a['total_sessions']} sessions, {a['success_rate']*100:.0f}% success")

    elif cmd == "prune":
        for p in get_projects():
            deleted = prune_knowledge(p["name"])
            print(f"  {p['name']}: pruned {deleted} low-value rules")
