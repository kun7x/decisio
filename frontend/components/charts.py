"""
Decisio – Plotly Chart Factory
Centralized chart builder with consistent dark-mode styling.
All charts use the Decisio design system colors.
"""
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from .theme import (
    BRAND_BG, BRAND_SURFACE, BRAND_BORDER, BRAND_TEXT, BRAND_MUTED,
    BRAND_PRIMARY, BRAND_SECONDARY, BRAND_SUCCESS, BRAND_WARNING, BRAND_DANGER
)

# Shared layout template for all charts
_LAYOUT_BASE = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter", color=BRAND_TEXT, size=12),
    title_font=dict(family="Inter", color=BRAND_TEXT, size=14, weight="bold"),  # type: ignore[arg-type]
    legend=dict(
        bgcolor="rgba(0,0,0,0)",
        bordercolor=BRAND_BORDER,
        borderwidth=1,
        font=dict(color=BRAND_TEXT, size=11),
    ),
    xaxis=dict(
        gridcolor=BRAND_BORDER,
        zerolinecolor=BRAND_BORDER,
        tickfont=dict(color=BRAND_MUTED),
        title_font=dict(color=BRAND_MUTED),
    ),
    yaxis=dict(
        gridcolor=BRAND_BORDER,
        zerolinecolor=BRAND_BORDER,
        tickfont=dict(color=BRAND_MUTED),
        title_font=dict(color=BRAND_MUTED),
    ),
    margin=dict(l=20, r=20, t=40, b=20),
)

DECISIO_PALETTE = [
    BRAND_PRIMARY, BRAND_SECONDARY, BRAND_SUCCESS,
    BRAND_WARNING, BRAND_DANGER,
    "#4FC3F7", "#BA68C8", "#4DB6AC", "#FFB300", "#F06292",
]


def _apply_layout(fig, title: str = "", height: int = 380) -> go.Figure:
    fig.update_layout(**_LAYOUT_BASE, title=title, height=height)
    return fig


def bar_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    title: str = "",
    color: str = BRAND_PRIMARY,
    horizontal: bool = False,
    height: int = 380,
) -> go.Figure:
    orientation = "h" if horizontal else "v"
    if horizontal:
        fig = go.Figure(go.Bar(
            x=df[y], y=df[x], orientation="h",
            marker_color=color,
            marker_line_width=0,
        ))
    else:
        fig = go.Figure(go.Bar(
            x=df[x], y=df[y],
            marker_color=color,
            marker_line_width=0,
        ))
    return _apply_layout(fig, title, height)


def multi_bar_chart(df: pd.DataFrame, x: str, y_cols: list[str], title: str = "", height: int = 380) -> go.Figure:
    fig = go.Figure()
    for i, col in enumerate(y_cols):
        fig.add_trace(go.Bar(
            name=col, x=df[x], y=df[col],
            marker_color=DECISIO_PALETTE[i % len(DECISIO_PALETTE)],
            marker_line_width=0,
        ))
    fig.update_layout(barmode="group")
    return _apply_layout(fig, title, height)


def donut_chart(labels: list, values: list, title: str = "", height: int = 320) -> go.Figure:
    fig = go.Figure(go.Pie(
        labels=labels,
        values=values,
        hole=0.55,
        marker=dict(colors=DECISIO_PALETTE[:len(labels)], line=dict(color=BRAND_BG, width=2)),
        textinfo="percent+label",
        textfont=dict(color=BRAND_TEXT, size=11),
    ))
    fig.update_layout(**_LAYOUT_BASE, title=title, height=height, showlegend=True)
    return fig


def scatter_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    color_col: str = None,
    size_col: str = None,
    hover_name: str = None,
    title: str = "",
    height: int = 420,
) -> go.Figure:
    kwargs = dict(
        data_frame=df, x=x, y=y, title=title,
        color=color_col, size=size_col, hover_name=hover_name,
        color_discrete_sequence=DECISIO_PALETTE,
    )
    fig = px.scatter(**{k: v for k, v in kwargs.items() if v is not None})
    return _apply_layout(fig, title, height)


