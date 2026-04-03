#!/usr/bin/env python3
"""Red-to-Build Bridge — auto-create Build tasks from Hunter findings.

The core integration between AutoAgent (Build) and autonomous-hunter (Red).
When Hunter discovers a vulnerability, this bridge:
1. Creates a prioritized task in the Build backlog
2. Assigns the right agent based on vulnerability type
3. Includes reproduction evidence so the Build agent can fix it
4. Tracks fix status (finding_id → task_id → commit_hash)

Usage:
    from red_bridge import sync_findings, mark_verified
    new_tasks = sync_findings(ctx)     # Poll DB, create tasks
    mark_verified(finding_id, "abc123") # After Build fixes
"""
import json
import logging
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# Hunter DB path — default location, overridable
HUNTER_DB = Path.home() / ".autoagent" / "hunter.db"

# Vuln type → recommended Build agent
_AGENT_MAP = {
    "sqli": "security-auditor",
    "sql_injection": "security-auditor",
    "xss": "frontend",
    "csrf": "security-auditor",
    "ssrf": "security-auditor",
    "idor": "security-auditor",
    "auth_bypass": "security-auditor",
    "cors": "security-auditor",
    "rce": "security-auditor",
    "lfi": "security-auditor",
    "open_redirect": "frontend",
    "info_disclosure": "security-auditor",
    "rate_limiting": "reliability-engineer",
    "default": "security-auditor",
}

# Severity → task priority
_PRIORITY_MAP = {
    "critical": "critical",
    "high": "high",
    "medium": "medium",
    "low": "low",
    "info": "low",
}


def _get_hunter_db(db_path: Path = HUNTER_DB) -> Optional[sqlite3.Connection]:
    """Connect to Hunter's findings database."""
    if not db_path.exists():
        logger.warning("Hunter DB not found at %s", db_path)
        return None
    try:
        conn = sqlite3.connect(str(db_path))
        conn.row_factory = sqlite3.Row
        return conn
    except Exception as e:
        logger.error("Cannot connect to Hunter DB: %s", e)
        return None


def _get_agency_db():
    """Connect to the agency database."""
    from agency_db import get_connection
    return get_connection()


def _ensure_bridge_table():
    """Create the red_to_build_mappings table if it doesn't exist."""
    conn = _get_agency_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS red_to_build_mappings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            finding_id INTEGER NOT NULL,
            target_name TEXT,
            vuln_type TEXT,
            severity TEXT,
            task_id TEXT NOT NULL,
            project TEXT,
            created_at TEXT DEFAULT (datetime('now')),
            verified_at TEXT,
            fix_commit_hash TEXT,
            UNIQUE(finding_id)
        )
    """)
    conn.commit()


def recommend_agent(vuln_type: str) -> str:
    """Map vulnerability type to the best Build agent."""
    vt = (vuln_type or "").lower().replace(" ", "_").replace("-", "_")
    return _AGENT_MAP.get(vt, _AGENT_MAP["default"])


def severity_to_priority(severity: str) -> str:
    """Map finding severity to task priority."""
    return _PRIORITY_MAP.get((severity or "").lower(), "medium")


def _already_synced(finding_id: int) -> bool:
    """Check if this finding was already bridged to a Build task."""
    conn = _get_agency_db()
    row = conn.execute(
        "SELECT id FROM red_to_build_mappings WHERE finding_id = ?",
        (finding_id,)
    ).fetchone()
    return row is not None


def sync_findings(ctx, hunter_db_path: Path = HUNTER_DB) -> list[dict]:
    """Poll Hunter's findings DB and create Build tasks for new findings.

    Returns list of newly created tasks.
    """
    _ensure_bridge_table()
    hunter = _get_hunter_db(hunter_db_path)
    if not hunter:
        return []

    try:
        rows = hunter.execute("""
            SELECT id, title, vuln_type, severity, confidence, endpoint,
                   evidence_request, evidence_response, description,
                   target_id
            FROM findings
            WHERE false_positive = 0
              AND (report_status IS NULL OR report_status = 'draft')
            ORDER BY
                CASE severity
                    WHEN 'critical' THEN 0
                    WHEN 'high' THEN 1
                    WHEN 'medium' THEN 2
                    WHEN 'low' THEN 3
                    ELSE 4
                END,
                confidence DESC
        """).fetchall()
    except Exception as e:
        logger.error("Failed to query Hunter findings: %s", e)
        return []
    finally:
        hunter.close()

    new_tasks = []
    backlog_file = ctx.memory_dir / "backlog.md"
    backlog = backlog_file.read_text(encoding="utf-8") if backlog_file.exists() else ""

    for row in rows:
        fid = row["id"]
        if _already_synced(fid):
            continue

        agent = recommend_agent(row["vuln_type"])
        priority = severity_to_priority(row["severity"])
        task_id = f"RED-{fid}"
        title = (row["title"] or f"{row['vuln_type']} vulnerability")[:80]

        # Build the task line
        task_line = (
            f"\n### {task_id}. Fix {row['vuln_type']}: {title} "
            f"[agent: {agent}] (priority: {priority})\n"
            f"- Severity: {row['severity']} | Confidence: {row['confidence']}\n"
            f"- Endpoint: {row['endpoint'] or 'unknown'}\n"
            f"- Evidence: {(row['description'] or '')[:200]}\n"
            f"- Source: Red Team finding #{fid}\n"
        )

        # Append to backlog
        backlog += task_line

        # Record the mapping
        agency = _get_agency_db()
        agency.execute("""
            INSERT OR IGNORE INTO red_to_build_mappings
                (finding_id, target_name, vuln_type, severity, task_id, project)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (fid, "", row["vuln_type"], row["severity"], task_id, ctx.name))
        agency.commit()

        new_tasks.append({
            "task_id": task_id,
            "finding_id": fid,
            "title": title,
            "severity": row["severity"],
            "agent": agent,
        })
        logger.info("Bridged finding #%d → task %s [%s]", fid, task_id, agent)

    # Write updated backlog
    if new_tasks:
        backlog_file.write_text(backlog, encoding="utf-8")

    return new_tasks


