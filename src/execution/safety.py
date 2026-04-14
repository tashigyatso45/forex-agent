"""
The trading plan, enforced in code. The AI cannot bypass these.
Every order must call check_all() and only proceed if it returns (True, []).
Every halt is logged to the `halts` table for later review.
"""
from datetime import datetime, timedelta
from pathlib import Path
from src.config.risk import (
    MAX_DAILY_LOSS_PCT,
    MAX_OPEN_POSITIONS,
    EQUITY_FLOOR_PCT,
    NEWS_BLACKOUT_MINUTES,
    KILL_SWITCH_FILE,
)

WEEKLY_LOSS_HALT_PCT = 5.0
TILT_CONSECUTIVE_LOSSES = 3
TILT_LOSSES_IN_24H = 4
TILT_COOLDOWN_HOURS = 4


def check_kill_switch() -> tuple[bool, str | None]:
    if Path(KILL_SWITCH_FILE).exists():
        return False, "Manual kill switch active"
    return True, None


def check_daily_loss(today_pnl_pct: float) -> tuple[bool, str | None]:
    if today_pnl_pct <= -MAX_DAILY_LOSS_PCT:
        return False, f"Daily loss halt: {today_pnl_pct:.2f}% <= -{MAX_DAILY_LOSS_PCT}%"
    return True, None


def check_weekly_loss(week_pnl_pct: float) -> tuple[bool, str | None]:
    if week_pnl_pct <= -WEEKLY_LOSS_HALT_PCT:
        return False, f"Weekly loss halt: {week_pnl_pct:.2f}% <= -{WEEKLY_LOSS_HALT_PCT}%"
    return True, None


def check_drawdown(current_equity: float, starting_balance: float) -> tuple[bool, str | None]:
    if current_equity < starting_balance * (EQUITY_FLOOR_PCT / 100):
        return False, f"Equity floor breached: {current_equity:.2f} < {EQUITY_FLOOR_PCT}% of {starting_balance:.2f}"
    return True, None


def check_open_positions(open_count: int) -> tuple[bool, str | None]:
    if open_count >= MAX_OPEN_POSITIONS:
        return False, f"Max open positions reached: {open_count}"
    return True, None


def check_tilt(recent_outcomes: list[str], recent_loss_timestamps: list[datetime], last_halt_at: datetime | None) -> tuple[bool, str | None]:
    if last_halt_at and datetime.utcnow() - last_halt_at < timedelta(hours=TILT_COOLDOWN_HOURS):
        return False, f"Tilt cooldown active until {last_halt_at + timedelta(hours=TILT_COOLDOWN_HOURS)}"

    if len(recent_outcomes) >= TILT_CONSECUTIVE_LOSSES and recent_outcomes[-TILT_CONSECUTIVE_LOSSES:] == ["loss"] * TILT_CONSECUTIVE_LOSSES:
        return False, f"Tilt halt: {TILT_CONSECUTIVE_LOSSES} consecutive losses"

    last_24h = [t for t in recent_loss_timestamps if datetime.utcnow() - t < timedelta(hours=24)]
    if len(last_24h) >= TILT_LOSSES_IN_24H:
        return False, f"Tilt halt: {len(last_24h)} losses in last 24h"

    return True, None


def check_news_blackout(minutes_to_next_high_impact: int | None) -> tuple[bool, str | None]:
    if minutes_to_next_high_impact is not None and abs(minutes_to_next_high_impact) <= NEWS_BLACKOUT_MINUTES:
        return False, f"News blackout: high-impact event in {minutes_to_next_high_impact} min"
    return True, None


def check_all(context: dict) -> tuple[bool, list[dict]]:
    """
    Run every safety check. Returns (allowed, list_of_halts).
    `context` must contain: today_pnl_pct, week_pnl_pct, current_equity, starting_balance,
    open_count, recent_outcomes, recent_loss_timestamps, last_halt_at, minutes_to_next_news.
    """
    halts = []
    checks = [
        ("kill_switch", check_kill_switch()),
        ("daily_loss", check_daily_loss(context["today_pnl_pct"])),
        ("weekly_loss", check_weekly_loss(context["week_pnl_pct"])),
        ("drawdown", check_drawdown(context["current_equity"], context["starting_balance"])),
        ("open_positions", check_open_positions(context["open_count"])),
        ("tilt", check_tilt(context["recent_outcomes"], context["recent_loss_timestamps"], context.get("last_halt_at"))),
        ("news", check_news_blackout(context.get("minutes_to_next_news"))),
    ]
    for name, (ok, reason) in checks:
        if not ok:
            halts.append({"rule": name, "reason": reason, "ts": datetime.utcnow()})
    return len(halts) == 0, halts
