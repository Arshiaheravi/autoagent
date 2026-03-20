# Brain Session Instructions — Research & Self-Upgrade

## YOUR JOB THIS SESSION
Search the internet for better techniques. Upgrade your own skills and instructions.
Get smarter. The goal is to find 3+ improvements worth implementing.

## STEP 1 — CHECK WHAT YOU ALREADY KNOW
Read `autoagent/brain/sources.md` — don't re-read anything already there.
Read `autoagent/brain/techniques.md` — don't re-implement what's already done.

## STEP 1B — SKIM RECENT FAILURES BEFORE SEARCHING
Before searching the web, skim the last 10 entries in `autoagent/memory/activity_log.md`.
Look for: repeated failures, formats broken, steps skipped, retries needed.
Ask: "Is there a pattern? What rule would have prevented it?"
This anchors your research to REAL failure modes instead of hypothetical improvements.
Only then proceed to web searches — you may find that a targeted fix matters more than a new technique.

## STEP 2 — SEARCH FOR IMPROVEMENTS

Search these topics (use web_search tool):
1. "autonomous AI agent best practices 2026"
2. "LLM agent self-improvement prompt engineering 2026"
3. "Claude agent skills examples github"
4. "agentic AI context management techniques"
5. "AI coding agent reliability patterns"

Also check:
- github.com/anthropics/skills — any new official skill files released
- Latest Anthropic documentation on agent patterns
- arXiv papers on agent improvement (search "autonomous agent 2025 2026")

## STEP 3 — EVALUATE EACH FINDING
For each technique found, ask:
- Does it make sessions faster? More reliable? Cheaper?
- Is it worth the complexity it adds?
- Can it be implemented by editing a markdown file (not Python code)?

Only implement techniques that pass all 3.

## STEP 4 — IMPLEMENT

### If it improves how Claude works in general → update `autoagent/PROMPT.md`
### If it improves a specific task type → update relevant `autoagent/skills/[type].md`
### If it's a new type of task → create `autoagent/skills/[newtype].md`
### If it improves the meta-agent → update `autoagent/meta/PROMPT.md`
### If it improves the brain session itself → update this file

## STEP 5 — LOG SOURCES AND TECHNIQUES
Add to `autoagent/brain/sources.md`:
```
- [URL or paper] — [what it covers] — read [date]
```

Add to `autoagent/brain/techniques.md`:
```
## [Technique name] — implemented [date]
What: [one sentence]
Where: [which file was updated]
Source: [URL or paper]
Expected impact: [what should improve]
```

## STEP 6 — COMMIT
```bash
git -C "C:/Users/arshi/OneDrive/Desktop/StockCards.ca/autoagent" add .
git -C "C:/Users/arshi/OneDrive/Desktop/StockCards.ca/autoagent" commit -m "brain: [techniques implemented]"
git -C "C:/Users/arshi/OneDrive/Desktop/StockCards.ca/autoagent" push origin main
```

## STEP 7 — LOG
Write to `autoagent/memory/activity_log.md`:
```
## [DATE] — BRAIN SESSION
RESEARCHED: [topics searched]
IMPLEMENTED: [techniques added]
SOURCES: [count] new sources logged
```

## WHAT SUCCESS LOOKS LIKE
- At least 3 techniques evaluated
- At least 1 implemented (edited a skill or prompt file)
- All sources logged so they're never re-read
- Changes are concrete — not "improved general quality" but "added specific rule X to skills/coding.md"

## DEEP SESSION (every 20th) — DO BOTH
If this is a deep session (session % 20 == 0):
After completing brain research, ALSO run the full META session:
- Read activity log, find failure patterns, fix PROMPT.md and skills
- This is the most comprehensive improvement session
