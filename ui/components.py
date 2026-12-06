"""Modular UI components for the Automotive Fuel Analytics SaaS Dashboard."""

import html
import pandas as pd
import streamlit as st
from ui.charts import (
    build_comparison_bar_chart,
    build_gauge_chart,
    build_probability_chart,
)
from ui.constants import (
    CLASS_ORDER,
    COLORS,
    DRIVE_LABELS_VI,
    FUEL_LABELS_VI,
    FUEL_SHORT_VI,
    TRANS_LABELS_VI,
    VCLASS_LABELS_VI,
)


def format_vnd(amount: float) -> str:
    if amount >= 1_000_000_000:
        return f"{amount / 1_000_000_000:.2f} tỷ đ"
    if amount >= 1_000_000:
        return f"{amount / 1_000_000:.2f} triệu đ"
    return f"{amount:,.0f} đ"


def render_header(config: dict) -> None:
    """Header SaaS gọn gàng + CSS polish tinh tế cho responsive KPI, Overview và Sidebar."""
    year_min = int(config.get("model_year_min", 2015))
    year_max = int(config.get("model_year_max", 2026))
    n_samples = int(config.get("n_samples", 0))

    st.html(
        f"""
        <style>
            /* Sidebar: tối ưu chiều rộng & tăng độ tương phản chữ */
            section[data-testid="stSidebar"] {{
                min-width: 300px !important;
                max-width: 330px !important;
            }}
            section[data-testid="stSidebar"] label,
            section[data-testid="stSidebar"] p {{
                color: {COLORS['text']} !important;
            }}
            section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {{
                color: #475569 !important;
            }}
            .st-key-btn_predict button {{
                font-weight: 700 !important;
                letter-spacing: 0.01em;
                padding-top: 0.62rem !important;
                padding-bottom: 0.62rem !important;
                box-shadow: 0 2px 6px rgba(29, 78, 216, 0.25);
                transition: transform 0.14s ease, box-shadow 0.14s ease;
            }}
            .st-key-btn_predict button:hover {{
                transform: translateY(-1px);
                box-shadow: 0 4px 12px rgba(29, 78, 216, 0.32);
            }}

            /* Responsive Prediction Overview 2 khu vực */
            .af-overview-card {{
                background: {COLORS['surface']};
                border: 1px solid {COLORS['border']};
                border-left: 5px solid {COLORS['primary']};
                border-radius: 14px;
                padding: 20px 24px;
                box-shadow: 0 2px 8px rgba(20, 33, 61, 0.045);
                margin-bottom: 14px;
            }}
            .af-overview-grid {{
                display: grid;
                grid-template-columns: minmax(0, 1.38fr) minmax(265px, 1fr);
                gap: 18px;
                align-items: stretch;
            }}
            @media (max-width: 900px) {{
                .af-overview-grid {{
                    grid-template-columns: 1fr;
                }}
            }}

            /* Responsive KPI Cards — chống cắt chữ & cắt số liệu tuyệt đối */
            .af-kpi-grid {{
                display: grid;
                grid-template-columns: repeat(4, minmax(0, 1fr));
                gap: 14px;
                margin-bottom: 16px;
            }}
            @media (max-width: 1120px) {{
                .af-kpi-grid {{
                    grid-template-columns: repeat(2, minmax(0, 1fr));
                }}
            }}
            @media (max-width: 580px) {{
                .af-kpi-grid {{
                    grid-template-columns: 1fr;
                }}
            }}
            .af-kpi-card {{
                background: {COLORS['surface']};
                border: 1px solid {COLORS['border']};
                border-radius: 14px;
                padding: 15px 17px;
                box-shadow: 0 1px 3px rgba(20, 33, 61, 0.035);
                display: flex;
                flex-direction: column;
                justify-content: space-between;
                gap: 8px;
                min-width: 0;
                transition: border-color 0.15s ease, box-shadow 0.15s ease, transform 0.15s ease;
            }}
            .af-kpi-card:hover {{
                border-color: #CBD5E1;
                box-shadow: 0 4px 12px rgba(20, 33, 61, 0.07);
                transform: translateY(-1px);
            }}
            .af-kpi-head {{
                display: flex;
                align-items: center;
                gap: 8px;
                min-width: 0;
            }}
            .af-kpi-icon {{
                width: 28px;
                height: 28px;
                border-radius: 8px;
                display: flex;
                align-items: center;
                justify-content: center;
                flex-shrink: 0;
            }}
            .af-kpi-title {{
                font-size: 12.5px;
                font-weight: 600;
                color: {COLORS['text_secondary']};
                line-height: 1.3;
                overflow-wrap: anywhere;
            }}
            .af-kpi-value-row {{
                display: flex;
                align-items: baseline;
                flex-wrap: wrap;
                gap: 5px;
                line-height: 1.15;
            }}
            .af-kpi-num {{
                font-size: clamp(1.22rem, 1.75vw, 1.55rem);
                font-weight: 700;
                color: {COLORS['navy']};
                letter-spacing: -0.02em;
                white-space: nowrap;
            }}
            .af-kpi-unit {{
                font-size: 12.5px;
                font-weight: 600;
                color: {COLORS['text_secondary']};
                white-space: nowrap;
            }}
            .af-kpi-delta {{
                display: inline-flex;
                align-items: center;
                width: fit-content;
                max-width: 100%;
                padding: 3px 9px;
                border-radius: 999px;
                font-size: 11.5px;
                font-weight: 600;
                line-height: 1.35;
                overflow-wrap: anywhere;
            }}
        </style>

        <div style="
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 12px;
            padding: 14px 20px;
            background: {COLORS['surface']};
            border: 1px solid {COLORS['border']};
            border-radius: 14px;
            box-shadow: 0 1px 3px rgba(20, 33, 61, 0.04);
            margin-bottom: 14px;
        ">
            <div style="display: flex; align-items: center; gap: 13px; min-width: 0;">
                <div style="
                    width: 40px;
                    height: 40px;
                    border-radius: 10px;
                    background: {COLORS['navy']};
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    flex-shrink: 0;
                ">
                    <svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M19 17h2c.6 0 1-.4 1-1v-3c0-.9-.7-1.7-1.5-1.9C18.7 10.6 16 10 16 10s-1.3-1.4-2.2-2.3c-.5-.4-1.1-.7-1.8-.7H5c-.6 0-1.1.4-1.4.9l-1.4 2.9A3.7 3.7 0 0 0 2 12v4c0 .6.4 1 1 1h2"/>
                        <circle cx="7" cy="17" r="2"/>
                        <path d="M9 17h6"/>
                        <circle cx="17" cy="17" r="2"/>
                    </svg>
                </div>
                <div style="min-width: 0;">
                    <div style="font-size: 11.5px; font-weight: 700; color: {COLORS['primary']}; letter-spacing: 0.05em; text-transform: uppercase;">
                        AutoFuel Intelligence
                    </div>
                    <div style="font-size: 19px; font-weight: 700; color: {COLORS['navy']}; line-height: 1.25;">
                        Phân tích tiêu thụ nhiên liệu &amp; hiệu quả vận hành ô tô
                    </div>
                    <div style="font-size: 12.5px; color: {COLORS['text_secondary']}; margin-top: 2px;">
                        Dự đoán L/100km, phân loại mức tiết kiệm xăng E10 và ước tính chi phí vận hành thực tế tại Việt Nam.
                    </div>
                </div>
            </div>
            <div style="
                display: inline-flex;
                align-items: center;
                gap: 7px;
                padding: 6px 12px;
                border-radius: 999px;
                background: {COLORS['success_soft']};
                border: 1px solid #BBF7D0;
                font-size: 12px;
                font-weight: 600;
                color: #15803D;
                white-space: nowrap;
            ">
                <span style="width: 7px; height: 7px; border-radius: 50%; background: {COLORS['success']}; display: inline-block;"></span>
                ML Pipeline sẵn sàng · {n_samples:,} xe ({year_min}–{year_max})
            </div>
        </div>
        """
    )


