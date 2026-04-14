# How to start — paste this into Claude Code

Run `claude` in the project root and paste the following:

---

Read these files in order before writing any code: `README.md`, `PROJECT_PLAN.md`, `SETUP_BIBLE.md`, `DASHBOARD_SPEC.md`.

Phase 1 is mostly pre-written. The foundation files are already in place:
- `src/config/settings.py` (env loader)
- `src/agents/client.py` (Anthropic wrapper with model router)
- `src/storage/db.py` (SQLAlchemy engine and session factory)
- `src/storage/models.py` (all database models)
- `src/data/oanda_bridge.py` (OANDA REST bridge)
- `src/execution/sizing.py` (confidence-scaled position sizing)
- `src/execution/safety.py` (trading plan safety rails)
- `scripts/init_db.py` (initialize database + pgvector extension)
- `scripts/check_health.py` (the Phase 1 gate)

Your Phase 1 job is to:

1. Install dependencies: `pip install -r requirements.txt`
2. Confirm `.env` has all the required values (ANTHROPIC_API_KEY, DATABASE_URL, OANDA_API_TOKEN, OANDA_ACCOUNT_ID, OANDA_ENV, FINNHUB_API_KEY, FRED_API_KEY)
3. Run `python scripts/init_db.py` to create all tables and the pgvector extension
4. Run `python scripts/check_health.py` — this is the gate. All three checks must pass.
5. If anything fails, debug the specific check. Do not skip or mock any of them.

Once the health check prints "All systems green," Phase 1 is complete. Stop and confirm with me before starting Phase 2.

Do not modify the prompts in `prompts/`. Do not add new setups beyond what's in `SETUP_BIBLE.md`. Do not change the constants in `src/config/risk.py`.
