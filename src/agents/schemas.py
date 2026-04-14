"""
Schemas that flow between the data layer, agents, executor, and storage.
These are the contracts. Every agent input and output is one of these.
"""
from typing import Literal
from pydantic import BaseModel, Field
from datetime import datetime


class SwingPoint(BaseModel):
    ts: datetime
    price: float
    type: Literal["high", "low"]
    strength: int


class OrderBlock(BaseModel):
    ts: datetime
    high: float
    low: float
    direction: Literal["bullish", "bearish"]
    mitigated: bool


class FairValueGap(BaseModel):
    ts: datetime
    high: float
    low: float
    direction: Literal["bullish", "bearish"]
    filled_pct: float


class Zone(BaseModel):
    high: float
    low: float
    type: Literal["supply", "demand"]
    freshness: Literal["fresh", "tested", "mitigated"]
    strength: int


class MarketSnapshot(BaseModel):
    pair: str
    timeframe: str
    ts: datetime
    last_price: float
    swings: list[SwingPoint]
    order_blocks: list[OrderBlock]
    fvgs: list[FairValueGap]
    zones: list[Zone]
    bos_events: list[dict]
    choch_events: list[dict]
    regime: Literal["trending_up", "trending_down", "ranging", "volatile"]
    adx: float
    atr_pct: float


class NewsEvent(BaseModel):
    ts: datetime
    currency: str
    impact: Literal["low", "medium", "high"]
    title: str
    actual: str | None = None
    forecast: str | None = None


class NewsContext(BaseModel):
    recent_headlines: list[str]
    upcoming_events: list[NewsEvent]
    minutes_to_next_high_impact: int | None


class MacroContext(BaseModel):
    dxy: float
    dxy_change_pct: float
    rate_spread: float
    cot_net_position_base: float
    cot_net_position_quote: float


class ConditionCheck(BaseModel):
    met: bool
    evidence: str


class TechnicalView(BaseModel):
    bias: Literal["bullish", "bearish", "neutral"]
    setup_type: Literal["demand_zone_bounce", "supply_zone_rejection", "no_setup"]
    conditions_met: dict[str, ConditionCheck]
    key_levels: list[dict]
    entry_zone: dict
    invalidation: float
    targets: list[float]
    confidence: int = Field(ge=0, le=100)
    reasoning: str


class SentimentView(BaseModel):
    pair_strength_read: Literal["strong_bull", "mild_bull", "neutral", "mild_bear", "strong_bear"]
    currency_strength_base: int = Field(ge=-100, le=100)
    currency_strength_quote: int = Field(ge=-100, le=100)
    cot_positioning: Literal["overweight_long", "mild_long", "neutral", "mild_short", "overweight_short"]
    risk_mood: Literal["risk_on", "risk_off", "mixed"]
    key_observations: list[str]
    confidence: int = Field(ge=0, le=100)
    reasoning: str


class FundamentalView(BaseModel):
    sentiment: str
    event_risk: Literal["none", "low", "medium", "high", "extreme"]
    key_drivers: list[str]
    time_horizon: Literal["intraday", "swing", "positional"]
    confidence: int = Field(ge=0, le=100)
    reasoning: str


class RiskView(BaseModel):
    allow_trade: bool
    max_position_size: float
    risk_amount_usd: float
    r_multiple_to_first_target: float
    concerns: list[str]
    reasoning: str


class Signal(BaseModel):
    pair: str
    timeframe: str
    action: Literal["buy", "sell", "hold"]
    setup_type: str
    conditions_met: dict[str, ConditionCheck]
    entry: float | None
    stop_loss: float | None
    take_profit_1: float | None
    take_profit_2: float | None
    position_size: float
    confluence_score: int = Field(ge=0, le=100)
    confluence_breakdown: dict
    gate_result: Literal["passed", "fundamental_veto", "no_valid_setup", "risk_blocked", "score_too_low"]
    summary: str
    full_reasoning: str
    invalidation_conditions: list[str]
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Lesson(BaseModel):
    outcome: Literal["win", "loss", "breakeven"]
    r_multiple: float
    setup_type: str
    regime_tag: str
    pair: str
    what_worked: list[str]
    what_failed: list[str]
    key_feature: str
    surprise_factor: int = Field(ge=0, le=100)
    actionable_lesson: str
    news_impact: str
    tags: list[str]