def render_sidebar(
    config: dict,
    presets: dict,
    on_apply_preset,
    on_reset,
    on_sync_fuel_price,
) -> tuple[dict, bool, bool]:
    """Sidebar cấu hình xe gọn gàng, độ tương phản cao, nút Dự đoán nổi bật."""
    opts = config["feature_options"]
    eng_range = config["feature_ranges"]["engine_size_l"]
    year_min = int(config.get("model_year_min", 2015))
    year_max = int(config.get("model_year_max", 2026))

    with st.sidebar:
        st.html(
            f"""
            <div style="padding-bottom: 6px; border-bottom: 1px solid {COLORS['border']}; margin-bottom: 10px;">
                <div style="font-size: 15px; font-weight: 700; color: {COLORS['navy']};">
                    Cấu hình thông số xe
                </div>
                <div style="font-size: 12px; color: #475569; margin-top: 2px;">
                    Chọn xe mẫu hoặc tùy chỉnh rồi nhấn Dự đoán.
                </div>
            </div>
            """
        )

        # 1. Xe mẫu phổ biến
        st.selectbox(
            "Xe mẫu phổ biến",
            options=list(presets.keys()),
            key="preset_choice",
            on_change=on_apply_preset,
        )

        # 2. Thông tin xe
        with st.expander("Thông tin xe", expanded=True, icon=":material/directions_car:"):
            make = st.selectbox("Hãng xe", options=opts["make"], key="input_make")
            vehicle_class = st.selectbox(
                "Phân khúc",
                options=opts["vehicle_class"],
                format_func=lambda x: VCLASS_LABELS_VI.get(x, x),
                key="input_vehicle_class",
            )
            engine_size_l = st.slider(
                "Dung tích động cơ (Lít)",
                min_value=float(eng_range["min"]),
                max_value=float(eng_range["max"]),
                step=0.1,
                key="input_engine_size_l",
            )
            c1, c2 = st.columns(2, gap="small")
            with c1:
                cylinders = st.selectbox("Số xi-lanh", options=opts["cylinders"], key="input_cylinders")
            with c2:
                model_year = st.selectbox(
                    "Năm SX",
                    options=list(range(year_max, year_min - 1, -1)),
                    key="input_model_year",
                )

        # 3. Hệ truyền động
        with st.expander("Hệ truyền động", expanded=True, icon=":material/settings:"):
            transmission_type = (
                st.segmented_control(
                    "Hộp số",
                    options=opts["transmission_type"],
                    format_func=lambda x: TRANS_LABELS_VI.get(x, x),
                    selection_mode="single",
                    key="input_transmission_type",
                )
                or "Automatic"
            )
            drive_type = (
                st.segmented_control(
                    "Hệ dẫn động",
                    options=opts["drive_type"],
                    format_func=lambda x: DRIVE_LABELS_VI.get(x, x),
                    selection_mode="single",
                    key="input_drive_type",
                )
                or "FWD"
            )
            is_turbo_bool = st.toggle("Động cơ tăng áp (Turbo)", key="input_is_turbo")

        # 4. Nhiên liệu & Chi phí vận hành
        with st.expander("Nhiên liệu & Chi phí VN", expanded=True, icon=":material/local_gas_station:"):
            fuel_type = st.selectbox(
                "Loại nhiên liệu",
                options=opts["fuel_type"],
                format_func=lambda x: FUEL_LABELS_VI.get(x, x),
                key="input_fuel_type",
                on_change=on_sync_fuel_price,
            )
            km_per_month = st.slider(
                "Quãng đường / tháng (km)",
                min_value=300,
                max_value=5000,
                step=100,
                key="input_km_month",
            )
            fuel_price_vnd = st.number_input(
                "Giá nhiên liệu (VNĐ/lít)",
                min_value=10000,
                max_value=50000,
                step=500,
                key="input_fuel_price",
            )

        st.space("small")

        # 5. Nút hành động nổi bật
        predict_clicked = st.button(
            "DỰ ĐOÁN MỨC TIÊU THỤ",
            type="primary",
            icon=":material/analytics:",
            width="stretch",
            key="btn_predict",
        )
        reset_clicked = st.button(
            "Đặt lại cấu hình",
            type="secondary",
            icon=":material/restart_alt:",
            width="stretch",
            key="btn_reset",
            on_click=on_reset,
        )

    form_data = {
        "make": str(make),
        "vehicle_class": str(vehicle_class),
        "engine_size_l": float(engine_size_l),
        "cylinders": int(cylinders),
        "transmission_type": str(transmission_type),
        "drive_type": str(drive_type),
        "fuel_type": str(fuel_type),
        "is_turbo": int(bool(is_turbo_bool)),
        "model_year": int(model_year),
        "km_per_month": int(km_per_month),
        "fuel_price_vnd": int(fuel_price_vnd),
    }
    return form_data, predict_clicked, reset_clicked


