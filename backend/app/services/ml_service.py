"""
Decisio – ML Service
Wrapper service for exposing ML predictions via the API.
"""
import pandas as pd
from sqlalchemy.orm import Session
from ..models.vendor import VendorMaster, VendorPerformance
from ...ml.demand_forecast import compute_demand_forecast
from ...ml.delivery_delay import predict_delivery_delay


def get_demand_forecast(db: Session, limit: int = 10) -> list[dict]:
    """
    Returns 30/60/90 day demand forecasts for the top-selling items.
    """
    # Fetch top selling products from DB
    results = db.query(VendorPerformance).order_by(
        VendorPerformance.total_sales_dollars.desc()
    ).limit(limit).all()
    
    if not results:
        return []
        
    # Convert ORM to DataFrame
    data = []
    for r in results:
        data.append({
            "vendor_name": r.vendor_name,
            "description": r.description,
            "total_sales_quantity": r.total_sales_quantity,
            "inventory_turnover": r.inventory_turnover,
        })
        
    df = pd.DataFrame(data)
    
    # Run ML model
    forecast_df = compute_demand_forecast(df)
    
    return forecast_df.to_dict(orient="records")


def get_delivery_delays(db: Session, limit: int = 100) -> list[dict]:
    """
    Returns the predicted probability of delivery delays for active vendors.
    """
    # Fetch vendor profiles + their aggregate spend
    results = db.query(
        VendorMaster.vendor_name, 
        VendorMaster.risk_score,
        VendorPerformance.abc_class,
        VendorPerformance.total_purchase_dollars
    ).join(
        VendorPerformance, VendorMaster.vendor_number == VendorPerformance.vendor_number
    ).order_by(
        VendorMaster.risk_score.desc()
    ).limit(limit).all()
    
    if not results:
        return []
        
    df = pd.DataFrame([dict(r._mapping) for r in results])
    
    # Run ML model
    delay_df = predict_delivery_delay(df)
    
    # Sort by delay probability and take top X
    delay_df = delay_df.sort_values(by="delay_probability", ascending=False).head(limit)
    
    return delay_df.to_dict(orient="records")
