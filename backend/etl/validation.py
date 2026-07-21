"""
Decisio – Data Validation Module
Checks data quality before loading into the database.
"""
import logging
import pandas as pd

logger = logging.getLogger(__name__)

REQUIRED_COLUMNS = [
    "VendorNumber", "VendorName", "Brand",
    "TotalPurchaseDollars", "TotalSalesDollars", "ProfitMargin",
]


def validate_dataframe(df: pd.DataFrame) -> list[str]:
    """
    Validates the dataframe against expected schema and business rules.
    Returns a list of warning strings (empty = all OK).
    """
    issues: list[str] = []

    # Check required columns
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        issues.append(f"Missing required columns: {missing}")

    # Check for completely empty dataset
    if len(df) == 0:
        issues.append("DataFrame is empty — no data to process.")
        return issues  # No point continuing

    # Check null ratios
    for col in REQUIRED_COLUMNS:
        if col in df.columns:
            null_pct = df[col].isnull().mean() * 100
            if null_pct > 10:
                issues.append(f"Column '{col}' has {null_pct:.1f}% null values.")

    # Business rule: ProfitMargin should be bounded
    if "ProfitMargin" in df.columns:
        extreme = (df["ProfitMargin"] > 100) | (df["ProfitMargin"] < -100)
        if extreme.sum() > 0:
            issues.append(f"{extreme.sum()} rows have ProfitMargin outside [-100, 100].")

    # Business rule: Quantities should be non-negative
    for col in ["TotalPurchaseQuantity", "TotalSalesQuantity"]:
        if col in df.columns:
            neg = (df[col] < 0).sum()
            if neg > 0:
                issues.append(f"{neg} rows have negative {col}.")

    if not issues:
        logger.info("Data validation passed — no issues found.")
    else:
        logger.warning(f"Data validation found {len(issues)} issue(s).")

    return issues
