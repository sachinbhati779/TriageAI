"""Audit Log router — query rule override history with pagination."""
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from pydantic import BaseModel, ConfigDict
from typing import Optional

from app.database import get_db
from app.models import RuleAuditLog

router = APIRouter(prefix="/api", tags=["audit"])


class AuditLogResponse(BaseModel):
    """Single audit log entry."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    ticket_id: int
    rule_id: int | None
    rule_name: str
    original_severity: str | None
    overridden_severity: str | None
    original_category: str | None
    overridden_category: str | None
    triggered_at: str | None
    created_at: str | None


class PaginatedAuditResponse(BaseModel):
    """Paginated list of audit log entries."""
    logs: list[AuditLogResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


@router.get("/audit-log", response_model=PaginatedAuditResponse)
async def get_audit_logs(
    ticket_id: Optional[int] = Query(None, description="Filter by ticket ID"),
    rule_id: Optional[int] = Query(None, description="Filter by policy rule ID"),
    from_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    to_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Results per page"),
    db: AsyncSession = Depends(get_db),
):
    """
    Retrieve rule override audit logs with filtering and pagination.

    - **ticket_id**: Filter logs for a specific ticket
    - **rule_id**: Filter logs for a specific policy rule
    - **from_date**: Start date filter (YYYY-MM-DD)
    - **to_date**: End date filter (YYYY-MM-DD)
    - **page**: Page number (1-indexed)
    - **page_size**: Number of results per page (max 100)
    """
    conditions = []

    if ticket_id is not None:
        conditions.append(RuleAuditLog.ticket_id == ticket_id)

    if rule_id is not None:
        conditions.append(RuleAuditLog.rule_id == rule_id)

    if from_date:
        try:
            start = datetime.strptime(from_date, "%Y-%m-%d").replace(tzinfo=timezone.utc)
            conditions.append(RuleAuditLog.triggered_at >= start)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid from_date format: '{from_date}'. Expected YYYY-MM-DD.",
            )

    if to_date:
        try:
            end = datetime.strptime(to_date, "%Y-%m-%d").replace(
                hour=23, minute=59, second=59, tzinfo=timezone.utc
            )
            conditions.append(RuleAuditLog.triggered_at <= end)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid to_date format: '{to_date}'. Expected YYYY-MM-DD.",
            )

    # Count total matching records
    count_query = select(func.count(RuleAuditLog.id))
    if conditions:
        count_query = count_query.where(and_(*conditions))
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    # Fetch paginated results
    offset = (page - 1) * page_size
    query = (
        select(RuleAuditLog)
        .order_by(RuleAuditLog.triggered_at.desc())
        .offset(offset)
        .limit(page_size)
    )
    if conditions:
        query = query.where(and_(*conditions))

    result = await db.execute(query)
    logs = result.scalars().all()

    total_pages = max(1, (total + page_size - 1) // page_size)

    return PaginatedAuditResponse(
        logs=[
            AuditLogResponse(
                id=log.id,
                ticket_id=log.ticket_id,
                rule_id=log.rule_id,
                rule_name=log.rule_name,
                original_severity=log.original_severity,
                overridden_severity=log.overridden_severity,
                original_category=log.original_category,
                overridden_category=log.overridden_category,
                triggered_at=log.triggered_at.isoformat() if log.triggered_at else None,
                created_at=log.created_at.isoformat() if log.created_at else None,
            )
            for log in logs
        ],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )
