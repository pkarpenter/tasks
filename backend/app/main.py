"""FastAPI application entry point.

Initializes CORS, registers routers, and seeds the database on startup.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.session import engine, SessionLocal, Base
from app.models.models import HCP, Interaction
from app.routers import chat, interaction, hcp


def seed_database():
    """Seed the database with sample HCPs if empty."""
    db = SessionLocal()
    try:
        if db.query(HCP).count() == 0:
            sample_hcps = [
                HCP(name="Dr. Sarah Chen", specialty="Oncology"),
                HCP(name="Dr. James Wilson", specialty="Cardiology"),
                HCP(name="Dr. Priya Sharma", specialty="Neurology"),
                HCP(name="Dr. Michael Roberts", specialty="Internal Medicine"),
                HCP(name="Dr. Emily Zhang", specialty="Endocrinology"),
                HCP(name="Dr. David Kim", specialty="Pulmonology"),
                HCP(name="Dr. Lisa Anderson", specialty="Rheumatology"),
                HCP(name="Dr. Robert Martinez", specialty="Gastroenterology"),
            ]
            db.add_all(sample_hcps)
            db.commit()
            print(f"Seeded {len(sample_hcps)} HCPs")
        else:
            print(f"Database already has {db.query(HCP).count()} HCPs")
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create tables and seed data on startup."""
    Base.metadata.create_all(bind=engine)
    print("Database tables created")
    seed_database()
    yield


app = FastAPI(
    title="HCP CRM - AI Interaction Logger",
    description="AI-first CRM for logging HCP interactions via chat",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — allow frontend dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:3000", "http://127.0.0.1:5173", "http://127.0.0.1:5174"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(chat.router)
app.include_router(interaction.router)
app.include_router(hcp.router)


@app.get("/")
async def root():
    return {"message": "HCP CRM API is running", "docs": "/docs"}
