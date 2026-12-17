#!/usr/bin/env python3
"""用 KiCad 的 pcbnew Python API 產生範例板，並用 kicad-cli 匯出 Gerber。

需要安裝 KiCad（7 以上），並用 KiCad 附帶的 Python 執行：
    python3 test-boards/make_boards.py          # Linux：系統 python3 通常就能 import pcbnew

產生：
    test-boards/demo-led/demo-led.kicad_pcb   ATtiny85 SOIC-8 + 0603 + 0805 LED 小板
    test-boards/line-test/line-test.kicad_pcb 線寬梯度、線距梯度、電阻量測焊盤、填充區
以及各自的 gerber/ 資料夾（F.Cu、F.Paste、Edge.Cuts）。

範例板不需要零件庫：焊盤直接用程式建立。
"""
import os
import subprocess
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))


def mm(v):
    return pcbnew.FromMM(v)


def pt(x, y):
    return pcbnew.VECTOR2I(mm(x), mm(y))


class Builder:
    def __init__(self):
        self.board = pcbnew.BOARD()
        self.nets = {}

    def net(self, name):
        if name not in self.nets:
            n = pcbnew.NETINFO_ITEM(self.board, name)
            self.board.Add(n)
            self.nets[name] = n
        return self.nets[name]

    def outline(self, x0, y0, x1, y1):
        corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        for i in range(4):
            seg = pcbnew.PCB_SHAPE(self.board)
            seg.SetShape(pcbnew.SHAPE_T_SEGMENT)
            seg.SetStart(pt(*corners[i]))
            seg.SetEnd(pt(*corners[(i + 1) % 4]))
            seg.SetLayer(pcbnew.Edge_Cuts)
            seg.SetWidth(mm(0.1))
            self.board.Add(seg)

    def footprint(self, ref, x, y, pads):
        """pads: [(編號, 相對x, 相對y, 寬, 高, 形狀, 網路)]；形狀 'rect'、'roundrect'、'circle'。"""
        fp = pcbnew.FOOTPRINT(self.board)
        fp.SetReference(ref)
        fp.SetPosition(pt(x, y))
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
        self.board.Add(fp)
        shapes = {
            "rect": pcbnew.PAD_SHAPE_RECT,
            "roundrect": pcbnew.PAD_SHAPE_ROUNDRECT,
            "circle": pcbnew.PAD_SHAPE_CIRCLE,
        }
        for num, dx, dy, w, h, shape, net in pads:
            p = pcbnew.PAD(fp)
            p.SetNumber(str(num))
            p.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
            p.SetShape(shapes[shape])
            if shape == "roundrect":
                p.SetRoundRectRadiusRatio(0.25)
            p.SetSize(pt(w, h))
            p.SetLayerSet(p.SMDMask())
            fp.Add(p)
            p.SetPos0(pt(dx, dy))
            p.SetPosition(pt(x + dx, y + dy))
            if net:
                p.SetNet(self.net(net))
        return fp

    def track(self, points, width, net=None):
        for a, b in zip(points, points[1:]):
            t = pcbnew.PCB_TRACK(self.board)
            t.SetStart(pt(*a))
            t.SetEnd(pt(*b))
            t.SetWidth(mm(width))
            t.SetLayer(pcbnew.F_Cu)
            if net:
                t.SetNet(self.net(net))
            self.board.Add(t)

    def arc(self, start, mid, end, width, net=None):
        a = pcbnew.PCB_ARC(self.board)
        a.SetStart(pt(*start))
        a.SetMid(pt(*mid))
        a.SetEnd(pt(*end))
        a.SetWidth(mm(width))
        a.SetLayer(pcbnew.F_Cu)
        if net:
            a.SetNet(self.net(net))
        self.board.Add(a)

    def zone(self, x0, y0, x1, y1, net):
        z = pcbnew.ZONE(self.board)
        z.SetLayer(pcbnew.F_Cu)
        z.SetNet(self.net(net))
        z.SetMinThickness(mm(0.25))
        z.SetLocalClearance(mm(0.5))
        poly = z.Outline()
        poly.NewOutline()
        for x, y in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]:
            poly.Append(mm(x), mm(y))
        self.board.Add(z)

    def save(self, name):
        d = os.path.join(HERE, name)
        os.makedirs(d, exist_ok=True)
        path = os.path.join(d, name + ".kicad_pcb")
        self.board.Save(path)
        if self.board.Zones():
            # 直接對新建的 BOARD 填充會當掉，先存檔再重新載入後填充
            board = pcbnew.LoadBoard(path)
            board.BuildConnectivity()
            pcbnew.ZONE_FILLER(board).Fill(board.Zones())
            board.Save(path)
        gdir = os.path.join(d, "gerber")
        os.makedirs(gdir, exist_ok=True)
        subprocess.run(
            ["kicad-cli", "pcb", "export", "gerbers", "--layers", "F.Cu,F.Paste,Edge.Cuts",
             "--no-x2", "--output", gdir + os.sep, path],
            check=True)
        print("寫入", path)


