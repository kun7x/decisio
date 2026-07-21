"""
Decisio – Vendor Analytics Router
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..services import vendor_service

router = APIRouter(prefix="/vendors", tags=["Vendor Analytics"])


@router.get("/scorecards")
def get_scorecards(limit: int = Query(50, le=200), db: Session = Depends(get_db)):
    return vendor_service.get_vendor_scorecards(db, limit=limit)


@router.get("/ranking")
def get_ranking(db: Session = Depends(get_db)):
    return vendor_service.get_vendor_ranking(db)


@router.get("/risk-distribution")
def get_risk_distribution(db: Session = Depends(get_db)):
    return vendor_service.get_risk_distribution(db)


@router.get("/top-risk")
def get_top_risk(limit: int = Query(10, le=50), db: Session = Depends(get_db)):
    return vendor_service.get_top_vendors_by_risk(db, limit=limit)


@router.get("/abc-distribution")
def get_abc(db: Session = Depends(get_db)):
    return vendor_service.get_abc_distribution(db)
