# Forex Analysis Agent

AI-powered forex trading assistant combining Smart Money Concepts (SMC), live news sentiment, and a self-improving reflection loop. Built around an MT5 broker bridge with three autonomy modes.

## Hand this to Claude Code

```
Read README.md and PROJECT_PLAN.md, then implement phase by phase.
Ask me before starting each phase. Use the file structure already in place.
```

## Stack

- Python 3.11+
- MetaTrader5 Python package (direct broker feed)
- Anthropic SDK — Opus for synthesis, Sonnet for agents, Haiku for tagging
- Postgres + pgvector (Supabase free tier or local Docker)
- Finnhub + ForexFactory for news, FRED for macro
- APScheduler for periodic scans, FastAPI + HTMX for the local dashboard

## Folder layout

```
forex-agent/
├── src/
│   ├── data/        # MT5 bridge, news, macro feeds
│   ├── features/    # SMC computation (deterministic, no AI)
│   ├── agents/      # Claude API agents
│   ├── execution/   # Autonomy router + order placement
│   ├── learning/    # Reflection loop, regime detector, retrieval
│   ├── storage/     # DB models, vector store
│   └── config/      # Settings, risk limits, kill switches
├── prompts/         # Versioned agent system prompts
├── scripts/         # Replay backtester, migrations
└── tests/
```

## Critical rules

- All risk limits live in `src/config/risk.py` as Python constants — never in prompts
- Every order MUST have a stop loss attached at placement time
- News blackout windows enforced in code, not by the AI
- Daily loss kill switch checked before every order
- Demo account only until backtested + 30 days of forward demo run
