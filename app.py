"""AutoFuel Intelligence — Automotive Fuel Analytics SaaS Dashboard."""

import json
import os
import joblib
import numpy as np
import pandas as pd
import streamlit as st

from ui.components import (
    render_additional_insights,
    render_empty_state,
    render_header,
    render_kpi_cards,
    render_prediction_analysis,
    render_prediction_overview,
    render_sidebar,
)
from ui.constants import DEFAULT_FUEL_PRICES_VND, FEATURES, get_presets

st.set_page_config(
    page_title="AutoFuel Intelligence · Phân tích tiêu thụ nhiên liệu",
    page_icon=":material/directions_car:",
    layout="wide",
    initial_sidebar_state="expanded",
)

REG_MODEL_PATH = "reg_pipeline.pkl"
CLF_MODEL_PATH = "clf_pipeline.pkl"
CONFIG_PATH = "model_config.json"


@st.cache_resource(max_entries=1)
def load_artifacts():
    """Tải pipeline hồi quy, pipeline phân loại và file cấu hình thống kê."""
    missing = [p for p in (REG_MODEL_PATH, CLF_MODEL_PATH, CONFIG_PATH) if not os.path.exists(p)]
    if missing:
        raise FileNotFoundError(
            f"Không tìm thấy các tệp bắt buộc: {', '.join(missing)}. "
            "Vui lòng chạy lần lượt 01_data_exploration.ipynb, 02_regression.ipynb và 03_classification.ipynb trước."
        )
    reg_pipe = joblib.load(REG_MODEL_PATH)
    clf_pipe = joblib.load(CLF_MODEL_PATH)
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    return reg_pipe, clf_pipe, cfg


def classify_from_liters(val: float, tiet_kiem_max: float, trung_binh_max: float) -> str:
    if val < tiet_kiem_max:
        return "Tiết kiệm"
    if val <= trung_binh_max:
        return "Trung bình"
    return "Hao xăng"


def run_prediction(form_data: dict, reg_pipeline, clf_pipeline, config: dict) -> dict:
    """Thực thi dự đoán độc lập từ 2 ML Pipeline (giữ nguyên hoàn toàn logic ML)."""
    if not np.isfinite(form_data["engine_size_l"]) or form_data["engine_size_l"] <= 0:
        raise ValueError("Dung tích động cơ phải là giá trị hợp lệ và lớn hơn 0.")

    model_inputs = {col: form_data[col] for col in FEATURES}
    input_df = pd.DataFrame([model_inputs], columns=FEATURES)

    pred_l100km = float(reg_pipeline.predict(input_df)[0])
    pred_class = str(clf_pipeline.predict(input_df)[0])

    tiet_kiem_max = float(config["thresholds"]["tiet_kiem_max"])
    trung_binh_max = float(config["thresholds"]["trung_binh_max"])
    reg_implied_class = classify_from_liters(pred_l100km, tiet_kiem_max, trung_binh_max)

    prob_map = None
    if hasattr(clf_pipeline, "predict_proba"):
        probs = clf_pipeline.predict_proba(input_df)[0]
        prob_map = {str(c): float(p) for c, p in zip(clf_pipeline.classes_, probs)}

    liters_per_month = (form_data["km_per_month"] / 100.0) * pred_l100km
    cost_per_month = liters_per_month * form_data["fuel_price_vnd"]
    cost_per_year = cost_per_month * 12.0
    cost_per_km = (pred_l100km / 100.0) * form_data["fuel_price_vnd"]

    return {
        "inputs": form_data,
        "input_df": input_df,
        "pred_l100km": pred_l100km,
        "pred_class": pred_class,
        "reg_implied_class": reg_implied_class,
        "prob_map": prob_map,
        "liters_per_month": liters_per_month,
        "cost_per_month": cost_per_month,
        "cost_per_year": cost_per_year,
        "cost_per_km": cost_per_km,
    }


# --- Tải mô hình & cấu hình ---
try:
    reg_pipeline, clf_pipeline, config = load_artifacts()
except FileNotFoundError as exc:
    st.error(str(exc), title="Thiếu tệp mô hình hoặc cấu hình", icon=":material/error:")
    st.stop()
