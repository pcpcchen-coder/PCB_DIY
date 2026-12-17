# gerber2dispense：KiCad / Gerber → 點膠 G-code

把 KiCad 的電路板轉成兩份給 Sovol SV08（Klipper）跑的 G-code：

| 輸出 | 來源層 | 內容 |
|---|---|---|
| `*-ink.gcode` | 銅箔層（F.Cu） | 用導電銀漿**畫線路**：走線沿中心線畫、寬走線畫多條平行線、焊盤與填充區用同心圈填滿 |
| `*-paste.gcode` | 錫膏層（F.Paste） | 在焊盤上**點錫膏**：依焊盤面積算量，大焊盤分多點，細間距 IC 整排拉一條線 |

另外輸出 SVG 預覽和一份文字報告（用量、時間、DRC 警告）。

為什麼要自己寫、評估過哪些現成工具，見 [docs/v0/software-flow.md](../../docs/v0/software-flow.md)。

---

## 安裝

需要 Python 3.11 以上。

```bash
cd tools/gerber2dispense
python3 -m venv .venv && . .venv/bin/activate      # Windows：.venv\Scripts\activate
pip install -e .
```

`kicad` 子指令需要 KiCad 7 以上的 `kicad-cli`（裝 KiCad 就有）。只用 `ink` / `paste` 子指令時不需要 KiCad。

## 使用

### 一行搞定：直接吃 KiCad 板檔

```bash
gerber2dispense kicad 我的板子.kicad_pcb -o build/ -c profiles/sv08.toml
```

會在 `build/` 產生：

```
build/gerber/                     kicad-cli 匯出的 F.Cu、F.Paste、Edge.Cuts
build/我的板子-ink.gcode           銀漿線路
build/我的板子-ink.svg             預覽
build/我的板子-paste.gcode         錫膏
build/我的板子-paste.svg           預覽
build/我的板子-report.txt          用量、預估時間、警告
```

背面板加 `--side back`（會自動左右鏡像）。加 `--strict` 時，只要有錯誤（例如印出來會短路）就回傳非 0。

### 已經有 Gerber

```bash
gerber2dispense ink   板子-F_Cu.gtl    --outline 板子-Edge_Cuts.gm1 -o ink.gcode   --svg ink.svg
gerber2dispense paste 板子-F_Paste.gtp --outline 板子-Edge_Cuts.gm1 -o paste.gcode --svg paste.svg
```

`--outline` 用來決定座標原點（外框左下角）。沒給的話用銅箔範圍的左下角。

### 範例

[`test-boards/`](../../test-boards/) 有兩塊範例板，產出的 G-code 和預覽已經放在各自的 `dispense/` 資料夾：

- `demo-led`：ATtiny85（SOIC-8）+ 0603 + 0805 LED 小板，40 × 25 mm
- `line-test`：線寬 / 線距梯度測試板（M3 校正用），60 × 45 mm

---

## G-code 約定

與點膠頭設計（`config/klipper/dispenser.cfg`、`config/klipper/macros/dispense.cfg`）一致：

| 項目 | 約定 |
|---|---|
| XY | **相對板子外框左下角**（mm）。開頭的 `DISPENSER_ON` 用 `SET_GCODE_OFFSET` 對到機台上的板子位置，所以 G-code 不含機台絕對座標 |
| Z | **針尖離板面的高度**（mm），Z0 = 針尖剛好碰到板面。板面起伏由 Klipper `bed_mesh` 補償 |
| E | **漿料體積 mm³**，相對座標（M83）。換針筒不用重新產生 G-code，由 `DISPENSER_ON ID=針筒內徑` 換算 |
| 開頭 / 結尾 | `DISPENSER_ON ID=9.6 PA=0` …… `DISPENSER_OFF` |
| 字元 | 只用 ASCII（中文註解在 Klipper 逐塊讀檔時可能被切斷而解碼失敗） |

一筆線的動作：移到起點（Z = `travel_z`）→ 降到 `gap` → 補回上一筆的回抽量 → 停 `start_dwell_ms` → 邊走邊出膠 → 最後 `coast` mm 不出膠 → 回抽 → 停 → 抬起。

一個錫膏點：移到點上 → 降到 `gap` → 出膠 → 停 `dwell_ms` → 回抽 `retract_ratio` → 慢速抬起（拉斷錫膏）→ 補回回抽量。

## 參數

全部參數與說明在 [`gerber2dispense/config.py`](gerber2dispense/config.py)。用 TOML 檔只覆寫要改的項目，範例 [`profiles/sv08.toml`](profiles/sv08.toml)（起始值來自 [docs/v0/materials.md](../../docs/v0/materials.md)）。最常調的：

