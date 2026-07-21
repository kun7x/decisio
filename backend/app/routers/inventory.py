"""
Decisio – Inventory Intelligence Router
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..services import inventory_service

router = APIRouter(prefix="/inventory", tags=["Inventory Intelligence"])


@router.get("/alerts")
def get_alerts(db: Session = Depends(get_db)):
    return inventory_service.get_inventory_alerts(db)


@router.get("/abc")
def get_abc(db: Session = Depends(get_db)):
    return inventory_service.get_abc_analysis(db)


@router.get("/capital-at-risk")
def get_capital(db: Session = Depends(get_db)):
    return inventory_service.get_capital_at_risk(db)
