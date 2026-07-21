"""
Decisio – Procurement Analytics Router
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..services import procurement_service

router = APIRouter(prefix="/procurement", tags=["Procurement Analytics"])


@router.get("/summary")
def get_summary(db: Session = Depends(get_db)):
    return procurement_service.get_procurement_summary(db)


@router.get("/cost-optimization")
def get_cost_opt(db: Session = Depends(get_db)):
    return procurement_service.get_cost_optimization_opportunities(db)


@router.get("/spend-by-abc")
def get_spend(db: Session = Depends(get_db)):
    return procurement_service.get_spend_by_abc(db)


@router.get("/bulk-pricing")
def get_bulk(db: Session = Depends(get_db)):
    return procurement_service.get_bulk_pricing_analysis(db)
