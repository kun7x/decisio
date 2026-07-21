"""
Decisio – Procurement Analytics Service
Spend analysis, cost optimization, vendor comparison.
"""
import logging
from sqlalchemy.orm import Session
from sqlalchemy import func

from ..models.vendor import VendorPerformance

logger = logging.getLogger(__name__)


def get_procurement_summary(db: Session, limit: int = 20) -> list[dict]:
    """Vendor-level procurement summary with cost efficiency metrics."""
    rows = (
        db.query(
            VendorPerformance.vendor_name,
            func.sum(VendorPerformance.total_purchase_dollars).label("total_purchase"),
            func.sum(VendorPerformance.freight_cost).label("total_freight"),
            func.avg(VendorPerformance.unit_purchase_price).label("avg_unit_price"),
            func.avg(VendorPerformance.freight_cost_ratio).label("avg_freight_ratio"),
        )
        .group_by(VendorPerformance.vendor_name)
        .order_by(func.sum(VendorPerformance.total_purchase_dollars).desc())
        .limit(limit)
        .all()
    )
    total = sum(r.total_purchase for r in rows) or 1
    return [
        {
            "vendor_name": r.vendor_name,
            "total_purchase_dollars": round(r.total_purchase or 0, 2),
            "total_freight_cost": round(r.total_freight or 0, 2),
            "avg_unit_price": round(r.avg_unit_price or 0, 4),
            "purchase_contribution_pct": round((r.total_purchase / total) * 100, 2),
            "freight_cost_ratio": round(r.avg_freight_ratio or 0, 4),
        }
        for r in rows
    ]


def get_cost_optimization_opportunities(db: Session) -> list[dict]:
    """
    Identifies SKUs where the price premium (actual/purchase) is low,
    indicating poor negotiation or margin squeeze.
    These are highest-savings opportunities.
    """
    rows = (
        db.query(VendorPerformance)
        .filter(
            VendorPerformance.price_premium < 1.2,          # less than 20% markup
            VendorPerformance.total_purchase_dollars > 1000, # material spend
        )
        .order_by(VendorPerformance.total_purchase_dollars.desc())
        .limit(50)
        .all()
    )
    return [
        {
            "vendor_name": r.vendor_name,
            "description": r.description,
            "purchase_price": round(r.purchase_price or 0, 2),
            "actual_price": round(r.actual_price or 0, 2),
            "price_premium": round(r.price_premium or 0, 4),
            "total_purchase_dollars": round(r.total_purchase_dollars or 0, 2),
            "potential_savings_pct": round((1.2 - (r.price_premium or 1)) * 100, 2),
        }
        for r in rows
    ]


def get_spend_by_abc(db: Session) -> list[dict]:
    """Department/ABC spend breakdown for treemap/pie chart."""
    return [
        {
            "abc_class": r.abc_class,
            "total_spend": round(r.total_spend or 0, 2),
            "product_count": r.n,
        }
        for r in db.query(
            VendorPerformance.abc_class,
            func.sum(VendorPerformance.total_purchase_dollars).label("total_spend"),
            func.count(VendorPerformance.id).label("n"),
        )
        .group_by(VendorPerformance.abc_class)
        .all()
    ]


def get_bulk_pricing_analysis(db: Session) -> list[dict]:
    """
    Shows how unit purchase price varies by order size (Small/Medium/Large).
    Derived from base project's bulk pricing analysis.
    """
    rows = db.query(
        VendorPerformance.total_purchase_quantity,
        VendorPerformance.unit_purchase_price,
    ).filter(VendorPerformance.total_purchase_quantity > 0).all()

    import numpy as np
    qtys = [r.total_purchase_quantity for r in rows]
    prices = [r.unit_purchase_price for r in rows]

    q33 = float(np.percentile(qtys, 33))
    q66 = float(np.percentile(qtys, 66))

    buckets = {"Small": [], "Medium": [], "Large": []}
    for q, p in zip(qtys, prices):
        if q <= q33:
            buckets["Small"].append(p)
        elif q <= q66:
            buckets["Medium"].append(p)
        else:
            buckets["Large"].append(p)

    result = []
    for label, plist in buckets.items():
        if plist:
            result.append({
                "order_size": label,
                "avg_unit_price": round(float(np.mean(plist)), 4),
                "count": len(plist),
            })
    return result
