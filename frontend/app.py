"""
Decisio – Main Streamlit Application
Enterprise Vendor Intelligence & Decision Support Platform
"""
import streamlit as st
import sys
from pathlib import Path

# Make sure imports work from any working directory
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from frontend.components.theme import inject_theme, BRAND_PRIMARY, BRAND_SECONDARY, BRAND_MUTED, BRAND_BORDER

# ── Page config ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Decisio – Enterprise Vendor Intelligence",
    page_icon="⬡",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help": None,
        "Report a bug": None,
        "About": "Decisio v1.0 — Enterprise Vendor Intelligence Platform",
    },
)

inject_theme()

# ── Sidebar Logo ─────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-logo">
            <div class="sidebar-logo-text">⬡ Decisio</div>
            <div class="sidebar-logo-sub">Vendor Intelligence Platform</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"<p style='font-size:0.68rem;color:{BRAND_MUTED};padding:0 0.5rem;'>Navigate using the pages menu →</p>",
        unsafe_allow_html=True,
    )

    # Quick system status
    st.markdown(f"<hr style='border-color:{BRAND_BORDER};margin:1rem 0;'>", unsafe_allow_html=True)
    st.markdown(
        f"<p style='font-size:0.68rem;color:{BRAND_MUTED};padding:0 0.5rem;'>📡 API: localhost:8000</p>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"<p style='font-size:0.68rem;color:{BRAND_MUTED};padding:0 0.5rem;'>🗄 DB: SQLite (decisio.db)</p>",
        unsafe_allow_html=True,
    )


# ── Home / Landing ────────────────────────────────────────────────────────────
st.markdown(
    f"""
    <div style="text-align:center; padding: 3rem 2rem 2rem 2rem;">
        <div style="font-size:3.5rem; margin-bottom:0.5rem;">⬡</div>
        <h1 style="font-size:3rem!important; margin-bottom:0.5rem;">Decisio</h1>
        <p style="font-size:1.1rem; color:{BRAND_MUTED}; max-width:600px; margin:0 auto 2rem auto;">
            Enterprise Vendor Intelligence &amp; Decision Support Platform
        </p>
        <p style="font-size:0.85rem; color:{BRAND_MUTED};">
            Select a module from the sidebar to begin →
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── Module cards grid ─────────────────────────────────────────────────────────
modules = [
    ("📊", "Executive Dashboard",      "KPIs, spend overview, risk summary, top vendors"),
    ("🏢", "Vendor Analytics",         "Scorecards, rankings, risk profiles, ABC analysis"),
    ("📦", "Inventory Intelligence",   "Stockout prediction, overstock detection, capital lock"),
    ("🛒", "Procurement Analytics",    "Spend analysis, cost optimization, bulk pricing"),
    ("🤖", "Predictive Analytics",     "Demand forecasting, risk prediction, delay probability"),
    ("💡", "Recommendations",          "AI-driven action cards with quantified business impact"),
    ("🎯", "Decision Center",          "Business problem → Root cause → Action → Impact flow"),
    ("📄", "Reports",                  "Download executive, vendor, and inventory reports"),
]

rows = [modules[i:i+4] for i in range(0, len(modules), 4)]

for row in rows:
    cols = st.columns(4)
    for j, (icon, name, desc) in enumerate(row):
        with cols[j]:
            st.markdown(
                f"""
                <div style="
                    background: #111827;
                    border: 1px solid {BRAND_BORDER};
                    border-radius: 12px;
                    padding: 1.25rem;
                    margin-bottom: 1rem;
                    transition: box-shadow 0.2s;
                    cursor: default;
                ">
                    <div style="font-size:1.8rem; margin-bottom:0.5rem;">{icon}</div>
                    <div style="font-size:0.9rem; font-weight:700; color:#E8EDF5; margin-bottom:0.3rem;">{name}</div>
                    <div style="font-size:0.75rem; color:{BRAND_MUTED}; line-height:1.4;">{desc}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

st.markdown(
    f"""
    <div style="text-align:center; margin-top:2rem; padding-top:1.5rem; border-top:1px solid {BRAND_BORDER};">
        <p style="font-size:0.72rem; color:{BRAND_MUTED};">
            Decisio v1.0 &nbsp;•&nbsp; Powered by FastAPI + Streamlit + Scikit-Learn
            &nbsp;•&nbsp; Data: 10,692 vendor-product combinations
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)
