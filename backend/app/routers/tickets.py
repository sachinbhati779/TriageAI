"""Ticket analysis and management endpoints."""
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel

from app.database import get_db
from app.models import Ticket, Policy, RuleAuditLog
from app.ai_engine import full_analysis, classify_text, analyze_sentiment, assign_severity

router = APIRouter(prefix="/api", tags=["tickets"])

SLA_THRESHOLDS = {
    "Sev-1": timedelta(hours=4),
    "Sev-2": timedelta(hours=24),
    "Sev-3": timedelta(hours=72),
}


class TicketInput(BaseModel):
    text: str


class TicketResponse(BaseModel):
    id: int | None = None
    category: str
    severity: str
    sentiment_score: float
    sentiment: str = "neutral"
    routed_to: str
    policy_triggered: str | None
    confidence: float
    reason: str = ""


@router.post("/analyze-ticket", response_model=TicketResponse)
async def analyze_ticket(payload: TicketInput, db: AsyncSession = Depends(get_db)):
    """Analyze customer text and create a triaged ticket."""
    # Fetch active policies
    result = await db.execute(
        select(Policy).where(Policy.is_active == True)
    )
    policies = result.scalars().all()
    policy_dicts = [
        {"id": p.id, "rule_condition": p.rule_condition, "rule_action": p.rule_action, "priority": p.priority}
        for p in policies
    ]

    # Run AI analysis
    analysis = full_analysis(payload.text, policy_dicts)

    # Calculate SLA deadline
    now = datetime.now(timezone.utc)
    sla_delta = SLA_THRESHOLDS.get(analysis["severity"], timedelta(hours=72))
    sla_deadline = now + sla_delta

    # Save ticket
    ticket = Ticket(
        text=payload.text,
        category=analysis["category"],
        severity=analysis["severity"],
        sentiment_score=analysis["sentiment_score"],
        routed_to=analysis["routed_to"],
        policy_triggered=analysis["policy_triggered"],
        confidence=analysis["confidence"],
        sla_deadline=sla_deadline,
    )
    db.add(ticket)
    await db.commit()
    await db.refresh(ticket)

    # ── Audit Log: log if a policy override was applied ──
    if analysis.get("policy_triggered"):
        # Compute what severity would have been WITHOUT the policy override
        category_raw, _ = classify_text(payload.text)
        sentiment_raw = analyze_sentiment(payload.text)
        severity_without_policy = assign_severity(payload.text, sentiment_raw, category_raw, None)

        audit_entry = RuleAuditLog(
            ticket_id=ticket.id,
            rule_id=analysis.get("policy_rule_id"),
            rule_name=analysis["policy_triggered"],
            original_severity=severity_without_policy,
            overridden_severity=analysis["severity"] if analysis["severity"] != severity_without_policy else None,
            original_category=category_raw,
            overridden_category=analysis["category"] if analysis["category"] != category_raw else None,
        )
        db.add(audit_entry)
        await db.commit()

    return TicketResponse(
        id=ticket.id,
        category=analysis["category"],
        severity=analysis["severity"],
        sentiment_score=analysis["sentiment_score"],
        sentiment=analysis.get("sentiment", "neutral"),
        routed_to=analysis["routed_to"],
        policy_triggered=analysis["policy_triggered"],
        confidence=analysis["confidence"],
        reason=analysis.get("reason", ""),
    )


@router.get("/tickets")
async def list_tickets(
    severity: str | None = None,
    category: str | None = None,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
):
    """List tickets with optional filters."""
    query = select(Ticket).order_by(Ticket.created_at.desc()).limit(limit)
    if severity:
        query = query.where(Ticket.severity == severity)
    if category:
        query = query.where(Ticket.category == category)
    result = await db.execute(query)
    tickets = result.scalars().all()
    return [
        {
            "id": t.id,
            "text": t.text[:200],
            "category": t.category,
            "severity": t.severity,
            "sentiment_score": t.sentiment_score,
            "routed_to": t.routed_to,
            "policy_triggered": t.policy_triggered,
            "confidence": t.confidence,
            "status": t.status,
            "sla_deadline": t.sla_deadline.isoformat() if t.sla_deadline else None,
            "created_at": t.created_at.isoformat() if t.created_at else None,
        }
        for t in tickets
    ]
