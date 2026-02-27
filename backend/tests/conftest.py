"""Shared test fixtures for Triage AI backend tests."""
import asyncio
import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from app.database import Base, get_db
from app.main import app
from app.models import Policy


@pytest.fixture(scope="session")
def event_loop():
    """Create a single event loop for the entire test session."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture
async def db_session():
    """Create a fresh in-memory SQLite database for each test."""
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:", echo=False
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )

    async with session_factory() as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture
async def seeded_db(db_session: AsyncSession):
    """Seed the test database with sample policy rules."""
    policies = [
        Policy(
            rule_condition="fraud OR scam OR stolen",
            rule_action="Sev-1 — Escalate to Security & Compliance immediately",
            priority=10,
        ),
        Policy(
            rule_condition="refund AND pending",
            rule_action="Sev-1 — Escalate to Finance for immediate processing",
            priority=10,
        ),
        Policy(
            rule_condition="wrong item OR damaged",
            rule_action="Sev-2 — Route to Fulfillment for replacement",
            priority=7,
        ),
    ]
    for p in policies:
        db_session.add(p)
    await db_session.commit()
    return db_session


@pytest_asyncio.fixture
async def client(seeded_db: AsyncSession):
    """Create an httpx AsyncClient that uses the test database."""

    async def _override_get_db():
        yield seeded_db

    app.dependency_overrides[get_db] = _override_get_db
    transport = ASGITransport(app=app)  # type: ignore[arg-type]
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()
