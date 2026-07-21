"""
Decisio – ML Module: Stockout Predictor
Uses logistic regression concepts to map inventory turnover and sales velocity
into a probability score of stocking out within N days.
"""
import logging
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

logger = logging.getLogger(__name__)


def compute_stockout_risk(df: pd.DataFrame) -> pd.DataFrame:
    """
    Computes a stockout risk score (0 to 1) using a synthetic logistic regression
    approach (since we only have snapshot aggregated data, we infer the probability).
    """
    df = df.copy()

    # Features:
    # 1. Inventory Turnover (higher means selling fast relative to purchase)
    turnover = df["InventoryTurnover"].clip(0, 1)
    
    # 2. Sales velocity (normalized sales quantity)
    max_sales = df["TotalSalesQuantity"].max()
    sales_velocity = df["TotalSalesQuantity"] / max_sales if max_sales > 0 else 0

    # 3. Unsold buffer ratio (unsold value normalized)
    max_unsold = df["UnsoldInventoryValue"].max() + 1e-6
    unsold_ratio = (df["UnsoldInventoryValue"] / max_unsold).clip(0, 1)

    # We synthesize a target variable for training:
    # If turnover > 0.8 and unsold_ratio < 0.1 -> high risk (1)
    synthetic_target = ((turnover > 0.8) & (unsold_ratio < 0.2)).astype(int)
    
    X = pd.DataFrame({
        "turnover": turnover,
        "velocity": sales_velocity,
        "unsold_ratio": unsold_ratio
    }).fillna(0)

    try:
        # Train simple logistic regression to smooth the probabilities
        model = LogisticRegression(class_weight="balanced", random_state=42)
        model.fit(X, synthetic_target)
        
        # Predict probability of class 1 (stockout risk)
        probs = model.predict_proba(X)[:, 1]
    except Exception as e:
        logger.error(f"LogisticRegression failed: {e}")
        # Fallback to weighted composite
        probs = (turnover * 0.5 + sales_velocity * 0.3 + (1 - unsold_ratio) * 0.2).clip(0, 1)

    df["StockoutRiskScore"] = np.round(probs, 4)
    return df
