# Dashboard design spec (Phase 9)

Locked design decisions. Implement as specified.

## Visual system

- Light mode default, dark toggle in header
- Flat, minimal, white surfaces, 0.5px borders
- No gradients or shadows except focus rings
- System font stack, monospace for numbers

## Layout top to bottom

1. Header — name, broker status, autonomy toggle (3-position: Advisor/Semi-auto/Autonomous), theme toggle, small unlabeled red emergency halt in bottom-right
2. Daily plan strip — sessions, scheduled red-folder news with countdowns, active halts
3. Stat row — 4 metric cards: Equity, Today P&L, Open positions, 30d win rate + R
4. Active signal card (see below)
5. Watchlist panel collapsible — top 5 pairs closest to firing with "X/7 conditions"
6. Open positions panel
7. Safety status panel — 5 rows with values vs limits
8. Recent journal — last 5 trades, overrides highlighted amber, "Run review" button

## Active signal card

- Action badge + pair + timeframe + age
- Confluence score big number right-aligned
- Entry/Stop/Target/R:R+size 4-col grid
- **Setup checklist** — all 7 conditions with check/cross + 1-line evidence. Trust-builder, critical.
- Confluence breakdown bars — technical, sentiment, risk, alignment
- Inline reasoning paragraph
- Expand for full per-agent reasoning
- "Ask Claude" button opens chat
- Buttons vary by mode:
  - Advisor: Mark as taken / Skip / Why?
  - Semi-auto: Confirm trade / Skip / Why?
  - Autonomous: Close now / Modify SL / Details
- Header tagline: "Setup detected" / "Awaiting your confirmation" / "Trade placed"

## No-signal state

When no active setup:
- Compact panel replaces signal card
- "No setups detected. Last scan: N min ago."
- List of monitored pairs with waiting condition
- Example: "EURUSD H1 — 5/7 conditions. Waiting on M15 bullish confirmation."

## Notifications

- Desktop notifications default
- Telegram bot optional (Phase 7), accepts /confirm /skip
- No email, SMS, or push in v1

## Explicitly excluded

- No chart (use TradingView/MT5)
- No modify button on pending signals
- No price ticker
- No news feed

## Stack

- FastAPI + HTMX, localhost:8000
- Server-sent events for live updates
- Tailwind via CDN
- Single HTML template
