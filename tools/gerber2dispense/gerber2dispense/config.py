"""參數設定：內建預設值，可用 TOML 檔覆寫（見 profiles/sv08.toml）。

G-code 介面約定（與 config/klipper/dispenser.cfg 的點膠頭一致）：
- E = 漿料體積 mm³，相對座標（M83）。點膠頭的 DISPENSER_ON 會依針筒內徑換算步進量，
  所以換針筒不用重新產生 G-code。
- XY = 相對板子外框左下角（DISPENSER_ON 用 SET_GCODE_OFFSET 對到機台上的板子原點）。
- Z = 針尖離板面的高度。
舊式「E = 活塞行程 mm」可用 machine.e_unit = "plunger_mm" 切換。
"""
from __future__ import annotations

import copy
import math
import tomllib
from pathlib import Path

DEFAULTS = {
    "machine": {
        "name": "Sovol SV08 + PCB_DIY heated bed",
        # 允許的路徑範圍（相對板子原點 mm）；加熱床 200 × 160 mm
        "work_area": [0.0, 0.0, 200.0, 160.0],
        # 板子外框左下角在輸出座標中的位置。預設 0,0（由 DISPENSER_ON 對到機台）
        "origin": [0.0, 0.0],
        "travel_z": 1.0,            # 移動時針尖離板面高度
        "safe_z": 10.0,             # 開始 / 結束時的高度
        "travel_speed": 100.0,      # mm/s
        "z_speed": 10.0,            # mm/s
        "e_unit": "mm3",            # "mm3"（漿料體積）或 "plunger_mm"（活塞行程）
        "syringe_inner_diameter": 9.6,  # mm，3 cc 約 9.6、5 cc 約 12.4、10 cc 約 15.9
        "e_resolution": 0.0022,     # 點膠頭一個微步的出膠量 mm³（3 cc 針筒）
        "min_steps": 10,            # 一筆 / 一點少於這麼多微步就警告（量不準）
        "start_gcode": "DISPENSER_ON ID={syringe_id} PA={pressure_advance}",
        "end_gcode": "DISPENSER_OFF",
    },
    "ink": {
        "material": "silver_ink",
        "needle": "25G",
        "bead_width": 0.30,         # 一條線的寬度（mm）
        "bead_height": 0.053,       # 濕膜厚度（mm）；截面積 ≈ 寬 × 高，0.3 mm 線約 0.016 mm²
        "flow": 1.0,                # 出膠量倍率，用測試板校正
        "gap": 0.12,                # 畫線時針尖離板面（mm）
        "speed": 8.0,               # 畫線速度 mm/s
        "max_single_pass_width": 0.45,  # 走線寬度 ≤ 這個值：沿中心線畫一筆（出膠量依線寬調整）
        "fill_overlap": 0.15,       # 填充時相鄰兩圈的重疊比例
        "pressure_advance": 0.0,    # Klipper pressure advance（秒），DISPENSER_ON 的 PA
        "prime": 0.0,               # 起筆前預推量（mm³）
        "start_dwell_ms": 100,      # 起筆後停留，讓漿料先接觸板面
        "coast": 1.5,               # 收筆前最後幾 mm 不再推膠，靠殘壓收尾
        "retract": 0.005,           # 收筆回抽量（mm³），約 0.3 mm 線的量；需實測
        "end_dwell_ms": 50,
        "e_speed": 0.05,            # 預推 / 回抽的出膠速度 mm³/s
        "min_line_width": 0.30,     # DRC：設計線寬下限
        "min_spacing": 0.30,        # DRC：印出來的線距下限
    },
    "paste": {
        "material": "solder_paste_snbi",
        "needle": "22G",
        "thickness": 0.10,          # 等效鋼網厚度（mm）
        "ratio": 0.7,               # 錫膏量 = 焊盤面積 × 厚度 × 比例
        "flow": 1.0,
        "pressure_advance": 0.0,
        "gap": 0.15,                # 點膠時針尖離板面（mm）
        "dot_span": 1.3,            # 一個點最多涵蓋的焊盤長度（mm）；超過就分成多點
        "e_speed": 0.1,             # 點錫膏時的出膠速度 mm³/s
        "dwell_ms": 80,             # 點完停留再抬起
        "retract_ratio": 0.2,       # 回抽量 = 該點出膠量 × 比例
        "lift_speed": 5.0,          # 抬針速度 mm/s（拉斷錫膏）
        "fine_pitch": 0.8,          # 焊盤間距 ≤ 這個值的整排焊盤，改拉一條線
        "line_speed": 5.0,          # 拉線速度 mm/s
    },
}


def _merge(base, over):
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            _merge(base[k], v)
        else:
            if k not in base:
                raise KeyError(f"未知的設定：{k}")
            base[k] = v
    return base


def load_config(path: str | Path | None = None) -> dict:
    cfg = copy.deepcopy(DEFAULTS)
    if path:
        with open(path, "rb") as f:
            _merge(cfg, tomllib.load(f))
    return cfg


def e_per_mm3(cfg) -> float:
    """1 mm³ 漿料對應多少 E。"""
    if cfg["machine"]["e_unit"] == "plunger_mm":
        d = cfg["machine"]["syringe_inner_diameter"]
        return 1 / (math.pi * d * d / 4)
    if cfg["machine"]["e_unit"] != "mm3":
        raise ValueError("machine.e_unit 只能是 mm3 或 plunger_mm")
    return 1.0
