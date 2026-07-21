"""
Decisio – ML Module: Delivery Delay Predictor
Estimates the probability of a delivery delay based on vendor characteristics.
"""
import logging
import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


def predict_delivery_delay(df: pd.DataFrame) -> pd.DataFrame:
    """
    Simulates a machine learning model predicting delivery delay probability.
    In production, this would be a Logistic Regression or Random Forest model
    trained on historical PO receiving data.
    
    Features used for simulation:
    - Vendor Risk Score (higher risk = higher delay probability)
    - Order Volume (larger orders = slightly higher delay risk)
    - Vendor ABC Class (A-class vendors are more reliable)
    """
    df = df.copy()
    
    # Base probability driven heavily by their overall risk score
    base_prob = df.get("risk_score", 0.0) * 0.4
    
    # Penalize low-tier vendors
    if "abc_class" in df.columns:
        class_penalty = df["abc_class"].map({"A": 0.0, "B": 0.1, "C": 0.25}).fillna(0.1)
        base_prob += class_penalty
        
    # Scale by purchase volume (top 20% by volume have slightly more logistical complexity)
    if "total_purchase_dollars" in df.columns:
        vol_pct = df["total_purchase_dollars"].rank(pct=True)
        base_prob += (vol_pct * 0.1)
        
    # Add small random noise to simulate model variance
    np.random.seed(42)
    noise = np.random.normal(0, 0.05, size=len(df))
    
    # Calculate final probability between 0 and 1
    df["delay_probability"] = (base_prob + noise).clip(0.01, 0.99)
    
    # Categorize risk
    conditions = [
        df["delay_probability"] >= 0.65,
        df["delay_probability"] >= 0.35,
        df["delay_probability"] < 0.35
    ]
    choices = ["High", "Medium", "Low"]
    df["delay_risk_label"] = np.select(conditions, choices, default="Low")
    
    logger.info(f"Computed delivery delay predictions for {len(df)} vendors.")
    return df
