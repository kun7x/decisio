"""
Decisio – Feature Engineering Module
Derives analytics-ready features from the cleaned dataset.
All logic is grounded in procurement/vendor domain knowledge.
"""
import logging
import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
from sklearn.ensemble import IsolationForest

logger = logging.getLogger(__name__)


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Adds the following feature columns to the dataframe:
    - UnitPurchasePrice   : cost per unit purchased
    - UnsoldInventoryValue: capital locked in unsold stock
    - InventoryTurnover   : sales qty / purchase qty (efficiency)
    - FreightCostRatio    : freight / total purchase cost
    - PricePremium        : actual market price / purchase price
    - ABCClass            : A/B/C by purchase spend contribution
    - OverstockFlag       : True when turnover < 0.3
    - StockoutRiskScore   : 0–1 risk of stockout
    - risk_score          : composite vendor risk score (0–1)
    - risk_label          : Low / Medium / High
    """
    df = df.copy()

    # ------------------------------------------------------------------ #
    # 1. Unit economics
    # ------------------------------------------------------------------ #
    df["UnitPurchasePrice"] = np.where(
        df["TotalPurchaseQuantity"] > 0,
        df["TotalPurchaseDollars"] / df["TotalPurchaseQuantity"],
        0,
    )

    # ------------------------------------------------------------------ #
    # 2. Inventory metrics (from base project concept)
    # ------------------------------------------------------------------ #
    df["UnsoldInventoryValue"] = np.maximum(
        (df["TotalPurchaseQuantity"] - df["TotalSalesQuantity"]) * df["PurchasePrice"],
        0,
    )

    df["InventoryTurnover"] = np.where(
        df["TotalPurchaseQuantity"] > 0,
        df["TotalSalesQuantity"] / df["TotalPurchaseQuantity"],
        0,
    ).clip(0, 1)

    # ------------------------------------------------------------------ #
    # 3. Cost efficiency
    # ------------------------------------------------------------------ #
    df["FreightCostRatio"] = np.where(
        df["TotalPurchaseDollars"] > 0,
        df["FreightCost"] / df["TotalPurchaseDollars"],
        0,
    ).clip(0, 1)

    df["PricePremium"] = np.where(
        df["PurchasePrice"] > 0,
        df["ActualPrice"] / df["PurchasePrice"],
        1.0,
    )

    # ------------------------------------------------------------------ #
    # 4. ABC Analysis (by cumulative purchase spend — standard procurement)
    # ------------------------------------------------------------------ #
    df = _abc_classification(df)

    # ------------------------------------------------------------------ #
    # 5. Overstock detection: turnover < 30% means stock is moving slowly
    # ------------------------------------------------------------------ #
    df["OverstockFlag"] = df["InventoryTurnover"] < 0.30

    from ..ml.stockout_predictor import compute_stockout_risk
    from ..ml.vendor_risk import compute_vendor_risk

    # ------------------------------------------------------------------ #
    # 6. Stockout Risk Score (ML Logistic Regression)
    # ------------------------------------------------------------------ #
    df = compute_stockout_risk(df)

    # ------------------------------------------------------------------ #
    # 7. Vendor Risk Score (ML IsolationForest)
    # ------------------------------------------------------------------ #
    df = compute_vendor_risk(df)

    logger.info(
        f"Feature engineering complete | "
        f"OverstockFlag={df['OverstockFlag'].sum()} | "
        f"High-risk products={((df['StockoutRiskScore'] > 0.6)).sum()}"
    )
    return df


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------

def _abc_classification(df: pd.DataFrame) -> pd.DataFrame:
    """
    Standard Pareto-based ABC classification by purchase spend.
    A = top 70% of spend, B = next 20%, C = remaining 10%.
    """
    df = df.sort_values("TotalPurchaseDollars", ascending=False)
    total = df["TotalPurchaseDollars"].sum()
    if total == 0:
        df["ABCClass"] = "C"
        return df

    df["_cum_pct"] = df["TotalPurchaseDollars"].cumsum() / total

    def _classify(cum_pct):
        if cum_pct <= 0.70:
            return "A"
        elif cum_pct <= 0.90:
            return "B"
        return "C"

    df["ABCClass"] = df["_cum_pct"].apply(_classify)
    df = df.drop(columns=["_cum_pct"])
    return df



