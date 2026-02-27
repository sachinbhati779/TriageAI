"""Policy management endpoints."""
from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel

from app.database import get_db
from app.models import Policy
from app.rule_engine import extract_rules_from_text, extract_text_from_pdf

router = APIRouter(prefix="/api", tags=["policies"])


class PolicyCreate(BaseModel):
    rule_condition: str
    rule_action: str
    priority: int = 5


@router.post("/upload-policy")
async def upload_policy(file: UploadFile = File(...), db: AsyncSession = Depends(get_db)):
    """Upload a PDF or text file and extract policy rules."""
    content = await file.read()

    if file.filename and file.filename.lower().endswith(".pdf"):
        text = extract_text_from_pdf(content)
    else:
        text = content.decode("utf-8", errors="ignore")

    # Extract rules
    rules = extract_rules_from_text(text)

    # Save to DB
    saved_rules = []
    for rule in rules:
        policy = Policy(
            rule_condition=rule["rule_condition"],
            rule_action=rule["rule_action"],
            priority=rule["priority"],
        )
        db.add(policy)
        saved_rules.append(rule)

    await db.commit()

    return {
        "message": f"Extracted {len(saved_rules)} rules from {file.filename}",
        "extracted_text_preview": text[:500],
        "rules": saved_rules,
    }


@router.get("/policies")
async def list_policies(db: AsyncSession = Depends(get_db)):
    """List all active policy rules."""
    result = await db.execute(
        select(Policy).where(Policy.is_active == True).order_by(Policy.priority.desc())
    )
    policies = result.scalars().all()
    return [
        {
            "id": p.id,
            "rule_condition": p.rule_condition,
            "rule_action": p.rule_action,
            "priority": p.priority,
            "is_active": p.is_active,
        }
        for p in policies
    ]


@router.post("/policies")
async def create_policy(payload: PolicyCreate, db: AsyncSession = Depends(get_db)):
    """Create a manual policy rule."""
    policy = Policy(
        rule_condition=payload.rule_condition,
        rule_action=payload.rule_action,
        priority=payload.priority,
    )
    db.add(policy)
    await db.commit()
    await db.refresh(policy)
    return {
        "id": policy.id,
        "rule_condition": policy.rule_condition,
        "rule_action": policy.rule_action,
        "priority": policy.priority,
    }


@router.delete("/policies/{policy_id}")
async def delete_policy(policy_id: int, db: AsyncSession = Depends(get_db)):
    """Deactivate a policy rule."""
    result = await db.execute(select(Policy).where(Policy.id == policy_id))
    policy = result.scalar_one_or_none()
    if not policy:
        return {"error": "Policy not found"}
    policy.is_active = False
    await db.commit()
    return {"message": "Policy deactivated"}
