# 錫膏與導電銀漿：選購建議與製程參數

> 狀態：草案 v0.1（2026-12-17）
> 對應：[design.md](design.md) §5.3 點膠頭、§5.5 加熱床、§6 材料；巨集在 [`config/klipper/macros/process.cfg`](../../config/klipper/macros/process.cfg)
> 價格是 2026-12 查到的參考值（新台幣，或標示美金），下單前請再確認。標「未驗證」的項目是我查不到規格書、只依類別推估的。

---

## 0. 一頁結論

| 項目 | 建議 | 理由 |
|---|---|---|
| **低溫錫膏（主力）** | 維修佬 MECHANIC 138 °C 無鉛低溫錫膏，針筒 40 g（Sn42Bi58、4 號粉），約 NT$350 | 台灣現貨、針筒裝可直接上點膠頭、4 號粉適合 0603 |
| 錫膏（對照組） | Chip Quik **TS391LT**（Sn42/Bi57.6/Ag0.4，T4，5 cc 針筒），Digi-Key 台灣可訂 | 有完整規格書：點膠黏度、回流曲線，常溫可存放。用來校正自己的曲線 |
| **銀漿（首選）** | Voltera **Conductor 4**（2 mL，US$99.99，官網有貨）；Conductor 3 為同級備案（官網缺貨） | Voltera 是目前唯一查得到「點膠用 + 低溫固化 + 明確可用 SnBi 焊接」完整數據的品牌；C4 是 2026-08 推出的新版，主打可焊性比 C3 好 |
| 銀漿（便宜備案） | 台灣愛迪克 ITK 低溫銀漿（GA / PAX / KA 系列，120–150 °C 固化），或淘寶「可焊錫低溫銀漿」 | 便宜很多，但大多**不保證可上錫**，一定要先做 §3.4 的測試 |
| 銀漿不能上錫時 | 元件改用**導電銀膠（ECA）**黏著，跳過錫膏 | 見 §3.5 |

**買樣品的建議組合（M2–M3 前）**：維修佬錫膏 ×1、TS391LT ×1、Voltera Conductor 4 ×2（雙入 9 折）、ITK 或淘寶低溫銀漿 1–2 種小包裝、點膠針頭組（22G / 23G / 25G / 27G 平口不鏽鋼）。合計約 NT$5,000–7,000，跟 design.md §8 的起步耗材預算一致。

---

## 1. 低溫錫膏（Sn42Bi58 / Sn42Bi57.6Ag0.4）

### 1.1 為什麼一定要低溫錫

- 銀漿是「銀粉 + 高分子樹脂」，固化溫度只有 130–200 °C。一般 SAC305 錫膏回流要 240–250 °C，會把樹脂燒壞、讓銀被錫溶掉（俗稱「吃銀」）。
- Sn42Bi58 熔點 138 °C，峰值 165–175 °C 就能焊好，在銀漿可以承受的範圍內。
- 代價：鉍讓焊點**比較脆**，怕摔、怕反覆彎折。原型板沒問題；需要耐震的產品之後改用板廠板 + 一般錫膏（方案 F）。

### 1.2 候選產品

