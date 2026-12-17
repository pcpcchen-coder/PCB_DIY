import math

import pytest
from shapely.geometry import LineString, box

from gerber2dispense.config import load_config
from gerber2dispense.drc import check_ink, printed_shape
from gerber2dispense.geometry import Layer, Track, chain_tracks, load_layer, load_outline
from gerber2dispense.plan import plan_ink, plan_paste


@pytest.fixture
def cfg():
    return load_config()


# ---------------------------------------------------------------- Gerber 讀取

def test_load_kicad_copper(demo):
    cu, _, edge = demo
    layer = load_layer(cu)
    # demo-led：11 條線 + 1 段圓弧；16 個焊盤
    assert len(layer.tracks) == 12
    assert len(layer.areas) == 16
    widths = sorted({round(t.width, 3) for t in layer.tracks})
    assert widths == [0.4, 0.8]
    # 圓弧被離散成多點，兩端點正確
    arc = max(layer.tracks, key=lambda t: len(t.points))
    assert len(arc.points) > 10
    ends = {tuple(round(v, 3) for v in arc.points[0]), tuple(round(v, 3) for v in arc.points[-1])}
    assert ends == {(117.095, -105.0), (120.095, -108.0)}
    # 0603 圓角焊盤面積略小於 0.9 × 0.95
    small = [a for a in layer.areas if 0.7 < a.area < 0.9 * 0.95 + 1e-6]
    assert len(small) >= 4


def test_outline(demo):
    assert load_outline(demo[2]) == pytest.approx((100, -125, 140, -100), abs=0.06)


def test_chain_tracks_stops_at_t_junction():
    a = Track([(0, 0), (5, 0)], 0.3)
    b = Track([(5, 0), (10, 0)], 0.3)
    c = Track([(10, 0), (10, 5)], 0.3)
    d = Track([(10, 0), (15, 0)], 0.3)   # (10,0) 是 T 字路口
    out = chain_tracks([a, b, c, d])
    assert len(out) == 3
    assert any(t.points[0] in [(0, 0), (10, 0)] and t.points[-1] in [(0, 0), (10, 0)] and len(t.points) == 3
               for t in out)


# ---------------------------------------------------------------- 銀漿

def test_single_track_volume(cfg):
    layer = Layer(tracks=[Track([(0, 0), (30, 0)], 0.3)])
    plan = plan_ink(layer, cfg)
    assert len(plan.strokes) == 1
    expected = 30 * 0.3 * cfg["ink"]["bead_height"]
    assert plan.volume == pytest.approx(expected, rel=1e-6)


def test_wide_track_parallel_passes(cfg):
    layer = Layer(tracks=[Track([(0, 0), (20, 0)], 1.2)])
    plan = plan_ink(layer, cfg)
    assert len(plan.strokes) >= 4
    # 總截面積 = 線寬 × 膜厚
    assert plan.volume == pytest.approx(20 * 1.2 * cfg["ink"]["bead_height"], rel=1e-6)
    printed = printed_shape(plan)
    design = LineString([(0, 0), (20, 0)]).buffer(0.6, cap_style="flat")
    assert design.difference(printed).area / design.area < 0.02


def test_pad_fill_coverage(cfg):
    pad = box(0, 0, 2, 2)
    plan = plan_ink(Layer(areas=[pad]), cfg)
    printed = printed_shape(plan)
    assert pad.difference(printed).area / pad.area < 0.05
    # 不會畫出焊盤外太多（最多 bead/2 的圓角誤差）
    assert printed.difference(pad.buffer(0.01)).area < 0.05


def test_track_clipped_at_pad(cfg):
    pad = box(-1, -1, 1, 1)
    layer = Layer(tracks=[Track([(0, 0), (10, 0)], 0.3)], areas=[pad])
    plan = plan_ink(layer, cfg)
    tracks = [s for s in plan.strokes if s.kind == "track"]
    assert len(tracks) == 1
    xs = [p[0] for p in tracks[0].points]
    # 走線從焊盤內縮 bead/2 的邊界開始，與焊盤填充重疊 bead/2
    assert min(xs) == pytest.approx(1 - cfg["ink"]["bead_width"] / 2, abs=1e-6)


def test_drc_spacing_and_short(cfg):
    # 0.2 mm 線、設計間距 0.25 mm：畫成 0.3 mm 後只剩 0.15 mm
    layer = Layer(tracks=[Track([(0, 0), (10, 0)], 0.2), Track([(0, 0.45), (10, 0.45)], 0.2)])
    plan = plan_ink(layer, cfg)
    check_ink(layer, plan, cfg)
    assert not plan.errors
    assert any("線距" in w for w in plan.warnings)

    # 設計間距 0.05 mm：畫出來會連在一起
    layer = Layer(tracks=[Track([(0, 0), (10, 0)], 0.2), Track([(0, 0.25), (10, 0.25)], 0.2)])
    plan = plan_ink(layer, cfg)
    check_ink(layer, plan, cfg)
    assert any("短路" in e for e in plan.errors)


def test_line_test_board(linetest, cfg):
    layer = load_layer(linetest[0])
    plan = plan_ink(layer, cfg)
    check_ink(layer, plan, cfg)
    assert not plan.errors
    text = " ".join(plan.warnings)
    assert "線寬 0.200" in text
    assert "線距 0.200" in text
    # 0.3 mm 以上的間距不應該被警告
    assert "線距 0.300" not in text and "線距 0.400" not in text


def test_demo_board_clean(demo, cfg):
    layer = load_layer(demo[0])
    plan = plan_ink(layer, cfg)
    check_ink(layer, plan, cfg)
    assert not plan.errors
    assert not [w for w in plan.warnings if "線距" in w or "覆蓋" in w]


# ---------------------------------------------------------------- 錫膏

def test_paste_volume_and_dots(cfg):
    pc = cfg["paste"]
    p0603 = box(0, 0, 0.9, 0.95)
    big = box(10, 0, 12, 3)
    plan = plan_paste(Layer(areas=[p0603, big]), cfg)
    assert plan.volume == pytest.approx((p0603.area + big.area) * pc["thickness"] * pc["ratio"], rel=1e-9)
    near_small = [d for d in plan.dots if d.x < 5]
    near_big = [d for d in plan.dots if d.x > 5]
    assert len(near_small) == 1
    assert len(near_big) == 6       # 2 × 3 mm → 2 × 3 點
    for d in near_big:
        assert big.contains(__import__("shapely").geometry.Point(d.x, d.y))


def test_fine_pitch_row_becomes_line(cfg):
    pads = [box(i * 0.5 - 0.125, 0, i * 0.5 + 0.125, 1.2) for i in range(8)]
    plan = plan_paste(Layer(areas=pads), cfg)
    assert not plan.dots
    assert len(plan.strokes) == 1
    s = plan.strokes[0]
    assert s.kind == "paste_line"
    assert s.length == pytest.approx(3.5)
    total = sum(p.area for p in pads) * cfg["paste"]["thickness"] * cfg["paste"]["ratio"]
    assert plan.volume == pytest.approx(total)


def test_soic_is_not_fine_pitch(demo, cfg):
    plan = plan_paste(load_layer(demo[1]), cfg)
    assert not plan.strokes      # 1.27 mm 間距，逐顆點
    assert len(plan.dots) == 34  # J1 6×2、SOIC 2×8、0603/0805 1×6
