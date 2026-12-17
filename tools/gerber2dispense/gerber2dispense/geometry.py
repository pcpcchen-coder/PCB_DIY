"""讀 Gerber，轉成兩類幾何：

- Track：圓形光圈畫出的線段 / 圓弧（KiCad 的走線），保留中心線與線寬。
- 面積（shapely 多邊形）：焊盤（Flash）、填充區（Region）、非圓形光圈畫的線。

座標一律換成 mm，Y 軸向上（Gerber 原本就是 Y 向上；KiCad 匯出時 Y 會是負值，屬正常）。
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from gerbonara import GerberFile
from gerbonara import graphic_objects as go
from gerbonara import graphic_primitives as gp
from gerbonara.apertures import CircleAperture
from gerbonara.utils import MM
from shapely import affinity
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
from shapely.ops import unary_union

ARC_TOL = 0.005  # 圓弧離散化的最大弦誤差（mm）


@dataclass
class Track:
    points: list[tuple[float, float]]
    width: float

    @property
    def line(self) -> LineString:
        return LineString(self.points)


@dataclass
class Layer:
    tracks: list[Track] = field(default_factory=list)
    areas: list[Polygon] = field(default_factory=list)  # 每個焊盤 / 區域各一個（未合併）
    clear: list[Polygon] = field(default_factory=list)  # 負極性（挖空）

    def copper(self):
        """全部銅箔（走線 + 面積）合併後的形狀。"""
        geoms = [t.line.buffer(t.width / 2) for t in self.tracks] + list(self.areas)
        g = unary_union(geoms) if geoms else Polygon()
        if self.clear:
            g = g.difference(unary_union(self.clear))
        return g


def arc_points(x1, y1, x2, y2, cx, cy, clockwise, tol=ARC_TOL):
    r = math.hypot(x1 - cx, y1 - cy)
    a1 = math.atan2(y1 - cy, x1 - cx)
    a2 = math.atan2(y2 - cy, x2 - cx)
    sweep = a2 - a1
    if clockwise:
        if sweep >= 0:
            sweep -= 2 * math.pi
    else:
        if sweep <= 0:
            sweep += 2 * math.pi
    if abs(x1 - x2) < 1e-9 and abs(y1 - y2) < 1e-9:
        sweep = -2 * math.pi if clockwise else 2 * math.pi
    if r < 1e-9:
        return [(x1, y1), (x2, y2)]
    step = 2 * math.acos(max(-1.0, min(1.0, 1 - tol / r))) if r > tol else math.pi / 4
    n = max(2, int(math.ceil(abs(sweep) / max(step, 1e-3))))
    pts = [(cx + r * math.cos(a1 + sweep * i / n), cy + r * math.sin(a1 + sweep * i / n)) for i in range(n + 1)]
    pts[0], pts[-1] = (x1, y1), (x2, y2)
    return pts


def primitive_to_shape(p):
    """gerbonara 圖元 → shapely 多邊形。"""
    if isinstance(p, gp.Circle):
        return Point(p.x, p.y).buffer(p.r, quad_segs=16)
    if isinstance(p, gp.Rectangle):
        r = box(p.x - p.w / 2, p.y - p.h / 2, p.x + p.w / 2, p.y + p.h / 2)
        if p.rotation:
            r = affinity.rotate(r, p.rotation, origin=(p.x, p.y), use_radians=True)
        return r
    if isinstance(p, gp.Line):
        return LineString([(p.x1, p.y1), (p.x2, p.y2)]).buffer(p.width / 2, quad_segs=16)
    if isinstance(p, gp.Arc):
        pts = arc_points(p.x1, p.y1, p.x2, p.y2, p.cx, p.cy, p.clockwise)
        return LineString(pts).buffer(p.width / 2, quad_segs=16)
    if isinstance(p, gp.ArcPoly):
        pts = []
        for a, b, (cw, (cx, cy)) in p.segments:
            if cw is None:
                pts.append(tuple(a))
            else:
                pts.extend(arc_points(a[0], a[1], b[0], b[1], cx, cy, cw)[:-1])
        if len(pts) < 3:
            return Polygon()
        poly = Polygon(pts)
        return poly if poly.is_valid else poly.buffer(0)
    raise TypeError(f"不支援的圖元：{type(p).__name__}")


def object_to_shape(obj):
    dark, clear = [], []
    for p in obj.to_primitives(MM):
        (dark if p.polarity_dark else clear).append(primitive_to_shape(p))
    g = unary_union(dark) if dark else Polygon()
    if clear:
        g = g.difference(unary_union(clear))
    return g


def _polys(g):
    if g.is_empty:
        return []
    if isinstance(g, Polygon):
        return [g]
    if isinstance(g, MultiPolygon):
        return list(g.geoms)
    return [x for x in getattr(g, "geoms", []) if isinstance(x, Polygon)]


def load_layer(path_or_file) -> Layer:
    gf = path_or_file if isinstance(path_or_file, GerberFile) else GerberFile.open(path_or_file)
    layer = Layer()
    for obj in gf.objects:
        is_stroke = isinstance(obj, (go.Line, go.Arc))
        if is_stroke and isinstance(obj.aperture, CircleAperture) and obj.polarity_dark:
            w = MM(obj.aperture.diameter, obj.aperture.unit)
            o = obj.converted(MM)
            if isinstance(o, go.Line):
                pts = [(o.x1, o.y1), (o.x2, o.y2)]
            else:
                a = next(iter(o.to_primitives(MM)))  # 圖元裡的圓心是絕對座標
                pts = arc_points(a.x1, a.y1, a.x2, a.y2, a.cx, a.cy, a.clockwise)
            if math.dist(pts[0], pts[-1]) < 1e-6 and len(pts) == 2:
                # 長度為 0 的線（KiCad 偶爾會輸出）：當作圓點焊盤
                layer.areas.append(Point(pts[0]).buffer(w / 2, quad_segs=16))
            else:
                layer.tracks.append(Track(pts, w))
            continue
        shape = object_to_shape(obj)
        target = layer.areas if getattr(obj, "polarity_dark", True) else layer.clear
        target.extend(_polys(shape))
    return layer


def load_outline(path):
    """外框層 → 板子外框的 bounding box (minx, miny, maxx, maxy)。"""
    gf = GerberFile.open(path)
    xs, ys = [], []
    for obj in gf.objects:
        o = obj.converted(MM)
        for attr in ("x1", "x2", "x"):
            if hasattr(o, attr):
                xs.append(getattr(o, attr))
        for attr in ("y1", "y2", "y"):
            if hasattr(o, attr):
                ys.append(getattr(o, attr))
    if not xs:
        raise ValueError(f"{path} 裡找不到外框")
    return min(xs), min(ys), max(xs), max(ys)


def chain_tracks(tracks: list[Track], tol=1e-3) -> list[Track]:
    """把首尾相接、線寬相同的走線串成連續路徑，減少起筆 / 收筆次數。

    只在「度數為 2」的節點串接（T 字路口不串），避免同一點重複塗兩次。
    """
    def key(p):
        return (round(p[0] / tol), round(p[1] / tol))

    by_width: dict[float, list[Track]] = {}
    for t in tracks:
        by_width.setdefault(round(t.width, 4), []).append(t)

    result = []
    for width, group in by_width.items():
        # 所有線寬一起計算節點度數，T 字路口才不會因線寬不同被誤判
        degree: dict = {}
        for t in tracks:
            for p in (t.points[0], t.points[-1]):
                degree[key(p)] = degree.get(key(p), 0) + 1
        ends: dict = {}
        for i, t in enumerate(group):
            ends.setdefault(key(t.points[0]), []).append(i)
            ends.setdefault(key(t.points[-1]), []).append(i)
        used = [False] * len(group)

        def extend(pts):
            while True:
                k = key(pts[-1])
                if degree.get(k, 0) != 2:
                    return pts
                nxt = [j for j in ends.get(k, []) if not used[j]]
                if not nxt:
                    return pts
                j = nxt[0]
                used[j] = True
                seg = group[j].points
                if key(seg[0]) != k:
                    seg = seg[::-1]
                pts = pts + seg[1:]

        for i, t in enumerate(group):
            if used[i]:
                continue
            used[i] = True
            pts = extend(list(t.points))
            pts = extend(pts[::-1])[::-1]
            result.append(Track(pts, t.width))
    return result
