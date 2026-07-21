"""
Decisio – Reports Page
Generate and download executive, vendor, and inventory reports.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import io
import streamlit as st
import pandas as pd
from datetime import datetime

from frontend.components.theme import inject_theme, section_header, BRAND_PRIMARY, BRAND_MUTED, BRAND_BORDER, BRAND_SUCCESS
from frontend.components.api_client import get_kpis, get_vendor_scorecards, get_inventory_alerts, get_recommendations, get_procurement_summary

st.set_page_config(page_title="Reports – Decisio", page_icon="📄", layout="wide")
inject_theme()

st.markdown("# Reports & Exports")
st.markdown(
    f"<p style='color:{BRAND_MUTED}; margin-top:-0.5rem; margin-bottom:1.5rem; font-size:0.9rem;'>"
    "Generate and download executive summaries, vendor scorecards, and operational reports."
    "</p>",
    unsafe_allow_html=True,
)

# ── Fetch ─────────────────────────────────────────────────────────────────────
with st.spinner("Preparing report data..."):
    kpis = get_kpis()
    vendors = get_vendor_scorecards(limit=200)
    alerts = get_inventory_alerts()
    recs = get_recommendations()
    proc = get_procurement_summary()

timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
date_str = datetime.now().strftime("%Y%m%d")


def df_to_csv(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8")


def df_to_excel(sheets: dict[str, pd.DataFrame]) -> bytes:
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="xlsxwriter") as writer:
        for sheet_name, df in sheets.items():
            df.to_excel(writer, sheet_name=sheet_name[:31], index=False)
    return buf.getvalue()


# ── Report Cards ──────────────────────────────────────────────────────────────
col1, col2 = st.columns(2)

with col1:
    # ── Executive Summary ─────────────────────────────────────────────────────
    st.markdown(
        f"""<div style="background:#111827;border:1px solid {BRAND_BORDER};border-radius:12px;padding:1.5rem;margin-bottom:1.25rem;">
        <div style="font-size:1rem;font-weight:700;color:#E8EDF5;margin-bottom:0.5rem;">📊 Executive KPI Summary</div>
        <div style="font-size:0.8rem;color:{BRAND_MUTED};margin-bottom:1rem;">Platform-wide KPIs: spend, margins, risk levels, and savings opportunities.</div>
        </div>""",
        unsafe_allow_html=True,
    )
    if kpis:
        df_kpi = pd.DataFrame([{
            "Metric": k.replace("_", " ").title(),
            "Value": str(round(v, 2) if isinstance(v, float) else v),
        } for k, v in kpis.items()])
        st.dataframe(df_kpi.style.set_properties(**{"background-color": "#111827", "color": "#E8EDF5"}), use_container_width=True, hide_index=True, height=250)
        st.download_button(
            "⬇ Download Executive KPI Report (CSV)",
            data=df_to_csv(df_kpi),
            file_name=f"decisio_executive_kpis_{date_str}.csv",
            mime="text/csv",
        )

    # ── Recommendations Report ────────────────────────────────────────────────
    st.markdown("<div style='height:1rem;'></div>", unsafe_allow_html=True)
    st.markdown(
        f"""<div style="background:#111827;border:1px solid {BRAND_BORDER};border-radius:12px;padding:1.5rem;margin-bottom:1.25rem;">
        <div style="font-size:1rem;font-weight:700;color:#E8EDF5;margin-bottom:0.5rem;">💡 Recommendations Report</div>
        <div style="font-size:0.8rem;color:{BRAND_MUTED};margin-bottom:1rem;">All AI-generated recommendations with impact values and action items.</div>
        </div>""",
        unsafe_allow_html=True,
    )
    if recs:
        df_recs = pd.DataFrame(recs)[["priority", "category", "entity_name", "problem_statement", "recommended_action", "expected_impact", "impact_value"]]
        df_recs.columns = ["Priority", "Category", "Entity", "Problem", "Action", "Expected Impact", "Impact Value ($)"]
        st.dataframe(df_recs.style.set_properties(**{"background-color": "#111827", "color": "#E8EDF5"}), use_container_width=True, hide_index=True, height=200)
        st.download_button(
            "⬇ Download Recommendations (CSV)",
            data=df_to_csv(df_recs),
            file_name=f"decisio_recommendations_{date_str}.csv",
            mime="text/csv",
        )

with col2:
    # ── Vendor Scorecard Report ────────────────────────────────────────────────
    st.markdown(
        f"""<div style="background:#111827;border:1px solid {BRAND_BORDER};border-radius:12px;padding:1.5rem;margin-bottom:1.25rem;">
        <div style="font-size:1rem;font-weight:700;color:#E8EDF5;margin-bottom:0.5rem;">🏢 Vendor Scorecard Report</div>
        <div style="font-size:0.8rem;color:{BRAND_MUTED};margin-bottom:1rem;">Full vendor analytics: spend, margins, risk scores, ABC classification.</div>
        </div>""",
        unsafe_allow_html=True,
    )
    if vendors:
        df_v = pd.DataFrame(vendors)
        preview_cols = ["vendor_name", "total_purchase_dollars", "total_sales_dollars", "avg_profit_margin", "risk_label", "abc_class", "risk_score"]
        st.dataframe(df_v[preview_cols].head(15).style.set_properties(**{"background-color": "#111827", "color": "#E8EDF5"}), use_container_width=True, hide_index=True, height=250)
        st.download_button(
            "⬇ Download Vendor Scorecard (CSV)",
            data=df_to_csv(df_v),
            file_name=f"decisio_vendor_scorecard_{date_str}.csv",
            mime="text/csv",
        )

    # ── Full Excel Report ─────────────────────────────────────────────────────
    st.markdown("<div style='height:1rem;'></div>", unsafe_allow_html=True)
    st.markdown(
        f"""<div style="background:#111827;border:1px solid {BRAND_BORDER};border-radius:12px;padding:1.5rem;margin-bottom:1.25rem;">
        <div style="font-size:1rem;font-weight:700;color:#E8EDF5;margin-bottom:0.5rem;">📋 Full Platform Report (Excel)</div>
        <div style="font-size:0.8rem;color:{BRAND_MUTED};margin-bottom:1rem;">Multi-sheet Excel workbook: KPIs + Vendors + Inventory + Procurement + Recommendations.</div>
        </div>""",
        unsafe_allow_html=True,
    )
    if st.button("🔄 Generate Full Report"):
        with st.spinner("Generating Excel report..."):
            sheets = {}
            if kpis:
                sheets["Executive KPIs"] = pd.DataFrame([{"Metric": k.replace("_"," ").title(), "Value": v} for k, v in kpis.items()])
            if vendors:
                sheets["Vendor Scorecards"] = pd.DataFrame(vendors)
            if recs:
                df_r = pd.DataFrame(recs)
                sheets["Recommendations"] = df_r
            if proc:
                sheets["Procurement"] = pd.DataFrame(proc)
            stockout = alerts.get("stockout_risk", [])
            if stockout:
                sheets["Stockout Risk"] = pd.DataFrame(stockout)

            excel_bytes = df_to_excel(sheets)

        st.download_button(
            "⬇ Download Full Excel Report",
            data=excel_bytes,
            file_name=f"decisio_full_report_{date_str}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        st.success("✅ Report generated successfully!")

# ── Inventory Stockout Report ────────────────────────────────────────────────
section_header("Inventory Alert Report", "📦")
stockout = alerts.get("stockout_risk", [])
overstock = alerts.get("overstock", [])

if stockout or overstock:
    df_inv = pd.DataFrame(stockout + overstock)
    st.dataframe(
        df_inv[["alert_type", "vendor_name", "description", "abc_class", "inventory_turnover", "stockout_risk_score", "unsold_inventory_value"]].style
        .set_properties(**{"background-color": "#111827", "color": "#E8EDF5", "border": "1px solid #1E2D40"}),
        use_container_width=True, hide_index=True,
    )
    st.download_button(
        "⬇ Download Inventory Alert Report (CSV)",
        data=df_to_csv(df_inv),
        file_name=f"decisio_inventory_alerts_{date_str}.csv",
        mime="text/csv",
    )
else:
    st.info("No active inventory alerts to report.")
