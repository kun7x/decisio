"""
Decisio – ETL Pipeline
Orchestrates: ingestion → cleaning → feature engineering → database load.
Reuses and extends logic from the base project's EDA & Vendor Performance notebooks.
"""
import logging
import time
from pathlib import Path
from datetime import datetime

import pandas as pd
import numpy as np
from sqlalchemy.orm import Session
from sqlalchemy import text

from ..app.database import engine, SessionLocal, Base
from ..app.models.vendor import VendorMaster, VendorPerformance, KPISnapshot
from .cleaning import clean_dataframe
from .feature_engineering import engineer_features
from .validation import validate_dataframe

logger = logging.getLogger(__name__)

RAW_CSV = Path(__file__).resolve().parent.parent.parent / "data" / "final_table.csv"


def run_pipeline() -> dict:
    """
    Full ETL run. Returns a summary dict with counts and timing.
    """
    start = time.time()
    logger.info("=" * 60)
    logger.info("Decisio ETL Pipeline starting")
    logger.info("=" * 60)

    # 1 — Create all tables
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created/verified.")

    # 2 — Ingest raw CSV
    df = _ingest(RAW_CSV)
    logger.info(f"Ingested {len(df):,} rows from {RAW_CSV.name}")

    # 3 — Validate
    issues = validate_dataframe(df)
    if issues:
        for issue in issues:
            logger.warning(f"Validation: {issue}")

    # 4 — Clean
    df = clean_dataframe(df)
    logger.info(f"After cleaning: {len(df):,} rows")

    # 5 — Feature engineering (adds risk scores, ABC, turnover, etc.)
    df = engineer_features(df)
    logger.info("Feature engineering complete.")

    # 6 — Load to DB (disable FK checks during bulk load, then re-enable)
    with engine.connect() as raw_conn:
        raw_conn.execute(text("PRAGMA foreign_keys=OFF"))
        raw_conn.commit()

    with SessionLocal() as db:
        _load_vendor_master(db, df)
        db.commit()
        _load_performance(db, df)
        _load_kpi_snapshot(db, df)
        db.commit()

    with engine.connect() as raw_conn:
        raw_conn.execute(text("PRAGMA foreign_keys=ON"))
        raw_conn.commit()

    elapsed = round(time.time() - start, 2)
    summary = {
        "status": "success",
        "rows_processed": len(df),
        "vendors": df["VendorNumber"].nunique(),
        "elapsed_seconds": elapsed,
        "timestamp": datetime.utcnow().isoformat(),
    }
    logger.info(f"Pipeline complete in {elapsed}s | {summary}")
    return summary


# ---------------------------------------------------------------------------
# Internal steps
# ---------------------------------------------------------------------------

def _ingest(path: Path) -> pd.DataFrame:
    """Load raw CSV produced by the base project's EDA notebook."""
    if not path.exists():
        raise FileNotFoundError(f"Raw data not found at: {path}")
    df = pd.read_csv(path, encoding="utf-8")
    return df


def _load_vendor_master(db: Session, df: pd.DataFrame) -> None:
    """Upsert into dim_vendors — one row per unique vendor."""
    # Clear existing records for a full refresh
    db.execute(text("DELETE FROM dim_vendors"))

    vendor_df = (
        df.groupby("VendorNumber")
        .agg(
            vendor_name=("VendorName", "first"),
            risk_score=("risk_score", "mean"),
            risk_label=("risk_label", "first"),
        )
        .reset_index()
    )

    for _, row in vendor_df.iterrows():
        db.add(VendorMaster(
            vendor_number=int(row["VendorNumber"]),
            vendor_name=str(row["vendor_name"]),
            risk_score=float(row["risk_score"]),
            risk_label=str(row["risk_label"]),
        ))
    logger.info(f"Loaded {len(vendor_df)} vendors into dim_vendors.")


