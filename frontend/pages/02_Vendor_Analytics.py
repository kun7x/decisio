"""
Decisio – Vendor Analytics Page
Scorecards, performance ranking, risk profiles, ABC analysis.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from frontend.components.theme import inject_theme, section_header, BRAND_PRIMARY, BRAND_SECONDARY, BRAND_SUCCESS, BRAND_WARNING, BRAND_DANGER, BRAND_MUTED, BRAND_BORDER
from frontend.components.charts import bar_chart, donut_chart, scatter_chart
from frontend.components.api_client import get_vendor_scorecards, get_vendor_ranking, get_risk_distribution, get_abc_distribution

st.set_page_config(page_title="Vendor Analytics – Decisio", page_icon="🏢", layout="wide")
inject_theme()

st.markdown("# Vendor Analytics")
st.markdown(f"<p style='color:{BRAND_MUTED}; margin-top:-0.5rem; margin-bottom:1.5rem; font-size:0.9rem;'>Vendor scorecards, performance ranking, and risk profiling.</p>", unsafe_allow_html=True)

# ── Fetch ─────────────────────────────────────────────────────────────────────
with st.spinner("Loading vendor data..."):
    vendors = get_vendor_scorecards(limit=100)
    ranking = get_vendor_ranking()
    abc = get_abc_distribution()

if not vendors:
    st.warning("No vendor data found. Ensure the API server is running.")
    st.stop()

df = pd.DataFrame(vendors)
df_rank = pd.DataFrame(ranking)

# ── Filters ───────────────────────────────────────────────────────────────────
col_f1, col_f2, col_f3 = st.columns([1.5, 1, 1])
with col_f1:
    search = st.text_input("🔍 Search Vendor", placeholder="Type vendor name...")
with col_f2:
    risk_filter = st.selectbox("Risk Level", ["All", "High", "Medium", "Low"])
with col_f3:
    abc_filter = st.selectbox("ABC Class", ["All", "A", "B", "C"])

# Apply filters
df_filtered = df.copy()
if search:
    df_filtered = df_filtered[df_filtered["vendor_name"].str.contains(search, case=False, na=False)]
if risk_filter != "All":
    df_filtered = df_filtered[df_filtered["risk_label"] == risk_filter]
if abc_filter != "All":
    df_filtered = df_filtered[df_filtered["abc_class"] == abc_filter]

# ── KPI Strip ─────────────────────────────────────────────────────────────────
k1, k2, k3, k4, k5 = st.columns(5)
total_spend = df_filtered["total_purchase_dollars"].sum()
total_gp = df_filtered["gross_profit"].sum()
avg_margin = df_filtered["avg_profit_margin"].mean()
avg_risk = df_filtered["risk_score"].mean()

for col, label, value, color in [
    (k1, "Vendors", str(len(df_filtered)), BRAND_PRIMARY),
    (k2, "Total Spend", f"${total_spend/1e6:.1f}M", BRAND_PRIMARY),
    (k3, "Gross Profit", f"${total_gp/1e6:.1f}M", BRAND_SUCCESS),
    (k4, "Avg Margin", f"{avg_margin:.1f}%", BRAND_SUCCESS),
    (k5, "Avg Risk Score", f"{avg_risk:.3f}", BRAND_WARNING if avg_risk > 0.4 else BRAND_SUCCESS),
]:
    with col:
        st.markdown(
            f"""<div style="background:#111827;border:1px solid {BRAND_BORDER};border-radius:10px;padding:0.85rem;text-align:center;margin-bottom:1rem;">
            <div style="font-size:0.65rem;color:{BRAND_MUTED};text-transform:uppercase;letter-spacing:0.1em;">{label}</div>
            <div style="font-size:1.4rem;font-weight:700;color:{color};">{value}</div>
            </div>""",
            unsafe_allow_html=True,
        )

# ── Charts Row ────────────────────────────────────────────────────────────────
col1, col2 = st.columns([2, 1])

with col1:
    section_header("Profit Margin vs. Purchase Spend (Bubble = Unsold Inventory)", "📊")
    if not df_filtered.empty:
        fig = go.Figure()
        for risk_label, color in [("High", BRAND_DANGER), ("Medium", BRAND_WARNING), ("Low", BRAND_SUCCESS)]:
            mask = df_filtered["risk_label"] == risk_label
            sub = df_filtered[mask]
            if not sub.empty:
                fig.add_trace(go.Scatter(
                    x=sub["total_purchase_dollars"],
                    y=sub["avg_profit_margin"],
                    mode="markers",
                    name=f"Risk: {risk_label}",
                    marker=dict(
                        size=(sub["unsold_inventory_value"] / (sub["unsold_inventory_value"].max() + 1) * 30 + 8),
                        color=color,
                        opacity=0.75,
                        line=dict(width=1, color="#1E2D40"),
                    ),
                    text=sub["vendor_name"],
                    hovertemplate="<b>%{text}</b><br>Spend: $%{x:,.0f}<br>Margin: %{y:.1f}%<extra></extra>",
                ))
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter", color="#E8EDF5"),
            xaxis=dict(title="Total Purchase Spend ($)", gridcolor="#1E2D40", tickfont=dict(color=BRAND_MUTED)),
            yaxis=dict(title="Avg Profit Margin (%)", gridcolor="#1E2D40", tickfont=dict(color=BRAND_MUTED)),
            legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#E8EDF5")),
            height=420, margin=dict(l=20, r=20, t=30, b=20),
        )
        st.plotly_chart(fig, use_container_width=True)

with col2:
    section_header("ABC Class Distribution", "📐")
    if abc:
        fig2 = go.Figure(go.Pie(
            labels=list(abc.keys()),
            values=[v["count"] for v in abc.values()],
            hole=0.55,
            marker=dict(colors=[BRAND_PRIMARY, BRAND_SECONDARY, BRAND_MUTED], line=dict(color="#0A0E1A", width=2)),
            textinfo="percent+label",
            textfont=dict(color="#E8EDF5", size=11),
        ))
        fig2.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter", color="#E8EDF5"),
            showlegend=False, height=420,
            margin=dict(l=20, r=20, t=30, b=20),
        )
        st.plotly_chart(fig2, use_container_width=True)

# ── Performance Ranking Table ─────────────────────────────────────────────────
section_header("Vendor Performance Scorecard", "🏆")
if not df_filtered.empty:
    display_cols = {
        "rank": "Rank",
        "vendor_name": "Vendor",
        "total_purchase_dollars": "Spend ($)",
        "total_sales_dollars": "Revenue ($)",
        "avg_profit_margin": "Margin (%)",
        "inventory_turnover": "Inv. Turnover",
        "freight_cost_ratio": "Freight Ratio",
        "risk_score": "Risk Score",
        "risk_label": "Risk",
        "abc_class": "ABC",
    }

    # Merge rank if available
    if not df_rank.empty and "rank" in df_rank.columns:
        merged = df_filtered.merge(
            df_rank[["vendor_number", "rank", "performance_index"]],
            on="vendor_number", how="left"
        )
    else:
        merged = df_filtered.copy()
        merged["rank"] = range(1, len(merged) + 1)

    merged = merged.sort_values("rank").reset_index(drop=True)
    show_df = merged[[c for c in display_cols.keys() if c in merged.columns]].rename(columns=display_cols)

    def _style_risk(val):
        if val == "High": return "background-color:rgba(255,75,107,0.12);color:#FF4B6B;font-weight:700;"
        if val == "Medium": return "background-color:rgba(255,181,71,0.12);color:#FFB547;font-weight:700;"
        return "background-color:rgba(0,229,160,0.12);color:#00E5A0;font-weight:700;"

    def _style_abc(val):
        if val == "A": return f"color:{BRAND_PRIMARY};font-weight:700;"
        if val == "B": return f"color:{BRAND_SECONDARY};font-weight:600;"
        return f"color:{BRAND_MUTED};"

    fmt_map = {}
    if "Spend ($)" in show_df.columns:        fmt_map["Spend ($)"] = "${:,.0f}"
    if "Revenue ($)" in show_df.columns:      fmt_map["Revenue ($)"] = "${:,.0f}"
    if "Margin (%)" in show_df.columns:       fmt_map["Margin (%)"] = "{:.1f}%"
    if "Inv. Turnover" in show_df.columns:    fmt_map["Inv. Turnover"] = "{:.3f}"
    if "Freight Ratio" in show_df.columns:    fmt_map["Freight Ratio"] = "{:.3f}"
    if "Risk Score" in show_df.columns:       fmt_map["Risk Score"] = "{:.3f}"

    styled = (
        show_df.style
        .applymap(_style_risk, subset=["Risk"])
        .applymap(_style_abc, subset=["ABC"])
        .format(fmt_map)
        .set_properties(**{"background-color": "#111827", "color": "#E8EDF5", "border": "1px solid #1E2D40", "font-size": "0.82rem"})
    )
    st.dataframe(styled, use_container_width=True, hide_index=True, height=450)
