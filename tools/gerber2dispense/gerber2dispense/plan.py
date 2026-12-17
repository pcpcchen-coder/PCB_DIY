"""點膠路徑規劃：銀漿線路（ink）與錫膏（paste）。

座標仍是 Gerber 座標（mm），轉成機台座標在 gcode.py 處理。
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from shapely.geometry import LineString, MultiLineString, Point, Polygon
from shapely.ops import nearest_points, unary_union

from .geometry import Layer, chain_tracks, _polys


@dataclass
class Stroke:
    """一筆連續出膠的路徑。"""
    points: list[tuple[float, float]]
    width: float          # 畫出來的線寬（mm），用來算出膠量與預覽
    volume_per_mm: float  # mm³ / mm
    closed: bool = False
    kind: str = "track"   # track / fill / paste_line

    @property
    def length(self):
        return sum(math.dist(a, b) for a, b in zip(self.points, self.points[1:]))


@dataclass
class Dot:
    x: float
    y: float
    volume: float         # mm³


@dataclass
class Plan:
    material: str
    strokes: list[Stroke] = field(default_factory=list)
    dots: list[Dot] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    order: list = field(default_factory=list)  # 實際執行順序（Stroke 與 Dot 混合）

    @property
    def volume(self):
        return sum(s.length * s.volume_per_mm for s in self.strokes) + sum(d.volume for d in self.dots)


# ---------------------------------------------------------------- 共用

def _lines(g):
    if g.is_empty:
        return []
    if isinstance(g, LineString):
        return [g]
    if isinstance(g, MultiLineString):
        return list(g.geoms)
    return [x for x in getattr(g, "geoms", []) if isinstance(x, LineString)]


def _ring_paths(poly: Polygon):
    rings = [poly.exterior] + list(poly.interiors)
    return [list(r.coords) for r in rings if r.length > 0]


def order_items(items, start=(0.0, 0.0)):
    """最近鄰排序，減少空跑。items：Stroke 或 Dot。開放路徑可反向，封閉路徑可換起點。"""
    remaining = list(items)
    out = []
    pos = start
    while remaining:
        best = None
        for i, it in enumerate(remaining):
            if isinstance(it, Dot):
                d = math.dist(pos, (it.x, it.y))
                cand = (d, i, None)
            elif it.closed:
                pts = it.points[:-1]
                j = min(range(len(pts)), key=lambda k: math.dist(pos, pts[k]))
                cand = (math.dist(pos, pts[j]), i, ("rot", j))
            else:
                d0 = math.dist(pos, it.points[0])
                d1 = math.dist(pos, it.points[-1])
                cand = (d0, i, None) if d0 <= d1 else (d1, i, ("rev",))
            if best is None or cand[0] < best[0]:
                best = cand
        _, i, op = best
        it = remaining.pop(i)
        if op and op[0] == "rev":
            it = Stroke(it.points[::-1], it.width, it.volume_per_mm, it.closed, it.kind)
        elif op and op[0] == "rot":
            pts = it.points[:-1]
            j = op[1]
            pts = pts[j:] + pts[:j]
            it = Stroke(pts + [pts[0]], it.width, it.volume_per_mm, it.closed, it.kind)
        out.append(it)
        pos = (it.x, it.y) if isinstance(it, Dot) else it.points[-1]
    return out


# ---------------------------------------------------------------- 銀漿

def fill_polygon(poly: Polygon, bead: float, step: float):
    """同心圈填充：由外往內每次內縮 step。回傳 [(points, closed)]。"""
    paths = []
    covered = []
    d = bead / 2
    while True:
        inner = poly.buffer(-d, join_style="mitre", mitre_limit=2.0)
        if inner.is_empty:
            break
        for p in _polys(inner):
            for ring in _ring_paths(p):
                paths.append((ring, True))
                covered.append(LineString(ring).buffer(bead / 2))
        d += step
    # 中間殘留的細縫：沿最小外接矩形的長軸補一筆
    left = poly.difference(unary_union(covered)) if covered else poly
    for piece in _polys(left):
        if piece.area < (bead * bead) / 4:
            continue
        rect = piece.minimum_rotated_rectangle
        if piece.area < 0.6 * rect.area:
            continue  # 形狀不規則的殘留不補，交給 DRC 的覆蓋率檢查回報
        c = list(rect.exterior.coords)[:4]
        e = [(c[i], c[(i + 1) % 4]) for i in range(4)]
        e.sort(key=lambda ab: -math.dist(*ab))
        (a, b), (c2, d2) = e[0], e[1]
        # 兩條長邊的中點連線就是長軸
        m1 = ((a[0] + d2[0]) / 2, (a[1] + d2[1]) / 2)
        m2 = ((b[0] + c2[0]) / 2, (b[1] + c2[1]) / 2)
        axis = LineString([m1, m2])
        shrink = min(bead / 2, axis.length / 2 * 0.9)
        if axis.length > 2 * shrink:
            p1 = axis.interpolate(shrink)
            p2 = axis.interpolate(axis.length - shrink)
            paths.append(([(p1.x, p1.y), (p2.x, p2.y)], False))
        else:
            ctr = piece.representative_point()
            paths.append(([(ctr.x, ctr.y), (ctr.x + 1e-3, ctr.y)], False))
    return paths


def plan_ink(layer: Layer, cfg: dict) -> Plan:
    ink = cfg["ink"]
    bead = ink["bead_width"]
    h = ink["bead_height"] * ink["flow"]
    plan = Plan(material=ink["material"])

    chained = chain_tracks(layer.tracks)
    narrow = [t for t in chained if t.width <= ink["max_single_pass_width"] + 1e-9]
    wide = [t for t in chained if t.width > ink["max_single_pass_width"] + 1e-9]

    step = bead * (1 - ink["fill_overlap"])
    areas = unary_union(layer.areas) if layer.areas else Polygon()
    if layer.clear:
        areas = areas.difference(unary_union(layer.clear))
    # 走線伸進焊盤的部分不畫，交給焊盤填充（留 bead/2 重疊確保接通）
    clip = areas.buffer(-bead / 2) if not areas.is_empty else areas

    def clipped(line):
        pieces = _lines(line.difference(clip)) if not clip.is_empty else [line]
        return [p for p in pieces if p.length >= 0.05]

    for t in narrow:
        w = max(t.width, bead)
        if t.width < ink["min_line_width"] - 1e-9:
            plan.warnings.append(
                f"線寬 {t.width:.3f} mm 小於設計下限 {ink['min_line_width']} mm（起點 {t.points[0][0]:.2f}, {t.points[0][1]:.2f}）")
        if t.width < bead - 1e-9:
            plan.warnings.append(
                f"線寬 {t.width:.3f} mm 小於針頭能畫的 {bead} mm，會畫成 {bead} mm（起點 {t.points[0][0]:.2f}, {t.points[0][1]:.2f}）")
        for p in clipped(t.line):
            plan.strokes.append(Stroke(list(p.coords), w, w * h, False, "track"))

    # 寬走線：沿中心線畫 n 條平行線，總截面積 = 線寬 × 膜厚
    for t in wide:
        n = max(2, math.ceil((t.width - bead) / step - 1e-9) + 1)
        span = t.width - bead
        for k in range(n):
            off = -span / 2 + span * k / (n - 1)
            line = t.line if abs(off) < 1e-9 else t.line.offset_curve(off, quad_segs=8, join_style="round")
            for part in _lines(line):
                for p in clipped(part):
                    plan.strokes.append(Stroke(list(p.coords), bead, t.width / n * h, False, "track"))

    for poly in _polys(areas):
        for pts, closed in fill_polygon(poly, bead, step):
            plan.strokes.append(Stroke(pts, bead, step * h, closed, "fill"))

    plan.strokes = order_items(plan.strokes)
    plan.order = list(plan.strokes)
    return plan


# ---------------------------------------------------------------- 錫膏

def _rect_frame(poly: Polygon):
    """最小外接矩形 → (中心, 長軸單位向量, 長, 寬)。"""
    rect = poly.minimum_rotated_rectangle
    c = list(rect.exterior.coords)[:4]
    e1 = (c[1][0] - c[0][0], c[1][1] - c[0][1])
    e2 = (c[2][0] - c[1][0], c[2][1] - c[1][1])
    l1, l2 = math.hypot(*e1), math.hypot(*e2)
    if l1 >= l2:
        u, L, W = (e1[0] / l1, e1[1] / l1) if l1 else (1, 0), l1, l2
    else:
        u, L, W = (e2[0] / l2, e2[1] / l2) if l2 else (1, 0), l2, l1
    ctr = rect.centroid
    return (ctr.x, ctr.y), u, L, W


def plan_paste(layer: Layer, cfg: dict) -> Plan:
    pc = cfg["paste"]
    plan = Plan(material=pc["material"])
    geoms = list(layer.areas) + [t.line.buffer(t.width / 2) for t in layer.tracks]
    pads = _polys(unary_union(geoms)) if geoms else []

    info = []
    for p in pads:
        ctr, u, L, W = _rect_frame(p)
        vol = p.area * pc["thickness"] * pc["ratio"] * pc["flow"]
        info.append({"poly": p, "ctr": ctr, "u": u, "L": L, "W": W, "vol": vol})

    # 細間距整排焊盤：尺寸相同、中心距 ≤ fine_pitch、排列方向垂直於焊盤長軸
    parent = list(range(len(info)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, a in enumerate(info):
        for j in range(i + 1, len(info)):
            b = info[j]
            dx, dy = b["ctr"][0] - a["ctr"][0], b["ctr"][1] - a["ctr"][1]
            dist = math.hypot(dx, dy)
            if dist == 0 or dist > pc["fine_pitch"] + 1e-6:
                continue
            if abs(a["L"] - b["L"]) > 0.1 * a["L"] or abs(a["W"] - b["W"]) > 0.1 * a["W"]:
                continue
            if abs(dx * a["u"][0] + dy * a["u"][1]) / dist > 0.2:
                continue
            parent[find(i)] = find(j)

    groups: dict[int, list[int]] = {}
    for i in range(len(info)):
        groups.setdefault(find(i), []).append(i)

    for members in groups.values():
        if len(members) >= 2:
            # 沿排列方向，從第一顆焊盤中心拉到最後一顆
            a = info[members[0]]
            dirv = (-a["u"][1], a["u"][0])
            proj = sorted(members, key=lambda k: info[k]["ctr"][0] * dirv[0] + info[k]["ctr"][1] * dirv[1])
            pts = [info[proj[0]]["ctr"], info[proj[-1]]["ctr"]]
            total = sum(info[k]["vol"] for k in members)
            length = math.dist(*pts)
            plan.strokes.append(Stroke(pts, a["W"], total / length, False, "paste_line"))
            continue
        a = info[members[0]]
        nL = max(1, math.ceil(a["L"] / pc["dot_span"] - 1e-9))
        nW = max(1, math.ceil(a["W"] / pc["dot_span"] - 1e-9))
        v = (-a["u"][1], a["u"][0])
        pts = []
        for i in range(nL):
            for j in range(nW):
                s = (i + 0.5) / nL - 0.5
                t = (j + 0.5) / nW - 0.5
                x = a["ctr"][0] + a["u"][0] * s * a["L"] + v[0] * t * a["W"]
                y = a["ctr"][1] + a["u"][1] * s * a["L"] + v[1] * t * a["W"]
                if not a["poly"].contains(Point(x, y)):
                    q = nearest_points(a["poly"].buffer(-0.05), Point(x, y))[0]
                    x, y = q.x, q.y
                pts.append((x, y))
        for x, y in pts:
            plan.dots.append(Dot(x, y, a["vol"] / len(pts)))

    items = order_items(plan.dots + plan.strokes)
    plan.dots = [i for i in items if isinstance(i, Dot)]
    plan.strokes = [i for i in items if isinstance(i, Stroke)]
    plan.order = items
    return plan
