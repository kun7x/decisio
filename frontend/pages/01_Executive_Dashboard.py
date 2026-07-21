"""
Decisio – Executive Dashboard
KPIs, spend overview, risk distribution, top vendor analysis.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from frontend.components.theme import inject_theme, section_header, BRAND_PRIMARY, BRAND_SECONDARY, BRAND_SUCCESS, BRAND_WARNING, BRAND_DANGER, BRAND_MUTED
from frontend.components.kpi_card import kpi_row
from frontend.components.charts import bar_chart, donut_chart, gauge_chart
from frontend.components.api_client import (
    get_kpis, get_vendor_scorecards, get_risk_distribution, get_top_risk_vendors
)

st.set_page_config(page_title="Executive Dashboard – Decisio", page_icon="📊", layout="wide")
inject_theme()

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("# Executive Dashboard")
st.markdown(
    f"<p style='color:{BRAND_MUTED}; margin-top:-0.5rem; margin-bottom:1.5rem; font-size:0.9rem;'>"
    "Enterprise-wide procurement and vendor performance overview."
    "</p>",
    unsafe_allow_html=True,
)

# ── Fetch Data ────────────────────────────────────────────────────────────────
with st.spinner("Loading executive KPIs..."):
    kpis = get_kpis()
    vendors = get_vendor_scorecards(limit=50)
    risk_dist = get_risk_distribution()
    top_risk = get_top_risk_vendors(limit=8)

if not kpis:
    st.warning("No data available. Make sure the FastAPI server is running.")
    st.stop()

# ── KPI Row 1 ─────────────────────────────────────────────────────────────────
section_header("Key Performance Indicators", "📈")

def fmt_dollars(v): return f"${v/1e6:.1f}M" if abs(v) >= 1e6 else f"${v/1e3:.0f}K"
def fmt_pct(v): return f"{v:.1f}%"

kpi_row([
    {"label": "Total Procurement Spend",  "value": fmt_dollars(kpis.get("total_spend", 0)),       "icon": "💰", "delta": "vs. target",     "delta_dir": "neutral"},
    {"label": "Total Revenue (Sales)",    "value": fmt_dollars(kpis.get("total_sales", 0)),        "icon": "📈", "delta": "Gross margin",   "delta_dir": "up"},
    {"label": "Active Vendors",           "value": str(kpis.get("active_vendors", 0)),              "icon": "🏢", "delta": "Tracked suppliers", "delta_dir": "neutral"},
    {"label": "Avg Profit Margin",        "value": fmt_pct(kpis.get("avg_profit_margin", 0)),      "icon": "📊", "delta": "Blended margin",  "delta_dir": "up"},
], cols=4)

st.markdown("<div style='height:0.75rem;'></div>", unsafe_allow_html=True)

kpi_row([
    {"label": "High-Risk Vendors",          "value": str(kpis.get("high_risk_vendor_count", 0)),          "icon": "⚠️",  "delta": "Require review",       "delta_dir": "down"},
    {"label": "Stockout Risk Alerts",       "value": str(kpis.get("stockout_risk_count", 0)),             "icon": "🔴",  "delta": "A-class items",        "delta_dir": "down"},
    {"label": "Overstock Products",         "value": str(kpis.get("overstock_product_count", 0)),         "icon": "📦",  "delta": "Capital locked",        "delta_dir": "down"},
    {"label": "Savings Opportunity",        "value": fmt_dollars(kpis.get("procurement_savings_opportunity", 0)), "icon": "💡", "delta": "Identified",     "delta_dir": "up"},
], cols=4)

st.markdown("<div style='height:1rem;'></div>", unsafe_allow_html=True)

# ── Charts Row ────────────────────────────────────────────────────────────────
col1, col2, col3 = st.columns([2, 1.5, 1.5])

with col1:
    section_header("Top Vendors by Procurement Spend", "🏆")
    if vendors:
        df_top = pd.DataFrame(vendors[:12])
        df_top["vendor_short"] = df_top["vendor_name"].str[:20]
        fig = bar_chart(
            df_top.sort_values("total_purchase_dollars"),
            x="vendor_short",
            y="total_purchase_dollars",
            title="",
            color=BRAND_PRIMARY,
            horizontal=True,
            height=380,
        )
        fig.update_traces(
            marker=dict(
                color=df_top.sort_values("total_purchase_dollars")["total_purchase_dollars"].tolist(),
                colorscale=[[0, BRAND_SECONDARY], [1, BRAND_PRIMARY]],
                showscale=False,
            )
        )
        fig.update_layout(xaxis_title="Total Purchase ($)", yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)

with col2:
    section_header("Vendor Risk Distribution", "🎯")
    if risk_dist:
        labels = list(risk_dist.keys())
        values = list(risk_dist.values())
        colors_map = {"High": BRAND_DANGER, "Medium": BRAND_WARNING, "Low": BRAND_SUCCESS}
        colors_list = [colors_map.get(l, BRAND_PRIMARY) for l in labels]

        fig = go.Figure(go.Pie(
            labels=labels, values=values, hole=0.55,
            marker=dict(colors=colors_list, line=dict(color="#0A0E1A", width=2)),
            textinfo="percent+label",
            textfont=dict(color="#E8EDF5", size=11),
        ))
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter", color="#E8EDF5"),
            showlegend=True, height=380,
            legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#E8EDF5")),
            margin=dict(l=20, r=20, t=20, b=20),
            annotations=[dict(
                text=f"<b>{sum(values)}</b><br>Vendors",
                x=0.5, y=0.5, showarrow=False,
                font=dict(size=14, color="#E8EDF5"),
            )],
        )
        st.plotly_chart(fig, use_container_width=True)

with col3:
    section_header("Platform Risk Score", "🔰")
    avg_risk = kpis.get("avg_risk_score", 0)
    fig = gauge_chart(avg_risk, "Platform Risk Level", height=250)
    st.plotly_chart(fig, use_container_width=True)

    # Inventory & freight summary mini cards
    st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)
    unsold = kpis.get("total_unsold_inventory", 0)
    freight = kpis.get("total_freight_cost", 0)
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(
            f"""<div style="background:#111827;border:1px solid #1E2D40;border-radius:10px;padding:0.75rem;text-align:center;">
            <div style="font-size:0.65rem;color:{BRAND_MUTED};text-transform:uppercase;">Capital Locked</div>
            <div style="font-size:1.1rem;font-weight:700;color:{BRAND_WARNING};">{fmt_dollars(unsold)}</div>
            </div>""",
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f"""<div style="background:#111827;border:1px solid #1E2D40;border-radius:10px;padding:0.75rem;text-align:center;">
            <div style="font-size:0.65rem;color:{BRAND_MUTED};text-transform:uppercase;">Freight Costs</div>
            <div style="font-size:1.1rem;font-weight:700;color:{BRAND_DANGER};">{fmt_dollars(freight)}</div>
            </div>""",
            unsafe_allow_html=True,
        )

# ── High Risk Vendor Table ────────────────────────────────────────────────────
st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)
section_header("High-Risk Vendor Watch List", "⚠️")

if top_risk:
    df_risk = pd.DataFrame(top_risk)

    def color_risk(val):
        if val == "High":
            return f"background-color: rgba(255,75,107,0.12); color: #FF4B6B; font-weight:600;"
        elif val == "Medium":
            return f"background-color: rgba(255,181,71,0.12); color: #FFB547; font-weight:600;"
        return f"background-color: rgba(0,229,160,0.12); color: #00E5A0; font-weight:600;"

    def color_score(val):
        if val > 0.65: return "color: #FF4B6B; font-weight:700;"
        if val > 0.40: return "color: #FFB547; font-weight:700;"
        return "color: #00E5A0;"

    styled = (
        df_risk.rename(columns={
            "vendor_number": "ID",
            "vendor_name": "Vendor",
            "risk_score": "Risk Score",
            "risk_label": "Risk Level",
        })
        .style
        .applymap(color_risk, subset=["Risk Level"])
        .applymap(color_score, subset=["Risk Score"])
        .format({"Risk Score": "{:.3f}"})
        .set_properties(**{"background-color": "#111827", "color": "#E8EDF5", "border": "1px solid #1E2D40"})
    )
    st.dataframe(styled, use_container_width=True, hide_index=True)

# ── Vendor Performance Pareto ─────────────────────────────────────────────────
section_header("Purchase Concentration (Pareto Analysis)", "📐")
if vendors:
    df_v = pd.DataFrame(vendors[:15])
    df_v["cumulative_pct"] = df_v["purchase_contribution_pct"].cumsum()

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df_v["vendor_name"].str[:18],
        y=df_v["purchase_contribution_pct"],
        name="Spend %",
        marker_color=BRAND_PRIMARY,
        marker_line_width=0,
    ))
    fig.add_trace(go.Scatter(
        x=df_v["vendor_name"].str[:18],
        y=df_v["cumulative_pct"],
        name="Cumulative %",
        mode="lines+markers",
        line=dict(color=BRAND_WARNING, width=2),
        marker=dict(size=6),
        yaxis="y2",
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color="#E8EDF5"),
        yaxis=dict(title="Spend Contribution %", gridcolor="#1E2D40", tickfont=dict(color=BRAND_MUTED)),
        yaxis2=dict(title="Cumulative %", overlaying="y", side="right", gridcolor="rgba(0,0,0,0)", tickfont=dict(color=BRAND_MUTED), range=[0, 120]),
        xaxis=dict(tickangle=-30, tickfont=dict(color=BRAND_MUTED, size=10)),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#E8EDF5")),
        height=380, margin=dict(l=20, r=60, t=30, b=80),
        barmode="overlay",
    )
    st.plotly_chart(fig, use_container_width=True)
