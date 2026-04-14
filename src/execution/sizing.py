"""
Confidence-scaled position sizing.
This is called by the risk agent BEFORE the trade goes to the synthesizer.
The AI does not get to override these multipliers.
"""
from src.config.risk import MAX_RISK_PER_TRADE_PCT


CONFLUENCE_MULTIPLIERS = {
    (70, 80): 0.6,
    (80, 90): 1.0,
    (90, 101): 1.5,
}

ABSOLUTE_RISK_CEILING_PCT = 0.75
HIGH_CONVICTION_REQUIRES_CONFIRM = 90


def confidence_multiplier(confluence: int) -> float:
    for (low, high), mult in CONFLUENCE_MULTIPLIERS.items():
        if low <= confluence < high:
            return mult
    return 0.0


def streak_modifier(recent_outcomes: list[str]) -> float:
    if len(recent_outcomes) >= 3 and recent_outcomes[-3:] == ["loss"] * 3:
        return 0.25
    if len(recent_outcomes) >= 2 and recent_outcomes[-2:] == ["loss"] * 2:
        return 0.5
    if len(recent_outcomes) >= 5 and recent_outcomes[-5:] == ["win"] * 5:
        return 0.8
    return 1.0


def calculate_risk_pct(confluence: int, recent_outcomes: list[str]) -> tuple[float, dict]:
    """Returns (risk_pct, breakdown_dict). risk_pct is capped at ABSOLUTE_RISK_CEILING_PCT."""
    base = MAX_RISK_PER_TRADE_PCT
    conf_mult = confidence_multiplier(confluence)
    streak_mult = streak_modifier(recent_outcomes)

    raw = base * conf_mult * streak_mult
    final = min(raw, ABSOLUTE_RISK_CEILING_PCT)

    return final, {
        "base_risk_pct": base,
        "confluence": confluence,
        "confluence_multiplier": conf_mult,
        "streak_multiplier": streak_mult,
        "raw_risk_pct": round(raw, 4),
        "final_risk_pct": round(final, 4),
        "ceiling_applied": raw > ABSOLUTE_RISK_CEILING_PCT,
        "requires_confirm": confluence >= HIGH_CONVICTION_REQUIRES_CONFIRM,
    }


def lots_from_risk(account_equity: float, risk_pct: float, sl_pips: float, pip_value: float) -> float:
    """Convert risk % into MT5 lot size."""
    risk_amount = account_equity * (risk_pct / 100)
    if sl_pips <= 0 or pip_value <= 0:
        return 0.0
    return round(risk_amount / (sl_pips * pip_value), 2)
