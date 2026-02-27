"""Tests for the Rule Override Audit Log — Improvement #2."""
import pytest
from httpx import AsyncClient


pytestmark = pytest.mark.asyncio


async def test_audit_log_empty(client: AsyncClient):
    """GET /api/audit-log returns 200 with empty results when no overrides exist."""
    resp = await client.get("/api/audit-log")
    assert resp.status_code == 200

    data = resp.json()
    assert data["logs"] == []
    assert data["total"] == 0
    assert data["page"] == 1
    assert data["total_pages"] == 1


async def test_audit_log_created_on_ticket_analysis(client: AsyncClient):
    """Submitting a complaint that triggers a policy rule must create an audit log entry."""
    # This text matches the "fraud OR scam OR stolen" policy rule
    ticket_resp = await client.post(
        "/api/analyze-ticket",
        json={"text": "My account has been hacked and I suspect fraud on my card"},
    )
    assert ticket_resp.status_code == 200
    ticket = ticket_resp.json()
    ticket_id = ticket["id"]

    # The audit log should now have at least one entry for this ticket
    audit_resp = await client.get(f"/api/audit-log?ticket_id={ticket_id}")
    assert audit_resp.status_code == 200

    data = audit_resp.json()
    assert data["total"] >= 1
    log = data["logs"][0]
    assert log["ticket_id"] == ticket_id
    assert log["rule_name"] is not None
    assert len(log["rule_name"]) > 0


async def test_audit_log_filter_by_ticket_id(client: AsyncClient):
    """Filtering by ticket_id returns only matching audit log entries."""
    # Create two different tickets that trigger policies
    resp1 = await client.post(
        "/api/analyze-ticket",
        json={"text": "This is clearly a scam and I want action taken!"},
    )
    ticket_id_1 = resp1.json()["id"]

    resp2 = await client.post(
        "/api/analyze-ticket",
        json={"text": "My refund has been pending for weeks, please process it"},
    )
    ticket_id_2 = resp2.json()["id"]

    # Filter for ticket 1 only
    audit_resp = await client.get(f"/api/audit-log?ticket_id={ticket_id_1}")
    data = audit_resp.json()
    for log in data["logs"]:
        assert log["ticket_id"] == ticket_id_1

    # Filter for ticket 2 only
    audit_resp2 = await client.get(f"/api/audit-log?ticket_id={ticket_id_2}")
    data2 = audit_resp2.json()
    for log in data2["logs"]:
        assert log["ticket_id"] == ticket_id_2


async def test_audit_log_invalid_date_format(client: AsyncClient):
    """Passing invalid date format returns HTTP 400."""
    resp = await client.get("/api/audit-log?from_date=not-a-date")
    assert resp.status_code == 400
    assert "Invalid" in resp.json()["detail"]


async def test_audit_log_pagination(client: AsyncClient):
    """page_size parameter limits results correctly."""
    resp = await client.get("/api/audit-log?page_size=1&page=1")
    assert resp.status_code == 200
    data = resp.json()
    assert data["page"] == 1
    assert data["page_size"] == 1
    assert len(data["logs"]) <= 1
