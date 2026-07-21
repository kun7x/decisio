"""
Decisio – ORM Models
Defines the normalized schema for the analytics platform.
"""
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, DateTime, Text, Boolean, ForeignKey
)
from sqlalchemy.orm import relationship
from ..database import Base


class VendorMaster(Base):
    """Dimension table – one row per vendor."""
    __tablename__ = "dim_vendors"

    id = Column(Integer, primary_key=True, index=True)
    vendor_number = Column(Integer, unique=True, index=True, nullable=False)
    vendor_name = Column(String(200), nullable=False)
    risk_score = Column(Float, default=0.0)         # 0–1 composite risk score
    risk_label = Column(String(20), default="Low")  # Low / Medium / High
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    performance = relationship("VendorPerformance", back_populates="vendor", cascade="all, delete-orphan")


class VendorPerformance(Base):
    """
    Fact / aggregate table — one row per vendor-brand combination.
    Derived from the base project's final_table with additional features.
    """
    __tablename__ = "fact_vendor_performance"

    id = Column(Integer, primary_key=True, index=True)
    vendor_number = Column(Integer, ForeignKey("dim_vendors.vendor_number"), index=True)
    vendor_name = Column(String(200))
    brand = Column(Integer)
    description = Column(String(500))

    # Pricing
    purchase_price = Column(Float)
    actual_price = Column(Float)
    volume = Column(Float)

    # Purchase metrics
    total_purchase_quantity = Column(Float)
    total_purchase_dollars = Column(Float)

    # Sales metrics
    total_sales_quantity = Column(Float)
    total_sales_dollars = Column(Float)
    total_sales_price = Column(Float)
    total_excise_tax = Column(Float)
    freight_cost = Column(Float)

    # Derived metrics (from base project)
    sales_to_purchase_ratio = Column(Float)
    gross_profit = Column(Float)
    profit_margin = Column(Float)  # percentage

    # --- Feature-engineered columns added by Decisio ---
    unit_purchase_price = Column(Float)          # cost per unit
    unsold_inventory_value = Column(Float)       # capital locked
    inventory_turnover = Column(Float)           # sales_qty / purchase_qty
    freight_cost_ratio = Column(Float)           # freight / total_purchase
    price_premium = Column(Float)                # actual_price / purchase_price
    abc_class = Column(String(1))                # A / B / C classification
    overstock_flag = Column(Boolean, default=False)
    stockout_risk_score = Column(Float, default=0.0)  # 0–1

    # Relationship
    vendor = relationship("VendorMaster", back_populates="performance")


class Recommendation(Base):
    """
    Auto-generated decision recommendations from the analytics engine.
    """
    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True, index=True)
    category = Column(String(50))           # Vendor / Inventory / Procurement / Risk
    priority = Column(String(10))           # High / Medium / Low
    entity_name = Column(String(200))       # Vendor name or product name
    problem_statement = Column(Text)
    root_cause = Column(Text)
    recommended_action = Column(Text)
    expected_impact = Column(Text)          # Quantified business impact
    impact_value = Column(Float)            # Numeric impact (₹ savings or %)
    is_active = Column(Boolean, default=True)
    generated_at = Column(DateTime, default=datetime.utcnow)


class KPISnapshot(Base):
    """
    Stores pre-computed KPI snapshots for the executive dashboard.
    Refreshed every time the ETL pipeline runs.
    """
    __tablename__ = "kpi_snapshots"

    id = Column(Integer, primary_key=True, index=True)
    snapshot_date = Column(DateTime, default=datetime.utcnow)
    total_spend = Column(Float)
    total_sales = Column(Float)
    active_vendors = Column(Integer)
    avg_profit_margin = Column(Float)
    avg_risk_score = Column(Float)
    total_unsold_inventory = Column(Float)
    total_freight_cost = Column(Float)
    high_risk_vendor_count = Column(Integer)
    overstock_product_count = Column(Integer)
    stockout_risk_count = Column(Integer)
    procurement_savings_opportunity = Column(Float)