| 產品 | 合金 / 粉徑 | 包裝 | 價格 | 管道 | 備註 |
|---|---|---|---|---|---|
| **維修佬 MECHANIC 低溫無鉛錫膏** | Sn42Bi58，4 號粉 | 40 g 針筒（附推桿與針頭） | NT$350 | [cpu.com.tw](https://shop.cpu.com.tw/product/67953/info/)、[蝦皮](https://shopee.tw/%E5%90%AB%E7%A8%85-%E7%B6%AD%E4%BF%AE%E4%BD%AC%E7%84%A1%E9%89%9B%E4%BD%8E%E6%BA%AB%E9%87%9D%E7%AD%92%E9%8C%AB%E8%86%8F-%E4%BD%8E%E6%BA%AB%E7%84%A1%E9%89%9B%E9%8C%AB%E6%BC%BF-%E7%84%A1%E9%89%9B%E7%92%B0%E4%BF%9D%E4%BD%8E%E6%BA%AB%E9%8C%AB%E8%86%8F-%E4%BD%8E%E6%BA%AB%E7%84%8A%E9%8C%AB%E8%86%8F-138%C2%B0C%E7%84%8A%E9%8C%AB%E6%BC%BF-CPU%E7%84%8A%E9%8C%AB%E6%B3%A5-%E7%94%A8%E6%96%BC%E6%89%8B%E6%A9%9F%E7%B6%AD%E4%BF%AE%E7%AD%89-i.5047161.507533144) | 要冷藏 5–10 °C。沒有公開黏度與回流曲線 |
| **Chip Quik TS391LT** | Sn42/Bi57.6/Ag0.4，T4（20–38 µm），金屬含量 87 % | 5 cc / 15 g 針筒（TS391LT10 為 10 cc） | 約 US$20–30（請查） | [Digi-Key 台灣](https://www.digikey.tw/)搜尋 TS391LT | 點膠黏度 115–160 kcps；常溫 20–25 °C 可存放 12 個月，不可冷凍（[規格書](https://datasheet.chipsmall.com/TS391LT/525968.pdf)） |
| 勝特力 100Y SN42BI58 | Sn42Bi58 | 200 g / 500 g（罐裝） | 請查 | [100Y](https://www.100y.com.tw/product/110497) | 量大、適合之後用鋼網；點膠要自己分裝到針筒 |
| EZmakeit 低溫 138 °C 錫膏 | Sn42Bi58（未驗證粉徑） | 50 g | 請查 | [PChome 24h](https://24h.pchome.com.tw/prod/DQBBAP-A900HQFQ7) | 備選 |
| 淘寶「Sn42Bi58 针筒锡膏 T4/T5」 | 依賣家 | 10–100 g 針筒 | 便宜 | 淘寶 | 第二順位。要求賣家提供粉徑（T4 或 T5）與製造日期 |

**選購規則**

1. **一定要針筒裝**，粉徑 **T4（20–38 µm）或 T5（15–25 µm）**。T3 粉太粗，會塞 25G 針頭。
2. 標示「點膠用（dispensing）」的比「印刷用（printing）」稀，比較好推。
3. 選**免洗（No-Clean）**助焊劑，焊完不用清洗。
4. 看製造日期：冷藏型錫膏通常 6 個月內用完。
5. 「低溫銀焊膏 316-220」這類**不是錫膏**，是補修用的銀焊料，不要買錯。

### 1.3 點膠參數（起始值，用 M2 測試板微調）

| 參數 | 0603 / SOT-23 | SOIC（1.27 mm 間距） | 0.65 mm 間距 IC |
|---|---|---|---|
| 針頭 | 22G（內徑 0.41 mm） | 22G 或 23G（0.33 mm） | 25G（0.26 mm），T5 粉 |
| 每焊盤錫膏量 | 約 0.05–0.07 mm³ | 約 0.08–0.12 mm³ | 拉一條細線跨過整排焊盤，靠助焊劑自己分開 |
| 針尖離板高度 | 約 0.5 × 針頭內徑（0.15–0.2 mm） | 同左 | 0.1–0.15 mm |
| 出膠後停留 | 50–100 ms，再抬起 | 同左 | — |
| 回抽 | 推出量的 10–30 %，防拉絲 | 同左 | 同左 |

- **針頭內徑要大於最大粉粒的 7 倍**，否則容易堵。T4 最大 38 µm → 內徑 ≥ 0.27 mm，所以 T4 用 22–23G 最穩，25G 要換 T5。
- 錫膏量估算：焊盤面積 × 0.1 mm（相當於 0.1 mm 鋼網）× 0.7。之後由 `gerber2dispense` 依錫膏層自動計算。
- 錫膏量寧少勿多：太多會錫橋，少了只是焊點小。

### 1.4 保存與使用

| 項目 | 規則 |
|---|---|
| 保存 | 冷藏型：冰箱 2–10 °C，**針頭朝下**直立放（避免氣泡跑到出口）。TS391LT：常溫 20–25 °C 即可，不能冷凍 |
| 回溫 | 從冰箱拿出來**放 2–4 小時**到室溫再開封，否則會吸水、回流時噴錫珠 |
| 攪拌 | 針筒裝不必攪；如果出膠時乾時稀，可用手搓針筒幾分鐘 |
| 開封後 | 用完蓋好針頭蓋，1–2 個月內用完；變乾、變硬就丟 |
| 點好的板子 | 點錫膏到回流不要超過 4 小時 |

---

## 2. 回流曲線：Sn42Bi58

Chip Quik TS391LT 規格書的建議曲線（時間是從開始加熱算起）：

| 階段 | 規格書 | 我們的巨集 `REFLOW_SNBI`（加熱床溫度） |
|---|---|---|
| 預熱 | 室溫 → 90 °C，約 90 s | 1.5 °C/s → 90 °C |
| 恆溫 | 90 → 130 °C，約 90 s | 0.6 °C/s → 130 °C，再持溫 30 s（共約 95 s） |
| 回流 | 峰值 **165 °C**，高於 138 °C 約 45–60 s | 1.2 °C/s → 峰值（預設 **170 °C**）持溫 5 s |
| 冷卻 | 自然冷卻 | 風扇全開，降到 60 °C 以下才結束 |

為什麼巨集峰值設 170 °C 而不是 165 °C：巨集量的是**加熱床**溫度，板面通常會比床低 3–8 °C。先用 170 °C，裝好板面熱電偶（`pcb_bed.cfg` 裡選配的 `board_surface`）實測後，再用 `REFLOW_SNBI PEAK=…` 調整，讓**板面**峰值落在 160–170 °C。

**要守的界線**

- 板面峰值 **≤ 175 °C**，高於 138 °C 的時間（TAL）**≤ 90 s**。超過的話，銀漿線路容易被錫溶掉或樹脂變色。
- 6 mm 鋁板降溫慢，TAL 很容易超過。巨集結束時會回報「高於 138 °C 共幾秒」，超過 90 s 就把 PEAK 調低，或加強冷卻風扇。
- 同一塊銀漿板盡量**只回流一次**；重工用烙鐵（180 °C）補焊。

---

## 3. 導電銀漿

### 3.1 我們需要的規格

| 項目 | 需求 | 原因 |
|---|---|---|
| 固化溫度 | ≤ 200 °C（最好 ≤ 170 °C） | FR-4 與加熱床都能承受，且不會先把板子烤黃 |
| 可焊性 | **可以用 SnBi 低溫錫焊接** | 否則只能改用導電銀膠黏元件 |
| 點膠 | 可以從 25–27G 針頭（內徑 0.15–0.26 mm）穩定擠出 | 0.3 mm 線寬的前提 |
| 片電阻 | ≤ 10 mΩ/□（約 15 µm 厚時） | 0.3 mm 線每公分 < 0.5 Ω |
| 附著力 | 膠帶測試 4B 以上 | 焊元件、重工不會剝落 |

### 3.2 候選產品

| 產品 | 固化 | 片電阻 / 電阻率 | 可焊性 | 針頭 | 價格 / 管道 |
|---|---|---|---|---|---|
| **Voltera Conductor 3** | 90 °C 5 min 乾燥 → **170 °C 15 min**，正面朝上 | 2.4 mΩ/□（15 µm）；4.35×10⁻⁶ Ω·cm（約銅的 40 %） | ✅ SnBiAg 錫、SMD291 助焊劑、180 °C 烙鐵；V-One 有 SnBi 回流預設 | 建議內徑 150–250 µm（27–25G） | 2 mL 約 US$100（官網常缺貨，要等補貨或找代理商）；[規格書](https://files.gitbook.com/v0/b/gitbook-x-prod.appspot.com/o/spaces%2FKMS1I2mCuOJeZyXjzOqV%2Fuploads%2F3lSQDtipbeT5ch4LjUSU%2FConductor%203%20Technical%20Data%20Sheet.pdf?alt=media&token=82077e7b-cb96-4080-a26a-660e25ecb76a)、[說明](https://docs.voltera.io/v-one/getting-started/introducing-conductor-3) |
| **Voltera Conductor 4**（2026-08 新款） | 100 °C 10 min 乾燥 → **170 °C 10 min**（V-One 上為 175 °C 10 min） | 2.4 mΩ/□（15 µm）；80 nm 奈米銀、含銀 80 % | ✅ 同 C3，官方稱焊點更可靠、冷焊更少 | 150–250 µm（27–25G）；印後線寬擴散 < 20 % | 2 mL US$99.99（2026-12-16 有貨），多入有折扣；[規格書](https://files.gitbook.com/v0/b/gitbook-x-prod.appspot.com/o/spaces%2FKMS1I2mCuOJeZyXjzOqV%2Fuploads%2FDEI6ESAL4slqt244No0S%2FConductor%204%20TDS.pdf?alt=media&token=83856a2d-e37a-4123-91f4-1b9e6b33dcc0)、[商店](https://store.voltera.io/collections/vendors/products/conductor-4-silver-nanoparticle-ink) |
| Voltera Conductor 2（舊款） | 190–210 °C 30 min | 2.05 mΩ/□（50 µm） | ✅ 但要先用拋光墊磨 20 s | 150–225 µm | 已被 Conductor 3 取代，有庫存也可用 |
| **愛迪克 ITK 低溫銀漿**（台灣台南） | 120–150 °C，30 min（例：GA-701B 130 °C/30 min、KAX-810 150 °C/30 min） | 13–40 mΩ/□/mil（約為 Voltera 的 5–15 倍） | ❓ 規格表沒寫，多數是薄膜開關用，**預設當作不能上錫** | 網印用，黏度可能太高，要問點膠版本 | 要寄信詢價、問最小量：[產品頁](https://www.itk.com.tw/products/39/1) |
| 淘寶「可焊锡 低温银浆 / 可焊接导电银浆」 | 通常 120–180 °C | 依賣家 | 標示可焊，但**未驗證** | 依賣家 | 每支幾十到幾百人民幣。要求賣家給規格書：固化條件、片電阻、可焊性、黏度 |

**怎麼看懂片電阻**：0.3 mm 寬、1 cm 長的線是 33 個方塊（10 mm ÷ 0.3 mm）。

- Voltera C3 / C4：33 × 2.4 mΩ ≈ **0.08 Ω/cm**，一般訊號、3.3 V 數位電路都沒問題。
- 30 mΩ/□ 的一般低溫銀漿：≈ **1 Ω/cm**。訊號線還行，但 USB 5 V、LED 這種幾百 mA 的電源線要加寬到 1–2 mm。

### 3.3 點膠與固化參數（起始值）

| 參數 | 起始值 | 說明 |
|---|---|---|
| 針頭 | 25G（內徑 0.26 mm），細線用 27G（0.21 mm） | 線寬約等於針頭內徑到 1.2 倍 |
| 針尖離板高度 | 0.10–0.15 mm（約 0.5 × 內徑） | 太高會斷線，太低會刮板、線變寬 |
| 走線速度 | 5–10 mm/s | 先慢後快 |
| 濕膜高度 | 50–100 µm，固化後約 15 µm | — |
| 起筆 | 先推出少量再開始移動（Klipper pressure advance） | 避免線頭斷 |
| 收筆 | 停止前 1–2 mm 先回抽 | 避免線尾堆積 |
| 固化（Voltera C4） | `CURE_VOLTERA_C4`（= 100 °C 10 min → 170 °C 10 min） | 印完要**馬上**固化 |
| 固化（Voltera C3） | `CURE_VOLTERA_C3`（= 90 °C 5 min → 170 °C 15 min） | 同上 |
| 固化（一般低溫銀漿） | 依規格書，例：`CURE_INK TEMP=130 TIME=30` | — |

**用量估算（給點膠頭與 `gerber2dispense` 參考）**

- 0.3 mm 寬、70 µm 高的濕線，截面約 0.016 mm²，**每 1 mm 線約 0.016 mm³**。2 mL 銀漿理論上可畫約 120 m 的線；扣掉針筒殘留與試線，一支大概能做 20–40 片小板。
- 3 cc 針筒內徑約 9.5 mm（截面 71 mm²），畫 1 mm 線只要推活塞 **0.0002 mm**。
  ⇒ **點膠頭需要大減速**：每一步最好 ≤ 0.00001 mm 的活塞行程。例如 M3 螺桿（0.5 mm 導程）+ 25:1 減速 + 16 細分 ≈ 0.000006 mm/步。只用 T8 螺桿直推（2 mm 導程）每一步就會擠出約 3 mm 線的量，太粗。
  點膠頭的實際設計（42 步進 + 5.18:1 行星減速 + T8×2 絲桿 + 64 細分，約 0.00003 mm/微步；另有 13.73:1 版本）見點膠頭文件。
- Klipper 的 E 單位約定以 [`config/klipper/dispenser.cfg`](../../config/klipper/dispenser.cfg) 為準：點膠頭是獨立的 `[extruder_stepper dispenser]`，**E 值 = 漿料體積 mm³**，`DISPENSER_ON ID=<針筒內徑>` 會換算 rotation_distance。所以本文件的用量（mm³）可以直接當 E 值用。

### 3.4 銀漿進貨測試（每買一種都做）

用一片 FR-4 畫測試圖樣，固化後依序檢查：

1. **電阻**：畫 50 mm 長、0.3 / 0.5 / 1.0 mm 寬三條線，三用電表量兩端，換算 Ω/cm 與片電阻。
2. **附著力**：3M 膠帶貼上壓緊、快速撕起，看有無剝落。
3. **可焊性**：在 2 × 2 mm 方塊上塗助焊劑、點 SnBi 錫膏、跑 `REFLOW_SNBI`。錫要能攤開、包住整個方塊（沾錫角小），不能縮成一顆球。
4. **吃銀測試**：同一個方塊再回流 1 次，看銀層有沒有消失，電阻有沒有上升超過 20 %。
5. **焊點強度**：焊一顆 0805 電阻，用鑷子側推，元件應帶著錫一起斷，而不是銀層從板子上整片剝起。

結果記在 `docs/v0/ink-log.md`（M3 開始建立），每種銀漿一列，含批號、固化條件、量測值。

### 3.5 銀漿不能上錫時：改用導電銀膠

如果測試 3 失敗（便宜銀漿很常見），流程改成：

- 畫線、固化 → 焊盤上點**導電銀膠**（雙液或單液環氧銀膠）→ 擺件 → 加熱床依銀膠規格書固化（通常 80–150 °C）。
- 優點：完全不用錫，溫度低。缺點：接觸電阻較高、不能重工、元件不能用烙鐵拆。
- 這條路對點膠頭的要求一樣，所以硬體不受影響，只要在 `process.cfg` 用 `CURE_INK` 跑銀膠的固化條件即可。

### 3.6 Voltera 怎麼買（2026-12-17 查詢）

| 管道 | 狀況 | 說明 |
|---|---|---|
| **Voltera 官網直購**（加拿大） | C4 有貨、C3 缺貨 | US$99.99／2 mL；2 入 9 折、4 入 8 折、6 入 7 折；耗材滿 US$200 免運（以結帳頁為準）；稅與關稅另計 |
| 台灣代理商 | **查不到** | Voltera 官網沒有公開經銷商名單，只有「成為經銷商」頁面。可寄信問 Voltera 官方在台灣／亞洲有沒有代理 |
| 歐洲經銷（eleshop.eu、MyBotShop.de） | C3 約 €110（未稅） | 寄台灣的運費與冷藏方式要另問，通常不比官網直購划算 |
| 蝦皮、露天、淘寶 | 查不到正品 | 不建議買來路不明的分裝品，銀漿保存條件很重要 |

**建議**：官網直接買 **Conductor 4 × 2**（約 US$180，雙入 9 折；再加 1 支 C3 或其他耗材可湊滿 US$200 免運，C3 有貨時）。

- **交期**：官網沒寫。從加拿大寄國際快遞，經驗上約 1–2 週（**未驗證**，以結帳頁的運送選項為準）。
- **運送溫度**：銀漿要冷藏，但短期常溫運送通常可接受（未驗證）。收到後馬上放冰箱，並記下收貨日。
- **關稅**：台灣小額進口有免稅門檻（目前約 NT$2,000，以關務署公告為準）；US$180 會超過，要準備付營業稅與可能的關稅。
- **卡匣格式（要注意）**：Voltera 的 2 mL 卡匣是為 V-One 設計的，**能不能直接裝到我們的魯爾鎖點膠頭還沒確認**。收到後先量外徑與出口接頭；如果不相容，就在冷藏前用乾淨的 3 cc 針筒分裝（從卡匣尾端推出、避免混入氣泡）。

### 3.7 保存

| 項目 | 規則 |
|---|---|
| 保存 | 密封冷藏 4–10 °C；Voltera C3 / C4 未開封 12 個月 |
| 回溫 | 用前室溫放 1–2 小時，擦乾針筒外的水氣 |
| 混合 | 銀粉會沉澱：使用前把針筒（針頭朝上）用手搓 1–2 分鐘，或依規格書離心 |
| 針頭 | 用完拔下泡 IPA 或直接丟（針頭便宜，乾掉的銀漿很難通） |

---

## 4. 點膠針頭與耗材

| 品項 | 規格 | 建議數量 | 管道 |
|---|---|---|---|
| 平口不鏽鋼點膠針頭 | 22G / 23G / 25G / 27G，長 6–13 mm，**魯爾鎖（Luer Lock）** | 各 20 支 | 蝦皮搜尋「點膠針頭 魯爾 25G」 |
| 錐形（PP 塑膠）針頭 | 22G / 25G | 各 10 支 | 錫膏用，出膠比較順 |
| 空針筒 + 活塞 | 3 cc / 5 cc，魯爾鎖，日式或美式規格要跟點膠頭快拆座一致 | 10 組 | 蝦皮 / 淘寶 |
| 免洗助焊膏 | 針筒裝，如 Chip Quik SMD291 或同級 | 1 支 | Digi-Key、蝦皮 |
| 異丙醇（IPA） | 99 % | 1 L | 蝦皮、化工行 |
| 板面熱電偶 | K 型 + MAX31855 模組（巨集對溫用） | 1 組 | 蝦皮 |

針頭規格對照：22G 內徑 0.41 mm、23G 0.33 mm、25G 0.26 mm、27G 0.21 mm（不同廠牌差 ±0.02 mm，以實測為準）。

---

## 5. 對 Klipper 巨集的修改（本次一併提交）

| 巨集 | 修改 |
|---|---|
| `REFLOW_SNBI` | 新增 `PEAK` 參數（預設 170，限 160–180 °C）；峰值持溫從 10 s 改為 5 s；流程結束時回報加熱床高於 138 °C 的總秒數，並在超過 90 s 時提醒 |
| `CURE_INK` | 新增選用的 `DRY_TEMP` / `DRY_TIME` 乾燥階段（Voltera C3：`DRY_TEMP=90 DRY_TIME=5`）；預設值改為 170 °C / 15 min |
| `CURE_VOLTERA_C3` | 新增快捷巨集：90 °C 5 min → 170 °C 15 min |
| `CURE_VOLTERA_C4` | 新增快捷巨集：100 °C 10 min → 170 °C 10 min（依 C4 規格書的烤箱流程） |

---

## 6. 待確認

1. ✅ 已決定（2026-12-17）：銀漿採用 Voltera，預算不是限制。因 C3 缺貨，建議改買 **Conductor 4**（購買方式見 §3.6）。
2. 愛迪克 ITK 是否有點膠黏度、可上錫的低溫銀漿，以及最小採購量：George 已於 2026-12-17 寄出詢價信，等回覆。
3. 淘寶「可焊錫低溫銀漿」挑 1–2 家索取規格書後再下單。

## 資料來源

- Chip Quik TS391LT 規格書：<https://datasheet.chipsmall.com/TS391LT/525968.pdf>
- Voltera Conductor 3 技術資料：<https://docs.voltera.io/v-one/getting-started/introducing-conductor-3>、[TDS PDF](https://files.gitbook.com/v0/b/gitbook-x-prod.appspot.com/o/spaces%2FKMS1I2mCuOJeZyXjzOqV%2Fuploads%2F3lSQDtipbeT5ch4LjUSU%2FConductor%203%20Technical%20Data%20Sheet.pdf?alt=media&token=82077e7b-cb96-4080-a26a-660e25ecb76a)
- Voltera Conductor 2 規格書：<https://assets.ctfassets.net/e6vf9wdhbae5/4kVMoPy3d4hmwGaCo17VU5/33130f6ffc1ab68abeae68721015b37a/Voltera_Standard_Conductor2_Ink__1000388_.pdf>
- Voltera 商店：<https://store.voltera.io/products/conductor-3-silver-ink>、<https://store.voltera.io/collections/vendors/products/conductor-4-silver-nanoparticle-ink>
- Voltera Conductor 4 規格書：[TDS PDF](https://files.gitbook.com/v0/b/gitbook-x-prod.appspot.com/o/spaces%2FKMS1I2mCuOJeZyXjzOqV%2Fuploads%2FDEI6ESAL4slqt244No0S%2FConductor%204%20TDS.pdf?alt=media&token=83856a2d-e37a-4123-91f4-1b9e6b33dcc0)、[發表文](https://www.voltera.io/blog/introducing-conductor-4-pcb-prototyping-v-one)
- 歐洲經銷：[eleshop.eu](https://eleshop.eu/voltera-conductor-3-silver-ink.html)、[MyBotShop](https://www.mybotshop.de/Voltera-V-One-Pastes-Conductor-3-Ink-Cartridge-2ml)
- 維修佬低溫錫膏：<https://shop.cpu.com.tw/product/67953/info/>
- 愛迪克 ITK 導電銀漿：<https://www.itk.com.tw/products/39/1>
- 勝特力 100Y 低溫錫膏：<https://www.100y.com.tw/product/110497>
