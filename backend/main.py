"""
Decisio – FastAPI Main Application
Entry point for the backend API server.
"""
import logging
import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Add project root to path so imports work regardless of where uvicorn is started
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from backend.app.config import settings
from backend.app.database import engine, Base
from backend.app.routers import executive, vendors, inventory, procurement, recommendations, predictive
from backend.etl.pipeline import run_pipeline

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("logs/api.log", mode="a", encoding="utf-8"),
    ],
)
logger = logging.getLogger("decisio")


# ---------------------------------------------------------------------------
# Lifespan — run ETL once on startup if DB is empty
# ---------------------------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"Decisio {settings.app_version} starting up")
    Base.metadata.create_all(bind=engine)

    # Auto-run ETL if no data exists yet
    from backend.app.database import SessionLocal
    from backend.app.models.vendor import KPISnapshot
    with SessionLocal() as db:
        count = db.query(KPISnapshot).count()
    if count == 0:
        logger.info("No data found — running ETL pipeline on startup...")
        try:
            result = run_pipeline()
            logger.info(f"ETL pipeline completed: {result}")
            # Generate initial recommendations
            from backend.app.database import SessionLocal
            from backend.app.services.recommendation_service import generate_all_recommendations
            with SessionLocal() as db:
                generate_all_recommendations(db)
        except Exception as e:
            logger.error(f"ETL pipeline failed on startup: {e}", exc_info=True)

    yield
    logger.info("Decisio shutting down.")


# ---------------------------------------------------------------------------
# Application
# ---------------------------------------------------------------------------
app = FastAPI(
    title="Decisio – Enterprise Vendor Intelligence API",
    description=(
        "Backend API for the Decisio decision support platform. "
        "Provides vendor analytics, inventory intelligence, procurement insights, "
        "and AI-driven recommendations."
    ),
    version=settings.app_version,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS — allow Streamlit frontend to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(executive.router, prefix=settings.api_prefix)
app.include_router(vendors.router, prefix=settings.api_prefix)
app.include_router(inventory.router, prefix=settings.api_prefix)
app.include_router(procurement.router, prefix=settings.api_prefix)
app.include_router(recommendations.router, prefix=settings.api_prefix)
app.include_router(predictive.router, prefix=settings.api_prefix)


@app.get("/", tags=["Health"])
def root():
    return {
        "app": settings.app_name,
        "version": settings.app_version,
        "status": "operational",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
def health():
    return {"status": "healthy"}


@app.post("/api/v1/pipeline/run", tags=["Pipeline"])
def trigger_pipeline():
    """Manually trigger the ETL pipeline and recommendation generation."""
    result = run_pipeline()
    from backend.app.database import SessionLocal
    from backend.app.services.recommendation_service import generate_all_recommendations
    with SessionLocal() as db:
        recs = generate_all_recommendations(db)
    result["recommendations_generated"] = len(recs)
    return result
