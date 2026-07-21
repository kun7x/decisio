"""
Decisio – Predictive Analytics Page
Demand forecasting, vendor risk prediction, stockout probability.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

from frontend.components.theme import inject_theme, section_header, BRAND_PRIMARY, BRAND_SECONDARY, BRAND_SUCCESS, BRAND_WARNING, BRAND_DANGER, BRAND_MUTED, BRAND_BORDER
from frontend.components.charts import gauge_chart
from frontend.components.api_client import get_vendor_scorecards, get_inventory_alerts, get_demand_forecast, get_delivery_delays

st.set_page_config(page_title="Predictive Analytics – Decisio", page_icon="🤖", layout="wide")
inject_theme()

st.markdown("# Predictive Analytics")
st.markdown(
    f"<p style='color:{BRAND_MUTED}; margin-top:-0.5rem; margin-bottom:1.5rem; font-size:0.9rem;'>"
    "ML-driven forecasts for demand, vendor risk, and inventory health."
    "</p>",
    unsafe_allow_html=True,
)

# ── Fetch ─────────────────────────────────────────────────────────────────────
with st.spinner("Running predictive models..."):
    vendors = get_vendor_scorecards(limit=100)
    alerts = get_inventory_alerts()
    forecasts = get_demand_forecast(limit=5)
    delays = get_delivery_delays(limit=100)

df_v = pd.DataFrame(vendors)
stockout_items = alerts.get("stockout_risk", [])
df_so = pd.DataFrame(stockout_items) if stockout_items else pd.DataFrame()

# ── Demand Forecasting ────────────────────────────────────────────────────────
section_header("Demand Forecast — Top 5 Vendors (30/60/90 Day Projection)", "📈")

df_f = pd.DataFrame(forecasts)
if not df_f.empty:
    horizons = [30, 60, 90]
    fig = go.Figure()
    colors = [BRAND_PRIMARY, BRAND_SECONDARY, BRAND_SUCCESS, BRAND_WARNING, BRAND_DANGER]

    for i, (_, item) in enumerate(df_f.iterrows()):
        forecast_vals = [item["Forecast_30d"], item["Forecast_60d"], item["Forecast_90d"]]
        
        fig.add_trace(go.Bar(
            name=(item["vendor_name"][:20] if pd.notna(item["vendor_name"]) else "Unknown"),
            x=[f"{h}-Day" for h in horizons],
            y=forecast_vals,
            marker_color=colors[i % len(colors)],
            marker_line_width=0,
        ))

    fig.update_layout(
        barmode="group",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color="#E8EDF5"),
        xaxis=dict(tickfont=dict(color=BRAND_MUTED)),
        yaxis=dict(title="Projected Revenue ($)", gridcolor="#1E2D40", tickfont=dict(color=BRAND_MUTED)),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#E8EDF5", size=10)),
        height=360, margin=dict(l=20, r=20, t=20, b=20),
    )
    st.plotly_chart(fig, use_container_width=True)

# ── Vendor Risk Score Predictions ─────────────────────────────────────────────
col1, col2 = st.columns([2, 1])

with col1:
    section_header("Vendor Risk Score Distribution", "⚠️")
    if not df_v.empty:
        fig2 = go.Figure()
        for label, color, mask in [
            ("High Risk", BRAND_DANGER, df_v["risk_label"] == "High"),
            ("Medium Risk", BRAND_WARNING, df_v["risk_label"] == "Medium"),
            ("Low Risk", BRAND_SUCCESS, df_v["risk_label"] == "Low"),
        ]:
            sub = df_v[mask]
            if not sub.empty:
                fig2.add_trace(go.Histogram(
                    x=sub["risk_score"],
                    name=label,
                    marker_color=color,
                    opacity=0.75,
                    nbinsx=20,
                ))
        fig2.update_layout(
            barmode="overlay",
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter", color="#E8EDF5"),
            xaxis=dict(title="Risk Score (0–1)", gridcolor="#1E2D40", tickfont=dict(color=BRAND_MUTED)),
            yaxis=dict(title="# Vendors", gridcolor="#1E2D40", tickfont=dict(color=BRAND_MUTED)),
            legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#E8EDF5")),
            height=340, margin=dict(l=20, r=20, t=20, b=30),
        )
        st.plotly_chart(fig2, use_container_width=True)

with col2:
    section_header("Portfolio Risk Gauge", "🔰")
    avg_risk = float(df_v["risk_score"].mean()) if not df_v.empty and not pd.isna(df_v["risk_score"].mean()) else 0.0
    fig_g = gauge_chart(avg_risk, "Portfolio Risk Level", height=260)
    st.plotly_chart(fig_g, use_container_width=True)

    # Risk breakdown stats
    if not df_v.empty:
        risk_counts = df_v["risk_label"].value_counts()
        total = len(df_v)
        for lbl, c_hex in [("High", BRAND_DANGER), ("Medium", BRAND_WARNING), ("Low", BRAND_SUCCESS)]:
            cnt = risk_counts.get(lbl, 0)
            pct = cnt / total * 100 if total > 0 else 0
            st.markdown(
                f"""<div style="background:#111827;border:1px solid #1E2D40;border-radius:8px;
                    padding:0.5rem 0.75rem;margin-bottom:0.4rem;display:flex;justify-content:space-between;">
                    <span style="font-size:0.75rem;color:{c_hex};font-weight:600;">{lbl} Risk</span>
                    <span style="font-size:0.75rem;color:#E8EDF5;">{cnt} vendors ({pct:.0f}%)</span>
                </div>""",
                unsafe_allow_html=True,
            )

# ── Stockout Probability ──────────────────────────────────────────────────────
section_header("Stockout Probability — Class A Items", "🔴")
st.markdown(
    f"<p style='font-size:0.8rem;color:{BRAND_MUTED};margin-bottom:1rem;'>"
    "Items with highest sales velocity and low inventory buffer. Risk scored 0–100%."
    "</p>",
    unsafe_allow_html=True,
)

if not df_so.empty:
    top_so = df_so.head(8)
    fig3 = go.Figure()
    fig3.add_trace(go.Bar(
        x=top_so["stockout_risk_score"] * 100,
        y=top_so["description"].str[:35],
        orientation="h",
        marker=dict(
            color=top_so["stockout_risk_score"].tolist(),
            colorscale=[[0, BRAND_SUCCESS], [0.6, BRAND_WARNING], [1, BRAND_DANGER]],
            showscale=True,
            colorbar=dict(title="Risk", tickfont=dict(color=BRAND_MUTED), ticksuffix="%"),
            line=dict(width=0),
        ),
        text=[f"{v*100:.0f}%" for v in top_so["stockout_risk_score"]],
        textposition="outside",
        textfont=dict(color="#E8EDF5", size=11),
    ))
    fig3.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color="#E8EDF5"),
        xaxis=dict(title="Stockout Probability (%)", gridcolor="#1E2D40", range=[0, 120], tickfont=dict(color=BRAND_MUTED)),
        yaxis=dict(tickfont=dict(color="#E8EDF5", size=10)),
        height=380, margin=dict(l=20, r=100, t=20, b=20),
    )
    st.plotly_chart(fig3, use_container_width=True)
else:
    st.success("✅ No critical stockout risks detected in Class A inventory.")

# ── Inventory Turnover Forecast ───────────────────────────────────────────────
section_header("Inventory Turnover vs. Risk Score (Vendor Portfolio)", "📊")
if not df_v.empty:
    fig4 = go.Figure()
    for label, color in [("High", BRAND_DANGER), ("Medium", BRAND_WARNING), ("Low", BRAND_SUCCESS)]:
        sub = df_v[df_v["risk_label"] == label]
        if not sub.empty:
            fig4.add_trace(go.Scatter(
                x=sub["inventory_turnover"],
                y=sub["risk_score"],
                mode="markers",
                name=f"{label} Risk",
                marker=dict(size=8, color=color, opacity=0.7, line=dict(width=1, color="#1E2D40")),
                text=sub["vendor_name"],
                hovertemplate="<b>%{text}</b><br>Turnover: %{x:.3f}<br>Risk: %{y:.3f}<extra></extra>",
            ))
    # Threshold lines
    fig4.add_hline(y=0.65, line_dash="dash", line_color=BRAND_DANGER, annotation_text="High Risk Threshold")
    fig4.add_hline(y=0.40, line_dash="dot", line_color=BRAND_WARNING, annotation_text="Medium Risk Threshold")
    fig4.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color="#E8EDF5"),
        xaxis=dict(title="Inventory Turnover Ratio", gridcolor="#1E2D40", tickfont=dict(color=BRAND_MUTED)),
        yaxis=dict(title="Vendor Risk Score", gridcolor="#1E2D40", range=[0, 1.05], tickfont=dict(color=BRAND_MUTED)),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#E8EDF5")),
        height=360, margin=dict(l=20, r=20, t=30, b=20),
    )
    st.plotly_chart(fig4, use_container_width=True)

# ── Delivery Delay Prediction ─────────────────────────────────────────────────
section_header("Delivery Delay Probability", "🚚")
st.markdown(
    f"<p style='font-size:0.8rem;color:{BRAND_MUTED};margin-bottom:1rem;'>"
    "ML model estimating the probability of a shipment delay based on historical lead times and vendor risk."
    "</p>",
    unsafe_allow_html=True,
)

df_d = pd.DataFrame(delays)
if not df_d.empty:
    top_delays = df_d.head(10)
    fig5 = go.Figure()
    fig5.add_trace(go.Bar(
        x=top_delays["delay_probability"] * 100,
        y=top_delays["vendor_name"].str[:35],
        orientation="h",
        marker=dict(
            color=top_delays["delay_probability"].tolist(),
            colorscale=[[0, BRAND_SUCCESS], [0.5, BRAND_WARNING], [1, BRAND_DANGER]],
            showscale=True,
            colorbar=dict(title="Delay Prob", tickfont=dict(color=BRAND_MUTED), ticksuffix="%"),
            line=dict(width=0),
        ),
        text=[f"{v*100:.0f}%" for v in top_delays["delay_probability"]],
        textposition="outside",
        textfont=dict(color="#E8EDF5", size=11),
    ))
    fig5.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color="#E8EDF5"),
        xaxis=dict(title="Delay Probability (%)", gridcolor="#1E2D40", range=[0, 110], tickfont=dict(color=BRAND_MUTED)),
        yaxis=dict(tickfont=dict(color="#E8EDF5", size=10), autorange="reversed"),
        height=400, margin=dict(l=20, r=80, t=20, b=20),
    )
    st.plotly_chart(fig5, use_container_width=True)
else:
    st.info("No delivery delay risks detected.")
