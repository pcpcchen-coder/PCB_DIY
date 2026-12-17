"""把 Plan 輸出成 Klipper G-code。

- G90 絕對 XYZ，M83 相對 E。E 預設 = 漿料體積 mm³（見 config.py）。
- XY 相對板子外框左下角；Z = 針尖離板面高度，Z0 = 針尖剛好碰到板面。
  板面起伏靠 Klipper bed_mesh，板子原點與針尖高度靠 DISPENSER_ON 的 SET_GCODE_OFFSET。
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from . import __version__
from .config import e_per_mm3
from .plan import Dot, Plan, Stroke


@dataclass
class Transform:
    ref: tuple[float, float]       # Gerber 座標中的參考點（板子外框左下角）
    origin: tuple[float, float]    # 參考點在機台上的位置
    mirror_x: bool = False         # 背面層要鏡像
    width: float = 0.0             # 外框寬度（鏡像時使用）

    def __call__(self, x, y):
        dx = x - self.ref[0]
        if self.mirror_x:
            dx = self.width - dx
        return dx + self.origin[0], (y - self.ref[1]) + self.origin[1]


@dataclass
class Stats:
    dispense_length: float = 0.0
    travel_length: float = 0.0
    time_s: float = 0.0
    e_total: float = 0.0
    volume: float = 0.0
    strokes: int = 0
    dots: int = 0
    min_vol: float = math.inf   # 最小一筆 / 一點的體積 mm³
    bbox: list = field(default_factory=lambda: [math.inf, math.inf, -math.inf, -math.inf])


def _ascii(s):
    return str(s).encode("ascii", "replace").decode("ascii")


def _f(v):
    s = f"{v:.3f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def _e(v):
    s = f"{v:.6f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


class Writer:
    def __init__(self, cfg, section, tf: Transform):
        self.cfg = cfg
        self.m = cfg["machine"]
        self.p = cfg[section]
        self.section = section
        self.tf = tf
        self.k = e_per_mm3(cfg)  # E / mm³
        self.lines: list[str] = []
        self.pos = None       # 目前 XY（機台座標）
        self.z = None
        self.stats = Stats()
        self.e_carry = 0.0     # 四捨五入的誤差累積到下一段，總出膠量才不會失真
        self.retracted = 0.0   # 目前回抽了多少，下一筆起筆時補回

    # ---- 基本動作
    def emit(self, s=""):
        self.lines.append(s)

    def _track_xy(self, x, y):
        b = self.stats.bbox
        b[0], b[1], b[2], b[3] = min(b[0], x), min(b[1], y), max(b[2], x), max(b[3], y)

    def move_z(self, z):
        if self.z is not None and abs(self.z - z) < 1e-9:
            return
        self.emit(f"G1 Z{_f(z)} F{_f(self.m['z_speed'] * 60)}")
        if self.z is not None:
            self.stats.time_s += abs(z - self.z) / self.m["z_speed"]
        self.z = z

    def travel(self, x, y):
        if self.pos and math.dist(self.pos, (x, y)) < 1e-6:
            return
        self.move_z(self.m["travel_z"])
        self.emit(f"G0 X{_f(x)} Y{_f(y)} F{_f(self.m['travel_speed'] * 60)}")
        if self.pos:
            d = math.dist(self.pos, (x, y))
            self.stats.travel_length += d
            self.stats.time_s += d / self.m["travel_speed"]
        self.pos = (x, y)
        self._track_xy(x, y)

    def plunger(self, e, speed, comment=""):
        if abs(e) < 1e-9:
            return
        c = f" ; {comment}" if comment else ""
        self.emit(f"G1 E{_e(e)} F{_f(speed * 60)}{c}")
        self.stats.time_s += abs(e) / speed
        self.stats.e_total += e

    def dwell(self, ms):
        if ms > 0:
            self.emit(f"G4 P{int(ms)}")
            self.stats.time_s += ms / 1000

    # ---- 一筆線
    def stroke(self, s: Stroke, speed):
        pts = [self.tf(*p) for p in s.points]
        self.travel(*pts[0])
        self.move_z(self.p["gap"])
        p = self.p
        if self.section == "ink":
            self.plunger((self.retracted + p["prime"]) * self.k, p["e_speed"] * self.k, "unretract + prime")
            self.retracted = 0.0
            self.dwell(p["start_dwell_ms"])
        total = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
        coast = p.get("coast", 0.0) if total > 2 * p.get("coast", 0.0) else 0.0
        e_per_mm = s.volume_per_mm * self.k
        # 收筆前 coast mm 不推膠：把該段的膠量平均分給前面，總量不變
        if coast > 0:
            e_per_mm = e_per_mm * total / (total - coast)
        walked = 0.0
        for a, b in zip(pts, pts[1:]):
            seg = math.dist(a, b)
            if seg < 1e-6:
                continue
            push_len = max(0.0, min(seg, total - coast - walked))
            if 0 < push_len < seg - 1e-6:
                # 這一段中間開始滑行：拆成兩段
                t = push_len / seg
                mid = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                self._draw(mid, push_len * e_per_mm, speed)
                self._draw(b, 0.0, speed)
            else:
                self._draw(b, push_len * e_per_mm, speed)
            walked += seg
        if self.section == "ink":
            self.plunger(-p["retract"] * self.k, p["e_speed"] * self.k, "retract")
            self.retracted = p["retract"]
            self.dwell(p["end_dwell_ms"])
        else:
            self.dwell(p["dwell_ms"])
        self.stats.strokes += 1
        self.stats.volume += s.length * s.volume_per_mm
        self.stats.min_vol = min(self.stats.min_vol, s.length * s.volume_per_mm)
        self.move_z(self.m["travel_z"])

    def _draw(self, b, e, speed):
        if e > 0:
            want = e + self.e_carry
            out = round(want, 6)
            self.e_carry = want - out
            self.stats.e_total += e
            if out > 0:
                self.emit(f"G1 X{_f(b[0])} Y{_f(b[1])} E{_e(out)} F{_f(speed * 60)}")
            else:
                self.emit(f"G1 X{_f(b[0])} Y{_f(b[1])} F{_f(speed * 60)}")
        else:
            self.emit(f"G1 X{_f(b[0])} Y{_f(b[1])} F{_f(speed * 60)}")
        d = math.dist(self.pos, b)
        self.stats.dispense_length += d
        self.stats.time_s += d / speed
        self.pos = b
        self._track_xy(*b)

    # ---- 一個點
    def dot(self, d: Dot):
        p = self.p
        x, y = self.tf(d.x, d.y)
        self.travel(x, y)
        self.move_z(p["gap"])
        e = d.volume * self.k
        self.stats.min_vol = min(self.stats.min_vol, d.volume)
        self.plunger(e, p["e_speed"] * self.k)
        self.dwell(p["dwell_ms"])
        self.plunger(-e * p["retract_ratio"], p["e_speed"] * self.k)
        # 用比較慢的速度抬針，把錫膏拉斷
        self.emit(f"G1 Z{_f(self.m['travel_z'])} F{_f(p['lift_speed'] * 60)}")
        self.stats.time_s += abs(self.m["travel_z"] - p["gap"]) / p["lift_speed"]
        self.z = self.m["travel_z"]
        self.plunger(e * p["retract_ratio"], p["e_speed"] * self.k)  # 補回回抽量，下一點出膠量才準
        self.stats.dots += 1
        self.stats.volume += d.volume


def write_gcode(plan: Plan, cfg: dict, section: str, tf: Transform, source: str = "") -> tuple[str, Stats]:
    w = Writer(cfg, section, tf)
    m, p = cfg["machine"], cfg[section]
    body_start = len(w.lines)
    w.emit("G90")
    w.emit("M83")
    w.emit(f"G1 Z{_f(m['safe_z'])} F{_f(m['z_speed'] * 60)}")
    w.z = m["safe_z"]
    speed = p["speed"] if section == "ink" else p["line_speed"]
    for it in (plan.order or plan.strokes + plan.dots):
        if isinstance(it, Dot):
            w.dot(it)
        else:
            w.stroke(it, speed)
    w.move_z(m["safe_z"])
    body = w.lines[body_start:]

    st = w.stats
    head = [
        # G-code 只用 ASCII：Klipper 逐塊讀檔時，多位元組中文字被切開會解碼失敗
        f"; gerber2dispense {__version__}: {'silver ink traces' if section == 'ink' else 'solder paste'}",
        f"; source: {_ascii(source)}" if source else ";",
        f"; material: {_ascii(p['material'])}, needle {_ascii(p['needle'])}, syringe ID {_f(m['syringe_inner_diameter'])} mm",
        ("; E unit: paste volume mm^3 (relative, M83)" if m["e_unit"] == "mm3"
         else "; E unit: plunger travel mm (relative, M83; filament_diameter = syringe ID)"),
        f"; XY: board outline lower-left = X{_f(tf.origin[0])} Y{_f(tf.origin[1])}{' (back side, mirrored)' if tf.mirror_x else ''}; Z: needle height above board",
        f"; strokes {st.strokes}, dots {st.dots}",
        f"; dispense length {st.dispense_length:.1f} mm, travel {st.travel_length:.1f} mm",
        f"; volume {st.volume:.3f} mm^3 ({st.volume / 1000:.4f} mL), E sum {st.e_total:.4f}",
        f"; estimated time {st.time_s / 60:.1f} min",
        f"; extents X{_f(st.bbox[0])}..{_f(st.bbox[2])} Y{_f(st.bbox[1])}..{_f(st.bbox[3])}",
        "",
        m["start_gcode"].format(material=p["material"], syringe_id=_f(m["syringe_inner_diameter"]),
                                pressure_advance=_f(p["pressure_advance"])),
    ]
    tail = [m["end_gcode"], ""]
    text = "\n".join(head + body + tail)
    return _ascii(text), st