def mark_verified(finding_id: int, commit_hash: str, hunter_db_path: Path = HUNTER_DB):
    """Mark a finding as fixed after Build resolves it."""
    now = datetime.now().isoformat()

    # Update bridge table
    agency = _get_agency_db()
    agency.execute("""
        UPDATE red_to_build_mappings
        SET verified_at = ?, fix_commit_hash = ?
        WHERE finding_id = ?
    """, (now, commit_hash, finding_id))
    agency.commit()

    # Update Hunter's findings table
    hunter = _get_hunter_db(hunter_db_path)
    if hunter:
        try:
            hunter.execute("""
                UPDATE findings
                SET report_status = 'verified'
                WHERE id = ?
            """, (finding_id,))
            hunter.commit()
        except Exception:
            pass
        finally:
            hunter.close()

    logger.info("Finding #%d verified — commit %s", finding_id, commit_hash)


def get_unverified_findings() -> list[dict]:
    """Get all Red findings that haven't been fixed by Build yet."""
    _ensure_bridge_table()
    conn = _get_agency_db()
    rows = conn.execute("""
        SELECT finding_id, target_name, vuln_type, severity, task_id, project, created_at
        FROM red_to_build_mappings
        WHERE verified_at IS NULL
        ORDER BY
            CASE severity
                WHEN 'critical' THEN 0 WHEN 'high' THEN 1
                WHEN 'medium' THEN 2 ELSE 3
            END
    """).fetchall()
    return [dict(r) for r in rows]


def get_bridge_stats() -> dict:
    """Summary stats for the Red-to-Build bridge."""
    _ensure_bridge_table()
    conn = _get_agency_db()
    total = conn.execute("SELECT COUNT(*) FROM red_to_build_mappings").fetchone()[0]
    verified = conn.execute("SELECT COUNT(*) FROM red_to_build_mappings WHERE verified_at IS NOT NULL").fetchone()[0]
    by_severity = {}
    for row in conn.execute("SELECT severity, COUNT(*) as c FROM red_to_build_mappings GROUP BY severity"):
        by_severity[row[0]] = row[1]
    return {
        "total_findings": total,
        "verified": verified,
        "pending": total - verified,
        "by_severity": by_severity,
    }
