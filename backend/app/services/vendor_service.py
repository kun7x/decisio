import logging
import math
from typing import Optional
import pandas as pd
from sqlalchemy.orm import Session
from sqlalchemy import func

from ..models.vendor import VendorPerformance, VendorMaster

logger = logging.getLogger(__name__)


def _safe_round(val, digits: int = 2) -> float:
    """Round a float, returning 0.0 for None/NaN/Inf."""
    try:
        f = float(val or 0)
        if math.isnan(f) or math.isinf(f):
            return 0.0
        return round(f, digits)
    except (TypeError, ValueError):
        return 0.0


def get_vendor_scorecards(db: Session, limit: int = 50) -> list[dict]:
    """
    Returns vendor-level performance summary, sorted by total purchase spend.
    Aggregates product-level rows to vendor level.
    """
    rows = (
        db.query(
            VendorPerformance.vendor_number,
            VendorPerformance.vendor_name,
            func.sum(VendorPerformance.total_purchase_dollars).label("total_purchase_dollars"),
            func.sum(VendorPerformance.total_sales_dollars).label("total_sales_dollars"),
            func.sum(VendorPerformance.gross_profit).label("gross_profit"),
            func.avg(VendorPerformance.profit_margin).label("avg_profit_margin"),
            func.avg(VendorPerformance.inventory_turnover).label("inventory_turnover"),
            func.avg(VendorPerformance.freight_cost_ratio).label("freight_cost_ratio"),
            func.sum(VendorPerformance.unsold_inventory_value).label("unsold_inventory_value"),
            func.count(VendorPerformance.id).label("product_count"),
        )
        .group_by(VendorPerformance.vendor_number, VendorPerformance.vendor_name)
        .order_by(func.sum(VendorPerformance.total_purchase_dollars).desc())
        .limit(limit)
        .all()
    )

    total_spend = sum(r.total_purchase_dollars for r in rows) or 1

    result = []
    for r in rows:
        # Risk label from master table
        master = db.query(VendorMaster).filter(
            VendorMaster.vendor_number == r.vendor_number
        ).first()
        risk_label = master.risk_label if master else "Low"
        risk_score = master.risk_score if master else 0.0

        # ABC class — take the most common ABC class of this vendor's products
        abc = _get_vendor_abc_class(db, r.vendor_number)

        result.append({
            "vendor_number": r.vendor_number,
            "vendor_name": r.vendor_name,
            "total_purchase_dollars": _safe_round(r.total_purchase_dollars, 2),
            "total_sales_dollars": _safe_round(r.total_sales_dollars, 2),
            "gross_profit": _safe_round(r.gross_profit, 2),
            "avg_profit_margin": _safe_round(r.avg_profit_margin, 2),
            "inventory_turnover": _safe_round(r.inventory_turnover, 4),
            "freight_cost_ratio": _safe_round(r.freight_cost_ratio, 4),
            "risk_score": _safe_round(risk_score, 4),
            "risk_label": risk_label,
            "abc_class": abc,
            "purchase_contribution_pct": _safe_round((r.total_purchase_dollars / total_spend) * 100, 2),
            "unsold_inventory_value": _safe_round(r.unsold_inventory_value, 2),
            "product_count": r.product_count,
        })
    return result


def get_vendor_ranking(db: Session) -> list[dict]:
    """
    Returns ranked vendor list with composite performance index.
    Index = 40% profit_margin + 30% inventory_turnover + 30% (1 - risk_score)
    """
    vendors = get_vendor_scorecards(db, limit=200)
    for v in vendors:
        v["performance_index"] = round(
            (v["avg_profit_margin"] / 100) * 0.40
            + v["inventory_turnover"] * 0.30
            + (1 - v["risk_score"]) * 0.30,
            4,
        )
    vendors.sort(key=lambda x: x["performance_index"], reverse=True)
    for i, v in enumerate(vendors):
        v["rank"] = i + 1
    return vendors


def get_abc_distribution(db: Session) -> dict:
    """Returns count and spend by ABC class."""
    rows = (
        db.query(
            VendorPerformance.abc_class,
            func.count(VendorPerformance.id).label("count"),
            func.sum(VendorPerformance.total_purchase_dollars).label("total_spend"),
        )
        .group_by(VendorPerformance.abc_class)
        .all()
    )
    return {r.abc_class: {"count": r.count, "total_spend": round(r.total_spend or 0, 2)} for r in rows}


def get_risk_distribution(db: Session) -> dict:
    """Returns vendor count by risk label."""
    rows = (
        db.query(VendorMaster.risk_label, func.count(VendorMaster.id).label("count"))
        .group_by(VendorMaster.risk_label)
        .all()
    )
    return {r.risk_label: r.count for r in rows}


def get_top_vendors_by_risk(db: Session, limit: int = 10) -> list[dict]:
    """Returns highest-risk vendors."""
    rows = (
        db.query(VendorMaster)
        .order_by(VendorMaster.risk_score.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "vendor_number": r.vendor_number,
            "vendor_name": r.vendor_name,
            "risk_score": round(r.risk_score, 4),
            "risk_label": r.risk_label,
        }
        for r in rows
    ]


def _get_vendor_abc_class(db: Session, vendor_number: int) -> str:
    """Get the dominant ABC class for a vendor."""
    row = (
        db.query(VendorPerformance.abc_class, func.count(VendorPerformance.id).label("n"))
        .filter(VendorPerformance.vendor_number == vendor_number)
        .group_by(VendorPerformance.abc_class)
        .order_by(func.count(VendorPerformance.id).desc())
        .first()
    )
    return row.abc_class if row else "C"
