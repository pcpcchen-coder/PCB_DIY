"""印刷後的設計規則檢查：用「實際會畫出來的形狀」檢查短路與線距。

KiCad 的 DRC 只知道設計線寬；但針頭畫不出比 bead_width 更細的線，
所以這裡用規劃好的路徑（每筆依畫出的線寬加粗）重新檢查一次。
"""
from __future__ import annotations

from shapely.geometry import LineString, Point
from shapely.ops import nearest_points, unary_union
from shapely.strtree import STRtree

from .geometry import Layer, _polys
from .plan import Plan


def printed_shape(plan: Plan):
    geoms = []
    for s in plan.strokes:
        if len(s.points) >= 2:
            geoms.append(LineString(s.points).buffer(s.width / 2, quad_segs=8))
    for d in plan.dots:
        geoms.append(Point(d.x, d.y).buffer(0.1))
    return unary_union(geoms) if geoms else None


def check_ink(layer: Layer, plan: Plan, cfg: dict) -> None:
    """把錯誤 / 警告寫進 plan.errors / plan.warnings。"""
    ink = cfg["ink"]
    design = _polys(layer.copper())
    printed = printed_shape(plan)
    if printed is None:
        return
    printed_parts = _polys(printed)

    # 1. 短路：一塊印出來的銀漿同時碰到兩塊原本分開的銅
    tree = STRtree(design)
    for part in printed_parts:
        hits = [i for i in tree.query(part) if design[i].intersects(part)]
        if len(hits) > 1:
            p = part.representative_point()
            plan.errors.append(f"短路：印出來的線路把 {len(hits)} 塊原本分開的銅連在一起（約在 {p.x:.2f}, {p.y:.2f}）")

    # 2. 線距：印出來的不同塊之間距離 < min_spacing
    gap = ink["min_spacing"]
    tree2 = STRtree(printed_parts)
    seen = set()
    for i, part in enumerate(printed_parts):
        for j in tree2.query(part.buffer(gap)):
            if j <= i or (i, j) in seen:
                continue
            d = part.distance(printed_parts[j])
            if 0 < d < gap - 1e-6:
                seen.add((i, j))
                a, _ = nearest_points(part, printed_parts[j])
                plan.warnings.append(f"線距 {d:.3f} mm 小於 {gap} mm（約在 {a.x:.2f}, {a.y:.2f}）")

    # 3. 漏畫：設計上的銅有沒有被印到
    for poly in design:
        if poly.area < 1e-4:
            continue
        missing = poly.difference(printed).area / poly.area
        if missing > 0.15:
            p = poly.representative_point()
            plan.warnings.append(f"有 {missing:.0%} 的銅面積沒有被覆蓋（約在 {p.x:.2f}, {p.y:.2f}）")