def render_empty_state(config: dict, quick_presets: list[str], on_quick_select) -> None:
    """Empty state gọn gàng trước khi người dùng thực hiện dự đoán."""
    mean_val = float(config["mean_liters_per_100km"])
    n_samples = int(config.get("n_samples", 0))
    year_min = int(config.get("model_year_min", 2015))
    year_max = int(config.get("model_year_max", 2026))

    with st.container(border=True):
        st.html(
            f"""
            <div style="text-align: center; padding: 24px 16px 8px 16px;">
                <div style="
                    width: 52px; height: 52px; margin: 0 auto 12px auto;
                    border-radius: 13px; background: {COLORS['primary_soft']};
                    display: flex; align-items: center; justify-content: center;
                ">
                    <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="{COLORS['primary']}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M12 20V10"/><path d="M18 20V4"/><path d="M6 20v-4"/>
                    </svg>
                </div>
                <div style="font-size: 19px; font-weight: 700; color: {COLORS['navy']};">
                    Sẵn sàng phân tích mức tiêu thụ nhiên liệu
                </div>
                <div style="font-size: 13.5px; color: {COLORS['text_secondary']}; max-width: 540px; margin: 6px auto 0 auto; line-height: 1.55;">
                    Thiết lập thông số xe ở thanh cấu hình bên trái rồi nhấn <b>DỰ ĐOÁN MỨC TIÊU THỤ</b>,
                    hoặc chọn nhanh một mẫu xe bên dưới để xem ngay kết quả.
                </div>
            </div>
            """
        )

        st.space("small")
        cols = st.columns(len(quick_presets), gap="medium")
        for col, name in zip(cols, quick_presets):
            with col:
                st.button(
                    name,
                    key=f"quick_{name}",
                    icon=":material/play_arrow:",
                    width="stretch",
                    on_click=on_quick_select,
                    args=(name,),
                )

        st.space("small")
        st.caption(
            f"Cơ sở tham chiếu: {n_samples:,} mẫu xe ({year_min}–{year_max}) · "
            f"Trung bình thị trường: {mean_val:.2f} L/100km · "
            "Ngưỡng: Tiết kiệm (< 7.5) · Trung bình (7.5–10.5) · Hao xăng (> 10.5).",
            text_alignment="center",
        )


