"""Professional Plotly visualizations adhering to the Automotive Analytics Design System."""

import plotly.graph_objects as go
from ui.constants import CLASS_ORDER, COLORS


def build_gauge_chart(
    pred_l100km: float,
    dataset_mean: float,
    tiet_kiem_max: float,
    trung_binh_max: float,
) -> go.Figure:
    """Biểu đồ đồng hồ Gauge đo mức tiêu thụ L/100km theo 3 phân vùng ngưỡng."""
    gauge_max = max(25.0, round(pred_l100km + 3.0, 0))
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number+delta",
            value=pred_l100km,
            number={
                "suffix": " L/100km",
                "valueformat": ".2f",
                "font": {"size": 28, "color": COLORS["navy"], "family": "Be Vietnam Pro, Inter, sans-serif"},
            },
            delta={
                "reference": dataset_mean,
                "increasing": {"color": COLORS["danger"]},
                "decreasing": {"color": COLORS["success"]},
                "valueformat": ".2f",
                "suffix": " vs TB",
                "font": {"size": 14},
            },
            gauge={
                "axis": {
                    "range": [0, gauge_max],
                    "tickwidth": 1,
                    "tickcolor": COLORS["text_secondary"],
                    "tickfont": {"size": 11, "color": COLORS["text_secondary"]},
                },
                "bar": {"color": COLORS["primary"], "thickness": 0.28},
                "bgcolor": COLORS["surface"],
                "borderwidth": 1,
                "bordercolor": COLORS["border"],
                "steps": [
                    {"range": [0, tiet_kiem_max], "color": "rgba(22, 163, 74, 0.20)"},
                    {"range": [tiet_kiem_max, trung_binh_max], "color": "rgba(245, 158, 11, 0.22)"},
                    {"range": [trung_binh_max, gauge_max], "color": "rgba(220, 38, 38, 0.20)"},
                ],
                "threshold": {
                    "line": {"color": COLORS["navy"], "width": 3},
                    "thickness": 0.82,
                    "value": dataset_mean,
                },
            },
        )
    )
    fig.update_layout(
        height=285,
        margin=dict(l=20, r=20, t=22, b=14),
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Be Vietnam Pro, Inter, sans-serif", color=COLORS["text"]),
    )
    return fig


def build_comparison_bar_chart(
    pred_l100km: float,
    fuel_mean: float,
    fuel_label: str,
    dataset_mean: float,
    year_min: int,
    year_max: int,
    tiet_kiem_max: float,
    trung_binh_max: float,
) -> go.Figure:
    """Biểu đồ cột so sánh mức tiêu thụ dự đoán với nhóm nhiên liệu và toàn thị trường."""
    labels = [
        "Xe đang phân tích",
        f"TB {fuel_label}",
        f"TB thị trường ({year_min}–{year_max})",
    ]
    values = [pred_l100km, fuel_mean, dataset_mean]
    colors = [COLORS["primary"], COLORS["navy"], COLORS["neutral_bar"]]

    fig = go.Figure(
        data=[
            go.Bar(
                x=labels,
                y=values,
                marker=dict(color=colors, cornerradius=6),
                text=[f"{v:.2f} L" for v in values],
                textposition="outside",
                textfont=dict(size=12, color=COLORS["text"], family="Be Vietnam Pro, Inter, sans-serif"),
                width=0.46,
                hovertemplate="<b>%{x}</b><br>Mức tiêu thụ: <b>%{y:.2f} L/100km</b><extra></extra>",
            )
        ]
    )
    fig.add_hline(
        y=tiet_kiem_max,
        line_dash="dot",
        line_width=1.5,
        line_color=COLORS["success"],
        annotation_text=f"Tiết kiệm ({tiet_kiem_max} L)",
        annotation_position="top left",
        annotation_font=dict(size=11, color=COLORS["success"]),
    )
    fig.add_hline(
        y=trung_binh_max,
        line_dash="dot",
        line_width=1.5,
        line_color=COLORS["danger"],
        annotation_text=f"Hao xăng ({trung_binh_max} L)",
        annotation_position="top left",
        annotation_font=dict(size=11, color=COLORS["danger"]),
    )
    y_top = max(max(values), trung_binh_max) + 3.8
    fig.update_layout(
        height=285,
        yaxis=dict(
            title="Lít / 100km",
            range=[0, y_top],
            gridcolor="#EDF2F7",
            zerolinecolor=COLORS["border"],
            tickfont=dict(size=11, color=COLORS["text_secondary"]),
            title_font=dict(size=12, color=COLORS["text_secondary"]),
        ),
        xaxis=dict(tickfont=dict(size=11, color=COLORS["text"])),
        margin=dict(l=18, r=18, t=22, b=22),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Be Vietnam Pro, Inter, sans-serif"),
        showlegend=False,
    )
    return fig


def build_probability_chart(prob_map: dict[str, float]) -> go.Figure:
    """Biểu đồ thanh ngang phân phối xác suất của 3 nhóm phân loại."""
    color_map = {
        "Tiết kiệm": COLORS["success"],
        "Trung bình": COLORS["warning"],
        "Hao xăng": COLORS["danger"],
    }
    labels = list(reversed(CLASS_ORDER))
    pcts = [round(float(prob_map.get(lbl, 0.0)) * 100.0, 1) for lbl in labels]
    bar_colors = [color_map[lbl] for lbl in labels]

    fig = go.Figure(
        data=[
            go.Bar(
                y=labels,
                x=pcts,
                orientation="h",
                marker=dict(color=bar_colors, cornerradius=6),
                text=[f"{p:.1f}%" for p in pcts],
                textposition="outside",
                textfont=dict(size=12, color=COLORS["text"], family="Be Vietnam Pro, Inter, sans-serif"),
                width=0.52,
                hovertemplate="<b>Nhóm %{y}</b><br>Xác suất dự đoán: <b>%{x:.1f}%</b><extra></extra>",
            )
        ]
    )
    fig.update_layout(
        height=205,
        xaxis=dict(
            range=[0, 114],
            ticksuffix="%",
            gridcolor="#EDF2F7",
            zerolinecolor=COLORS["border"],
            tickfont=dict(size=11, color=COLORS["text_secondary"]),
        ),
        yaxis=dict(tickfont=dict(size=12, color=COLORS["text"])),
        margin=dict(l=16, r=28, t=12, b=16),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Be Vietnam Pro, Inter, sans-serif"),
        showlegend=False,
    )
    return fig
