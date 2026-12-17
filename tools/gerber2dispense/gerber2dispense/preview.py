"""輸出 SVG 預覽：灰色 = 設計銅箔，藍色 = 銀漿路徑，橘色 = 錫膏，紅色虛線 = 空跑，綠點 = 起筆。"""
from __future__ import annotations

import math
from xml.sax.saxutils import escape

from .geometry import _polys
from .plan import Dot, Plan, Stroke


def _path_d(coords, tf):
    pts = [tf(x, y) for x, y in coords]
    return "M" + " L".join(f"{x:.3f},{y:.3f}" for x, y in pts)


def render_svg(plan: Plan, copper, outline_bbox, title: str, color: str) -> str:
    """copper：shapely 幾何（設計銅箔）；outline_bbox：(minx, miny, maxx, maxy)，Gerber 座標。"""
    minx, miny, maxx, maxy = outline_bbox
    pad = 2.0
    w, h = maxx - minx + 2 * pad, maxy - miny + 2 * pad

    def tf(x, y):  # Gerber Y 向上 → SVG Y 向下
        return x - minx + pad, maxy - y + pad

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.3f} {h + 6:.3f}" '
        f'width="{w * 12:.0f}" height="{(h + 6) * 12:.0f}" font-family="sans-serif">',
        f'<rect x="0" y="0" width="{w:.3f}" height="{h + 6:.3f}" fill="#ffffff"/>',
        f'<rect x="{pad}" y="{pad}" width="{maxx - minx:.3f}" height="{maxy - miny:.3f}" '
        'fill="#f6f1e4" stroke="#999" stroke-width="0.1"/>',
    ]
    for poly in _polys(copper):
        d = _path_d(poly.exterior.coords, tf) + " Z"
        for r in poly.interiors:
            d += " " + _path_d(r.coords, tf) + " Z"
        out.append(f'<path d="{d}" fill="#c9c9c9" fill-rule="evenodd"/>')

    order = plan.order or (plan.strokes + plan.dots)
    prev = None
    travel = []
    for it in order:
        start = (it.x, it.y) if isinstance(it, Dot) else it.points[0]
        if prev is not None:
            travel.append((prev, start))
        prev = (it.x, it.y) if isinstance(it, Dot) else it.points[-1]
    for a, b in travel:
        (x1, y1), (x2, y2) = tf(*a), tf(*b)
        out.append(f'<line x1="{x1:.3f}" y1="{y1:.3f}" x2="{x2:.3f}" y2="{y2:.3f}" '
                   'stroke="#e04040" stroke-width="0.05" stroke-dasharray="0.3,0.2" opacity="0.7"/>')

    for it in order:
        if isinstance(it, Stroke):
            out.append(f'<path d="{_path_d(it.points, tf)}" fill="none" stroke="{color}" '
                       f'stroke-width="{it.width:.3f}" stroke-linecap="round" stroke-linejoin="round" opacity="0.6"/>')
            x, y = tf(*it.points[0])
            out.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="0.08" fill="#1a9a3a"/>')
        else:
            # 半球體積 V = 2/3 π r³ 換算顯示半徑
            r = (3 * it.volume / (2 * math.pi)) ** (1 / 3)
            x, y = tf(it.x, it.y)
            out.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r:.3f}" fill="{color}" opacity="0.75"/>')

    out.append(f'<text x="{pad}" y="{h + 2.5:.3f}" font-size="1.6" fill="#333">{escape(title)}</text>')
    out.append(f'<text x="{pad}" y="{h + 4.7:.3f}" font-size="1.1" fill="#666">'
               '灰：設計銅箔　色線/點：點膠路徑　紅虛線：空跑　綠點：起筆</text>')
    out.append("</svg>")
    return "\n".join(out)