| 參數 | 預設 | 意思 |
|---|---|---|
| `ink.bead_width` | 0.30 mm | 一筆銀漿的線寬。走線比這細會被畫成這麼寬，並發出警告 |
| `ink.bead_height` | 0.053 mm | 等效膜厚 = 截面積 ÷ 線寬。每 mm 線的用量 = 線寬 × 膜厚 × `flow` |
| `ink.flow` | 1.0 | 出膠倍率，用 line-test 板校正 |
| `ink.max_single_pass_width` | 0.45 mm | 走線寬度 ≤ 這個值畫一筆（出膠量依線寬放大）；更寬就畫多條平行線 |
| `ink.gap` / `ink.speed` | 0.12 mm / 8 mm/s | 針尖高度、畫線速度 |
| `ink.coast` / `ink.retract` | 1.5 mm / 0.005 mm³ | 收筆前滑行距離、回抽量 |
| `paste.thickness` × `paste.ratio` | 0.10 × 0.7 | 錫膏量 = 焊盤面積 × 厚度 × 比例 |
| `paste.dot_span` | 1.3 mm | 一個點最多涵蓋多長的焊盤；更長就分多點 |
| `paste.fine_pitch` | 0.8 mm | 間距 ≤ 這個值的整排焊盤改拉一條線 |
| `machine.syringe_inner_diameter` | 9.6 mm | 只寫進 `DISPENSER_ON ID=`；E 是體積所以不影響 G-code 其他部分 |
| `machine.e_resolution` | 0.0022 mm³ | 點膠頭每微步出膠量；一筆少於 `min_steps` 微步會警告 |

舊式「E = 活塞行程 mm」可以設 `machine.e_unit = "plunger_mm"`。

## 印後 DRC

KiCad 的 DRC 只知道設計線寬，但針頭畫不出比 `bead_width` 細的線。所以 `ink` 會用「實際會畫出來的形狀」再檢查一次：

- **短路（錯誤）**：一塊印出來的銀漿碰到兩塊原本分開的銅。
- **線距（警告）**：印出來的兩塊之間 < `ink.min_spacing`。
- **漏畫（警告）**：某塊銅有超過 15 % 面積沒被覆蓋。
- **線寬（警告）**：設計線寬 < `ink.min_line_width` 或 < `bead_width`。
- **超出範圍（錯誤）**：路徑超出 `machine.work_area`。
- **出膠量太小（警告）**：某一筆或某一點少於 `min_steps` 個微步。

## 演算法摘要

1. **讀 Gerber**（[gerbonara](https://gitlab.com/gerbolyze/gerbonara)）：圓形光圈畫的線 / 圓弧 → 有線寬的中心線；焊盤、填充區、其他光圈 → 用 [shapely](https://shapely.readthedocs.io/) 轉成多邊形（支援 KiCad 的圓角矩形巨集）。
2. **串接走線**：首尾相接、線寬相同的走線串成一條，T 字路口不串，減少起筆次數。
3. **銀漿路徑**：
   - 細走線：一筆中心線，伸進焊盤的部分切掉（留 bead/2 重疊確保接通）。
   - 寬走線：n 條平行線，總截面積 = 線寬 × 膜厚。
   - 焊盤 / 填充區：由外往內同心圈，每圈間距 = bead × (1 − 重疊率)；中間殘留的細縫沿長軸補一筆。
4. **錫膏**：每個焊盤算體積；依最小外接矩形決定點數；同尺寸、間距 ≤ `fine_pitch`、排列方向垂直於焊盤長軸的整排焊盤改成一條線。
5. **排序**：最近鄰，開放路徑可反向、封閉路徑可換起點，減少空跑。

## 測試

```bash
pip install -e '.[test]'
pytest tests
```

- 單元測試：Gerber 讀取、走線串接、各種路徑的用量守恆、焊盤填充覆蓋率、DRC 抓短路與線距、錫膏點數與細間距拉線、G-code 安全規則（只有在點膠高度才出膠、空跑不在板面高度）、座標原點與鏡像、只用 ASCII。
- 有安裝 KiCad 時：從 `.kicad_pcb` 跑完整流程。
- **Klipper 離線模擬**：設定 `KLIPPER_DIR` 後，會用 Klipper 的批次模式（Linux 程序 MCU）實際執行四份範例 G-code，檢查沒有任何錯誤，並解碼 Klipper 送給 MCU 的步進指令，確認**擠出機實際步數 = G-code 的出膠量**。另有一個反向測試：故意把板子放到行程外，模擬必須報錯。

  ```bash
  scripts/klipper-sim.sh        # 下載並編譯 Klipper（Linux MCU），然後跑全部測試
  ```

  模擬用的設定在 [`tests/klipper/sim-sv08.cfg`](tests/klipper/sim-sv08.cfg)：運動學與行程比照 SV08；`DISPENSER_ON/OFF` 用替身巨集，等點膠頭的設定檔合併後改成直接 include。

## 已知限制

- 只處理單面（一次一層）。雙面板要分別轉換正、反面，並靠定位銷對位。
- 不處理鑽孔（v0 不在機上鑽孔）。
- 細縫補筆只處理接近矩形的殘留區；形狀不規則的填充區若有漏畫，會出現在「漏畫」警告。
- 錫膏的細間距判斷只看相鄰焊盤；QFN 的中央散熱焊盤會被當成一般大焊盤分多點。
- 參數都是起始值，要用 `test-boards/line-test` 實際校正。