def line_chart(
    df: pd.DataFrame,
    x: str,
    y_cols: list[str],
    title: str = "",
    height: int = 380,
) -> go.Figure:
    fig = go.Figure()
    for i, col in enumerate(y_cols):
        fig.add_trace(go.Scatter(
            x=df[x], y=df[col],
            mode="lines+markers",
            name=col,
            line=dict(color=DECISIO_PALETTE[i], width=2),
            marker=dict(size=6),
        ))
    return _apply_layout(fig, title, height)


def heatmap_chart(
    z: list,
    x: list,
    y: list,
    title: str = "",
    height: int = 380,
) -> go.Figure:
    fig = go.Figure(go.Heatmap(
        z=z, x=x, y=y,
        colorscale=[[0, BRAND_SURFACE], [0.5, BRAND_SECONDARY], [1, BRAND_PRIMARY]],
        showscale=True,
    ))
    return _apply_layout(fig, title, height)


def gauge_chart(value: float, title: str = "", max_val: float = 1.0, height: int = 280) -> go.Figure:
    """Risk/score gauge chart."""
    color = BRAND_SUCCESS if value < 0.40 else BRAND_WARNING if value < 0.65 else BRAND_DANGER
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value * 100,
        title=dict(text=title, font=dict(color=BRAND_MUTED, size=13)),
        number=dict(suffix="%", font=dict(color=BRAND_TEXT, size=28)),
        gauge=dict(
            axis=dict(
                range=[0, 100],
                tickcolor=BRAND_MUTED,
                tickfont=dict(color=BRAND_MUTED, size=10),
            ),
            bar=dict(color=color, thickness=0.6),
            bgcolor=BRAND_SURFACE,
            bordercolor=BRAND_BORDER,
            steps=[
                dict(range=[0, 40], color="rgba(0,229,160,0.08)"),
                dict(range=[40, 65], color="rgba(255,181,71,0.08)"),
                dict(range=[65, 100], color="rgba(255,75,107,0.08)"),
            ],
            threshold=dict(
                line=dict(color=color, width=3),
                thickness=0.85,
                value=value * 100,
            ),
        ),
    ))
    fig.update_layout(**_LAYOUT_BASE, height=height)
    return fig


def treemap_chart(
    df: pd.DataFrame,
    path: list[str],
    values: str,
    title: str = "",
    height: int = 400,
) -> go.Figure:
    fig = px.treemap(
        df, path=path, values=values,
        color=values,
        color_continuous_scale=[[0, BRAND_SECONDARY], [0.5, BRAND_PRIMARY], [1, BRAND_SUCCESS]],
    )
    fig.update_traces(
        textfont=dict(color="white"),
        marker=dict(line=dict(width=1, color=BRAND_BG)),
    )
    return _apply_layout(fig, title, height)


def waterfall_chart(
    categories: list,
    values: list,
    title: str = "",
    height: int = 380,
) -> go.Figure:
    colors = [BRAND_SUCCESS if v >= 0 else BRAND_DANGER for v in values]
    fig = go.Figure(go.Waterfall(
        x=categories,
        y=values,
        measure=["relative"] * len(values),
        marker_color=colors,
        connector=dict(line=dict(color=BRAND_BORDER, width=1)),
        decreasing=dict(marker=dict(color=BRAND_DANGER)),
        increasing=dict(marker=dict(color=BRAND_SUCCESS)),
    ))
    return _apply_layout(fig, title, height)


def funnel_chart(stages: list, values: list, title: str = "", height: int = 380) -> go.Figure:
    fig = go.Figure(go.Funnel(
        y=stages,
        x=values,
        marker=dict(color=DECISIO_PALETTE[:len(stages)]),
        textinfo="value+percent initial",
        textfont=dict(color=BRAND_TEXT),
    ))
    return _apply_layout(fig, title, height)
