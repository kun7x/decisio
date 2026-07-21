"""
Decisio – Pydantic Schemas
Request/response models for all API endpoints.
"""
from typing import Optional
from pydantic import BaseModel


# ---------------------------------------------------------------------------
# Executive Dashboard
# ---------------------------------------------------------------------------
class KPISummary(BaseModel):
    total_spend: float
    total_sales: float
    active_vendors: int
    avg_profit_margin: float
    avg_risk_score: float
    total_unsold_inventory: float
    total_freight_cost: float
    high_risk_vendor_count: int
    overstock_product_count: int
    stockout_risk_count: int
    procurement_savings_opportunity: float

    class Config:
        from_attributes = True


# ---------------------------------------------------------------------------
# Vendor Analytics
# ---------------------------------------------------------------------------
class VendorScore(BaseModel):
    vendor_number: int
    vendor_name: str
    total_purchase_dollars: float
    total_sales_dollars: float
    gross_profit: float
    avg_profit_margin: float
    inventory_turnover: float
    freight_cost_ratio: float
    risk_score: float
    risk_label: str
    abc_class: str
    purchase_contribution_pct: Optional[float] = None

    class Config:
        from_attributes = True


class VendorDetail(VendorScore):
    product_count: int
    unsold_inventory_value: float
    overstock_count: int
    stockout_risk_count: int


# ---------------------------------------------------------------------------
# Inventory Intelligence
# ---------------------------------------------------------------------------
class InventoryAlert(BaseModel):
    vendor_name: str
    description: str
    abc_class: str
    inventory_turnover: float
    unsold_inventory_value: float
    stockout_risk_score: float
    overstock_flag: bool
    alert_type: str  # STOCKOUT / OVERSTOCK / HEALTHY

    class Config:
        from_attributes = True


# ---------------------------------------------------------------------------
# Procurement Analytics
# ---------------------------------------------------------------------------
class ProcurementSummary(BaseModel):
    vendor_name: str
    total_purchase_dollars: float
    total_freight_cost: float
    avg_unit_price: float
    purchase_contribution_pct: float
    freight_cost_ratio: float

    class Config:
        from_attributes = True


# ---------------------------------------------------------------------------
# Recommendations
# ---------------------------------------------------------------------------
class RecommendationOut(BaseModel):
    id: int
    category: str
    priority: str
    entity_name: str
    problem_statement: str
    root_cause: str
    recommended_action: str
    expected_impact: str
    impact_value: float

    class Config:
        from_attributes = True


# ---------------------------------------------------------------------------
# Pipeline
# ---------------------------------------------------------------------------
class PipelineResult(BaseModel):
    status: str
    rows_processed: int
    vendors: int
    elapsed_seconds: float
    timestamp: str
