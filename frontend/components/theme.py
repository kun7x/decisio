"""
Decisio – Theme & Design System
Centralized dark-mode styling applied to all Streamlit pages.
Enterprise aesthetic: Deloitte/McKinsey-inspired dark, professional, minimal.
"""

# Brand palette
BRAND_PRIMARY = "#00D4FF"    # Electric cyan — action, highlights
BRAND_SECONDARY = "#7B61FF"  # Deep violet — secondary accents
BRAND_SUCCESS = "#00E5A0"    # Emerald — positive signals
BRAND_WARNING = "#FFB547"    # Amber — caution
BRAND_DANGER = "#FF4B6B"     # Rose red — risk / alert
BRAND_BG = "#0A0E1A"         # Deep navy background
BRAND_SURFACE = "#111827"    # Card surface
BRAND_SURFACE2 = "#1C2433"   # Elevated surface
BRAND_BORDER = "#1E2D40"     # Border color
BRAND_TEXT = "#E8EDF5"       # Primary text
BRAND_MUTED = "#6B7A99"      # Secondary text


GLOBAL_CSS = f"""
<style>
/* ── Google Fonts ─────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

/* ── Root overrides ───────────────────────────── */
html, body, [class*="css"] {{
    font-family: 'Inter', -apple-system, sans-serif !important;
    background-color: {BRAND_BG} !important;
    color: {BRAND_TEXT} !important;
}}

/* ── Streamlit app container ──────────────────── */
.stApp {{
    background: linear-gradient(135deg, {BRAND_BG} 0%, #0D1220 50%, #0A0E1A 100%) !important;
}}

/* ── Main block container ─────────────────────── */
.main .block-container {{
    padding: 1.5rem 2rem 2rem 2rem !important;
    max-width: 1400px !important;
}}

/* ── Sidebar ──────────────────────────────────── */
[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, #0D1220 0%, #111827 100%) !important;
    border-right: 1px solid {BRAND_BORDER} !important;
}}

[data-testid="stSidebar"] .stRadio label,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span {{
    color: {BRAND_TEXT} !important;
}}

/* ── Hide default Streamlit elements ──────────── */
#MainMenu, footer, header {{ visibility: hidden; }}
.stDeployButton {{ display: none; }}

/* ── Typography ───────────────────────────────── */
h1 {{ 
    font-size: 2rem !important; 
    font-weight: 800 !important;
    letter-spacing: -0.5px !important;
    background: linear-gradient(135deg, {BRAND_PRIMARY}, {BRAND_SECONDARY});
    -webkit-background-clip: text !important;
    -webkit-text-fill-color: transparent !important;
    margin-bottom: 0.25rem !important;
}}
h2 {{ 
    font-size: 1.3rem !important; 
    font-weight: 700 !important;
    color: {BRAND_TEXT} !important;
    border-bottom: 1px solid {BRAND_BORDER};
    padding-bottom: 0.5rem;
    margin-top: 1.5rem !important;
}}
h3 {{ 
    font-size: 1rem !important; 
    font-weight: 600 !important; 
    color: {BRAND_MUTED} !important;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}}

/* ── KPI / Metric cards ───────────────────────── */
.kpi-card {{
    background: linear-gradient(135deg, {BRAND_SURFACE}, {BRAND_SURFACE2});
    border: 1px solid {BRAND_BORDER};
    border-radius: 12px;
    padding: 1.25rem 1.5rem;
    text-align: center;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
    position: relative;
    overflow: hidden;
}}
.kpi-card::before {{
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: linear-gradient(90deg, {BRAND_PRIMARY}, {BRAND_SECONDARY});
    border-radius: 12px 12px 0 0;
}}
.kpi-card:hover {{
    transform: translateY(-2px);
    box-shadow: 0 8px 32px rgba(0, 212, 255, 0.12);
}}
.kpi-label {{
    font-size: 0.72rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: {BRAND_MUTED};
    margin-bottom: 0.5rem;
}}
.kpi-value {{
    font-size: 1.9rem;
    font-weight: 800;
    color: {BRAND_TEXT};
    line-height: 1;
    margin-bottom: 0.25rem;
}}
.kpi-delta {{
    font-size: 0.8rem;
    font-weight: 500;
}}
.kpi-delta.up {{ color: {BRAND_SUCCESS}; }}
.kpi-delta.down {{ color: {BRAND_DANGER}; }}

/* ── Recommendation cards ─────────────────────── */
.rec-card {{
    background: {BRAND_SURFACE};
    border: 1px solid {BRAND_BORDER};
    border-left: 4px solid {BRAND_PRIMARY};
    border-radius: 0 12px 12px 0;
    padding: 1.25rem 1.5rem;
    margin-bottom: 1rem;
    transition: box-shadow 0.2s ease;
}}
.rec-card:hover {{
    box-shadow: 0 4px 20px rgba(0, 212, 255, 0.08);
}}
.rec-card.high {{ border-left-color: {BRAND_DANGER}; }}
.rec-card.medium {{ border-left-color: {BRAND_WARNING}; }}
.rec-card.low {{ border-left-color: {BRAND_SUCCESS}; }}
.rec-priority {{
    font-size: 0.7rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    padding: 2px 8px;
    border-radius: 20px;
    display: inline-block;
    margin-bottom: 0.5rem;
}}
.rec-priority.high {{ background: rgba(255,75,107,0.15); color: {BRAND_DANGER}; }}
.rec-priority.medium {{ background: rgba(255,181,71,0.15); color: {BRAND_WARNING}; }}
.rec-priority.low {{ background: rgba(0,229,160,0.15); color: {BRAND_SUCCESS}; }}

/* ── Decision center flow ─────────────────────── */
.decision-step {{
    background: {BRAND_SURFACE};
    border: 1px solid {BRAND_BORDER};
    border-radius: 10px;
    padding: 1rem 1.25rem;
    margin-bottom: 0.5rem;
}}
.decision-step-label {{
    font-size: 0.65rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    color: {BRAND_PRIMARY};
    margin-bottom: 0.35rem;
}}
.decision-arrow {{
    text-align: center;
    color: {BRAND_MUTED};
    font-size: 1.2rem;
    margin: 0.15rem 0;
}}

/* ── Risk badges ──────────────────────────────── */
.risk-high {{ 
    background: rgba(255,75,107,0.15); 
    color: {BRAND_DANGER}; 
    padding: 3px 10px; 
    border-radius: 20px; 
    font-size: 0.72rem; 
    font-weight: 700;
    letter-spacing: 0.06em;
}}
.risk-medium {{ 
    background: rgba(255,181,71,0.15); 
    color: {BRAND_WARNING}; 
    padding: 3px 10px; 
    border-radius: 20px; 
    font-size: 0.72rem; 
    font-weight: 700;
}}
.risk-low {{ 
    background: rgba(0,229,160,0.15); 
    color: {BRAND_SUCCESS}; 
    padding: 3px 10px; 
    border-radius: 20px; 
    font-size: 0.72rem; 
    font-weight: 700;
}}

/* ── Alert banner ─────────────────────────────── */
.alert-stockout {{
    background: rgba(255,75,107,0.08);
    border: 1px solid rgba(255,75,107,0.3);
    border-radius: 8px;
    padding: 0.75rem 1rem;
    margin-bottom: 0.5rem;
    font-size: 0.85rem;
}}
.alert-overstock {{
    background: rgba(255,181,71,0.08);
    border: 1px solid rgba(255,181,71,0.3);
    border-radius: 8px;
    padding: 0.75rem 1rem;
    margin-bottom: 0.5rem;
    font-size: 0.85rem;
}}

/* ── Section header with accent bar ──────────── */
.section-header {{
    display: flex;
    align-items: center;
    gap: 0.75rem;
    margin-bottom: 1rem;
    margin-top: 1.5rem;
}}
.section-accent {{
    width: 4px;
    height: 24px;
    background: linear-gradient(180deg, {BRAND_PRIMARY}, {BRAND_SECONDARY});
    border-radius: 4px;
}}
.section-title {{
    font-size: 1rem;
    font-weight: 700;
    color: {BRAND_TEXT};
    text-transform: uppercase;
    letter-spacing: 0.06em;
}}

/* ── Streamlit dataframe ──────────────────────── */
.dataframe {{
    background-color: {BRAND_SURFACE} !important;
    color: {BRAND_TEXT} !important;
    border: 1px solid {BRAND_BORDER} !important;
    border-radius: 8px !important;
    font-size: 0.82rem !important;
}}

/* ── Selectbox / input ────────────────────────── */
.stSelectbox > div > div {{
    background-color: {BRAND_SURFACE2} !important;
    border-color: {BRAND_BORDER} !important;
    color: {BRAND_TEXT} !important;
}}

/* ── Button ───────────────────────────────────── */
.stButton > button {{
    background: linear-gradient(135deg, {BRAND_PRIMARY}, {BRAND_SECONDARY}) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
    padding: 0.5rem 1.25rem !important;
    transition: opacity 0.2s ease !important;
}}
.stButton > button:hover {{
    opacity: 0.88 !important;
}}

/* ── Progress bar ─────────────────────────────── */
.stProgress > div > div > div {{
    background: linear-gradient(90deg, {BRAND_PRIMARY}, {BRAND_SECONDARY}) !important;
}}

/* ── Scrollbar ────────────────────────────────── */
::-webkit-scrollbar {{ width: 6px; height: 6px; }}
::-webkit-scrollbar-track {{ background: {BRAND_BG}; }}
::-webkit-scrollbar-thumb {{ background: {BRAND_BORDER}; border-radius: 3px; }}
::-webkit-scrollbar-thumb:hover {{ background: {BRAND_MUTED}; }}

/* ── Plotly chart background ──────────────────── */
.js-plotly-plot .plotly .main-svg {{
    background: transparent !important;
}}

/* ── Sidebar logo area ────────────────────────── */
.sidebar-logo {{
    text-align: center;
    padding: 1.5rem 1rem 1rem 1rem;
    border-bottom: 1px solid {BRAND_BORDER};
    margin-bottom: 1rem;
}}
.sidebar-logo-text {{
    font-size: 1.5rem;
    font-weight: 800;
    background: linear-gradient(135deg, {BRAND_PRIMARY}, {BRAND_SECONDARY});
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    letter-spacing: -0.5px;
}}
.sidebar-logo-sub {{
    font-size: 0.65rem;
    color: {BRAND_MUTED};
    text-transform: uppercase;
    letter-spacing: 0.15em;
    margin-top: 0.15rem;
}}
</style>
"""


def inject_theme():
    """Call this at the top of every Streamlit page."""
    import streamlit as st
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)


def section_header(title: str, icon: str = ""):
    """Render a styled section header with accent bar."""
    import streamlit as st
    st.markdown(
        f"""
        <div class="section-header">
            <div class="section-accent"></div>
            <div class="section-title">{icon} {title}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def risk_badge(label: str) -> str:
    """Return HTML for a colored risk badge."""
    cls = f"risk-{label.lower()}"
    return f'<span class="{cls}">{label.upper()}</span>'