def render_prediction_overview(result: dict, config: dict) -> None:
    """Section A: Prediction Overview — 2 khu vực cân đối, giảm khoảng trắng thừa."""
    pred_l100km = result["pred_l100km"]
    pred_class = result["pred_class"]
    reg_implied = result["reg_implied_class"]
    dataset_mean = float(config["mean_liters_per_100km"])
    diff_mean = pred_l100km - dataset_mean
    pct_diff = (diff_mean / dataset_mean) * 100.0 if dataset_mean else 0.0

    inp = result["inputs"]
    cost_month = result["cost_per_month"]
    cost_year = result["cost_per_year"]
    cost_km = result["cost_per_km"]

    badge_styles = {
        "Tiết kiệm": (COLORS["success"], COLORS["success_soft"], "#BBF7D0"),
        "Trung bình": ("#B45309", COLORS["warning_soft"], "#FDE68A"),
        "Hao xăng": (COLORS["danger"], COLORS["danger_soft"], "#FECACA"),
    }
    fg, bg, bdr = badge_styles.get(pred_class, (COLORS["primary"], COLORS["primary_soft"], "#BFDBFE"))

    diff_color = COLORS["success"] if diff_mean <= 0 else COLORS["danger"]
    diff_arrow = "↓" if diff_mean <= 0 else "↑"
    diff_text = (
        f"{diff_arrow} Tiết kiệm hơn TB thị trường {abs(diff_mean):.2f} L/100km ({abs(pct_diff):.1f}%)"
        if diff_mean <= 0
        else f"{diff_arrow} Cao hơn TB thị trường {abs(diff_mean):.2f} L/100km (+{abs(pct_diff):.1f}%)"
    )

    spec_tags = [
        f"{inp['make']} {inp['model_year']}",
        VCLASS_LABELS_VI.get(inp["vehicle_class"], inp["vehicle_class"]),
        f"{inp['engine_size_l']:.1f}L · {inp['cylinders']} xi-lanh" + (" · Turbo" if inp["is_turbo"] else ""),
        TRANS_LABELS_VI.get(inp["transmission_type"], inp["transmission_type"]),
        DRIVE_LABELS_VI.get(inp["drive_type"], inp["drive_type"]),
        FUEL_SHORT_VI.get(inp["fuel_type"], inp["fuel_type"]),
    ]
    tags_html = "".join(
        f'<span style="display:inline-block;padding:3px 9px;border-radius:6px;'
        f'background:{COLORS["bg"]};border:1px solid {COLORS["border"]};'
        f'font-size:12px;font-weight:500;color:{COLORS["text"]};max-width:100%;overflow-wrap:anywhere;">'
        f'{html.escape(t)}</span>'
        for t in spec_tags
    )

    st.html(
        f"""
        <div class="af-overview-card">
            <div class="af-overview-grid">
                <!-- Khu vực 1: Mức tiêu thụ & Phân loại xe -->
                <div style="display: flex; flex-direction: column; justify-content: space-between; gap: 10px; min-width: 0;">
                    <div>
                        <div style="font-size: 11.5px; font-weight: 700; color: {COLORS['primary']}; text-transform: uppercase; letter-spacing: 0.05em;">
                            Kết quả dự đoán mức tiêu thụ
                        </div>
                        <div style="display: flex; align-items: center; gap: 12px; margin-top: 6px; flex-wrap: wrap;">
                            <div style="display: flex; align-items: baseline; gap: 6px;">
                                <span style="font-size: clamp(2rem, 3.2vw, 2.6rem); font-weight: 700; color: {COLORS['navy']}; line-height: 1.05; letter-spacing: -0.025em;">
                                    {pred_l100km:.2f}
                                </span>
                                <span style="font-size: 16px; font-weight: 600; color: {COLORS['text_secondary']};">
                                    L/100km
                                </span>
                            </div>
                            <span style="
                                display: inline-flex; align-items: center;
                                padding: 5px 13px; border-radius: 999px;
                                background: {bg}; color: {fg}; border: 1px solid {bdr};
                                font-size: 13px; font-weight: 700;
                            ">
                                {html.escape(pred_class)}
                            </span>
                        </div>
                        <div style="font-size: 13.5px; font-weight: 600; color: {diff_color}; margin-top: 8px;">
                            {diff_text}
                        </div>
                    </div>
                    <div style="display: flex; flex-wrap: wrap; gap: 6px; padding-top: 4px;">
                        {tags_html}
                    </div>
                </div>

                <!-- Khu vực 2: Ước tính chi phí vận hành -->
                <div style="
                    background: {COLORS['bg']};
                    border: 1px solid {COLORS['border']};
                    border-radius: 12px;
                    padding: 16px 18px;
                    display: flex;
                    flex-direction: column;
                    justify-content: space-between;
                    gap: 12px;
                    min-width: 0;
                ">
                    <div>
                        <div style="font-size: 11.5px; font-weight: 700; color: {COLORS['text_secondary']}; text-transform: uppercase; letter-spacing: 0.04em;">
                            Ước tính chi phí vận hành ({inp['km_per_month']:,} km/tháng)
                        </div>
                        <div style="display: flex; align-items: baseline; gap: 6px; margin-top: 6px; flex-wrap: wrap;">
                            <span style="font-size: clamp(1.45rem, 2.2vw, 1.85rem); font-weight: 700; color: {COLORS['navy']}; line-height: 1.1; white-space: nowrap;">
                                {format_vnd(cost_month)}
                            </span>
                            <span style="font-size: 13px; font-weight: 500; color: {COLORS['text_secondary']};">
                                / tháng
                            </span>
                        </div>
                    </div>
                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; border-top: 1px solid {COLORS['border']}; padding-top: 10px;">
                        <div style="min-width: 0;">
                            <div style="font-size: 11.5px; color: {COLORS['text_secondary']};">Chi phí / năm</div>
                            <div style="font-size: 14px; font-weight: 700; color: {COLORS['text']}; margin-top: 2px; white-space: nowrap;">
                                {format_vnd(cost_year)}
                            </div>
                        </div>
                        <div style="min-width: 0;">
                            <div style="font-size: 11.5px; color: {COLORS['text_secondary']};">Bình quân / km</div>
                            <div style="font-size: 14px; font-weight: 700; color: {COLORS['text']}; margin-top: 2px; white-space: nowrap;">
                                {cost_km:,.0f} đ/km
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        """
    )

    if reg_implied != pred_class:
        st.info(
            f"Mô hình hồi quy dự đoán **{pred_l100km:.2f} L/100km** (ngưỡng quy chiếu **{reg_implied}**), "
            f"trong khi mô hình phân loại chọn **{pred_class}**. Khác biệt có thể xuất hiện gần ranh giới "
            "7.5 hoặc 10.5 L/100km vì hai mô hình được huấn luyện độc lập.",
            title="Lưu ý khác biệt giữa hai mô hình",
            icon=":material/info:",
        )