def demo_led():
    """ATtiny85（SOIC-8）閃爍 LED 小板，40 × 25 mm，單面。

    J1：2 個 2×3 mm SMD 焊盤（VCC、GND）
    C1：0603 去耦電容；R1：0603 限流電阻；D1：0805 LED
    線寬：電源 0.8 mm、訊號 0.4 mm；VCC 轉角用一段圓弧測試 Arc 轉換。
    """
    b = Builder()
    b.outline(100, 100, 140, 125)

    # J1 電源輸入
    b.footprint("J1", 104, 112.5, [
        (1, 0, -7.5, 2.0, 3.0, "rect", "VCC"),
        (2, 0, 7.5, 2.0, 3.0, "rect", "GND"),
    ])
    # U1 SOIC-8，水平擺放：1–4 腳在下排（y=+2.7），5–8 腳在上排（y=-2.7）
    soic = []
    for i in range(4):
        x = -1.905 + i * 1.27
        soic.append((i + 1, x, 2.7, 0.6, 1.5, "roundrect", {4: "GND"}.get(i + 1)))
        soic.append((8 - i, x, -2.7, 0.6, 1.5, "roundrect", {8: "VCC", 5: "PB0"}.get(8 - i)))
    # 依 i 排列時，上排 x 由左到右是 8、7、6、5
    b.footprint("U1", 122, 112.5, soic)
    # C1 0603 直立
    b.footprint("C1", 114, 107.6, [
        (1, 0, -0.8, 0.9, 0.95, "roundrect", "VCC"),
        (2, 0, 0.8, 0.9, 0.95, "roundrect", "GND"),
    ])
    # R1 0603 水平
    b.footprint("R1", 128.8, 107, [
        (1, -0.8, 0, 0.95, 0.9, "roundrect", "PB0"),
        (2, 0.8, 0, 0.95, 0.9, "roundrect", "LED"),
    ])
    # D1 0805 直立：1=陰極（下）、2=陽極（上）
    b.footprint("D1", 134, 110, [
        (2, 0, -0.95, 1.0, 1.25, "roundrect", "LED"),
        (1, 0, 0.95, 1.0, 1.25, "roundrect", "GND"),
    ])

    # VCC：J1.1 → 上方匯流 → 圓弧轉角 → U1.8
    b.track([(104, 105), (117.095, 105)], 0.8, "VCC")
    b.arc((117.095, 105), (119.216, 105.879), (120.095, 108), 0.8, "VCC")
    b.track([(120.095, 108), (120.095, 109.8)], 0.4, "VCC")
    b.track([(114, 105), (114, 106.8)], 0.4, "VCC")
    # GND：J1.2 → 下方匯流 → U1.4、C1.2、D1.1
    b.track([(104, 120), (134, 120)], 0.8, "GND")
    b.track([(123.81, 120), (123.81, 115.2)], 0.4, "GND")
    b.track([(114, 108.4), (114, 120)], 0.4, "GND")
    b.track([(134, 110.95), (134, 120)], 0.4, "GND")
    # PB0：U1.5 → R1.1
    b.track([(123.81, 109.8), (123.81, 107), (128.0, 107)], 0.4, "PB0")
    # LED：R1.2 → 45° → D1.2
    b.track([(129.6, 107), (132, 107), (134, 109.05)], 0.4, "LED")
    b.save("demo-led")


def line_test():
    """M3 銀漿測試板，60 × 45 mm。

    上半：線寬梯度 0.2 / 0.3 / 0.4 / 0.5 / 0.8 / 1.2 mm，長 30 mm，兩端 2 × 2 mm 量測焊盤。
    下半：線距梯度，兩條 0.3 mm 平行線，間距 0.2 / 0.3 / 0.4 / 0.5 mm，各接獨立量測焊盤（量絕緣）。
    右下：6 × 6 mm 填充區（測試面積填充與錫膏多點）。
    """
    b = Builder()
    b.outline(100, 100, 160, 145)
    widths = [0.2, 0.3, 0.4, 0.5, 0.8, 1.2]
    for i, w in enumerate(widths):
        y = 104 + i * 3.5
        net = f"W{int(w * 100):03d}"
        b.footprint(f"TPW{i}", 120, y, [
            (1, -17, 0, 2, 2, "rect", net),
            (2, 17, 0, 2, 2, "rect", net),
        ])
        b.track([(104, y), (136, y)], w, net)

    gaps = [0.2, 0.3, 0.4, 0.5]
    for i, g in enumerate(gaps):
        y = 126 + i * 4.5
        dy = (0.3 + g) / 2
        na, nb = f"G{i}A", f"G{i}B"
        # 量測焊盤錯開，避免焊盤本身太近
        b.footprint(f"TPG{i}", 120, y, [
            (1, -17, -1.2, 2, 1.6, "rect", na),
            (2, 17, 1.2, 2, 1.6, "rect", nb),
        ])
        b.track([(103, y - 1.2), (105, y - 1.2), (105, y - dy), (133, y - dy)], 0.3, na)
        b.track([(137, y + 1.2), (135, y + 1.2), (135, y + dy), (107, y + dy)], 0.3, nb)

    # 填充區（對應一個測試焊盤，讓它有連線）
    b.footprint("TPZ", 151, 140, [(1, 0, 0, 2, 2, "rect", "ZONE")])
    b.zone(145, 128, 151, 134, "ZONE")
    b.track([(151, 134), (151, 139)], 0.5, "ZONE")
    b.save("line-test")


if __name__ == "__main__":
    demo_led()
    line_test()
    sys.exit(0)
