"""
Decisio – Inventory Intelligence Page
Stockout risk, overstock detection, ABC analysis, capital at risk.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from frontend.components.theme import inject_theme, section_header, BRAND_PRIMARY, BRAND_SECONDARY, BRAND_SUCCESS, BRAND_WARNING, BRAND_DANGER, BRAND_MUTED, BRAND_BORDER
from frontend.components.api_client import get_inventory_alerts, get_abc_analysis, get_capital_at_risk

st.set_page_config(page_title="Inventory Intelligence – Decisio", page_icon="📦", layout="wide")
inject_theme()

st.markdown("# Inventory Intelligence")
st.markdown(f"<p style='color:{BRAND_MUTED}; margin-top:-0.5rem; margin-bottom:1.5rem; font-size:0.9rem;'>Stockout prediction, overstock detection, and capital-at-risk analysis.</p>", unsafe_allow_html=True)

with st.spinner("Analyzing inventory..."):
    alerts = get_inventory_alerts()
    abc_data = get_abc_analysis()
    capital = get_capital_at_risk()

summary = alerts.get("summary", {})

# ── Summary KPIs ─────────────────────────────────────────────────────────────
k1, k2, k3, k4 = st.columns(4)
for col, label, value, color, icon in [
    (k1, "Stockout Risk Items",   str(summary.get("stockout_count", 0)), BRAND_DANGER,   "🔴"),
    (k2, "Overstock Items",       str(summary.get("overstock_count", 0)), BRAND_WARNING, "🟡"),
    (k3, "Healthy Items",         str(summary.get("healthy_count", 0)), BRAND_SUCCESS,   "🟢"),
    (k4, "Capital Locked",        f"${capital.get('total_locked_capital', 0)/1e6:.1f}M", BRAND_WARNING, "💰"),
]:
    with col:
        st.markdown(
            f"""<div style="background:#111827;border:1px solid {BRAND_BORDER};border-left:4px solid {color};border-radius:0 10px 10px 0;padding:1rem;margin-bottom:1rem;">
            <div style="font-size:0.65rem;color:{BRAND_MUTED};text-transform:uppercase;">{icon} {label}</div>
            <div style="font-size:1.6rem;font-weight:800;color:{color};">{value}</div>
            </div>""",
            unsafe_allow_html=True,
        )

# ── ABC Analysis Section ──────────────────────────────────────────────────────
col1, col2 = st.columns([1.5, 2])

with col1:
    section_header("ABC Classification Summary", "📐")
    if abc_data:
        df_abc = pd.DataFrame(abc_data)
        for _, row in df_abc.iterrows():
            color = {"A": BRAND_PRIMARY, "B": BRAND_SECONDARY, "C": BRAND_MUTED}.get(row["abc_class"], BRAND_MUTED)
            pct = row["spend_pct"]
            st.markdown(
                f"""
                <div style="background:#111827;border:1px solid {BRAND_BORDER};border-radius:10px;padding:1rem;margin-bottom:0.75rem;">
                    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.5rem;">
                        <span style="font-size:1.1rem;font-weight:800;color:{color};">Class {row['abc_class']}</span>
                        <span style="font-size:0.75rem;color:{BRAND_MUTED};">{row['product_count']:,} products</span>
                    </div>
                    <div style="background:{BRAND_BORDER};border-radius:4px;height:6px;margin-bottom:0.5rem;">
                        <div style="background:{color};width:{min(pct,100):.0f}%;height:6px;border-radius:4px;"></div>
                    </div>
                    <div style="display:flex;justify-content:space-between;font-size:0.75rem;color:{BRAND_MUTED};">
                        <span>Spend: ${row['total_spend']/1e6:.1f}M ({pct:.1f}%)</span>
                        <span>Turnover: {row['avg_turnover']:.3f}</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

