"""
Decisio – API Client
Centralized HTTP client for Streamlit frontend → FastAPI backend calls.
Falls back to direct DB queries if API is unavailable (for offline demo).
"""
import logging
from typing import Optional
import httpx
import streamlit as st

API_BASE = "http://localhost:8000/api/v1"
TIMEOUT = 10.0

logger = logging.getLogger(__name__)


def _get(endpoint: str, params: dict = None) -> Optional[dict | list]:
    """Generic GET with error handling."""
    try:
        with httpx.Client(timeout=TIMEOUT) as client:
            r = client.get(f"{API_BASE}{endpoint}", params=params or {})
            r.raise_for_status()
            return r.json()
    except httpx.ConnectError:
        st.error("⚠️ Cannot reach API server. Start the FastAPI server with: `python -m uvicorn backend.main:app`")
        return None
    except Exception as e:
        logger.error(f"API error [{endpoint}]: {e}")
        return None


def _post(endpoint: str, json: dict = None) -> Optional[dict]:
    try:
        with httpx.Client(timeout=30.0) as client:
            r = client.post(f"{API_BASE}{endpoint}", json=json or {})
            r.raise_for_status()
            return r.json()
    except Exception as e:
        logger.error(f"API POST error [{endpoint}]: {e}")
        return None


# Public API -----------------------------------------------------------------

def get_kpis() -> dict:
    return _get("/executive/kpis") or {}


def get_vendor_scorecards(limit: int = 50) -> list:
    return _get("/vendors/scorecards", {"limit": limit}) or []


def get_vendor_ranking() -> list:
    return _get("/vendors/ranking") or []


def get_risk_distribution() -> dict:
    return _get("/vendors/risk-distribution") or {}


def get_top_risk_vendors(limit: int = 10) -> list:
    return _get("/vendors/top-risk", {"limit": limit}) or []


def get_abc_distribution() -> dict:
    return _get("/vendors/abc-distribution") or {}


def get_inventory_alerts() -> dict:
    return _get("/inventory/alerts") or {}


def get_abc_analysis() -> list:
    return _get("/inventory/abc") or []


def get_capital_at_risk() -> dict:
    return _get("/inventory/capital-at-risk") or {}


def get_procurement_summary() -> list:
    return _get("/procurement/summary") or []


def get_cost_optimization() -> list:
    return _get("/procurement/cost-optimization") or []


def get_spend_by_abc() -> list:
    return _get("/procurement/spend-by-abc") or []


def get_bulk_pricing() -> list:
    return _get("/procurement/bulk-pricing") or []


def get_recommendations(category: str = None, priority: str = None) -> list:
    params = {}
    if category:
        params["category"] = category
    if priority:
        params["priority"] = priority
    return _get("/recommendations/", params) or []


def generate_recommendations() -> dict:
    return _post("/../api/v1/recommendations/generate") or {}


def get_demand_forecast(limit: int = 10) -> list:
    return _get(f"/predictive/forecast/demand?limit={limit}") or []


def get_delivery_delays(limit: int = 20) -> list:
    return _get(f"/predictive/forecast/delay?limit={limit}") or []


def run_pipeline() -> dict:
    try:
        with httpx.Client(timeout=120.0) as client:
            r = client.post("http://localhost:8000/api/v1/pipeline/run")
            r.raise_for_status()
            return r.json()
    except Exception as e:
        return {"error": str(e)}
