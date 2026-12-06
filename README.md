# Đồ án: Dự đoán tiêu thụ nhiên liệu & chi phí vận hành ô tô (VN 2026)

## 1. Tổng quan dự án
Dự án sử dụng dữ liệu thương mại thực tế từ **US EPA Fuel Economy (`fueleconomy.gov`) giai đoạn 2015–2026** gồm **14,049 mẫu xe** (động cơ đốt trong & Hybrid), bản địa hóa cho người dùng tại **Việt Nam năm 2026** (đơn vị Lít, chi phí xăng/dầu VNĐ/tháng, VNĐ/năm, VNĐ/km).

- **Hồi quy (Regression):** Dự đoán mức tiêu thụ nhiên liệu `liters_per_100km` (`235.215 / comb08`).
- **Phân loại (Classification):** Phân loại mức độ tiết kiệm xăng `efficiency_class`:
  - `Tiết kiệm`: `< 7.5 L/100km`
  - `Trung bình`: `7.5 – 10.5 L/100km`
  - `Hao xăng`: `> 10.5 L/100km`

## 2. Kết quả đánh giá (Tập Test — 2,810 mẫu xe)
- **Hồi quy (`reg_pipeline.pkl` — Random Forest Regressor):**
  - `CV_RMSE = 0.6279` | `Test_MAE = 0.3972 L/100km` | `Test_RMSE = 0.6101 L/100km` | `Test_R² = 0.9486`
- **Phân loại (`clf_pipeline.pkl` — Random Forest Classifier):**
  - `CV_Macro_F1 = 0.9216` | `Test_Accuracy = 92.42%` | `Test_Macro_F1 = 0.9163`

## 3. Hướng dẫn chạy giao diện Dashboard
```bash
pip install -r requirements.txt
python -m streamlit run app.py
```
