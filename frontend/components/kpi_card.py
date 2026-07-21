"""
Decisio – KPI Card Component
Renders styled metric cards for the executive dashboard.
"""
import streamlit as st
from .theme import BRAND_PRIMARY, BRAND_SUCCESS, BRAND_DANGER, BRAND_WARNING


def kpi_card(label: str, value: str, delta: str = "", delta_dir: str = "up", icon: str = ""):
    """
    Renders a single KPI card with label, large value, and optional delta.
    delta_dir: 'up' (green) | 'down' (red) | 'neutral'
    """
    delta_html = ""
    if delta:
        cls = delta_dir if delta_dir in ("up", "down") else "neutral"
        arrow = "▲" if delta_dir == "up" else "▼" if delta_dir == "down" else "—"
        delta_html = f'<div class="kpi-delta {cls}">{arrow} {delta}</div>'

    icon_html = f'<div style="font-size:1.5rem;margin-bottom:0.4rem;">{icon}</div>' if icon else ""

    st.markdown(
        f"""
        <div class="kpi-card">
            {icon_html}
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            {delta_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def kpi_row(metrics: list[dict], cols: int = 4):
    """
    Renders a row of KPI cards.
    Each metric dict: {label, value, delta, delta_dir, icon}
    """
    columns = st.columns(cols)
    for i, m in enumerate(metrics):
        with columns[i % cols]:
            kpi_card(
                label=m.get("label", ""),
                value=m.get("value", "—"),
                delta=m.get("delta", ""),
                delta_dir=m.get("delta_dir", "up"),
                icon=m.get("icon", ""),
            )


def mini_kpi(label: str, value: str, color: str = BRAND_PRIMARY):
    """Compact inline metric."""
    st.markdown(
        f"""
        <div style="text-align:center; padding:0.5rem;">
            <div style="font-size:0.68rem; color:#6B7A99; text-transform:uppercase; letter-spacing:0.1em;">{label}</div>
            <div style="font-size:1.25rem; font-weight:700; color:{color};">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
