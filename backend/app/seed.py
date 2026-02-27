"""Seed database with demo data — sample tickets, policies, and users."""
import asyncio
import random
from datetime import datetime, timedelta, timezone
from app.database import engine, async_session, Base
from app.models import User, Ticket, Policy
from app.auth import hash_password
from app.ai_engine import full_analysis

SAMPLE_COMPLAINTS = [
    "I was charged twice for order #45892 and nobody is responding to my emails. This feels like fraud.",
    "My refund has been pending for 15 days now. This is completely unacceptable!",
    "The laptop I received is damaged — the screen is cracked. I need an immediate replacement.",
    "Your delivery driver was extremely rude and threw my package at the door.",
    "URGENT: My account has been hacked and unauthorized purchases were made!",
    "I've been waiting on hold for over an hour. Your customer service is terrible.",
    "The product quality has really declined. Very disappointed with my last 3 orders.",
    "I received the wrong item. I ordered a blue dress but got a red one instead.",
    "My package shows as delivered but I never received it. Someone must have stolen it.",
    "The promo code SAVE20 isn't working and expires today. Very frustrated!",
    "I was harassed by your in-store staff when I tried to make a return.",
    "Your website crashed during the flash sale and I lost items in my cart!",
    "I've been a loyal customer for 5 years and the service quality keeps getting worse.",
    "The food items I ordered arrived expired. This is a serious health risk!",
    "My subscription was renewed without my consent. I want a full refund.",
    "The warranty claim I filed 3 weeks ago still hasn't been processed.",
    "Your app keeps crashing on my phone every time I try to track my order.",
    "I was overcharged $50 on my last bill and nobody can explain why.",
    "The product description was misleading. This is false advertising!",
    "My order has been stuck in transit for 10 days with no updates.",
]

SAMPLE_QUERIES = [
    "How do I track my order #78234?",
    "What is your return policy for electronics?",
    "Can you tell me when the next sale will be?",
    "Where is the nearest store location in San Francisco?",
    "How do I update my shipping address on an existing order?",
    "What payment methods do you accept?",
    "Is there a student discount available?",
    "How long does standard shipping usually take?",
    "Can I change the size of an item I already ordered?",
    "What are your customer service hours on weekends?",
]

SAMPLE_IMPROVEMENTS = [
    "It would be great if you added a wishlist feature to the mobile app.",
    "I suggest adding more payment options like Apple Pay and Google Pay.",
    "The search filters on your website could use improvement. Please add more categories.",
    "Would love to see a live chat option for customer support instead of just email.",
    "Consider adding a loyalty rewards program for frequent customers.",
    "The checkout process has too many steps. Please simplify it.",
    "I think adding product comparison feature would be really helpful.",
    "You should add estimated delivery dates before checkout, not after.",
    "A dark mode option for the mobile app would be a nice improvement.",
    "Please consider adding more sustainable packaging options.",
]

POLICY_RULES = [
    {"rule_condition": "refund AND pending", "rule_action": "Sev-1 — Escalate to Finance for immediate processing", "priority": 10},
    {"rule_condition": "fraud OR scam OR stolen", "rule_action": "Sev-1 — Escalate to Security & Compliance immediately", "priority": 10},
    {"rule_condition": "harassment OR rude OR abusive", "rule_action": "Sev-1 — Escalate to HR & Compliance for investigation", "priority": 10},
    {"rule_condition": "health risk OR expired OR safety", "rule_action": "Sev-1 — Escalate to Safety Department immediately", "priority": 10},
    {"rule_condition": "hacked OR unauthorized", "rule_action": "Sev-1 — Escalate to Security Team for account freeze", "priority": 10},
    {"rule_condition": "charged twice OR overcharged", "rule_action": "Sev-2 — Route to Finance for billing review", "priority": 8},
    {"rule_condition": "wrong item OR damaged", "rule_action": "Sev-2 — Route to Fulfillment for replacement", "priority": 7},
    {"rule_condition": "warranty OR claim", "rule_action": "Sev-2 — Route to Returns Department for processing", "priority": 7},
    {"rule_condition": "delay OR stuck in transit", "rule_action": "Sev-2 — Route to Logistics for tracking investigation", "priority": 6},
    {"rule_condition": "promo code OR discount", "rule_action": "Sev-3 — Route to Marketing for promo verification", "priority": 4},
    {"rule_condition": "website OR app OR crash", "rule_action": "Sev-2 — Route to Technical Support for bug investigation", "priority": 6},
    {"rule_condition": "subscription OR renewal", "rule_action": "Sev-2 — Route to Account Management for review", "priority": 7},
]


async def seed_database():
    """Seed the database with demo data."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session() as db:
        # Check if already seeded
        from sqlalchemy import select, func
        count = await db.execute(select(func.count(User.id)))
        if count.scalar() > 0:
            print("Database already seeded, skipping...")
            return

        print("🌱 Seeding database...")

        # Create users
        users = [
            User(name="Admin User", email="admin@triageai.com", hashed_password=hash_password("admin123"), role="Admin"),
            User(name="Sarah Agent", email="agent@triageai.com", hashed_password=hash_password("agent123"), role="Agent"),
            User(name="Manager Kim", email="manager@triageai.com", hashed_password=hash_password("manager123"), role="Manager"),
        ]
        for u in users:
            db.add(u)
        print("  ✓ Created 3 users")

        # Create policies
        for rule in POLICY_RULES:
            db.add(Policy(**rule))
        print(f"  ✓ Created {len(POLICY_RULES)} policy rules")

        await db.commit()

        # Fetch policies for analysis
        result = await db.execute(select(Policy).where(Policy.is_active == True))
        policies = result.scalars().all()
        policy_dicts = [
            {"rule_condition": p.rule_condition, "rule_action": p.rule_action, "priority": p.priority}
            for p in policies
        ]

        # Create tickets spread over last 7 days
        all_texts = SAMPLE_COMPLAINTS + SAMPLE_QUERIES + SAMPLE_IMPROVEMENTS
        now = datetime.now(timezone.utc)

        for i, text in enumerate(all_texts):
            analysis = full_analysis(text, policy_dicts)
            days_ago = random.randint(0, 6)
            hours_ago = random.randint(0, 23)
            created = now - timedelta(days=days_ago, hours=hours_ago)

            sla_map = {"Sev-1": timedelta(hours=4), "Sev-2": timedelta(hours=24), "Sev-3": timedelta(hours=72)}
            sla_deadline = created + sla_map.get(analysis["severity"], timedelta(hours=72))

            statuses = ["Open", "Open", "Open", "In Progress", "Resolved"]
            ticket = Ticket(
                text=text,
                category=analysis["category"],
                severity=analysis["severity"],
                sentiment_score=analysis["sentiment_score"],
                routed_to=analysis["routed_to"],
                policy_triggered=analysis["policy_triggered"],
                confidence=analysis["confidence"],
                status=random.choice(statuses),
                sla_deadline=sla_deadline,
                created_at=created,
            )
            db.add(ticket)

        await db.commit()
        print(f"  ✓ Created {len(all_texts)} sample tickets")
        print("✅ Database seeded successfully!")


if __name__ == "__main__":
    asyncio.run(seed_database())