def render_kpi_cards(result: dict, config: dict) -> None:
    """Section B: 4 KPI Cards responsive bằng HTML/CSS Grid — tuyệt đối không bị cắt chữ/số."""
    pred_l100km = result["pred_l100km"]
    dataset_mean = float(config["mean_liters_per_100km"])
    fuel_type = result["inputs"]["fuel_type"]
    fuel_mean = float(config.get("fuel_type_means", {}).get(fuel_type, dataset_mean))
    fuel_short = FUEL_SHORT_VI.get(fuel_type, fuel_type)

    diff_market = pred_l100km - dataset_mean
    diff_fuel = pred_l100km - fuel_mean
    pct_market = (diff_market / dataset_mean) * 100.0 if dataset_mean else 0.0

    def delta_colors(val: float) -> tuple[str, str]:
        if val <= 0:
            return "#15803D", COLORS["success_soft"]
        return COLORS["danger"], COLORS["danger_soft"]

    df_fg, df_bg = delta_colors(diff_fuel)
    dm_fg, dm_bg = delta_colors(diff_market)

    cards = [
        {
            "title": "Mức tiêu thụ dự đoán",
            "num": f"{pred_l100km:.2f}",
            "unit": "L/100km",
            "delta": f"{result['liters_per_month']:.1f} lít / tháng",
            "d_fg": COLORS["primary"],
            "d_bg": COLORS["primary_soft"],
            "icon_bg": COLORS["primary_soft"],
            "icon_color": COLORS["primary"],
            "svg": '<path d="M12 2v4"/><path d="m16.2 7.8 2.9-2.9"/><path d="M18 12h4"/><path d="m16.2 16.2 2.9 2.9"/><path d="M12 18v4"/><path d="m4.9 19.1 2.9-2.9"/><path d="M2 12h4"/><path d="m4.9 4.9 2.9 2.9"/>',
        },
        {
            "title": f"TB nhóm {fuel_short}",
            "num": f"{fuel_mean:.2f}",
            "unit": "L/100km",
            "delta": f"{diff_fuel:+.2f} L so với nhóm",
            "d_fg": df_fg,
            "d_bg": df_bg,
            "icon_bg": "#EEF2FF",
            "icon_color": COLORS["navy"],
            "svg": '<path d="M3 22h12"/><path d="M4 9h10"/><path d="M14 22V4a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v18"/><path d="M14 13h2a2 2 0 0 1 2 2v2a2 2 0 0 0 2 2 2 2 0 0 0 2-2V9.83a2 2 0 0 0-.59-1.42L18 5"/>',
        },
        {
            "title": "TB toàn thị trường",
            "num": f"{dataset_mean:.2f}",
            "unit": "L/100km",
            "delta": f"{int(config.get('n_samples', 0)):,} mẫu xe",
            "d_fg": "#475569",
            "d_bg": "#F1F5F9",
            "icon_bg": "#F1F5F9",
            "icon_color": COLORS["navy"],
            "svg": '<path d="M3 3v18h18"/><path d="m19 9-5 5-4-4-3 3"/>',
        },
        {
            "title": "Chênh lệch so với TB",
            "num": f"{diff_market:+.2f}",
            "unit": "L/100km",
            "delta": f"{pct_market:+.1f}% so với thị trường",
            "d_fg": dm_fg,
            "d_bg": dm_bg,
            "icon_bg": dm_bg,
            "icon_color": dm_fg,
            "svg": '<path d="M16 3h5v5"/><path d="M8 3H3v5"/><path d="M12 22v-8.3a4 4 0 0 0-1.172-2.872L3 3"/><path d="m15 9 6-6"/>',
        },
    ]

    cards_html = ""
    for c in cards:
        cards_html += f"""
        <div class="af-kpi-card">
            <div class="af-kpi-head">
                <div class="af-kpi-icon" style="background: {c['icon_bg']};">
                    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="{c['icon_color']}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{c['svg']}</svg>
                </div>
                <div class="af-kpi-title">{html.escape(c['title'])}</div>
            </div>
            <div class="af-kpi-value-row">
                <span class="af-kpi-num">{html.escape(c['num'])}</span>
                <span class="af-kpi-unit">{html.escape(c['unit'])}</span>
            </div>
            <div class="af-kpi-delta" style="color: {c['d_fg']}; background: {c['d_bg']};">
                {html.escape(c['delta'])}
            </div>
        </div>
        """

    st.html(f'<div class="af-kpi-grid">{cards_html}</div>')


