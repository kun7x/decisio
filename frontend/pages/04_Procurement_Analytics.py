"""
Decisio – Procurement Analytics Page
Spend analysis, cost optimization, vendor comparison, bulk pricing.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

from frontend.components.theme import inject_theme, section_header, BRAND_PRIMARY, BRAND_SECONDARY, BRAND_SUCCESS, BRAND_WARNING, BRAND_DANGER, BRAND_MUTED, BRAND_BORDER
from frontend.components.api_client import get_procurement_summary, get_cost_optimization, get_spend_by_abc, get_bulk_pricing

st.set_page_config(page_title="Procurement Analytics – Decisio", page_icon="🛒", layout="wide")
inject_theme()

st.markdown("# Procurement Analytics")
st.markdown(f"<p style='color:{BRAND_MUTED}; margin-top:-0.5rem; margin-bottom:1.5rem; font-size:0.9rem;'>Spend distribution, cost efficiency, and procurement optimization opportunities.</p>", unsafe_allow_html=True)

with st.spinner("Loading procurement data..."):
    summary = get_procurement_summary()
    cost_opt = get_cost_optimization()
    spend_abc = get_spend_by_abc()
    bulk = get_bulk_pricing()

if not summary:
    st.warning("No procurement data. Ensure the API server is running.")
    st.stop()

df_proc = pd.DataFrame(summary)
df_cost = pd.DataFrame(cost_opt) if cost_opt else pd.DataFrame()
df_abc_spend = pd.DataFrame(spend_abc) if spend_abc else pd.DataFrame()
df_bulk = pd.DataFrame(bulk) if bulk else pd.DataFrame()

# ── KPI Strip ─────────────────────────────────────────────────────────────────
total_spend = df_proc["total_purchase_dollars"].sum()
total_freight = df_proc["total_freight_cost"].sum()
freight_ratio = total_freight / total_spend if total_spend > 0 else 0

k1, k2, k3, k4 = st.columns(4)
for col, label, value, color in [
    (k1, "Total Procurement Spend", f"${total_spend/1e6:.1f}M", BRAND_PRIMARY),
    (k2, "Total Freight Cost",      f"${total_freight/1e6:.2f}M", BRAND_WARNING),
    (k3, "Freight-to-Spend Ratio",  f"{freight_ratio*100:.2f}%", BRAND_WARNING if freight_ratio > 0.05 else BRAND_SUCCESS),
    (k4, "Vendors Analyzed",        str(len(df_proc)), BRAND_PRIMARY),
]:
    with col:
        st.markdown(
            f"""<div style="background:#111827;border:1px solid {BRAND_BORDER};border-radius:10px;padding:1rem;text-align:center;margin-bottom:1rem;">
            <div style="font-size:0.65rem;color:{BRAND_MUTED};text-transform:uppercase;">{label}</div>
            <div style="font-size:1.4rem;font-weight:700;color:{color};">{value}</div>
            </div>""",
            unsafe_allow_html=True,
        )

# ── Charts ────────────────────────────────────────────────────────────────────
col1, col2 = st.columns([2, 1])

with col1:
    section_header("Top Vendors by Spend vs. Freight Cost", "💸")
    top15 = df_proc.head(15)
    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Purchase Spend", x=top15["vendor_name"].str[:20],
        y=top15["total_purchase_dollars"],
        marker_color=BRAND_PRIMARY, marker_line_width=0,
    ))
    fig.add_trace(go.Bar(
        name="Freight Cost", x=top15["vendor_name"].str[:20],
        y=top15["total_freight_cost"],
        marker_color=BRAND_DANGER, marker_line_width=0,
    ))
    fig.update_layout(
        barmode="group",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color="#E8EDF5"),
        xaxis=dict(tickangle=-35, tickfont=dict(color=BRAND_MUTED, size=9)),
        yaxis=dict(gridcolor="#1E2D40", tickfont=dict(color=BRAND_MUTED)),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#E8EDF5")),
        height=380, margin=dict(l=20, r=20, t=30, b=90),
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    section_header("Spend by ABC Class", "📊")
    if not df_abc_spend.empty:
        fig2 = go.Figure(go.Pie(
            labels=df_abc_spend["abc_class"],
            values=df_abc_spend["total_spend"],
            hole=0.5,
            marker=dict(
                colors=[BRAND_PRIMARY, BRAND_SECONDARY, BRAND_MUTED],
                line=dict(color="#0A0E1A", width=2),
            ),
            textinfo="percent+label",
            textfont=dict(color="#E8EDF5", size=12),
        ))
        fig2.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter", color="#E8EDF5"),
            showlegend=False, height=380,
            margin=dict(l=20, r=20, t=30, b=20),
        )
        st.plotly_chart(fig2, use_container_width=True)

# ── Bulk Pricing Analysis ─────────────────────────────────────────────────────
col3, col4 = st.columns([1, 2])

with col3:
    section_header("Bulk Order Pricing Effect", "📦")
    if not df_bulk.empty:
        colors_bulk = [BRAND_DANGER, BRAND_WARNING, BRAND_SUCCESS]
        for i, row in df_bulk.iterrows():
            color = colors_bulk[i % 3]
            st.markdown(
                f"""<div style="background:#111827;border:1px solid {BRAND_BORDER};border-left:3px solid {color};border-radius:0 8px 8px 0;padding:0.85rem;margin-bottom:0.6rem;">
                <div style="font-size:0.72rem;color:{BRAND_MUTED};text-transform:uppercase;">{row['order_size']} Orders ({row['count']:,} items)</div>
                <div style="font-size:1.2rem;font-weight:700;color:{color};">${row['avg_unit_price']:.2f} <span style="font-size:0.72rem;color:{BRAND_MUTED};">/ unit</span></div>
                </div>""",
                unsafe_allow_html=True,
            )
        st.markdown(
            f"<p style='font-size:0.78rem;color:{BRAND_MUTED};margin-top:0.5rem;'>💡 Large bulk orders achieve lowest per-unit cost, enabling better margins.</p>",
            unsafe_allow_html=True,
        )

with col4:
    section_header("Cost Optimization Opportunities", "💡")
    if not df_cost.empty:
        df_show = df_cost[["vendor_name", "description", "purchase_price", "actual_price", "price_premium", "total_purchase_dollars", "potential_savings_pct"]].copy()
        df_show.columns = ["Vendor", "Product", "Buy Price", "Market Price", "Premium Ratio", "Spend ($)", "Potential Saving %"]
        st.markdown(
            f"<p style='font-size:0.78rem;color:{BRAND_MUTED};margin-bottom:0.5rem;'>SKUs with price premium &lt; 1.2x (below 20% markup) — renegotiation targets.</p>",
            unsafe_allow_html=True,
        )
        st.dataframe(
            df_show.head(20).style
            .format({
                "Buy Price": "${:.2f}", "Market Price": "${:.2f}",
                "Premium Ratio": "{:.3f}", "Spend ($)": "${:,.0f}",
                "Potential Saving %": "{:.1f}%",
            })
            .set_properties(**{"background-color": "#111827", "color": "#E8EDF5", "border": "1px solid #1E2D40", "font-size": "0.8rem"}),
            use_container_width=True,
            hide_index=True,
            height=300,
        )

# ── Freight Efficiency Scatter ─────────────────────────────────────────────────
section_header("Vendor Freight Efficiency (Spend vs. Freight Ratio)", "🚛")
fig3 = go.Figure()
fig3.add_trace(go.Scatter(
    x=df_proc["total_purchase_dollars"],
    y=df_proc["freight_cost_ratio"] * 100,
    mode="markers",
    marker=dict(
        size=10,
        color=df_proc["freight_cost_ratio"],
        colorscale=[[0, BRAND_SUCCESS], [0.5, BRAND_WARNING], [1, BRAND_DANGER]],
        showscale=True,
        colorbar=dict(title="Ratio", tickfont=dict(color=BRAND_MUTED)),
        line=dict(width=1, color="#1E2D40"),
    ),
    text=df_proc["vendor_name"],
    hovertemplate="<b>%{text}</b><br>Spend: $%{x:,.0f}<br>Freight Ratio: %{y:.2f}%<extra></extra>",
))
fig3.add_hline(y=5.0, line_dash="dash", line_color=BRAND_WARNING, annotation_text="5% threshold")
fig3.update_layout(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter", color="#E8EDF5"),
    xaxis=dict(title="Total Purchase Spend ($)", gridcolor="#1E2D40", tickfont=dict(color=BRAND_MUTED)),
    yaxis=dict(title="Freight Cost Ratio (%)", gridcolor="#1E2D40", tickfont=dict(color=BRAND_MUTED)),
    height=360, margin=dict(l=20, r=20, t=20, b=20),
)
st.plotly_chart(fig3, use_container_width=True)
