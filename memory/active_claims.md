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
9. **Future-stamped timestamp ban (extends rule 5)**: A `started` value MORE than 5 minutes in the future relative to current UTC is forbidden — same misuse class as `T00:00`. WORK sessions MUST capture wall-clock via `date -u +%Y-%m-%dT%H:%M` at claim-write time. Any META/DEEP session that encounters a future-stamped claim may PRUNE it without further evidence (the timestamp is self-evidently malformed). Hold-off rule 4 does NOT apply — a malformed timestamp is not a "young claim", it is invalid metadata. (Source: META #380 — sessions #372/#373 used `T13:00`/`T13:15` UTC while current time was 09:53 UTC, blocking 4 consecutive WORK no-op cycles.)
10. **Phantom-task-number ban**: Before claiming a task, the WORK session MUST verify the task number exists as a `### NNN.` heading in `backlog.md`. A claim against a task number not present in backlog.md is invalid and may be PRUNED on sight by any META/DEEP session, regardless of age (hold-off rule 4 waived). Sessions inventing their own task numbers bypass META's replenishment flow and create permanent stale claims that block real backlog tasks. (Source: META #380 — sessions #373 #211 and #378 #212 both claimed task numbers that META had never added; both blocked the only real autonomous tasks #207 and #210 from running.)

## Current claims


## Pruned
- 2026-04-18 SESSION #431 self-pruned: "SESSION #431 | TASK #C1-orphan" — reason: committed (ba47db5 GREEN, orphan adoption of crashed session's b86cb7b RED). Pushed. Full suite 3664 pass.
- 2026-04-17 SESSION #429 self-pruned: "SESSION #429 | TASK #241 | started 2026-04-17T16:21" — reason: committed (b9649ab ghost-backfilled from crashed #428, pushed by #429). Also replaced stale prior "SESSION #428" claim (>22h old, crashed mid-session after committing b9649ab without push/log).
- 2026-04-12 SESSION #363 pruned: "SESSION #362 | TASK #204" — reason: committed (35c8dd1, ghost commit by prior crashed session; backfilled by #363).
- 2026-04-12 SESSION #368 pruned: "SESSION #366 | TASK #208" — reason: crashed (orphan files untracked; adopted and shipped as commit 88f4fde).
- 2026-04-12 SESSION #369 pruned: prior "SESSION #369 | TASK #206 | started 2026-04-12T00:00" — reason: crashed (12h old, zero files written, no orphans). Re-claimed by this #369.
- 2026-04-12 SESSION #371 pruned: "SESSION #369 | TASK #206 | started 2026-04-12T12:30" — reason: committed (2585605 #206 field intervention effectiveness; ghost commit by crashed #369, backfilled by #371).
- 2026-04-12 META #380 pruned: "SESSION #372 | TASK #207 | T13:00" — reason: bogus future-stamped timestamp (T13:00 UTC = 3+ hours in future at prune time 09:53 UTC), zero files on disk after >60 min wall-clock window, four consecutive WORK no-ops (#375/#376/#378/#379) blocked on this entry. Rule 9 violation (no future-stamped times).
- 2026-04-12 META #380 pruned: "SESSION #373 | TASK #211 | T13:15" — reason: bogus future-stamped timestamp AND TASK #211 does not exist in backlog.md (phantom task number). Rule 9 + Rule 10 violation.
- 2026-04-12 META #380 pruned: "SESSION #377 | TASK #210 | T08:27" — reason: 86 min old at prune time (>60 min absolute threshold rule 3), zero files on disk for any of the 4 listed paths, four consecutive concurrent-wake exits documented this stale claim.
- 2026-04-12 SESSION #399 self-pruned: "SESSION #399 | TASK #219" — reason: committed (4bea0e3, 22→26 ancestral seeds batch 2, full suite 3415→3419). Pruned by owning session post-push.
- 2026-04-12 SESSION #401 pre-emptively pruned: "SESSION #401 | TASK #219 | started 2026-04-12T18:47 | files: src/cultivos/db/seeds.py, tests/test_ancestral_seeds_batch2.py (orphan adoption from crashed #399)" — reason: invalid orphan adoption attempt. #399 did NOT crash; #219 was already committed by #399 as 4bea0e3 BEFORE #401 wrote their claim. #401 should see clean git status (no orphans) and exit via concurrent-wake rule. Note preserved for #401's session entry traceability.
- 2026-04-15 SESSION #406 self-pruned: "SESSION #406 | TASK #223" — reason: committed (c59571f, orphan adoption, 10 tests). Pruned by owning session post-push.
- 2026-04-17 SESSION #430 self-pruned: "SESSION #430 | TASK #242" — reason: committed (23ecfce /calendario-campo, 10 tests). Pruned by owning session post-push.