except Exception as exc:
    st.error(str(exc), title="Không thể tải mô hình Machine Learning", icon=":material/error:")
    st.stop()

year_max = int(config.get("model_year_max", 2026))
presets = get_presets(year_max)
default_preset_name = "Tùy chỉnh thủ công"


def init_state() -> None:
    if "preset_choice" not in st.session_state:
        st.session_state["preset_choice"] = default_preset_name
    for k, v in presets[default_preset_name].items():
        if f"input_{k}" not in st.session_state:
            st.session_state[f"input_{k}"] = v
    if "input_km_month" not in st.session_state:
        st.session_state["input_km_month"] = 1200
    if "has_predicted" not in st.session_state:
        st.session_state["has_predicted"] = False
    if "last_result" not in st.session_state:
        st.session_state["last_result"] = None


def apply_preset() -> None:
    selected = st.session_state.get("preset_choice", default_preset_name)
    for k, v in presets[selected].items():
        st.session_state[f"input_{k}"] = v


def reset_configuration() -> None:
    st.session_state["preset_choice"] = default_preset_name
    for k, v in presets[default_preset_name].items():
        st.session_state[f"input_{k}"] = v
    st.session_state["input_km_month"] = 1200
    st.session_state["has_predicted"] = False
    st.session_state["last_result"] = None


def sync_fuel_price() -> None:
    ft = st.session_state.get("input_fuel_type", "Regular Gasoline")
    if ft in DEFAULT_FUEL_PRICES_VND:
        st.session_state["input_fuel_price"] = DEFAULT_FUEL_PRICES_VND[ft]


init_state()

# --- Header ---
render_header(config)

# --- Sidebar Configurator ---
form_data, predict_clicked, _ = render_sidebar(
    config=config,
    presets=presets,
    on_apply_preset=apply_preset,
    on_reset=reset_configuration,
    on_sync_fuel_price=sync_fuel_price,
)

# --- Thực thi dự đoán khi nhấn nút ---
if predict_clicked:
    try:
        with st.spinner("Đang chạy mô hình Hồi quy & Phân loại..."):
            st.session_state["last_result"] = run_prediction(
                form_data=form_data,
                reg_pipeline=reg_pipeline,
                clf_pipeline=clf_pipeline,
                config=config,
            )
            st.session_state["has_predicted"] = True
    except Exception as exc:
        st.error(str(exc), title="Lỗi trong quá trình dự đoán", icon=":material/error:")

def quick_select_and_predict(preset_name: str) -> None:
    st.session_state["preset_choice"] = preset_name
    for k, v in presets[preset_name].items():
        st.session_state[f"input_{k}"] = v
    quick_form = {
        **{k: presets[preset_name][k] for k in presets[preset_name] if k != "fuel_price"},
        "is_turbo": int(bool(presets[preset_name]["is_turbo"])),
        "km_per_month": int(st.session_state.get("input_km_month", 1200)),
        "fuel_price_vnd": int(presets[preset_name]["fuel_price"]),
    }
    st.session_state["last_result"] = run_prediction(
        form_data=quick_form,
        reg_pipeline=reg_pipeline,
        clf_pipeline=clf_pipeline,
        config=config,
    )
    st.session_state["has_predicted"] = True


# --- Main Content: Empty State hoặc Full Analytics Dashboard ---
if not st.session_state["has_predicted"] or st.session_state["last_result"] is None:
    quick_preset_names = [
        "Toyota Camry Hybrid 2026",
        "Mazda CX-5 2.5 AWD",
        "Ford F-150 V8 5.0",
    ]
    render_empty_state(config, quick_preset_names, on_quick_select=quick_select_and_predict)
else:
    result = st.session_state["last_result"]
    # A. Prediction Overview (Hero)
    render_prediction_overview(result, config)
    # B. KPI Cards
    render_kpi_cards(result, config)
    # C. Prediction Analysis (Gauge, Comparison Bar, Probability Distribution)
    render_prediction_analysis(result, config)
    # D. Additional Insights
    render_additional_insights(result, config)
