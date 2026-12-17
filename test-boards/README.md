# 測試板

兩塊範例板都由 [`make_boards.py`](make_boards.py) 用 KiCad 的 Python API 產生（不需要零件庫），
可以直接用 KiCad 7 以上開啟 `.kicad_pcb`。

| 板子 | 大小 | 用途 |
|---|---|---|
| [`demo-led/`](demo-led/) | 40 × 25 mm | ATtiny85（SOIC-8）閃爍 LED：J1 電源焊盤、C1 0603、R1 0603、D1 0805。電源線 0.8 mm、訊號 0.4 mm，有一段圓弧轉角。M4 整合驗收前的練習板 |
| [`line-test/`](line-test/) | 60 × 45 mm | M3 銀漿校正：線寬 0.2–1.2 mm 各一條（兩端 2 × 2 mm 量測焊盤，量電阻）、線距 0.2–0.5 mm 的平行線對（量絕緣）、6 × 6 mm 填充區 |

每塊板子的資料夾：

```
板子.kicad_pcb / .kicad_pro   KiCad 檔
gerber/                       kicad-cli 匯出的 F.Cu、F.Paste、Edge.Cuts
dispense/                     gerber2dispense 的產出：ink / paste G-code、SVG 預覽、report.txt
```

`line-test` 的 0.2 mm 線寬與 0.2 mm 線距是**故意**低於設計規則的，報告裡的警告是預期結果。

重新產生：

```bash
python3 test-boards/make_boards.py          # 需要 KiCad（import pcbnew）
for b in demo-led line-test; do
  gerber2dispense kicad test-boards/$b/$b.kicad_pcb -o test-boards/$b/dispense -c tools/gerber2dispense/profiles/sv08.toml
done
```
