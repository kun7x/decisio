"""
Decisio – Data Cleaning Module
Handles whitespace, type coercion, duplicates, and outlier capping.
Derived from observations in base project's EDA notebook.
"""
import logging
import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

NUMERIC_COLS = [
    "PurchasePrice", "ActualPrice", "Volume",
    "TotalPurchaseQuantity", "TotalPurchaseDollars",
    "TotalSalesQuantity", "TotalSalesDollars",
    "TotalSalesPrice", "TotalExciseTax", "FreightCost",
    "SalesToPurchaseRatio", "GrossProffit", "ProfitMargin",
]


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """
    Apply all cleaning transformations. Returns clean DataFrame.
    """
    logger.info(f"Cleaning started | shape={df.shape}")

    df = df.copy()

    # 1 — Strip whitespace from string columns (base project had this issue)
    str_cols = df.select_dtypes(include="object").columns
    for col in str_cols:
        df[col] = df[col].str.strip()

    # 2 — Coerce numeric columns
    for col in NUMERIC_COLS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # 3 — Fix Volume type (was string in base project)
    if "Volume" in df.columns:
        df["Volume"] = pd.to_numeric(df["Volume"], errors="coerce")

    # 4 — Fill missing numerics with 0 (appropriate for sales/purchase amounts)
    df[NUMERIC_COLS] = df[NUMERIC_COLS].fillna(0)

    # 5 — Drop rows with no vendor identifier
    before = len(df)
    df = df.dropna(subset=["VendorNumber"])
    logger.info(f"Dropped {before - len(df)} rows with null VendorNumber")

    # 6 — Remove duplicate vendor-brand combinations (keep first)
    before = len(df)
    df = df.drop_duplicates(subset=["VendorNumber", "Brand"])
    logger.info(f"Removed {before - len(df)} duplicate vendor-brand rows")

    # 7 — Cap extreme outliers at 99th percentile for numerical stability
    for col in ["TotalPurchaseDollars", "TotalSalesDollars", "GrossProffit"]:
        if col in df.columns:
            cap = df[col].quantile(0.99)
            outlier_count = (df[col] > cap).sum()
            if outlier_count > 0:
                logger.info(f"Capping {outlier_count} outliers in {col} at {cap:.2f}")
                df[col] = df[col].clip(upper=cap)

    # 8 — Ensure VendorNumber is integer
    df["VendorNumber"] = df["VendorNumber"].astype(int)

    logger.info(f"Cleaning complete | final shape={df.shape}")
    return df
