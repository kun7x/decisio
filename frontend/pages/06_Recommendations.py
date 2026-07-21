"""
Decisio – Recommendations Page
AI-driven action cards with quantified business impact.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import streamlit as st
import pandas as pd

from frontend.components.theme import inject_theme, section_header, BRAND_PRIMARY, BRAND_SECONDARY, BRAND_SUCCESS, BRAND_WARNING, BRAND_DANGER, BRAND_MUTED, BRAND_BORDER
from frontend.components.api_client import get_recommendations

st.set_page_config(page_title="Recommendations – Decisio", page_icon="💡", layout="wide")
inject_theme()

st.markdown("# Recommendation Engine")
st.markdown(
    f"<p style='color:{BRAND_MUTED}; margin-top:-0.5rem; margin-bottom:1.5rem; font-size:0.9rem;'>"
    "Automatically generated action recommendations from analytics signals. "
    "Each card represents a quantified business opportunity."
    "</p>",
    unsafe_allow_html=True,
)

# ── Filters ───────────────────────────────────────────────────────────────────
col1, col2, col3 = st.columns([1.5, 1, 1])
with col1:
    cat_filter = st.selectbox("Category", ["All", "Vendor Risk", "Inventory", "Procurement"])
with col2:
    pri_filter = st.selectbox("Priority", ["All", "High", "Medium", "Low"])
with col3:
    sort_by = st.selectbox("Sort By", ["Impact Value", "Priority"])

cat = None if cat_filter == "All" else cat_filter
pri = None if pri_filter == "All" else pri_filter

with st.spinner("Loading recommendations..."):
    recs = get_recommendations(category=cat, priority=pri)

if not recs:
    st.info("No recommendations available. Ensure the API server and ETL pipeline have run.")
    st.stop()

# ── Sort ──────────────────────────────────────────────────────────────────────
df_recs = pd.DataFrame(recs)
if sort_by == "Impact Value":
    df_recs = df_recs.sort_values("impact_value", ascending=False)
else:
    priority_order = {"High": 0, "Medium": 1, "Low": 2}
    df_recs["pri_sort"] = df_recs["priority"].map(priority_order)
    df_recs = df_recs.sort_values("pri_sort").drop(columns=["pri_sort"])

# ── Summary Stats ─────────────────────────────────────────────────────────────
total_impact = df_recs["impact_value"].sum()
high_count = (df_recs["priority"] == "High").sum()
med_count = (df_recs["priority"] == "Medium").sum()
low_count = (df_recs["priority"] == "Low").sum()

k1, k2, k3, k4, k5 = st.columns(5)
for col, label, value, color in [
    (k1, "Total Recommendations", str(len(df_recs)), BRAND_PRIMARY),
    (k2, "High Priority", str(high_count), BRAND_DANGER),
    (k3, "Medium Priority", str(med_count), BRAND_WARNING),
    (k4, "Low Priority", str(low_count), BRAND_SUCCESS),
    (k5, "Total Impact Value", f"${total_impact/1e3:.0f}K", BRAND_SUCCESS),
]:
    with col:
        st.markdown(
            f"""<div style="background:#111827;border:1px solid {BRAND_BORDER};border-radius:10px;padding:1rem;text-align:center;margin-bottom:1.5rem;">
            <div style="font-size:0.65rem;color:{BRAND_MUTED};text-transform:uppercase;">{label}</div>
            <div style="font-size:1.4rem;font-weight:700;color:{color};">{value}</div>
            </div>""",
            unsafe_allow_html=True,
        )

# ── Recommendation Cards ──────────────────────────────────────────────────────
priority_colors = {"High": BRAND_DANGER, "Medium": BRAND_WARNING, "Low": BRAND_SUCCESS}
category_icons = {"Vendor Risk": "⚠️", "Inventory": "📦", "Procurement": "🛒"}

for _, rec in df_recs.iterrows():
    priority = rec["priority"]
    color = priority_colors.get(priority, BRAND_PRIMARY)
    icon = category_icons.get(rec["category"], "💡")

    st.markdown(
        f"""
        <div style="
            background: #111827;
            border: 1px solid {BRAND_BORDER};
            border-left: 5px solid {color};
            border-radius: 0 12px 12px 0;
            padding: 1.4rem 1.6rem;
            margin-bottom: 1.25rem;
        ">
            <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:0.8rem;">
                <div>
                    <span style="font-size:0.68rem;font-weight:700;text-transform:uppercase;letter-spacing:0.12em;
                        padding:2px 10px;border-radius:20px;
                        background:rgba(255,255,255,0.05);color:{color};">{priority}</span>
                    <span style="font-size:0.72rem;color:{BRAND_MUTED};margin-left:0.75rem;">{icon} {rec['category']}</span>
                </div>
                <div style="text-align:right;">
                    <div style="font-size:1.1rem;font-weight:700;color:{BRAND_SUCCESS};">${rec['impact_value']:,.0f}</div>
                    <div style="font-size:0.65rem;color:{BRAND_MUTED};">Est. Impact Value</div>
                </div>
            </div>
            <div style="font-size:1rem;font-weight:700;color:#E8EDF5;margin-bottom:1rem;">{rec['entity_name']}</div>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:1rem;">
                <div>
                    <div style="font-size:0.65rem;font-weight:700;text-transform:uppercase;color:{BRAND_PRIMARY};margin-bottom:0.3rem;">⚠ Problem</div>
                    <div style="font-size:0.82rem;color:#C8D0E0;line-height:1.5;">{rec['problem_statement']}</div>
                </div>
                <div>
                    <div style="font-size:0.65rem;font-weight:700;text-transform:uppercase;color:{BRAND_SECONDARY};margin-bottom:0.3rem;">🔍 Root Cause</div>
                    <div style="font-size:0.82rem;color:#C8D0E0;line-height:1.5;">{rec['root_cause']}</div>
                </div>
                <div>
                    <div style="font-size:0.65rem;font-weight:700;text-transform:uppercase;color:{BRAND_WARNING};margin-bottom:0.3rem;">🎯 Recommended Action</div>
                    <div style="font-size:0.82rem;color:#C8D0E0;line-height:1.5;">{rec['recommended_action']}</div>
                </div>
                <div>
                    <div style="font-size:0.65rem;font-weight:700;text-transform:uppercase;color:{BRAND_SUCCESS};margin-bottom:0.3rem;">📈 Expected Impact</div>
                    <div style="font-size:0.82rem;color:#C8D0E0;line-height:1.5;">{rec['expected_impact']}</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
