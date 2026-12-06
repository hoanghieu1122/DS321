"""Design system tokens, Vietnamese display mappings, and vehicle presets."""

COLORS = {
    "bg": "#F5F7FB",
    "surface": "#FFFFFF",
    "primary": "#1D4ED8",
    "primary_soft": "#EFF6FF",
    "navy": "#14213D",
    "text": "#172033",
    "text_secondary": "#64748B",
    "border": "#E2E8F0",
    "success": "#16A34A",
    "success_soft": "#F0FDF4",
    "warning": "#F59E0B",
    "warning_soft": "#FFFBEB",
    "danger": "#DC2626",
    "danger_soft": "#FEF2F2",
    "neutral_bar": "#94A3B8",
}

FEATURES = [
    "make",
    "vehicle_class",
    "engine_size_l",
    "cylinders",
    "transmission_type",
    "drive_type",
    "fuel_type",
    "is_turbo",
    "model_year",
]

CLASS_ORDER = ["Tiết kiệm", "Trung bình", "Hao xăng"]

FUEL_LABELS_VI = {
    "Hybrid": "Hybrid (Xăng E10 lai điện)",
    "Regular Gasoline": "Xăng E10 phổ thông (RON92/95)",
    "Premium Gasoline": "Xăng E10 cao cấp (RON95-V)",
    "Diesel": "Dầu Diesel",
}

FUEL_SHORT_VI = {
    "Hybrid": "Hybrid",
    "Regular Gasoline": "Xăng E10",
    "Premium Gasoline": "Xăng E10 cao cấp",
    "Diesel": "Dầu Diesel",
}

DEFAULT_FUEL_PRICES_VND = {
    "Hybrid": 21500,
    "Regular Gasoline": 20800,
    "Premium Gasoline": 21800,
    "Diesel": 19200,
}

TRANS_LABELS_VI = {
    "CVT": "CVT",
    "Automatic": "Số tự động",
    "Manual": "Số sàn",
}

DRIVE_LABELS_VI = {
    "FWD": "Cầu trước",
    "AWD / 4WD": "2 cầu / AWD",
    "RWD": "Cầu sau",
}

VCLASS_LABELS_VI = {
    "Sedan / Compact / Midsize": "Sedan / Hatchback",
    "SUV / Crossover": "SUV / Crossover (CUV)",
    "Pickup Truck": "Xe bán tải (Pickup)",
    "Coupe / Sports / Subcompact": "Coupe / Thể thao / Cỡ nhỏ",
    "Minivan / Wagon": "MPV / Minivan / Wagon",
    "Van / Commercial": "Xe Van / Thương mại",
}


def get_presets(year_max: int) -> dict:
    """Trả về danh sách kịch bản xe mẫu phổ biến tại thị trường Việt Nam."""
    recent_yr = min(2025, year_max)
    return {
        "Tùy chỉnh thủ công": {
            "make": "Toyota",
            "vehicle_class": "Sedan / Compact / Midsize",
            "engine_size_l": 1.5,
            "cylinders": 4,
            "transmission_type": "CVT",
            "drive_type": "FWD",
            "fuel_type": "Regular Gasoline",
            "is_turbo": False,
            "model_year": recent_yr,
            "fuel_price": DEFAULT_FUEL_PRICES_VND["Regular Gasoline"],
        },
        "Toyota Camry Hybrid 2026": {
            "make": "Toyota",
            "vehicle_class": "Sedan / Compact / Midsize",
            "engine_size_l": 2.5,
            "cylinders": 4,
            "transmission_type": "CVT",
            "drive_type": "FWD",
            "fuel_type": "Hybrid",
            "is_turbo": False,
            "model_year": year_max,
            "fuel_price": DEFAULT_FUEL_PRICES_VND["Hybrid"],
        },
        "Honda Civic 1.5 Turbo": {
            "make": "Honda",
            "vehicle_class": "Sedan / Compact / Midsize",
            "engine_size_l": 1.5,
            "cylinders": 4,
            "transmission_type": "CVT",
            "drive_type": "FWD",
            "fuel_type": "Regular Gasoline",
            "is_turbo": True,
            "model_year": recent_yr,
            "fuel_price": DEFAULT_FUEL_PRICES_VND["Regular Gasoline"],
        },
        "Mazda CX-5 2.5 AWD": {
            "make": "Mazda",
            "vehicle_class": "SUV / Crossover",
            "engine_size_l": 2.5,
            "cylinders": 4,
            "transmission_type": "Automatic",
            "drive_type": "AWD / 4WD",
            "fuel_type": "Regular Gasoline",
            "is_turbo": False,
            "model_year": recent_yr,
            "fuel_price": DEFAULT_FUEL_PRICES_VND["Regular Gasoline"],
        },
        "Ford F-150 V8 5.0": {
            "make": "Ford",
            "vehicle_class": "Pickup Truck",
            "engine_size_l": 5.0,
            "cylinders": 8,
            "transmission_type": "Automatic",
            "drive_type": "AWD / 4WD",
            "fuel_type": "Regular Gasoline",
            "is_turbo": False,
            "model_year": recent_yr,
            "fuel_price": DEFAULT_FUEL_PRICES_VND["Regular Gasoline"],
        },
    }
