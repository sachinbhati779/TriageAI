"""SQLAlchemy database models."""
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, Date, ForeignKey
from sqlalchemy.sql import func
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default="Agent")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)
    text = Column(Text, nullable=False)
    category = Column(String(30), nullable=False, index=True)
    severity = Column(String(10), nullable=False, index=True)
    sentiment_score = Column(Float, nullable=False)
    routed_to = Column(String(100), nullable=False)
    policy_triggered = Column(String(255), nullable=True)
    confidence = Column(Float, nullable=False)
    status = Column(String(20), default="Open", index=True)
    sla_deadline = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class Policy(Base):
    __tablename__ = "policies"

    id = Column(Integer, primary_key=True, index=True)
    rule_condition = Column(Text, nullable=False)
    rule_action = Column(Text, nullable=False)
    priority = Column(Integer, default=1)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class Metric(Base):
    __tablename__ = "metrics"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, unique=True, nullable=False, index=True)
    total_tickets = Column(Integer, default=0)
    sev1_count = Column(Integer, default=0)
    sev2_count = Column(Integer, default=0)
    sev3_count = Column(Integer, default=0)
    sla_breach_rate = Column(Float, default=0.0)


class RuleAuditLog(Base):
    """Tracks every policy rule override applied during ticket triage."""
    __tablename__ = "rule_audit_log"

    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(Integer, ForeignKey("tickets.id"), nullable=False, index=True)
    rule_id = Column(Integer, ForeignKey("policies.id"), nullable=True)
    rule_name = Column(String(255), nullable=False)
    original_severity = Column(String(10), nullable=True)
    overridden_severity = Column(String(10), nullable=True)
    original_category = Column(String(30), nullable=True)
    overridden_category = Column(String(30), nullable=True)
    triggered_at = Column(DateTime(timezone=True), server_default=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

