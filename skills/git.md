# Skill: Git

## TWO SEPARATE REPOS — CRITICAL
- cultivOS source code → project repo (`/Users/SebSan/Documents/cultivOS`)
- AutoAgent itself → autoagent repo (`/Users/SebSan/Documents/autoagent`)
- `autoagent/` is in .gitignore of cultivOS — NEVER `git add autoagent/` from the project root

## PROJECT REPO (cultivOS code changes)
```bash
git -C "/Users/SebSan/Documents/cultivOS" add src/ frontend/ tests/ requirements.txt
git -C "/Users/SebSan/Documents/cultivOS" commit -m "agent: <what> — <why>"
git -C "/Users/SebSan/Documents/cultivOS" push origin main
```

## AUTOAGENT REPO (agent improvements)
```bash
git -C "/Users/SebSan/Documents/autoagent" add .
git -C "/Users/SebSan/Documents/autoagent" commit -m "meta: <what>"
git -C "/Users/SebSan/Documents/autoagent" push origin V2
```

## DECISION RULE
Before every commit ask:
- Changed src/, frontend/, tests/, images/? → cultivOS repo (`agent:` prefix)
- Changed autoagent/? → AutoAgent repo (`meta:` prefix, branch V2)
- Changed both? → TWO commits, one per repo

## COMMIT MESSAGE FORMAT — EXPANDED (arxiv 2604.07502)
The 50-character convention was written for humans; agents read commit messages as cheap, persistent context. Expand beyond a one-line summary so the NEXT session can reconstruct intent without re-reading the diff.

**Required structure** for any non-trivial commit:
```
agent: <what changed> — <why>

<1-2 sentences on the decision: what approach was picked and what was rejected>
<1 sentence on constraints or assumptions baked in>
Tests: <count before → after>, <key test names if distinctive>
```

Example (good):
```
agent: add cooperative outbreak-risk aggregate — FODECIJAL ecosystem demo

Composed compute_disease_risk_assessment per field across member farms
(considered recomputing per-cooperative but rejected — duplicates field logic).
Assumes overall_risk_level = max across farms (high > medium > low).
Tests: 3128 → 3137, incl. mixed-severity aggregation and empty-cooperative 404.
```

Example (bad — forces re-read of diff next session):
```
agent: outbreak risk endpoint
```

Why it matters: a future ghost-recovery session reading `git log --oneline -3` to cross-check activity_log can identify the task from the subject line alone; a debugging session can identify WHICH alternatives were rejected without re-running the analysis.

## BEFORE COMMITTING
1. Run tests — they must be green (non-regression gate: count_after ≥ count_before)
2. `git diff --stat` — confirm you changed what you intended
3. Never force push to main / V2
4. Never commit .env files or API keys
5. Never skip hooks (`--no-verify`) unless the user explicitly authorizes it

## COMPOUND STAGE+COMMIT — closes the orphan-adoption race window
When ADOPTING orphan files (ghost recovery, crashed-session pickup), the gap between `git add` and `git commit` is the race window where a sibling session can claim the same orphans. Collapse staging and committing into ONE tool call with `&&`:

```bash
git -C "$PROJECT" add <paths> && git -C "$PROJECT" commit -m "<msg>" && git -C "$PROJECT" push origin main
```

**Why**: Session #395 adopted the same #210 orphans as sibling #397; both staged in the same ~5s window, #397 committed first, #395's commit failed "nothing added" and was a wasted no-op. The orphan-adoption commit-order rule (isolated test → commit → full suite) was followed but the `add`/`commit` split left room for the race. A single compound call eliminates the between-tool-calls gap entirely.

**When to use**: ANY orphan adoption, any ghost recovery, any commit where a sibling session might also be targeting the same files. For solo/claimed work the split form is fine — but the compound form is never wrong.

**Do NOT** compound `git add && git commit` with a pre-commit run of the full pytest suite — that re-opens the window AND burns 5 min of context. Ordering stays: isolated test → compound add+commit+push → full suite.
