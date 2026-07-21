"""
Decisio – Decision Center (Flagship Feature)
Structured view: Business Problem → Root Cause → Recommended Action → Expected Impact
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import streamlit as st
import pandas as pd

from frontend.components.theme import inject_theme, section_header, BRAND_PRIMARY, BRAND_SECONDARY, BRAND_SUCCESS, BRAND_WARNING, BRAND_DANGER, BRAND_MUTED, BRAND_BORDER
from frontend.components.api_client import get_recommendations, get_kpis, get_top_risk_vendors

st.set_page_config(page_title="Decision Center – Decisio", page_icon="🎯", layout="wide")
inject_theme()

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown(
    f"""
    <div style="margin-bottom:2rem;">
        <h1 style="margin-bottom:0.2rem;">Decision Center</h1>
        <p style="color:{BRAND_MUTED}; font-size:0.9rem; margin:0;">
            Business problems transformed into structured, actionable decisions — 
            the command center for management.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── Fetch ─────────────────────────────────────────────────────────────────────
with st.spinner("Loading decision intelligence..."):
    recs = get_recommendations()
    kpis = get_kpis()
    risk_vendors = get_top_risk_vendors(limit=5)

if not recs:
    st.warning("No recommendations available. Ensure the API server is running.")
    st.stop()

df_recs = pd.DataFrame(recs)
high_recs = df_recs[df_recs["priority"] == "High"].head(5)
all_recs = df_recs.head(12)

# ── Platform Health Banner ────────────────────────────────────────────────────
avg_risk = kpis.get("avg_risk_score", 0)
health_color = BRAND_DANGER if avg_risk > 0.65 else BRAND_WARNING if avg_risk > 0.40 else BRAND_SUCCESS
health_label = "CRITICAL" if avg_risk > 0.65 else "CAUTION" if avg_risk > 0.40 else "HEALTHY"

