"""Database models. Signals, trades, outcomes, lessons, halts, reviews."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, JSON, Text
from sqlalchemy.dialects.postgresql import UUID
from pgvector.sqlalchemy import Vector
import uuid
from src.storage.db import Base


class Signal(Base):
    __tablename__ = "signals"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    pair = Column(String, index=True)
    timeframe = Column(String)
    action = Column(String)
    setup_type = Column(String, index=True)
    confluence_score = Column(Integer)
    snapshot = Column(JSON)
    technical_view = Column(JSON)
    fundamental_view = Column(JSON)
    sentiment_view = Column(JSON)
    risk_view = Column(JSON)
    final_signal = Column(JSON)
    regime_tag = Column(String, index=True)
    was_taken = Column(Boolean, default=False)
    was_overridden = Column(Boolean, default=False)
    override_reason = Column(Text, nullable=True)


class Trade(Base):
    __tablename__ = "trades"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    signal_id = Column(UUID(as_uuid=True), ForeignKey("signals.id"))
    broker_order_id = Column(String)
    opened_at = Column(DateTime, default=datetime.utcnow, index=True)
    entry = Column(Float)
    stop_loss = Column(Float)
    take_profit = Column(Float)
    units = Column(Integer)
    direction = Column(String)
    status = Column(String, default="open")


class Outcome(Base):
    __tablename__ = "outcomes"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    trade_id = Column(UUID(as_uuid=True), ForeignKey("trades.id"))
    closed_at = Column(DateTime, default=datetime.utcnow)
    exit_price = Column(Float)
    pnl = Column(Float)
    r_multiple = Column(Float)
    mae = Column(Float)
    mfe = Column(Float)
    exit_reason = Column(String)


class Lesson(Base):
    __tablename__ = "lessons"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    signal_id = Column(UUID(as_uuid=True), ForeignKey("signals.id"))
    outcome_id = Column(UUID(as_uuid=True), ForeignKey("outcomes.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    pair = Column(String, index=True)
    setup_type = Column(String, index=True)
    regime_tag = Column(String, index=True)
    lesson_text = Column(Text)
    actionable_lesson = Column(Text)
    tags = Column(JSON)
    embedding = Column(Vector(1024))


class Halt(Base):
    __tablename__ = "halts"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ts = Column(DateTime, default=datetime.utcnow, index=True)
    rule = Column(String)
    reason = Column(Text)
    context_json = Column(JSON)


class SystemReview(Base):
    __tablename__ = "system_reviews"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at = Column(DateTime, default=datetime.utcnow)
    period_start = Column(DateTime)
    period_end = Column(DateTime)
    review_json = Column(JSON)
