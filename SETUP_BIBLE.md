# Setup bible — demand zone bounce / supply zone rejection

This is the ONE setup the system trades. Both directions covered. Read this before tuning anything.

## The thesis

Price is trending on the higher timeframe. It pulls back to a level where institutions previously stepped in aggressively (a fresh demand or supply zone). Just before reaching the zone, price sweeps obvious liquidity (recent swing low for longs, swing high for shorts). On the M15 lower timeframe, there's a clear reaction confirming buyers (or sellers) are stepping in right now. We enter in the direction of the higher timeframe trend, with stop just beyond the swept extreme.

## The seven conditions (ALL must be met)

1. **HTF bias confirmed** — H4 has a Break of Structure in the trade direction within the last 30 H4 candles
2. **Fresh zone exists** — H1 demand (long) or supply (short) zone, never tested
3. **Price is approaching** — within 20 pips of the zone or already inside it
4. **Liquidity sweep occurred** — recent swing low (long) or high (short) was swept within the last 10 H1 candles before entering the zone
5. **M15 confirmation present** — CHoCH in the trade direction OR strong rejection wick within the last 4 M15 candles
6. **Stop placement valid** — 5 pips beyond the swept extreme, or 1.5× M15 ATR(14) if spread doesn't allow 5 pips
7. **R:R clears 1.8** — first target (most recent opposing swing) gives at least 1.8R

If any one fails, the technical agent returns `setup_type = "no_setup"` and nothing further happens.

## Live trade invalidation

Three exit triggers beyond the stop loss, all enforced by the position monitor:

- H1 candle closes beyond the zone's far edge (below for long, above for short)
- New BOS forms in the opposite direction on H1
- Red-folder news breaks for either currency in the pair

## Why this setup

- Every condition is binary and codeable
- It only fires in trending regimes — protects you from chop
- Failure modes are categorizable by which condition failed, which makes the post-mortem agent much sharper
- Stop is wide enough to survive normal noise, R:R requirement keeps the math sane
- Documented and backtested across hundreds of public trader walkthroughs

## Reflection loop tagging

Every trade taken on this setup gets tagged with which conditions were strongest and which were weakest. Over time the lessons retrieved by the technical agent will say things like:

> "On EURUSD H1 in trending regime, demand bounces with weak M15 confirmation (rejection wick only, no CHoCH) won 4 of 12. Wait for CHoCH."

This is how the system gets smarter without retraining.

## When to add a second setup

Don't add a second setup type until:
- You have at least 30 trades on this one
- The journal shows positive expectancy
- You can explain why the second setup is uncorrelated with this one

If you add setups before that, you're guessing instead of learning.