st.markdown(
    f"""
    <div style="background:rgba(0,0,0,0.3);border:1px solid {health_color};border-radius:12px;padding:1rem 1.5rem;
        margin-bottom:2rem;display:flex;align-items:center;gap:1.5rem;">
        <div style="font-size:2rem;">{'🔴' if health_label=='CRITICAL' else '🟡' if health_label=='CAUTION' else '🟢'}</div>
        <div>
            <div style="font-size:0.7rem;font-weight:700;text-transform:uppercase;letter-spacing:0.15em;color:{health_color};">Platform Status: {health_label}</div>
            <div style="font-size:0.85rem;color:#C8D0E0;margin-top:0.2rem;">
                Avg risk score: <b style="color:{health_color};">{avg_risk:.3f}</b> &nbsp;|&nbsp;
                High-risk vendors: <b style="color:{BRAND_DANGER};">{kpis.get('high_risk_vendor_count',0)}</b> &nbsp;|&nbsp;
                Stockout alerts: <b style="color:{BRAND_WARNING};">{kpis.get('stockout_risk_count',0)}</b> &nbsp;|&nbsp;
                Savings opportunity: <b style="color:{BRAND_SUCCESS};">${kpis.get('procurement_savings_opportunity',0)/1e3:.0f}K</b>
            </div>
        </div>
        <div style="margin-left:auto;text-align:right;">
            <div style="font-size:0.7rem;color:{BRAND_MUTED};">Recommendations</div>
            <div style="font-size:1.5rem;font-weight:700;color:{BRAND_PRIMARY};">{len(recs)}</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── Decision Flow Cards ───────────────────────────────────────────────────────
section_header("Active Decision Cases", "🎯")
st.markdown(
    f"<p style='font-size:0.82rem;color:{BRAND_MUTED};margin-bottom:1.5rem;'>"
    "Each case shows the structured decision chain: Problem detected → Root cause identified → Action prescribed → Impact quantified."
    "</p>",
    unsafe_allow_html=True,
)

priority_map = {"High": BRAND_DANGER, "Medium": BRAND_WARNING, "Low": BRAND_SUCCESS}
category_icons = {"Vendor Risk": "🏢", "Inventory": "📦", "Procurement": "🛒"}

import textwrap

for i, (_, rec) in enumerate(all_recs.iterrows()):
    color = priority_map.get(rec["priority"], BRAND_PRIMARY)
    icon = category_icons.get(rec["category"], "💡")

    html_content = f"""<div style="background:#0D1220;border:1px solid {BRAND_BORDER};border-radius:14px;padding:1.5rem;margin-bottom:1.5rem;position:relative;overflow:hidden;">
<!-- Top accent -->
<div style="position:absolute;top:0;left:0;right:0;height:3px;background:linear-gradient(90deg, {color}, transparent);"></div>
<!-- Case header -->
<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:1.25rem;">
<div style="display:flex;align-items:center;gap:0.75rem;">
<div style="background:{color}22;border:1px solid {color}44;border-radius:8px;padding:0.3rem 0.7rem;font-size:0.72rem;font-weight:700;color:{color};">
CASE #{i+1:02d}
</div>
<div style="font-size:0.72rem;color:{BRAND_MUTED};">{icon} {rec['category']}</div>
<div style="font-size:0.68rem;font-weight:700;text-transform:uppercase;padding:2px 8px;border-radius:20px;background:{color}22;color:{color};">
{rec['priority']}
</div>
</div>
<div style="text-align:right;">
<div style="font-size:1.2rem;font-weight:800;color:{BRAND_SUCCESS};">${rec['impact_value']:,.0f}</div>
<div style="font-size:0.62rem;color:{BRAND_MUTED};">Estimated Impact</div>
</div>
</div>
<div style="font-size:1rem;font-weight:700;color:#E8EDF5;margin-bottom:1.25rem;">{rec['entity_name']}</div>
<!-- Decision flow -->
<div style="display:grid;grid-template-columns:1fr 1fr 1fr 1fr;gap:0.75rem;">
<div style="background:#111827;border:1px solid #1E2D40;border-radius:8px;padding:0.85rem;">
<div style="font-size:0.6rem;font-weight:700;text-transform:uppercase;letter-spacing:0.12em;color:{BRAND_DANGER};margin-bottom:0.4rem;">① Business Problem</div>
<div style="font-size:0.78rem;color:#C8D0E0;line-height:1.5;">{rec['problem_statement']}</div>
</div>
<div style="background:#111827;border:1px solid #1E2D40;border-radius:8px;padding:0.85rem;">
<div style="font-size:0.6rem;font-weight:700;text-transform:uppercase;letter-spacing:0.12em;color:{BRAND_WARNING};margin-bottom:0.4rem;">② Root Cause</div>
<div style="font-size:0.78rem;color:#C8D0E0;line-height:1.5;">{rec['root_cause']}</div>
</div>
<div style="background:#111827;border:1px solid #1E2D40;border-radius:8px;padding:0.85rem;">
<div style="font-size:0.6rem;font-weight:700;text-transform:uppercase;letter-spacing:0.12em;color:{BRAND_PRIMARY};margin-bottom:0.4rem;">③ Recommended Action</div>
<div style="font-size:0.78rem;color:#C8D0E0;line-height:1.5;">{rec['recommended_action']}</div>
</div>
<div style="background:#111827;border:1px solid #1E2D40;border-radius:8px;padding:0.85rem;">
<div style="font-size:0.6rem;font-weight:700;text-transform:uppercase;letter-spacing:0.12em;color:{BRAND_SUCCESS};margin-bottom:0.4rem;">④ Business Impact</div>
<div style="font-size:0.78rem;color:#C8D0E0;line-height:1.5;">{rec['expected_impact']}</div>
</div>
</div>
</div>"""
    st.markdown(html_content, unsafe_allow_html=True)

# ── Risk Watch List ───────────────────────────────────────────────────────────
section_header("Vendor Risk Watch List", "⚠️")
if risk_vendors:
    cols = st.columns(len(risk_vendors))
    for col, v in zip(cols, risk_vendors):
        score = v["risk_score"]
        c = BRAND_DANGER if score > 0.65 else BRAND_WARNING if score > 0.40 else BRAND_SUCCESS
        with col:
            st.markdown(
                f"""<div style="background:#111827;border:1px solid {BRAND_BORDER};border-radius:10px;padding:1rem;text-align:center;">
                <div style="font-size:0.65rem;color:{BRAND_MUTED};text-transform:uppercase;margin-bottom:0.4rem;">{v['vendor_name'][:20]}</div>
                <div style="font-size:1.3rem;font-weight:700;color:{c};">{score:.3f}</div>
                <div style="font-size:0.65rem;color:{c};font-weight:600;text-transform:uppercase;">{v['risk_label']}</div>
                </div>""",
                unsafe_allow_html=True,
            )