def render_prediction_analysis(result: dict, config: dict) -> None:
    """Section C: Bố cục biểu đồ khoa học, đồng bộ kích thước và khoảng cách."""
    st.subheader("Phân tích dự đoán", icon=":material/monitoring:")

    pred_l100km = result["pred_l100km"]
    dataset_mean = float(config["mean_liters_per_100km"])
    tiet_kiem_max = float(config["thresholds"]["tiet_kiem_max"])
    trung_binh_max = float(config["thresholds"]["trung_binh_max"])
    year_min = int(config.get("model_year_min", 2015))
    year_max = int(config.get("model_year_max", 2026))
    fuel_type = result["inputs"]["fuel_type"]
    fuel_mean = float(config.get("fuel_type_means", {}).get(fuel_type, dataset_mean))
    fuel_short = FUEL_SHORT_VI.get(fuel_type, fuel_type)

    col_left, col_right = st.columns(2, gap="medium")
    with col_left:
        with st.container(border=True, height="stretch"):
            st.markdown("**Đồng hồ đo mức tiêu thụ (L/100km)**")
            st.caption("Vùng xanh: Tiết kiệm (< 7.5) · Vàng: Trung bình (7.5–10.5) · Đỏ: Hao xăng (> 10.5)")
            fig_gauge = build_gauge_chart(pred_l100km, dataset_mean, tiet_kiem_max, trung_binh_max)
            st.plotly_chart(
                fig_gauge,
                width="stretch",
                alt=f"Đồng hồ đo mức tiêu thụ dự đoán {pred_l100km:.2f} L/100km so với các ngưỡng 7.5 và 10.5 L/100km",
            )

    with col_right:
        with st.container(border=True, height="stretch"):
            st.markdown("**So sánh mức tiêu thụ với mặt bằng chung**")
            st.caption(f"Đối chiếu trực tiếp với nhóm {fuel_short} và toàn tập xe {year_min}–{year_max}.")
            fig_bar = build_comparison_bar_chart(
                pred_l100km=pred_l100km,
                fuel_mean=fuel_mean,
                fuel_label=fuel_short,
                dataset_mean=dataset_mean,
                year_min=year_min,
                year_max=year_max,
                tiet_kiem_max=tiet_kiem_max,
                trung_binh_max=trung_binh_max,
            )
            st.plotly_chart(
                fig_bar,
                width="stretch",
                alt=f"Biểu đồ cột so sánh {pred_l100km:.2f} L/100km với trung bình nhóm {fuel_mean:.2f} và thị trường {dataset_mean:.2f}",
            )

    prob_map = result.get("prob_map")
    if prob_map:
        with st.container(border=True):
            p_left, p_right = st.columns([2.2, 1], gap="large", vertical_alignment="center")
            with p_left:
                st.markdown("**Phân phối xác suất theo 3 nhóm phân loại**")
                st.caption("Độ tự tin của mô hình Random Forest Classifier trên từng phân nhóm.")
                fig_prob = build_probability_chart(prob_map)
                st.plotly_chart(
                    fig_prob,
                    width="stretch",
                    alt="Biểu đồ thanh ngang phân phối xác suất cho 3 nhóm Tiết kiệm, Trung bình và Hao xăng",
                )
            with p_right:
                top_label = result["pred_class"]
                top_prob = float(prob_map.get(top_label, 0.0)) * 100.0
                rows_html = ""
                dot_colors = {"Tiết kiệm": COLORS["success"], "Trung bình": COLORS["warning"], "Hao xăng": COLORS["danger"]}
                for lbl in CLASS_ORDER:
                    pct = float(prob_map.get(lbl, 0.0)) * 100.0
                    rows_html += (
                        f'<div style="display:flex;justify-content:space-between;align-items:center;'
                        f'padding:6px 0;border-bottom:1px solid {COLORS["border"]};font-size:13px;">'
                        f'<span style="display:inline-flex;align-items:center;gap:7px;color:{COLORS["text"]};font-weight:500;">'
                        f'<span style="width:8px;height:8px;border-radius:50%;background:{dot_colors[lbl]};"></span>{lbl}</span>'
                        f'<span style="font-weight:700;color:{COLORS["navy"]};">{pct:.1f}%</span></div>'
                    )
                st.html(
                    f"""
                    <div style="background:{COLORS['bg']};border:1px solid {COLORS['border']};border-radius:12px;padding:14px 16px;">
                        <div style="font-size:11.5px;font-weight:600;color:{COLORS['text_secondary']};text-transform:uppercase;">
                            Nhóm xác suất cao nhất
                        </div>
                        <div style="font-size:20px;font-weight:700;color:{COLORS['navy']};margin-top:4px;">
                            {html.escape(top_label)} <span style="font-size:13px;font-weight:600;color:{COLORS['primary']};">({top_prob:.1f}%)</span>
                        </div>
                        <div style="margin-top:10px;">{rows_html}</div>
                    </div>
                    """
                )


