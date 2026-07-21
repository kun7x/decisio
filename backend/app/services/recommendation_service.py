"""
Decisio – Recommendation Engine Service
Auto-generates actionable business recommendations from analytics signals.
This is the most important service — it transforms data into decisions.
"""
import logging
from sqlalchemy.orm import Session
from sqlalchemy import func, text

from ..models.vendor import VendorPerformance, VendorMaster, Recommendation

logger = logging.getLogger(__name__)


def generate_all_recommendations(db: Session) -> list[dict]:
    """
    Master function — generates all recommendation types and stores them.
    Returns a list of recommendation dicts.
    """
    # Clear existing recommendations
    db.execute(text("DELETE FROM recommendations"))

    recs: list[dict] = []
    recs.extend(_vendor_risk_recommendations(db))
    recs.extend(_stockout_recommendations(db))
    recs.extend(_overstock_recommendations(db))
    recs.extend(_freight_optimization_recommendations(db))
    recs.extend(_low_margin_vendor_recommendations(db))

    # Persist to DB
    for r in recs:
        db.add(Recommendation(**r))
    db.commit()

    logger.info(f"Generated and stored {len(recs)} recommendations.")
    return recs


def get_recommendations(db: Session, category: str = None, priority: str = None) -> list[dict]:
    """Fetch stored recommendations with optional filters."""
    q = db.query(Recommendation).filter(Recommendation.is_active == True)
    if category:
        q = q.filter(Recommendation.category == category)
    if priority:
        q = q.filter(Recommendation.priority == priority)
    q = q.order_by(Recommendation.impact_value.desc())
    rows = q.all()
    return [
        {
            "id": r.id,
            "category": r.category,
            "priority": r.priority,
            "entity_name": r.entity_name,
            "problem_statement": r.problem_statement,
            "root_cause": r.root_cause,
            "recommended_action": r.recommended_action,
            "expected_impact": r.expected_impact,
            "impact_value": round(r.impact_value or 0, 2),
            "generated_at": r.generated_at.isoformat() if r.generated_at else None,
        }
        for r in rows
    ]


# ---------------------------------------------------------------------------
# Recommendation generators
# ---------------------------------------------------------------------------

def _vendor_risk_recommendations(db: Session) -> list[dict]:
    """Flag high-risk vendors with actionable switch/audit recommendations."""
    high_risk = (
        db.query(VendorMaster)
        .filter(VendorMaster.risk_label == "High")
        .order_by(VendorMaster.risk_score.desc())
        .limit(5)
        .all()
    )

    recs = []
    for vendor in high_risk:
        # Get total spend for this vendor
        spend = db.query(
            func.sum(VendorPerformance.total_purchase_dollars)
        ).filter(
            VendorPerformance.vendor_number == vendor.vendor_number
        ).scalar() or 0

        estimated_savings = spend * 0.08  # assume 8% savings by switching

        recs.append({
            "category": "Vendor Risk",
            "priority": "High",
            "entity_name": vendor.vendor_name,
            "problem_statement": (
                f"{vendor.vendor_name} has a risk score of {vendor.risk_score:.2f} "
                f"(classified as HIGH RISK), indicating elevated probability of "
                f"operational disruption, margin erosion, or delivery unreliability."
            ),
            "root_cause": (
                "Combination of below-average profit margins, high freight cost ratio, "
                "low inventory turnover, and anomalous transaction patterns detected "
                "by the vendor risk model."
            ),
            "recommended_action": (
                f"Initiate vendor audit for {vendor.vendor_name}. "
                f"Diversify procurement by reallocating 30-40% of spend to alternative vendors. "
                f"Set a 90-day performance improvement review."
            ),
            "expected_impact": (
                f"Estimated ${estimated_savings:,.0f} in risk-adjusted cost savings annually "
                f"by reducing dependency on this high-risk vendor."
            ),
            "impact_value": estimated_savings,
        })
    return recs


def _stockout_recommendations(db: Session) -> list[dict]:
    """Generate reorder recommendations for high stockout risk products."""
    at_risk = (
        db.query(VendorPerformance)
        .filter(
            VendorPerformance.stockout_risk_score > 0.70,
            VendorPerformance.abc_class == "A",  # prioritize A-class items
        )
        .order_by(VendorPerformance.stockout_risk_score.desc())
        .limit(5)
        .all()
    )

    recs = []
    for item in at_risk:
        avg_monthly_demand = (item.total_sales_quantity or 0) / 12
        reorder_qty = int(avg_monthly_demand * 2)  # 2-month safety stock
        reorder_value = reorder_qty * (item.purchase_price or 0)

        recs.append({
            "category": "Inventory",
            "priority": "High",
            "entity_name": item.description or f"Brand {item.brand}",
            "problem_statement": (
                f"Inventory of '{item.description}' (supplied by {item.vendor_name}) "
                f"has a stockout risk score of {item.stockout_risk_score:.2f}. "
                f"Inventory turnover is {item.inventory_turnover:.2%}, "
                f"indicating the product is selling faster than it's being replenished."
            ),
            "root_cause": (
                "High sales velocity relative to purchase quantity, combined with a "
                "thin unsold inventory buffer. This is a Class A item — a stockout would "
                "have significant revenue impact."
            ),
            "recommended_action": (
                f"Immediately raise a purchase order for approximately {reorder_qty:,} units "
                f"(approx. 2-month safety stock) from {item.vendor_name}. "
                f"Consider setting automated reorder triggers at 20% remaining stock level."
            ),
            "expected_impact": (
                f"Prevents estimated stockout within 7–14 days. "
                f"Reorder value: ${reorder_value:,.0f}. "
                f"Revenue protection from uninterrupted supply."
            ),
            "impact_value": reorder_value,
        })
    return recs


