# Project plan — build phases for Claude Code

Build in this exact order. Each phase has a "done when" checklist. Do not start the next phase until the previous one passes.

## Phase 1 — Foundation
**Goal**: Connect to MT5, hit Anthropic API, talk to Postgres.

- `src/config/settings.py` — load `.env` (MT5 creds, ANTHROPIC_API_KEY, DB url, Finnhub key)
- `src/config/risk.py` — hardcoded risk constants (see Risk Limits below)
- `src/data/mt5_bridge.py` — connect, fetch OHLCV for any symbol/timeframe, get account state
- `src/storage/db.py` — SQLAlchemy session, run migrations
- `src/storage/models.py` — Signal, Trade, Outcome, Lesson, RegimeSnapshot tables
- `src/agents/client.py` — wrapped Anthropic client with retry, cost logging, model router (haiku/sonnet/opus)
- `scripts/check_health.py` — pings MT5, DB, Anthropic; exits 0 if all green

**Done when**: `python scripts/check_health.py` returns OK.

## Phase 2 — Feature engineering (no AI)
**Goal**: Deterministic SMC features from raw OHLCV. This is the most important phase — get it right.

- `src/features/swings.py` — swing high/low detection (fractal-based, configurable lookback)
- `src/features/structure.py` — Break of Structure (BOS), Change of Character (CHoCH)
- `src/features/order_blocks.py` — bullish/bearish order block detection
- `src/features/fvg.py` — Fair Value Gap (imbalance) detection
- `src/features/liquidity.py` — equal highs/lows, liquidity pools
- `src/features/zones.py` — supply and demand zone scoring (fresh / tested / mitigated)
- `src/features/regime.py` — ADX trend strength, ATR volatility percentile, ranging vs trending classifier
- `src/features/extractor.py` — orchestrator: takes a DataFrame, returns a single `MarketSnapshot` Pydantic model

**Done when**: unit tests in `tests/test_features.py` pass against fixed historical fixtures with known patterns.

## Phase 3 — Technical agent MVP
**Goal**: One Claude call that turns a MarketSnapshot into a structured signal.

- `prompts/technical_agent.md` — system prompt (see Prompt Templates below)
- `src/agents/technical.py` — formats snapshot as JSON, calls Sonnet, parses structured output
- `src/agents/schemas.py` — Pydantic models: `TechnicalView`, `FundamentalView`, `RiskView`, `Signal`
- `scripts/scan_once.py` — pulls EUR/USD 1H from MT5, runs the technical agent, prints the signal

**Done when**: running `scan_once.py` produces a valid Signal JSON with direction, entry, SL, TP, confidence, reasoning.

## Phase 4 — Multi-agent + synthesizer
- `src/data/news.py` — Finnhub fetch + ForexFactory calendar scrape, returns `NewsContext`
- `src/data/macro.py` — DXY, rate spread, COT for the pair's currencies, returns `MacroContext`
- `src/agents/fundamental.py` — Sonnet, takes NewsContext + MacroContext, returns FundamentalView
- `src/agents/risk.py` — Sonnet, takes account state + open positions + recent drawdown, returns RiskView (max position size, allow_trade boolean)
- `src/agents/synthesizer.py` — Opus, takes all three views, returns final Signal with confluence score
- Run technical + fundamental in parallel with `asyncio.gather`

**Done when**: full pipeline produces a Signal that includes contributions from all three agents.

## Phase 5 — Storage + journal
- Persist every Signal whether or not it's acted on
- When a trade is opened, link it to the Signal id
- When a trade closes, write an Outcome row (pnl, R multiple, mae, mfe, exit reason)
- `scripts/journal_view.py` — CLI dump of recent signals + outcomes

## Phase 6 — Reflection loop (this is what makes it learn)
- `src/agents/post_mortem.py` — Opus call that takes Signal + Outcome + price action during trade + news during trade, returns a Lesson (structured: what worked, what failed, key feature, regime tag)
- `src/learning/embeddings.py` — Voyage or OpenAI embeddings of Lessons
- `src/storage/vector_store.py` — pgvector wrapper: store, query by similarity + metadata filter
- `src/learning/retrieval.py` — for a new MarketSnapshot, fetch top-5 similar past lessons filtered by pair + regime
- Wire retrieval into `src/agents/technical.py` — prepend retrieved lessons to the prompt as context

**Done when**: a new signal's prompt includes 3-5 relevant past lessons from the vector store.

## Phase 7 — Autonomy router + execution
- `src/execution/router.py` — reads `MODE` from settings (advisor / semi_auto / autonomous)
- `src/execution/notifier.py` — desktop notification + optional Telegram
- `src/execution/staging.py` — semi-auto: stages order, waits for user confirm via dashboard
- `src/execution/mt5_executor.py` — places order with SL/TP, modifies, closes
- `src/execution/safety.py` — hard rails checked before EVERY order:
  - daily loss kill switch
  - max open positions
  - news blackout window (no trades within ±15 min of red-folder events)
  - confluence score floor
  - SL must be present and within max risk
  - account equity must be above floor

**Done when**: in autonomous mode, the system places a demo trade end-to-end with all safety checks logged.

## Phase 8 — Replay backtester
- `scripts/replay.py` — feeds historical OHLCV through the full pipeline as if live
- Same agents, same prompts, same router (but a mock executor)
- Outputs a CSV of all signals + simulated outcomes
- Plus summary: win rate, profit factor, max drawdown, expectancy per setup type

