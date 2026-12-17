"""命令列介面。

    gerber2dispense kicad  板子.kicad_pcb  -o build/        # 一次完成：KiCad → Gerber → 兩份 G-code
    gerber2dispense ink    F_Cu.gtl   --outline Edge_Cuts.gm1 -o ink.gcode
    gerber2dispense paste  F_Paste.gtp --outline Edge_Cuts.gm1 -o paste.gcode
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from .config import load_config
from .drc import check_ink
from .gcode import Transform, write_gcode
from .geometry import load_layer, load_outline
from .plan import plan_ink, plan_paste
from .preview import render_svg


def _origin(s):
    try:
        x, y = (float(v) for v in s.split(","))
    except ValueError:
        raise argparse.ArgumentTypeError("格式：X,Y（例如 100,120）")
    return x, y


def convert(section, gerber, outline, cfg, origin=None, mirror=False, out=None, svg=None, strict=False, log=print):
    """轉換一層。回傳 (plan, stats)；有錯誤且 strict 時丟 SystemExit。"""
    layer = load_layer(gerber)
    copper = layer.copper()
    if outline:
        bbox = load_outline(outline)
    else:
        bbox = copper.bounds
        log("（沒有外框檔，用銅箔範圍當參考點）")
    tf = Transform(ref=(bbox[0], bbox[1]), origin=origin or tuple(cfg["machine"]["origin"]),
                   mirror_x=mirror, width=bbox[2] - bbox[0])

    if section == "ink":
        plan = plan_ink(layer, cfg)
        check_ink(layer, plan, cfg)
    else:
        plan = plan_paste(layer, cfg)

    text, st = write_gcode(plan, cfg, section, tf, source=Path(gerber).name)

    wa = cfg["machine"]["work_area"]
    if st.bbox[0] < wa[0] or st.bbox[1] < wa[1] or st.bbox[2] > wa[2] or st.bbox[3] > wa[3]:
        plan.errors.append(
            f"路徑超出可用範圍 {wa}：X{st.bbox[0]:.1f}–{st.bbox[2]:.1f} Y{st.bbox[1]:.1f}–{st.bbox[3]:.1f}")
    res = cfg["machine"]["e_resolution"]
    if st.min_vol < res * cfg["machine"]["min_steps"]:
        plan.warnings.append(
            f"最小的一筆 / 一點只有 {st.min_vol:.4f} mm³，約 {st.min_vol / res:.1f} 個微步"
            f"（點膠頭每微步 {res} mm³），出膠量會不準；可換內徑較小的針筒")

    name = "銀漿線路" if section == "ink" else "錫膏"
    log(f"[{name}] {Path(gerber).name}")
    log(f"  線段 {st.strokes} 筆、點 {st.dots} 個；出膠長度 {st.dispense_length:.1f} mm；"
        f"用量 {st.volume:.3f} mm³；預估 {st.time_s / 60:.1f} 分鐘")
    for w in dict.fromkeys(plan.warnings):
        log(f"  警告：{w}")
    for e in dict.fromkeys(plan.errors):
        log(f"  錯誤：{e}")

    if out:
        Path(out).write_text(text, encoding="utf-8")
        log(f"  → {Path(out).name}")
    if svg:
        title = f"{name}：{Path(gerber).name}"
        Path(svg).write_text(render_svg(plan, copper, bbox, title,
                                        "#2060d0" if section == "ink" else "#e08a00"), encoding="utf-8")
        log(f"  → {Path(svg).name}")
    if strict and plan.errors:
        raise SystemExit(2)
    return plan, st, text


def export_kicad(board: Path, outdir: Path, side: str):
    kc = shutil.which("kicad-cli")
    if not kc:
        raise SystemExit("找不到 kicad-cli，請安裝 KiCad 7 以上，或自行匯出 Gerber 後改用 ink / paste 指令")
    cu, paste = ("F.Cu", "F.Paste") if side == "front" else ("B.Cu", "B.Paste")
    gdir = outdir / "gerber"
    gdir.mkdir(parents=True, exist_ok=True)
    subprocess.run([kc, "pcb", "export", "gerbers", "--layers", f"{cu},{paste},Edge.Cuts",
                    "--no-x2", "--output", str(gdir) + "/", str(board)],
                   check=True, stdout=subprocess.DEVNULL)

    def find(tag):
        hits = sorted(gdir.glob(f"*-{tag.replace('.', '_')}.*"))
        if not hits:
            raise SystemExit(f"kicad-cli 沒有產生 {tag}")
        return hits[0]
    return find(cu), find(paste), find("Edge.Cuts")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="gerber2dispense", description="KiCad / Gerber → 點膠 G-code（Klipper）")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p):
        p.add_argument("-c", "--config", help="TOML 設定檔（預設值見 profiles/sv08.toml）")
        p.add_argument("--origin", type=_origin,
                       help="板子外框左下角在輸出座標的 X,Y（mm），預設 0,0；改用機台絕對座標時才需要")
        p.add_argument("--strict", action="store_true", help="有錯誤（短路、超出範圍）時回傳非 0")

    for name, helptext in (("ink", "銅箔層 → 銀漿線路 G-code"), ("paste", "錫膏層 → 錫膏點膠 G-code")):
        p = sub.add_parser(name, help=helptext)
        p.add_argument("gerber")
        p.add_argument("--outline", help="外框層 Gerber（Edge.Cuts），用來決定參考點")
        p.add_argument("--mirror", action="store_true", help="背面層：左右鏡像")
        p.add_argument("-o", "--output", required=True)
        p.add_argument("--svg", help="輸出 SVG 預覽")
        common(p)

    p = sub.add_parser("kicad", help="KiCad 板檔 → 匯出 Gerber → 銀漿 + 錫膏兩份 G-code")
    p.add_argument("board", type=Path)
    p.add_argument("-o", "--outdir", type=Path, required=True)
    p.add_argument("--side", choices=["front", "back"], default="front")
    common(p)

    a = ap.parse_args(argv)
    cfg = load_config(a.config)

    if a.cmd in ("ink", "paste"):
        out = Path(a.output)
        svg = a.svg
        convert(a.cmd, a.gerber, a.outline, cfg, a.origin, a.mirror, out, svg, a.strict)
        return 0

    a.outdir.mkdir(parents=True, exist_ok=True)
    cu, paste, edge = export_kicad(a.board, a.outdir, a.side)
    mirror = a.side == "back"
    stem = a.board.stem
    report = []

    def log(s):
        print(s)
        report.append(s)

    errs = 0
    for section, g in (("ink", cu), ("paste", paste)):
        plan, _, _ = convert(section, g, edge, cfg, a.origin, mirror,
                             a.outdir / f"{stem}-{section}.gcode", a.outdir / f"{stem}-{section}.svg",
                             strict=False, log=log)
        errs += len(plan.errors)
    (a.outdir / f"{stem}-report.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
    if a.strict and errs:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