def _overstock_recommendations(db: Session) -> list[dict]:
    """Flag overstock situations — capital locked in slow-moving inventory."""
    overstock = (
        db.query(VendorPerformance)
        .filter(
            VendorPerformance.overstock_flag == True,
            VendorPerformance.unsold_inventory_value > 10000,
        )
        .order_by(VendorPerformance.unsold_inventory_value.desc())
        .limit(3)
        .all()
    )

    recs = []
    for item in overstock:
        recs.append({
            "category": "Inventory",
            "priority": "Medium",
            "entity_name": item.description or f"Brand {item.brand}",
            "problem_statement": (
                f"${item.unsold_inventory_value:,.0f} in capital is locked in unsold inventory "
                f"for '{item.description}' (Vendor: {item.vendor_name}). "
                f"Inventory turnover of {item.inventory_turnover:.2%} is critically low."
            ),
            "root_cause": (
                "Procurement quantity significantly exceeds actual sales demand. "
                "This may be caused by over-forecasting, promotional failure, or "
                "vendor push strategy."
            ),
            "recommended_action": (
                f"Pause reorders for '{item.description}' for the next 60 days. "
                f"Initiate promotional pricing or bulk discount to liquidate stock. "
                f"Review demand forecast assumptions with the vendor."
            ),
            "expected_impact": (
                f"Frees ${item.unsold_inventory_value * 0.60:,.0f} in working capital "
                f"by liquidating 60% of overstock within 60 days."
            ),
            "impact_value": item.unsold_inventory_value * 0.60,
        })
    return recs


def _freight_optimization_recommendations(db: Session) -> list[dict]:
    """Identify vendors with disproportionately high freight costs."""
    high_freight = (
        db.query(
            VendorPerformance.vendor_name,
            func.avg(VendorPerformance.freight_cost_ratio).label("avg_freight_ratio"),
            func.sum(VendorPerformance.freight_cost).label("total_freight"),
            func.sum(VendorPerformance.total_purchase_dollars).label("total_spend"),
        )
        .group_by(VendorPerformance.vendor_name)
        .having(func.avg(VendorPerformance.freight_cost_ratio) > 0.05)
        .order_by(func.sum(VendorPerformance.freight_cost).desc())
        .limit(3)
        .all()
    )

    recs = []
    for r in high_freight:
        savings = (r.total_freight or 0) * 0.20

        recs.append({
            "category": "Procurement",
            "priority": "Medium",
            "entity_name": r.vendor_name,
            "problem_statement": (
                f"Freight costs for {r.vendor_name} represent "
                f"{(r.avg_freight_ratio or 0)*100:.1f}% of total purchase cost "
                f"(${r.total_freight:,.0f} total), exceeding the 5% efficiency benchmark."
            ),
            "root_cause": (
                "Likely caused by non-consolidated shipments, suboptimal routing, "
                "or lack of negotiated freight terms in the vendor contract."
            ),
            "recommended_action": (
                f"Renegotiate freight terms with {r.vendor_name}. "
                f"Consolidate shipments to reduce per-unit freight costs. "
                f"Explore 3PL alternatives for this lane."
            ),
            "expected_impact": (
                f"Estimated ${savings:,.0f} annual freight savings "
                f"(20% reduction target through renegotiation)."
            ),
            "impact_value": savings,
        })
    return recs


def _low_margin_vendor_recommendations(db: Session) -> list[dict]:
    """Flag vendors with profit margins below 15%."""
    low_margin = (
        db.query(
            VendorPerformance.vendor_name,
            func.avg(VendorPerformance.profit_margin).label("avg_margin"),
            func.sum(VendorPerformance.total_purchase_dollars).label("total_spend"),
        )
        .group_by(VendorPerformance.vendor_name)
        .having(func.avg(VendorPerformance.profit_margin) < 15)
        .order_by(func.sum(VendorPerformance.total_purchase_dollars).desc())
        .limit(3)
        .all()
    )

    recs = []
    for r in low_margin:
        savings = (r.total_spend or 0) * 0.05

        recs.append({
            "category": "Procurement",
            "priority": "Low",
            "entity_name": r.vendor_name,
            "problem_statement": (
                f"{r.vendor_name} delivers an average profit margin of "
                f"{(r.avg_margin or 0):.1f}%, below the 15% procurement threshold, "
                f"on total spend of ${r.total_spend:,.0f}."
            ),
            "root_cause": (
                "Either purchase prices are not competitive, or selling prices are "
                "insufficient to cover landed cost including freight and taxes."
            ),
            "recommended_action": (
                f"Conduct price benchmarking for {r.vendor_name}'s product catalog. "
                f"Negotiate 5–8% purchase price reduction or seek alternative suppliers."
            ),
            "expected_impact": (
                f"A 5% price reduction would save ${savings:,.0f} annually "
                f"while restoring margin to the target threshold."
            ),
            "impact_value": savings,
        })
    return recs
