"""FastAPI main application — Triage AI Backend."""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db
from app.seed import seed_database
from app.routers import tickets, policies, dashboard, auth_router, audit


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database, seed demo data, and warm up LLM on startup."""
    await init_db()
    await seed_database()
    # Pre-load the Ollama model into memory for faster first inference
    try:
        from app.llm_engine import warmup_model
        warmup_model()
    except Exception:
        pass  # Ollama may not be running; keyword engine will handle it
    yield


app = FastAPI(
    title="Triage AI — Enterprise Customer Triage Engine",
    description="AI-powered operational governance engine for customer input triage",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(tickets.router)
app.include_router(policies.router)
app.include_router(dashboard.router)
app.include_router(auth_router.router)
app.include_router(audit.router)


@app.get("/")
async def root():
    return {
        "name": "Triage AI",
        "description": "Enterprise Customer Triage Engine",
        "version": "1.0.0",
        "endpoints": {
            "analyze": "POST /api/analyze-ticket",
            "policies": "GET /api/policies",
            "metrics": "GET /api/dashboard-metrics",
            "docs": "GET /docs",
        },
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}
