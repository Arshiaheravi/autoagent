# API Keys Needed

> **CHECK THIS FILE after every agent session.**
> The agent MUST update this file whenever it builds a feature that needs a third-party API key.
> The agent keeps building regardless — code is ready, key just needs to be filled in to activate.
> Add keys to your project `.env` file (never commit it to GitHub).
>
> ❌ = built, needs key | ✅ = active | ⚠️ = optional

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
| Stripe | `STRIPE_SECRET_KEY` | ❌ | stripe.com → Developers → API Keys | Subscription billing (checkout, webhooks, portal) |
| Stripe | `STRIPE_WEBHOOK_SECRET` | ❌ | stripe.com → Webhooks → signing secret | Validate webhook authenticity |
| Stripe | `STRIPE_PRO_PRICE_ID` | ❌ | stripe.com → Products → create $29/mo price | Gate Pro tier features |
| Stripe | `STRIPE_ELITE_PRICE_ID` | ❌ | stripe.com → Products → create $79/mo price | Gate Elite tier features |
| Resend | `RESEND_API_KEY` | ❌ | resend.com → API Keys (free tier: 3k emails/mo) | PLAY signal email alerts to Pro+ subscribers |
| Clerk (optional) | `CLERK_PUBLISHABLE_KEY` | ⚠️ | clerk.com → API Keys (free up to 10k MAU) | User auth / JWT gating (alternative: custom JWT) |
| Clerk (optional) | `CLERK_SECRET_KEY` | ⚠️ | clerk.com → API Keys | Server-side JWT validation |
| Alpaca | `ALPACA_API_KEY` | ❌ | alpaca.markets → Paper Trading → API Keys | Auto-place trades on PLAY signals (paper mode by default) |
| Alpaca | `ALPACA_SECRET_KEY` | ❌ | alpaca.markets → Paper Trading → API Keys | Required alongside ALPACA_API_KEY |
| Discord | `DISCORD_WEBHOOK_URL` | ❌ | Discord channel → Edit → Integrations → Webhooks → Copy URL | Post PLAY signal alerts to a Discord channel after each daily scan |
| Telegram | `TELEGRAM_BOT_TOKEN` | ❌ | Telegram → @BotFather → /newbot → copy token | Post PLAY signal alerts to a Telegram channel or group |
| Telegram | `TELEGRAM_CHAT_ID` | ❌ | Add bot to channel as admin → use "@your_channel" or run `https://api.telegram.org/bot{TOKEN}/getUpdates` to find numeric group ID | Required alongside TELEGRAM_BOT_TOKEN |
| VAPID (push) | `VAPID_PUBLIC_KEY` | ❌ | Run `py -c "from py_vapid import Vapid; v=Vapid(); v.generate_keys(); print('PUBLIC:', v.public_key); print('PRIVATE:', v.private_key)"` | Browser push notifications for PLAY signals |
| VAPID (push) | `VAPID_PRIVATE_KEY` | ❌ | Same command as VAPID_PUBLIC_KEY (generate together as a pair) | Required alongside VAPID_PUBLIC_KEY |

---

## Agent Notes

<!-- The agent writes here when it hits a missing key during a session -->
<!-- Format: DATE — SERVICE — what it tried to do and got blocked -->

2026-03-17 — RESEARCHER — Identified Resend (email alerts) and Stripe (subscriptions) as the next two infrastructure keys. Code not yet built but these are the blockers for the next two HIGH priority backlog items. Resend free tier (3k emails/mo) is sufficient for early growth. Stripe is the MRR gate.

2026-03-17 — ENGINEER — Built complete Stripe subscription layer. User.subscription_tier, stripe_service.py, routes/stripe.py, dashboard gating all implemented. Add STRIPE_SECRET_KEY to .env to activate.

---

## How to add a key

1. Open `StockCards.ca/.env`
2. Add the line: `KEY_NAME=your_actual_key_here`
3. Save the file
4. Re-run the agent: `py -X utf8 autoagent/run.py --tasks 3`

Never add keys to `credentials.env` — that is only for the autoagent's own AI backend.
Never commit `.env` to GitHub.
