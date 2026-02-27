"""Dashboard metrics and demo simulation endpoints."""
import random
from datetime import datetime, timedelta, timezone, date
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.database import get_db
from app.models import Ticket, Metric
from app.ai_engine import full_analysis

router = APIRouter(prefix="/api", tags=["dashboard"])

DEMO_TEXTS = [
    "I was charged twice for my order and nobody is responding to my emails. This is fraud!",
    "My package has been delayed for 2 weeks. When will it arrive?",
    "The app keeps crashing every time I try to check out. Extremely frustrated!",
    "How do I return an item that doesn't fit?",
    "I think it would be great if you added a wishlist feature to the app.",
    "I received a damaged product and I want a full refund immediately!",
    "Where can I find your size guide for shoes?",
    "The customer service agent was incredibly rude and unhelpful.",
    "My refund has been pending for 15 days. This is unacceptable!",
    "Could you consider adding more payment options like Apple Pay?",
    "I never received my order but it shows as delivered. This is theft!",
    "What are your store hours during the holidays?",
    "The quality of your products has really gone downhill. Very disappointed.",
    "I'd suggest improving the search filters on your website.",
    "URGENT: My credit card information may have been compromised on your site!",
    "How do I cancel my subscription?",
    "Your new collection is amazing! When will you restock the sold out items?",
    "I've been waiting on hold for 45 minutes. This is terrible service!",
    "The tracking number you gave me shows invalid. Lost package?",
    "It would be helpful if you sent order confirmation texts, not just emails.",
]


@router.get("/dashboard-metrics")
async def get_metrics(db: AsyncSession = Depends(get_db)):
    """Get dashboard KPI metrics."""
    # Total tickets
    total = await db.execute(select(func.count(Ticket.id)))
    total_count = total.scalar() or 0

    # Severity counts
    sev1 = await db.execute(
        select(func.count(Ticket.id)).where(Ticket.severity == "Sev-1")
    )
    sev1_count = sev1.scalar() or 0

    sev2 = await db.execute(
        select(func.count(Ticket.id)).where(Ticket.severity == "Sev-2")
    )
    sev2_count = sev2.scalar() or 0

    sev3 = await db.execute(
        select(func.count(Ticket.id)).where(Ticket.severity == "Sev-3")
    )
    sev3_count = sev3.scalar() or 0

    # SLA breach risk — tickets within 25% of SLA deadline
    now = datetime.now(timezone.utc)
    at_risk = await db.execute(
        select(func.count(Ticket.id)).where(
            Ticket.status == "Open",
            Ticket.sla_deadline != None,
            Ticket.sla_deadline <= now + timedelta(hours=2),
        )
    )
    at_risk_count = at_risk.scalar() or 0
    sla_risk_pct = round((at_risk_count / max(total_count, 1)) * 100, 1)

    # Category distribution
    categories = {}
    for cat in ["Problem", "Query", "Improvement"]:
        result = await db.execute(
            select(func.count(Ticket.id)).where(Ticket.category == cat)
        )
        categories[cat] = result.scalar() or 0

    return {
        "total_tickets": total_count,
        "sev1_count": sev1_count,
        "sev2_count": sev2_count,
        "sev3_count": sev3_count,
        "sla_risk_percentage": sla_risk_pct,
        "at_risk_tickets": at_risk_count,
        "categories": categories,
    }


@router.get("/dashboard/trend")
async def get_trend(db: AsyncSession = Depends(get_db)):
    """Get 7-day ticket trend data."""
    now = datetime.now(timezone.utc)
    trend = []

    for i in range(6, -1, -1):
        day = (now - timedelta(days=i)).date()
        day_start = datetime.combine(day, datetime.min.time()).replace(tzinfo=timezone.utc)
        day_end = day_start + timedelta(days=1)

        total = await db.execute(
            select(func.count(Ticket.id)).where(
                Ticket.created_at >= day_start,
                Ticket.created_at < day_end,
            )
        )
        sev1 = await db.execute(
            select(func.count(Ticket.id)).where(
                Ticket.created_at >= day_start,
                Ticket.created_at < day_end,
                Ticket.severity == "Sev-1",
            )
        )

        trend.append({
            "date": day.isoformat(),
            "total": total.scalar() or 0,
            "sev1": sev1.scalar() or 0,
        })

    return {"trend": trend}


@router.get("/dashboard/recent-tickets")
async def get_recent_tickets(limit: int = 10, db: AsyncSession = Depends(get_db)):
    """Get most recent tickets for live feed."""
    result = await db.execute(
        select(Ticket).order_by(Ticket.created_at.desc()).limit(limit)
    )
    tickets = result.scalars().all()
    return [
        {
            "id": t.id,
            "text": t.text[:120] + ("..." if len(t.text) > 120 else ""),
            "category": t.category,
            "severity": t.severity,
            "routed_to": t.routed_to,
            "created_at": t.created_at.isoformat() if t.created_at else None,
        }
        for t in tickets
    ]


@router.post("/demo/simulate")
async def simulate_ticket(db: AsyncSession = Depends(get_db)):
    """Generate a random demo ticket for simulation mode."""
    text = random.choice(DEMO_TEXTS)

    # Fetch policies
    from app.models import Policy
    result = await db.execute(select(Policy).where(Policy.is_active == True))
    policies = result.scalars().all()
    policy_dicts = [
        {"rule_condition": p.rule_condition, "rule_action": p.rule_action, "priority": p.priority}
        for p in policies
    ]

    analysis = full_analysis(text, policy_dicts)

    sla_delta = {"Sev-1": timedelta(hours=4), "Sev-2": timedelta(hours=24), "Sev-3": timedelta(hours=72)}
    now = datetime.now(timezone.utc)

    ticket = Ticket(
        text=text,
        category=analysis["category"],
        severity=analysis["severity"],
        sentiment_score=analysis["sentiment_score"],
        routed_to=analysis["routed_to"],
        policy_triggered=analysis["policy_triggered"],
        confidence=analysis["confidence"],
        sla_deadline=now + sla_delta.get(analysis["severity"], timedelta(hours=72)),
    )
    db.add(ticket)
    await db.commit()
    await db.refresh(ticket)

    return {
        "id": ticket.id,
        "text": text[:120],
        "category": analysis["category"],
        "severity": analysis["severity"],
        "sentiment_score": analysis["sentiment_score"],
        "routed_to": analysis["routed_to"],
        "policy_triggered": analysis["policy_triggered"],
        "confidence": analysis["confidence"],
    }