def _load_performance(db: Session, df: pd.DataFrame) -> None:
    """Load fact table — one row per vendor-brand combination."""
    db.execute(text("DELETE FROM fact_vendor_performance"))

    col_map = {
        "VendorNumber": "vendor_number",
        "VendorName": "vendor_name",
        "Brand": "brand",
        "Description": "description",
        "PurchasePrice": "purchase_price",
        "ActualPrice": "actual_price",
        "Volume": "volume",
        "TotalPurchaseQuantity": "total_purchase_quantity",
        "TotalPurchaseDollars": "total_purchase_dollars",
        "TotalSalesQuantity": "total_sales_quantity",
        "TotalSalesDollars": "total_sales_dollars",
        "TotalSalesPrice": "total_sales_price",
        "TotalExciseTax": "total_excise_tax",
        "FreightCost": "freight_cost",
        "SalesToPurchaseRatio": "sales_to_purchase_ratio",
        "GrossProffit": "gross_profit",
        "ProfitMargin": "profit_margin",
        "UnitPurchasePrice": "unit_purchase_price",
        "UnsoldInventoryValue": "unsold_inventory_value",
        "InventoryTurnover": "inventory_turnover",
        "FreightCostRatio": "freight_cost_ratio",
        "PricePremium": "price_premium",
        "ABCClass": "abc_class",
        "OverstockFlag": "overstock_flag",
        "StockoutRiskScore": "stockout_risk_score",
        "risk_score": "risk_score_col",  # handled separately
    }

    records = []
    for _, row in df.iterrows():
        rec = VendorPerformance(
            vendor_number=_safe_int(row.get("VendorNumber")),
            vendor_name=str(row.get("VendorName", "")),
            brand=_safe_int(row.get("Brand")),
            description=str(row.get("Description", "")),
            purchase_price=_safe_float(row.get("PurchasePrice")),
            actual_price=_safe_float(row.get("ActualPrice")),
            volume=_safe_float(row.get("Volume")),
            total_purchase_quantity=_safe_float(row.get("TotalPurchaseQuantity")),
            total_purchase_dollars=_safe_float(row.get("TotalPurchaseDollars")),
            total_sales_quantity=_safe_float(row.get("TotalSalesQuantity")),
            total_sales_dollars=_safe_float(row.get("TotalSalesDollars")),
            total_sales_price=_safe_float(row.get("TotalSalesPrice")),
            total_excise_tax=_safe_float(row.get("TotalExciseTax")),
            freight_cost=_safe_float(row.get("FreightCost")),
            sales_to_purchase_ratio=_safe_float(row.get("SalesToPurchaseRatio")),
            gross_profit=_safe_float(row.get("GrossProffit")),
            profit_margin=_safe_float(row.get("ProfitMargin")),
            unit_purchase_price=_safe_float(row.get("UnitPurchasePrice")),
            unsold_inventory_value=_safe_float(row.get("UnsoldInventoryValue")),
            inventory_turnover=_safe_float(row.get("InventoryTurnover")),
            freight_cost_ratio=_safe_float(row.get("FreightCostRatio")),
            price_premium=_safe_float(row.get("PricePremium")),
            abc_class=str(row.get("ABCClass", "C")),
            overstock_flag=bool(row.get("OverstockFlag", False)),
            stockout_risk_score=_safe_float(row.get("StockoutRiskScore")),
        )
        records.append(rec)

    db.bulk_save_objects(records)
    logger.info(f"Loaded {len(records):,} rows into fact_vendor_performance.")


def _load_kpi_snapshot(db: Session, df: pd.DataFrame) -> None:
    """Compute and store executive KPI snapshot."""
    # Sanitize margins: clip to [-100, 100] to avoid inf/nan
    clean_margins = df["ProfitMargin"].replace([float('inf'), float('-inf')], float('nan')).dropna().clip(-100, 100)
    avg_margin = float(clean_margins.mean()) if len(clean_margins) > 0 else 0.0

    snap = KPISnapshot(
        total_spend=df["TotalPurchaseDollars"].sum(),
        total_sales=df["TotalSalesDollars"].sum(),
        active_vendors=df["VendorNumber"].nunique(),
        avg_profit_margin=round(avg_margin, 4),
        avg_risk_score=df["risk_score"].mean() if "risk_score" in df.columns else 0.0,
        total_unsold_inventory=df["UnsoldInventoryValue"].sum() if "UnsoldInventoryValue" in df.columns else 0.0,
        total_freight_cost=df["FreightCost"].sum(),
        high_risk_vendor_count=int((df.groupby("VendorNumber")["risk_score"].mean() > 0.65).sum()) if "risk_score" in df.columns else 0,
        overstock_product_count=int(df.get("OverstockFlag", pd.Series([False])).sum()),
        stockout_risk_count=int((df.get("StockoutRiskScore", pd.Series([0.0])) > 0.6).sum()),
        procurement_savings_opportunity=_compute_savings_opportunity(df),
    )
    db.add(snap)
    logger.info("KPI snapshot stored.")


def _compute_savings_opportunity(df: pd.DataFrame) -> float:
    """
    Estimate procurement savings from switching away from high-risk,
    low-margin vendors. Simple heuristic: bottom-quartile margin vendors.
    """
    low_margin = df[df["ProfitMargin"] < df["ProfitMargin"].quantile(0.25)]
    return float(low_margin["TotalPurchaseDollars"].sum() * 0.05)  # assume 5% savings


def _safe_float(val) -> float:
    try:
        f = float(val)
        if np.isnan(f) or np.isinf(f):
            return 0.0
        return f
    except (ValueError, TypeError):
        return 0.0


def _safe_int(val) -> int:
    try:
        return int(float(val))
    except (ValueError, TypeError):
        return 0
