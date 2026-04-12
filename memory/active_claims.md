# Active Claims

One line per running session. Append when you pick a task, remove after commit+push.

Format:
`SESSION #N | TASK #M | started YYYY-MM-DDTHH:MM | files: path/a.py, path/b.py | hot: [optional hot-file]`

Use ISO8601 with the date prefix — bare `HH:MM` is ambiguous across midnight and caused a premature prune of a still-running session (session #348 ↔ META #349 incident, 2026-04-12).

Rules:
- Read this file BEFORE picking a backlog task.
- If another session claims your target task_id OR your planned backlog keyword OR any file listed as `hot:` — pivot to a disjoint task.
- Stale claims (>60 min old AND no working-tree activity) can be pruned by any META session. See protocol below.

Stale-claim pruning protocol (DEEP/META sessions):
1. For each claim line, run `git -C <project> log --since="60 minutes ago" --all --pretty=format:"%s"` and grep for the claim's task number.
2. If a matching commit exists → the claim session committed but forgot to clear. PRUNE the line.
3. If no matching commit AND `started YYYY-MM-DDTHH:MM` is >60 min old in absolute terms AND none of the files listed in the claim show a mtime within the last 20 minutes (`ls -lt` the file paths) → the session crashed. PRUNE the line AND run the orphan intelligence sweep on the files listed (they may be untracked and adoptable by the next WORK session).
4. Never prune claims started <60 min ago without evidence of crash — the session may still be running.
5. If the timestamp is bare `HH:MM` without a date prefix (legacy format), treat it as >60 min old ONLY when absolutely certain it isn't from the current or previous hour — prefer a file-mtime check over guessing. When in doubt, do NOT prune.
6. Log every prune to activity_log under the META entry: `PRUNED: SESSION #N claim (reason: committed|crashed|stale)`.

## Current claims

## Pruned
- 2026-04-12 SESSION #363 pruned: "SESSION #362 | TASK #204" — reason: committed (35c8dd1, ghost commit by prior crashed session; backfilled by #363).
- 2026-04-12 SESSION #368 pruned: "SESSION #366 | TASK #208" — reason: crashed (orphan files untracked; adopted and shipped as commit 88f4fde).
- 2026-04-12 SESSION #369 pruned: prior "SESSION #369 | TASK #206 | started 2026-04-12T00:00" — reason: crashed (12h old, zero files written, no orphans). Re-claimed by this #369.
- 2026-04-12 SESSION #371 pruned: "SESSION #369 | TASK #206 | started 2026-04-12T12:30" — reason: committed (2585605 #206 field intervention effectiveness; ghost commit by crashed #369, backfilled by #371).
