"""
Decisio – Predictive Analytics Router
Exposes ML model forecasts and risk predictions.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..services import ml_service

router = APIRouter(prefix="/predictive", tags=["Predictive Analytics"])


@router.get("/forecast/demand")
def get_demand_forecast(limit: int = 10, db: Session = Depends(get_db)):
    """
    Get 30/60/90 day demand forecasts for the top-selling items.
    """
    return ml_service.get_demand_forecast(db, limit)


@router.get("/forecast/delay")
def get_delivery_delays(limit: int = 20, db: Session = Depends(get_db)):
    """
    Get the predicted probability of delivery delays for active vendors.
    """
    return ml_service.get_delivery_delays(db, limit)
