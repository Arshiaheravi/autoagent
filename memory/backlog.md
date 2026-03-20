# Agent Backlog — Open Tasks Only

Completed tasks are moved to `autoagent/memory/done.md` — never accumulate [x] items here.

---

## HIGH PRIORITY — Core / Revenue

- **Stripe pricing page (frontend)** — Add a `/pricing` nav tab with three tiers (Free / Pro $29/mo / Elite $79/mo). Cards show feature list per tier, highlight Pro, and have a "Get Started" CTA that links to signup. Pure frontend, no Stripe API calls yet — just the conversion page. Add `STRIPE_SECRET_KEY` to KEYS_NEEDED.md when implementing backend later.

- **Email welcome sequence** — When a user signs up (POST /api/auth/register already exists), trigger a 3-email drip via Resend: (1) welcome + what PLAY means (immediate), (2) how to read a signal card (day 2), (3) upgrade prompt with track record (day 5). Use `APScheduler` for scheduled sends. Store sent_at timestamps in User model. Uses existing `email_service.py` patterns.

- **Seed Track Record with real historical data** — Seb action: hit `POST /api/admin/signals/seed` with 20–30 real PLAY signals from IBKR/TFSA statements (ticker, entry price, entry date, pattern type, confidence score). Activates the trust loop.

---

## MEDIUM PRIORITY — Signal Quality & UX

- **Cache decorator wiring** — Wire `@cache(expire=300)` from fastapi-cache2 to `/api/dashboard` endpoint. The cache wrapper exists in `services/cache.py` and the inline `cache_get/cache_set` calls exist in dashboard.py — replace the manual calls with the decorator pattern. Halves average API response time for repeat loads.

- **Push notifications (VAPID)** — Browser push for PLAY alerts. Generate VAPID key pair, store `VAPID_PRIVATE_KEY` / `VAPID_PUBLIC_KEY` in `.env`. Add `PushSubscription` DB model. Frontend subscribes via `navigator.serviceWorker` + `PushManager.subscribe()`. Backend sends push when a PLAY signal fires in the daily scan. Add keys to KEYS_NEEDED.md. Uses `py-vapid` + `pywebpush`.

- **Landing page testimonials strip** — Add 2–3 static testimonial cards below the hero canvas in `frontend/index.html`. Format: quote + name + verified badge (e.g. "Caught BNS breakout — +14% in 3 weeks. — @tsx_trader"). Style matches dark card aesthetic. Pure HTML/CSS, no backend needed. Place between hero canvas and the signal cards preview section.

- **Signal alert threshold setting** — Allow users to set a minimum confidence score for alerts (e.g. "only alert me on signals ≥75"). Add `alert_min_score` integer field (default 70) to User model. Expose on account settings page (already built). Wire into Discord + email + push alert sends: `if signal.confidence_score < user.alert_min_score: skip`.

---

## LOW PRIORITY — Polish & Signal Quality

- **Score weight retuning** — Rebalance scoring weights based on outcome data (quarterly task, needs seeded Track Record first).

- **Pattern screenshot thumbnails** — Generate a mini TradingView chart image for each signal card using TradingView's lightweight chart library. Renders a 200×120 sparkline of the last 75 bars directly on the card face (not in modal). Pure frontend — use the already-loaded TradingView widget with a compact config.

---

## AGENT SELF-GROWTH

- **Agent architecture review** — Read `autoagent/run.py` fully, find one improvement to the agent loop itself (e.g. retry on timeout, better context window management, session-type detection).

- **Extract hooks from everything-claude-code** — Fetch and review only the hooks section of `https://github.com/affaan-m/everything-claude-code`: `hooks.json` pattern, `session-start.js`, `session-end.js`, `pre-compact.js`, `evaluate-session.js`. Extract any patterns that improve session lifecycle management. Save useful patterns to `autoagent/meta/PROMPT.md` or create `autoagent/hooks/` directory. Skip skills — already done in session #54.

- **Extract skill improvements from everything-claude-code** — Fetch only these skill files from `https://raw.githubusercontent.com/affaan-m/everything-claude-code/main/skills/`: `security-review/SKILL.md` → merge into `audit.md`, `tdd-workflow/SKILL.md` → merge into `testing.md`, `api-design/SKILL.md` → merge into `coding.md`, `verification-loop/SKILL.md` → extract retry/exit-condition logic into `PROMPT.md`. Targeted merges only — don't restructure existing files.
