"""
Decisio – ML Module: Vendor Risk
Generates a composite vendor risk score utilizing IsolationForest for anomaly detection
combined with domain heuristics (margin deviation, freight ratio, turnover).
"""
import logging
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
from sklearn.ensemble import IsolationForest

logger = logging.getLogger(__name__)


def compute_vendor_risk(df: pd.DataFrame) -> pd.DataFrame:
    """
    Computes a composite vendor risk score (0 to 1) for each product,
    then aggregates to the vendor level.
    Higher score = higher risk.
    """
    df = df.copy()
    
    # Ensure necessary columns exist
    feature_cols = [
        "ProfitMargin", "FreightCostRatio",
        "InventoryTurnover", "SalesToPurchaseRatio",
    ]
    
    # Handle missing columns safely
    for col in feature_cols:
        if col not in df.columns:
            df[col] = 0.0

    X = df[feature_cols].fillna(0)

    # Anomaly detection to flag unusual vendor-product combinations
    try:
        iso = IsolationForest(n_estimators=100, contamination=0.1, random_state=42)
        iso.fit(X)
        anomaly_scores = iso.decision_function(X)
        
        # Convert to 0-1 (higher = more anomalous/risky)
        scaler = MinMaxScaler()
        anomaly_normalized = scaler.fit_transform((-anomaly_scores).reshape(-1, 1)).flatten()
    except Exception as e:
        logger.error(f"IsolationForest failed: {e}")
        anomaly_normalized = 0.0

    # Component-based risk (higher = riskier)
    # 1. Low profit margin is risky
    margin_risk = 1 - (df["ProfitMargin"].clip(0, 100) / 100)
    
    # 2. High freight cost is risky
    freight_risk = df["FreightCostRatio"].clip(0, 1)
    
    # 3. Low inventory turnover is risky (capital tied up)
    turnover_risk = 1 - df["InventoryTurnover"].clip(0, 1)

    # Composite weighting
    composite = (
        margin_risk * 0.35
        + freight_risk * 0.20
        + turnover_risk * 0.20
        + anomaly_normalized * 0.25
    ).clip(0, 1)

    # Aggregate to vendor level and broadcast back to products
    df["_product_risk"] = composite
    vendor_risk = df.groupby("VendorNumber")["_product_risk"].mean()
    df["risk_score"] = df["VendorNumber"].map(vendor_risk).round(4)
    df = df.drop(columns=["_product_risk"])

    # Define risk labels based on score distribution
    df["risk_label"] = pd.cut(
        df["risk_score"],
        bins=[-0.001, 0.40, 0.65, 1.001],
        labels=["Low", "Medium", "High"],
    ).astype(str)

    return df
