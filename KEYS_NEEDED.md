# API Keys Needed

> The agent updates this file whenever it implements a feature that needs a third-party API key.
> The agent keeps building regardless — code is ready, it just needs the key to activate.
> Fill these in whenever you have time. Add keys to your project `.env` file (never commit it to GitHub).

---

## How to use this file

1. Check this file whenever you have time
2. Any row marked ❌ = code is built, key just needs to be filled in to activate
3. Any row marked ⚠️ = optional enhancement
4. Any row marked ✅ = already active
5. Add the key to `.env` — feature activates on next agent session automatically

---

## Keys Status

| Service | Key Name | Status | Where to Get It | What It Unlocks |
|---------|----------|--------|-----------------|-----------------|
| _agent fills this in as it builds features_ | | | | |

---

## Agent Notes

<!-- The agent writes here when it hits a missing key during a session -->
<!-- Format: DATE — SERVICE — what it tried to do and got blocked -->

_No blocks recorded yet._

---

## How to add a key

1. Open `StockCards.ca/.env`
2. Add the line: `KEY_NAME=your_actual_key_here`
3. Save the file
4. Re-run the agent: `py -X utf8 autoagent/run.py --tasks 3`

Never add keys to `credentials.env` — that is only for the autoagent's own AI backend.
Never commit `.env` to GitHub.
