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
4. **Minimum hold-off (15 minutes, MANDATORY)**: Never prune a claim whose `started` timestamp is <15 min old, regardless of other signals. A session in its read/plan phase legitimately has zero files written for the first 10-15 minutes. "Zero files written" is NOT independent crash evidence during this window — it is the expected state. Only after the 15-min hold-off expires does the absence of file activity become a prune-eligible signal (combined with the >60-min absolute age check in rule 3). (Source: session #370 incident 2026-04-12 — a sibling pruned a <2-min-old claim using "zero files written, no orphans" as crash evidence; the claimer was still in the plan phase and got clobbered mid-session.)
5. **Suspicious-timestamp rule (T00:00 and placeholder times)**: A `started` value of `T00:00` (midnight literal) is forbidden at claim-write time — sessions MUST capture the actual wall-clock time via `date -u +%Y-%m-%dT%H:%M`. When pruning, if you encounter a legacy `T00:00` claim: do NOT interpret it as "12 hours ago" or any other fixed offset. Instead, `ls -lt` the listed files AND check the file mtime of `active_claims.md` itself — if active_claims.md was last modified within the last 15 min, the `T00:00` claim is almost certainly a fresh claim whose author used a placeholder. Do NOT prune it under the hold-off rule. (Source: session #370 incident — `T00:00` was misread as "12h old" by a racing sibling who then pruned a still-running session.)
6. If the timestamp is bare `HH:MM` without a date prefix (legacy format), treat it as >60 min old ONLY when absolutely certain it isn't from the current or previous hour — prefer a file-mtime check over guessing. When in doubt, do NOT prune.
7. **Prune-decision hierarchy**: When signals conflict (e.g. T00:00 + no files + recent active_claims.md mtime), the safer action is ALWAYS "do not prune". A missed prune costs zero — the stale claim sits until the next META pass. A wrong prune costs an entire concurrent session. Asymmetric downside → bias toward preservation.
8. Log every prune to activity_log under the META entry: `PRUNED: SESSION #N claim (reason: committed|crashed|stale)` and include the evidence that met rules 1-7 (git commit hash, file mtimes, or explicit age).

## Current claims

## Pruned
- 2026-04-12 SESSION #363 pruned: "SESSION #362 | TASK #204" — reason: committed (35c8dd1, ghost commit by prior crashed session; backfilled by #363).
- 2026-04-12 SESSION #368 pruned: "SESSION #366 | TASK #208" — reason: crashed (orphan files untracked; adopted and shipped as commit 88f4fde).
- 2026-04-12 SESSION #369 pruned: prior "SESSION #369 | TASK #206 | started 2026-04-12T00:00" — reason: crashed (12h old, zero files written, no orphans). Re-claimed by this #369.
- 2026-04-12 SESSION #371 pruned: "SESSION #369 | TASK #206 | started 2026-04-12T12:30" — reason: committed (2585605 #206 field intervention effectiveness; ghost commit by crashed #369, backfilled by #371).

SESSION #372 | TASK #207 | started 2026-04-12T13:00 | files: src/cultivos/api/tek_adoption.py, src/cultivos/services/intelligence/tek_adoption.py, src/cultivos/models/tek_adoption.py, tests/test_tek_adoption.py, src/cultivos/db/models.py, src/cultivos/api/__init__.py
SESSION #373 | TASK #211 | started 2026-04-12T13:15 | files: src/cultivos/api/coop_treatment_roi.py, src/cultivos/services/intelligence/coop_treatment_roi.py, src/cultivos/models/coop_treatment_roi.py, tests/test_coop_treatment_roi.py, src/cultivos/api/__init__.py