**Done when**: replaying 6 months of EUR/USD 1H produces a coherent performance report.

## Phase 9 — Dashboard
- FastAPI + HTMX, served on localhost:8000
- Pages: live signals, journal, autonomy toggle, kill switch, lessons browser
- WebSocket push for new signals

## Phase 10 — Demo hardening
- Run on a demo account for 30+ days minimum
- Daily review of every signal — was the reasoning sound?
- Tune confluence threshold, risk limits, prompt wording
- Only after 30 days of stable demo: consider real capital, starting at the smallest possible position size

---

## Risk limits (hardcoded in `src/config/risk.py`)

```python
MAX_DAILY_LOSS_PCT = 2.0
MAX_OPEN_POSITIONS = 3
MAX_RISK_PER_TRADE_PCT = 0.5
MIN_CONFLUENCE_SCORE = 70
MIN_RR_RATIO = 1.8
NEWS_BLACKOUT_MINUTES = 15
EQUITY_FLOOR_PCT = 90.0
ALLOWED_PAIRS = ["EURUSD", "GBPUSD", "USDJPY", "AUDUSD", "USDCAD", "EURGBP", "EURJPY", "GBPJPY"]
ALLOWED_TIMEFRAMES = ["M15", "H1", "H4"]
```

## Database schema (high level)

- `signals` — id, ts, pair, tf, snapshot_json, technical_view, fundamental_view, risk_view, final_signal, confluence_score, regime
- `trades` — id, signal_id, mt5_ticket, opened_at, entry, sl, tp, size, status
- `outcomes` — id, trade_id, closed_at, exit_price, pnl, r_multiple, mae, mfe, exit_reason
- `lessons` — id, signal_id, outcome_id, lesson_text, embedding (vector), regime_tag, pair, setup_type, created_at
- `regime_snapshots` — id, ts, pair, adx, atr_pct, classification

## Cost control rules

- Cache snapshot → signal results for 5 minutes per (pair, tf) — same chart shouldn't re-call
- Use Haiku for: regime classification, news headline tagging, simple summarization
- Use Sonnet for: technical, fundamental, risk agents
- Use Opus only for: synthesizer, post-mortem
- Log every API call's input/output token count to a daily cost table
- Hard daily cost cap in settings; exceeded = pipeline pauses

## Prompt templates location

All system prompts live in `prompts/` as plain markdown files. Version them in git. Each agent loads its prompt at startup. Never inline prompts in Python code.

Files:
- `prompts/technical_agent.md`
- `prompts/fundamental_agent.md`
- `prompts/risk_agent.md`
- `prompts/synthesizer.md`
- `prompts/post_mortem.md`

---

## Updates after design discussion

### Architectural changes locked in

1. **Narrow setup focus** — `ALLOWED_SETUPS = ["demand_zone_bounce", "supply_zone_rejection"]` only. Technical agent returns `no_setup` for anything else. See SETUP_BIBLE.md for the seven conditions.

2. **Hard fundamental filter** — synthesizer uses gate-then-score, not weighted sum. If fundamental confidence >= 60 and opposes technical bias, the trade is killed at the gate. Neutral fundamentals cap the score at 75.

3. **Sentiment as third pillar** — new agent at `src/agents/sentiment.py` and `prompts/sentiment_agent.md`. Reads currency strength, COT, risk-on/risk-off. Independent of fundamentals.

4. **New scoring formula**:
   ```
   confluence = 0.55 × technical + 0.20 × sentiment + 0.25 × risk_gate + alignment_bonus
   ```

5. **Confidence-scaled position sizing** — see `src/execution/sizing.py`. 1.5× risk on 90+ confluence (with confirm), 1.0× on 80-89, 0.6× on 70-79, with streak modifiers.

6. **Five-rule safety system** — see `src/execution/safety.py`. Daily loss, weekly loss, drawdown, tilt detection, news blackout, all enforced in code.

7. **Review agent** — `prompts/review_agent.md` runs on demand to analyze the journal and produce structured fix recommendations.

### New files added

- `prompts/sentiment_agent.md`
- `prompts/review_agent.md`
- `src/execution/sizing.py`
- `src/execution/safety.py`
- `SETUP_BIBLE.md` (rules of the demand zone bounce setup)
- `DASHBOARD_SPEC.md` (full Phase 9 UI spec)

### Phase order updates

- Phase 4 now also includes the sentiment agent in the parallel execution
- Phase 5 logs the seven-condition checklist for every signal
- Phase 6 reflection loop tags lessons by which condition was the failure mode
- Phase 9 dashboard implements DASHBOARD_SPEC.md exactly

---

## Broker switch: OANDA REST (Mac-compatible)

The data bridge is now `src/data/oanda_bridge.py` using OANDA's v20 REST API. The MT5 bridge is removed.

### What changed
- `MetaTrader5` dropped from requirements.txt
- Added `OANDA_API_TOKEN`, `OANDA_ACCOUNT_ID`, `OANDA_ENV` to `.env.example`
- `src/data/oanda_bridge.py` provides: health_check, fetch_candles, account_state, open_positions, place_order, close_position, modify_stop_loss

### Public interface stays the same
Downstream code (agents, safety, sizing) does not know or care which broker is in use. The Pydantic schemas in `src/agents/schemas.py` abstract over it.

### Phase 1 health check
`scripts/check_health.py` should now verify the OANDA REST connection using `oanda_bridge.health_check()` instead of the MT5 connection.
