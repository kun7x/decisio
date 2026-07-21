"""
Decisio – Recommendations Router
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..services import recommendation_service

router = APIRouter(prefix="/recommendations", tags=["Recommendations"])


@router.post("/generate")
def generate(db: Session = Depends(get_db)):
    """Trigger recommendation generation from analytics signals."""
    recs = recommendation_service.generate_all_recommendations(db)
    return {"generated": len(recs), "recommendations": recs}


@router.get("/")
def get_recs(
    category: str = Query(None),
    priority: str = Query(None),
    db: Session = Depends(get_db),
):
    return recommendation_service.get_recommendations(db, category=category, priority=priority)
