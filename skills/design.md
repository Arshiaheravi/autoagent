# Skill: Design / Frontend

## RULES
- Dark theme always — no light mode
- No emojis except flag emojis (🇺🇸 🇨🇦) for market toggle
- All CSS in `frontend/styles.css` — no inline styles, no separate CSS files
- All JS in `frontend/app.js` — no separate JS files
- Trading card aesthetic — cards, badges, confidence bars
- Mobile-first: test at 375px width mentally before committing

## CARD ANATOMY (renderCard() in app.js)
Key differentiators should be VISIBLE on the card face — not hidden behind a modal.
Scan `renderCard()` first when doing any UX work — highest-leverage function in frontend.

## COLOR SYSTEM (from styles.css)
- Background: #0a0a0a (near-black)
- Card surface: #141414
- PLAY green: #00c896
- WATCH yellow: #f0b429
- DECK blue: #4da6ff
- PASS gray: #666
- Earnings warning: red chip

## SIGNAL DISPLAY RULES
- PLAY: show score, pattern type badge, earnings warning if within 21 days
- Score confidence bar fills proportionally (score/100)
- Pattern badge: green for bullish (Flag, Pennant, Asc. Triangle, Falling Wedge), orange for bearish warning (Desc. Triangle, Rising Wedge)

## AFTER FRONTEND CHANGES
- Open browser, check at 375px, 768px, 1280px widths mentally
- Check dark theme renders correctly
- Check no layout breaks when signal list is empty
- Run tests: `py -m pytest tests/ -q --ignore=tests/test_e2e.py`