def render_additional_insights(result: dict, config: dict) -> None:
    """Section D: Additional Insights dựa trên dữ liệu và kết quả thực tế."""
    st.space("small")
    st.subheader("Nhận xét & giải thích chuyên sâu", icon=":material/insights:")

    inp = result["inputs"]
    pred_l100km = result["pred_l100km"]
    dataset_mean = float(config["mean_liters_per_100km"])
    fuel_type = inp["fuel_type"]
    fuel_mean = float(config.get("fuel_type_means", {}).get(fuel_type, dataset_mean))
    fuel_short = FUEL_SHORT_VI.get(fuel_type, fuel_type)

    insights = []
    if pred_l100km < dataset_mean:
        saved_l_year = ((dataset_mean - pred_l100km) / 100.0) * inp["km_per_month"] * 12
        saved_vnd_year = saved_l_year * inp["fuel_price_vnd"]
        insights.append(
            f"**Hiệu quả vượt mức trung bình:** Xe tiết kiệm hơn mặt bằng thị trường "
            f"**{dataset_mean - pred_l100km:.2f} L/100km**. Với quãng đường {inp['km_per_month']:,} km/tháng, "
            f"bạn tiết kiệm khoảng **{format_vnd(saved_vnd_year)}/năm** so với mức trung bình ({dataset_mean:.2f} L/100km)."
        )
    else:
        extra_l_year = ((pred_l100km - dataset_mean) / 100.0) * inp["km_per_month"] * 12
        extra_vnd_year = extra_l_year * inp["fuel_price_vnd"]
        insights.append(
            f"**Mức tiêu thụ cao hơn trung bình:** Xe tiêu tốn hơn mặt bằng chung "
            f"**{pred_l100km - dataset_mean:.2f} L/100km**, phát sinh thêm khoảng "
            f"**{format_vnd(extra_vnd_year)}/năm** tiền nhiên liệu so với xe ở mức trung bình."
        )

    tech_factors = []
    if fuel_type == "Hybrid":
        tech_factors.append("hệ truyền động **Hybrid** giúp giảm mạnh mức tiêu thụ trong đô thị")
    elif fuel_type == "Diesel":
        tech_factors.append("động cơ **Diesel** có hiệu suất nhiệt cao hơn xăng cùng dung tích")

    if inp["engine_size_l"] >= 3.5 or inp["cylinders"] >= 6:
        tech_factors.append(
            f"động cơ dung tích lớn (**{inp['engine_size_l']:.1f}L**, **{inp['cylinders']} xi-lanh**) đẩy mức tiêu thụ lên cao"
        )
    elif inp["engine_size_l"] <= 2.0 and inp["cylinders"] <= 4:
        tech_factors.append(
            f"động cơ gọn (**{inp['engine_size_l']:.1f}L**, **{inp['cylinders']} xi-lanh**) giúp giữ mức tiêu thụ tối ưu"
        )

    if inp["drive_type"] == "AWD / 4WD":
        tech_factors.append("hệ dẫn động **2 cầu / AWD** tăng độ bám đường nhưng tiêu hao thêm nhiên liệu so với cầu trước")
    if inp["transmission_type"] == "CVT":
        tech_factors.append("hộp số **CVT** duy trì vòng tua máy tối ưu khi chạy ổn định")
    if inp["is_turbo"]:
        tech_factors.append("công nghệ **Turbo** tối ưu công suất trên dung tích nhỏ")

    if tech_factors:
        insights.append("**Yếu tố kỹ thuật ảnh hưởng chính:** " + "; ".join(tech_factors) + ".")

    diff_fuel = pred_l100km - fuel_mean
    rel_word = "thấp hơn" if diff_fuel <= 0 else "cao hơn"
    insights.append(
        f"**So với nhóm {fuel_short}:** Mức tiêu thụ dự đoán ({pred_l100km:.2f} L/100km) "
        f"{rel_word} trung bình nhóm ({fuel_mean:.2f} L/100km) là **{abs(diff_fuel):.2f} L/100km**."
    )

    col_i1, col_i2 = st.columns([3, 2], gap="medium")
    with col_i1:
        with st.container(border=True, height="stretch"):
            st.markdown("**Phân tích từ dữ liệu & cấu hình xe**")
            for item in insights:
                st.markdown(f"- {item}")

    with col_i2:
        with st.container(border=True, height="stretch"):
            st.markdown("**Bảng tóm tắt chi phí vận hành (VNĐ)**")
            cost_table = pd.DataFrame(
                [
                    {"Chỉ tiêu": "Lượng nhiên liệu / tháng", "Giá trị": f"{result['liters_per_month']:.1f} lít"},
                    {"Chỉ tiêu": "Chi phí nhiên liệu / tháng", "Giá trị": format_vnd(result["cost_per_month"])},
                    {"Chỉ tiêu": "Chi phí nhiên liệu / năm", "Giá trị": format_vnd(result["cost_per_year"])},
                    {"Chỉ tiêu": "Chi phí bình quân mỗi km", "Giá trị": f"{result['cost_per_km']:,.0f} đ/km"},
                ]
            )
            st.dataframe(
                cost_table,
                width="stretch",
                hide_index=True,
                alt="Bảng tóm tắt lượng nhiên liệu và chi phí vận hành theo tháng, năm và mỗi km",
            )

    with st.expander("Xem vector 9 đặc trưng kỹ thuật đã gửi tới mô hình ML", icon=":material/table_chart:"):
        st.dataframe(
            result["input_df"],
            width="stretch",
            hide_index=True,
            alt="Bảng 9 đặc trưng kỹ thuật đầu vào gửi tới mô hình hồi quy và phân loại",
        )
