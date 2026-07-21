"""
Decisio – Executive Dashboard Router
KPI endpoints for the executive summary view.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.vendor import KPISnapshot

router = APIRouter(prefix="/executive", tags=["Executive Dashboard"])


@router.get("/kpis")
def get_kpis(db: Session = Depends(get_db)):
    """Returns the latest executive KPI snapshot."""
    snap = (
        db.query(KPISnapshot)
        .order_by(KPISnapshot.snapshot_date.desc())
        .first()
    )
    if not snap:
        return {"error": "No KPI data available. Run the ETL pipeline first."}

    import math

    def safe_val(v):
        if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
            return 0.0
        return v

    return {
        "total_spend": safe_val(round(snap.total_spend or 0, 2)),
        "total_sales": safe_val(round(snap.total_sales or 0, 2)),
        "active_vendors": snap.active_vendors,
        "avg_profit_margin": safe_val(round(snap.avg_profit_margin or 0, 2)),
        "avg_risk_score": safe_val(round(snap.avg_risk_score or 0, 4)),
        "total_unsold_inventory": safe_val(round(snap.total_unsold_inventory or 0, 2)),
        "total_freight_cost": safe_val(round(snap.total_freight_cost or 0, 2)),
        "high_risk_vendor_count": snap.high_risk_vendor_count,
        "overstock_product_count": snap.overstock_product_count,
        "stockout_risk_count": snap.stockout_risk_count,
        "procurement_savings_opportunity": safe_val(round(snap.procurement_savings_opportunity or 0, 2)),
        "snapshot_date": snap.snapshot_date.isoformat() if snap.snapshot_date else None,
    }
