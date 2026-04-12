# Active Claims

One line per running session. Append when you pick a task, remove after commit+push.

Format:
`SESSION #N | TASK #M | started HH:MM | files: path/a.py, path/b.py | hot: [optional hot-file]`

Rules:
- Read this file BEFORE picking a backlog task.
- If another session claims your target task_id OR your planned backlog keyword OR any file listed as `hot:` — pivot to a disjoint task.
- Stale claims (>45 min old, no matching commit) can be pruned by any META session.

Stale-claim pruning protocol (DEEP/META sessions):
1. For each claim line, run `git -C <project> log --since="60 minutes ago" --all --pretty=format:"%s"` and grep for the claim's task number.
2. If a matching commit exists → the claim session committed but forgot to clear. PRUNE the line.
3. If no matching commit AND `started HH:MM` is >60 min old → the session crashed. PRUNE the line AND run the orphan intelligence sweep on the files listed (they may be untracked and adoptable by the next WORK session).
4. Never prune claims started <45 min ago without evidence of crash — the session may still be running.
5. Log every prune to activity_log under the META entry: `PRUNED: SESSION #N claim (reason: committed|crashed|stale)`.

## Current claims

SESSION #345 | TASK #197 | started 23:40 | files: src/cultivos/api/alert_escalations.py, src/cultivos/services/intelligence/alert_escalations.py, src/cultivos/models/alert_escalations.py, tests/test_alert_escalations.py