with col2:
    section_header("Capital Locked by Vendor (Top 10)", "🔒")
    top_vendors = capital.get("top_vendors", [])
    if top_vendors:
        df_cap = pd.DataFrame(top_vendors)
        fig = go.Figure(go.Bar(
            x=df_cap["locked_capital"],
            y=df_cap["vendor_name"].str[:22],
            orientation="h",
            marker=dict(
                color=df_cap["locked_capital"].tolist(),
                colorscale=[[0, BRAND_SECONDARY], [1, BRAND_WARNING]],
                showscale=False,
                line=dict(width=0),
            ),
            text=df_cap["locked_capital"].apply(lambda v: f"${v/1e3:.0f}K"),
            textposition="outside",
            textfont=dict(color=BRAND_MUTED, size=11),
        ))
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter", color="#E8EDF5"),
            xaxis=dict(title="Capital Locked ($)", gridcolor="#1E2D40", tickfont=dict(color=BRAND_MUTED)),
            yaxis=dict(tickfont=dict(color="#E8EDF5", size=11)),
            height=380, margin=dict(l=20, r=80, t=20, b=20),
        )
        st.plotly_chart(fig, use_container_width=True)

# ── Stockout Risk Items ────────────────────────────────────────────────────────
stockout_items = alerts.get("stockout_risk", [])
section_header(f"Stockout Risk Alerts ({len(stockout_items)} items)", "⚠️")

if stockout_items:
    df_so = pd.DataFrame(stockout_items[:20])
    for _, row in df_so.iterrows():
        risk = row.get("stockout_risk_score", 0)
        bar_pct = int(risk * 100)
        bar_color = BRAND_DANGER if risk > 0.8 else BRAND_WARNING

        st.markdown(
            f"""
            <div class="alert-stockout">
                <div style="display:flex;justify-content:space-between;align-items:flex-start;">
                    <div>
                        <span style="font-weight:600;color:#E8EDF5;font-size:0.88rem;">{row.get('description','')[:55]}</span>
                        <span style="font-size:0.72rem;color:{BRAND_MUTED};margin-left:0.75rem;">{row.get('vendor_name','')[:25]}</span>
                    </div>
                    <span style="font-size:0.72rem;font-weight:700;color:{bar_color};background:rgba(255,75,107,0.12);padding:2px 8px;border-radius:12px;">RISK: {bar_pct}%</span>
                </div>
                <div style="background:#1E2D40;border-radius:3px;height:4px;margin-top:0.6rem;">
                    <div style="background:{bar_color};width:{bar_pct}%;height:4px;border-radius:3px;transition:width 0.5s;"></div>
                </div>
                <div style="display:flex;gap:1.5rem;margin-top:0.5rem;font-size:0.72rem;color:{BRAND_MUTED};">
                    <span>Turnover: {row.get('inventory_turnover',0):.3f}</span>
                    <span>Purchased: {int(row.get('total_purchase_quantity',0)):,}</span>
                    <span>Sold: {int(row.get('total_sales_quantity',0)):,}</span>
                    <span>Class: <b style="color:{BRAND_PRIMARY};">{row.get('abc_class','?')}</b></span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
else:
    st.success("✅ No critical stockout risks detected.")

# ── Overstock Items ───────────────────────────────────────────────────────────
overstock_items = alerts.get("overstock", [])
section_header(f"Overstock Alerts ({len(overstock_items)} items)", "📦")

if overstock_items:
    df_os = pd.DataFrame(overstock_items[:15])
    show = df_os[["vendor_name", "description", "abc_class", "inventory_turnover", "unsold_inventory_value"]].copy()
    show.columns = ["Vendor", "Product", "Class", "Turnover", "Locked Value ($)"]
    st.dataframe(
        show.style
        .format({"Turnover": "{:.3f}", "Locked Value ($)": "${:,.0f}"})
        .set_properties(**{"background-color": "#111827", "color": "#E8EDF5", "border": "1px solid #1E2D40"}),
        use_container_width=True,
        hide_index=True,
    )
