# 軟體流程：從 KiCad 設計到點膠 G-code

> 狀態：v0 可用（2026-12-17）。程式在 [tools/gerber2dispense/](../../tools/gerber2dispense/)，範例板在 [test-boards/](../../test-boards/)。
> 對應：[design.md](design.md) §4 製作流程、§7 軟體；參數來源 [materials.md](materials.md)；點膠頭與巨集見 `config/klipper/dispenser.cfg`。

---

## 1. 結論

- **沒有現成的開源工具能把 KiCad 走線轉成「導電銀漿畫線」的路徑。** 現有工具幾乎都是做「隔離銑削」（沿著銅箔外圍銑掉銅），跟我們「沿走線中心畫出銅」的方向剛好相反。錫膏點膠有一些舊工具，但都已停止維護或綁在 GUI 裡。
- 所以 **自己寫一支轉換程式 `gerber2dispense`**，但不從零開始：Gerber 解析用成熟的開源函式庫 **gerbonara**，幾何運算用 **shapely**，KiCad 匯出用 KiCad 內建的 **kicad-cli**。
- 已完成並測試：一行指令從 `.kicad_pcb` 產生**銀漿線路**與**錫膏**兩份 G-code，含預覽、用量、印後 DRC；並用 **Klipper 批次模式實際執行**這些 G-code，確認點膠馬達的實際步數等於設計用量。

## 2. 現有開源工具評估

