"""
Decisio – Inventory Intelligence Service
Detects stockout risk, overstock, and generates inventory alerts.
"""
import logging
from sqlalchemy.orm import Session
from sqlalchemy import func

from ..models.vendor import VendorPerformance

logger = logging.getLogger(__name__)


def get_inventory_alerts(db: Session) -> dict:
    """
    Returns categorized inventory alerts: STOCKOUT, OVERSTOCK, HEALTHY.
    """
    rows = (
        db.query(VendorPerformance)
        .order_by(VendorPerformance.stockout_risk_score.desc())
        .all()
    )

    stockout = []
    overstock = []
    healthy = []

    for r in rows:
        item = {
            "vendor_name": r.vendor_name,
            "description": r.description,
            "abc_class": r.abc_class,
            "inventory_turnover": round(r.inventory_turnover or 0, 4),
            "unsold_inventory_value": round(r.unsold_inventory_value or 0, 2),
            "stockout_risk_score": round(r.stockout_risk_score or 0, 4),
            "overstock_flag": bool(r.overstock_flag),
            "total_purchase_quantity": round(r.total_purchase_quantity or 0, 0),
            "total_sales_quantity": round(r.total_sales_quantity or 0, 0),
        }

        if r.stockout_risk_score and r.stockout_risk_score > 0.6:
            item["alert_type"] = "STOCKOUT"
            stockout.append(item)
        elif r.overstock_flag:
            item["alert_type"] = "OVERSTOCK"
            overstock.append(item)
        else:
            item["alert_type"] = "HEALTHY"
            healthy.append(item)

    return {
        "stockout_risk": stockout,
        "overstock": overstock,
        "healthy": healthy,
        "summary": {
            "stockout_count": len(stockout),
            "overstock_count": len(overstock),
            "healthy_count": len(healthy),
            "total": len(rows),
        },
    }


def get_abc_analysis(db: Session) -> list[dict]:
    """ABC analysis summary by class."""
    rows = (
        db.query(
            VendorPerformance.abc_class,
            func.count(VendorPerformance.id).label("product_count"),
            func.sum(VendorPerformance.total_purchase_dollars).label("total_spend"),
            func.avg(VendorPerformance.profit_margin).label("avg_margin"),
            func.avg(VendorPerformance.inventory_turnover).label("avg_turnover"),
        )
        .group_by(VendorPerformance.abc_class)
        .order_by(VendorPerformance.abc_class)
        .all()
    )
    total = sum(r.total_spend for r in rows) or 1
    return [
        {
            "abc_class": r.abc_class,
            "product_count": r.product_count,
            "total_spend": round(r.total_spend or 0, 2),
            "spend_pct": round((r.total_spend / total) * 100, 2),
            "avg_margin": round(r.avg_margin or 0, 2),
            "avg_turnover": round(r.avg_turnover or 0, 4),
        }
        for r in rows
    ]


def get_capital_at_risk(db: Session) -> dict:
    """Total and top-10 unsold inventory capital locked."""
    total = db.query(func.sum(VendorPerformance.unsold_inventory_value)).scalar() or 0
    rows = (
        db.query(
            VendorPerformance.vendor_name,
            func.sum(VendorPerformance.unsold_inventory_value).label("locked_capital"),
        )
        .group_by(VendorPerformance.vendor_name)
        .order_by(func.sum(VendorPerformance.unsold_inventory_value).desc())
        .limit(10)
        .all()
    )
    return {
        "total_locked_capital": round(total, 2),
        "top_vendors": [
            {"vendor_name": r.vendor_name, "locked_capital": round(r.locked_capital or 0, 2)}
            for r in rows
        ],
    }