| 工具 | 做什麼 | 能不能用在我們的機台 | 結論 |
|---|---|---|---|
| [FlatCAM](http://flatcam.org/)（含 FlatCAM Beta 分支） | 圖形介面 CAM：Gerber → 隔離銑削、鑽孔；Beta 版另有[錫膏點膠工具](https://bitbucket.org/jpcgt/flatcam/wiki/solder_paste_dispensing) | 隔離銑削不適用銀漿；錫膏工具可產生點膠 G-code，但要在 GUI 裡手動操作，難以自動化，也沒有銀漿線路功能 | 不採用；錫膏演算法可參考 |
| [pcb2gcode](https://github.com/pcb2gcode/pcb2gcode) | 命令列：Gerber → 隔離銑削、鑽孔、外框 | 只做銑削 | 不適用 |
| [gbr2ngc](https://github.com/abetusk/gbr2ngc) | Gerber → 隔離銑削 G-code | 只做銑削 | 不適用 |
| [rpt2paste / rpt2pnp](https://github.com/hzeller/rpt2pnp) | 讀 KiCad 舊版的零件報告 → 錫膏點膠 + 取放 G-code | 只有錫膏、依賴舊版 KiCad 的 .rpt 格式，已多年未更新 | 不採用；想法可參考 |
| [OpenPnP](https://openpnp.org/) | 取放機軟體 | 是 v1 自動取放的候選，但不負責畫線路 | v1 再評估 |
| Voltera V-One 軟體 | 商用：Gerber → 導電墨水線路 + 錫膏 | 封閉、只支援自家機器；證明「Gerber → 墨水線路」這條路可行 | 只當參考 |
| [gerbonara](https://gitlab.com/gerbolyze/gerbonara)（Python 函式庫，v1.6） | 完整讀寫 Gerber / Excellon，包含光圈巨集（KiCad 的圓角焊盤） | 解析這一步可以直接用 | ✅ **採用** |
| [pygerber](https://pypi.org/project/pygerber/) | Gerber 解析與繪圖 | 也可用，但我們需要把每個物件轉成幾何圖元，gerbonara 的介面比較直接 | 備案 |
| [shapely](https://shapely.readthedocs.io/) | 2D 幾何運算（內縮、聯集、距離） | 路徑規劃與 DRC 需要 | ✅ **採用** |
| `kicad-cli`（KiCad 7 起內建） | 命令列匯出 Gerber | 讓使用者不用手動匯出 | ✅ **採用** |

**為什麼讀 Gerber、不直接讀 `.kicad_pcb`？** Gerber 是所有 PCB 軟體共通的輸出，之後換 EasyEDA 或拿別人的 Gerber 也能用；而且 KiCad 的走線在 Gerber 裡仍保留「中心線 + 線寬」，不會失去資訊。`kicad` 子指令只是幫你呼叫 `kicad-cli` 匯出。

## 3. 整體流程

```mermaid
flowchart LR
    K[KiCad 設計<br/>單面、線寬 ≥ 0.3 mm] -->|kicad-cli| G[Gerber<br/>F.Cu / F.Paste / Edge.Cuts]
    G --> GD[gerber2dispense]
    GD --> INK[板子-ink.gcode<br/>銀漿線路]
    GD --> PASTE[板子-paste.gcode<br/>錫膏]
    GD --> RPT[預覽 SVG + 報告<br/>用量、時間、印後 DRC]
    INK --> M[SV08 + Klipper<br/>Mainsail 上傳執行]
    PASTE --> M
```

一行指令：

```bash
gerber2dispense kicad 板子.kicad_pcb -o build/ -c tools/gerber2dispense/profiles/sv08.toml
```

## 4. KiCad 設計規則（銀漿板）

| 項目 | 規則 | 原因 |
|---|---|---|
| 層數 | **只用 F.Cu**（單面）。需要跨線時用 0 Ω 電阻或跳線 | v0 不做雙面導通 |
| 線寬 | **≥ 0.3 mm**，電源 ≥ 0.8 mm | 25G 針頭畫不出更細的線；銀漿電阻比銅高很多 |
| 線距 | **≥ 0.3 mm**，建議 0.4 mm | 畫出來的線會比設計稍寬 |
| 鋪銅 | 盡量不要大面積鋪銅 | 銀漿很貴；填充區會用同心圈畫滿 |
| 過孔 / 通孔 | 不要用 | v0 不在機上鑽孔 |
| 外框 | Edge.Cuts 畫一個矩形 | **外框左下角 = G-code 的原點**，校正針尖時要對準這一點 |
| 錫膏層 | 用 KiCad 預設（SMD 焊盤自動有 F.Paste） | 錫膏量依這一層的面積計算 |

KiCad 的 DRC 可以照上表設定；`gerber2dispense` 還會依「實際畫出來的線寬」再檢查一次（短路、線距、漏畫）。

## 5. 上機步驟（v0）

點膠頭的巨集由 `config/klipper/macros/dispense.cfg` 提供，詳細操作以該檔與點膠頭 README 為準。

1. 在電腦上執行 `gerber2dispense kicad …`，看 `report.txt` 的警告和 SVG 預覽，沒問題就把兩份 `.gcode` 上傳到 Mainsail。
2. 空白 FR-4 擦乾淨，固定在加熱床上。
3. `G28` → `BED_MESH_CALIBRATE`（範圍涵蓋板子即可）。
4. 裝**銀漿**針筒 → 針尖校正：`NEEDLE_CALIBRATE X=… Y=…` → 點動讓針尖對準**板子外框左下角**、夾住 0.10 mm 塞尺 → `NEEDLE_SAVE`。
5. 執行 `板子-ink.gcode`（開頭的 `DISPENSER_ON` 會套用校正值；沒校正或沒載入床網會自動中止）。
6. `DISPENSER_PARK` → `CURE_INK TEMP=… TIME=…`（依銀漿規格）→ 冷卻 → 三用電表量電阻、查短路。
7. 換**錫膏**針筒 → 重做第 4 步的針尖校正 → 執行 `板子-paste.gcode`。
8. 真空吸筆擺件 → `DISPENSER_PARK` → `REFLOW_SNBI`。

## 6. 驗證方式

| 層級 | 做法 | 結果（2026-12-17） |
|---|---|---|
| 單元測試 | 用量守恆、填充覆蓋率、DRC、錫膏點數、細間距拉線、座標轉換、G-code 安全規則（只有在點膠高度才出膠） | 全部通過 |
| KiCad 端到端 | 用 KiCad 7 的 Python API 產生兩塊範例板，`kicad-cli` 匯出 Gerber，再轉成 G-code | 通過；產出放在 `test-boards/*/dispense/` |
| **Klipper 離線模擬** | Klipper 批次模式（Linux 程序 MCU），SV08 的運動學與行程 + 點膠頭的 `dispenser.cfg` 與巨集，實際執行四份範例 G-code；解碼送給 MCU 的步進指令 | 沒有任何錯誤；**點膠馬達淨步數 = G-code 出膠量**（例：demo-led 銀漿 3.955 mm³ → 1812 步 = 3.956 mm³）；故意放到行程外時會被 Klipper 擋下 |

範例板的用量與時間（預設參數）：

| 板子 | 銀漿 | 錫膏 |
|---|---|---|
| demo-led（40 × 25 mm） | 266 mm 線、約 4.0 mm³、約 1 分鐘 | 34 點、約 1.7 mm³、約 0.6 分鐘 |
| line-test（60 × 45 mm） | 1,095 mm 線、約 15.7 mm³、約 3.3 分鐘 | 84 點、約 5.4 mm³、約 1.8 分鐘 |

以 2 mL 銀漿計，demo-led 這種小板一支大約可以畫數百片（實際還要扣掉針筒殘留、試線與排氣泡）。

## 7. 發現的問題與後續

1. **短走線出膠量太少**：點膠頭每微步約 0.0022 mm³（3 cc 針筒），焊盤之間很短的一小段線（例如 0.4 mm 長）只有約 3 步，出膠量不準。報告會列出這種情況。需要時可改用較小的針筒（1 cc），或在 KiCad 把短線拉長。
2. **線寬校正**：`bead_width`、`bead_height`、`flow` 都是起始值，M3 要用 `test-boards/line-test` 實際畫線、量線寬和電阻後回填 `profiles/sv08.toml`。
3. **QFN 散熱焊盤**：目前當成一般大焊盤分多點，錫膏量可能太多，之後可加「散熱焊盤減量」參數。
4. **雙面板**：`--side back` 已支援鏡像，但對位流程（定位銷）還沒寫。
