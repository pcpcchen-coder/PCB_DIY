# M0 加熱床：購買管道

> 依使用者要求：**台灣賣場優先，淘寶第二**。
> 蝦皮、露天的商品頁經常下架或改價，所以這裡給的是**已經填好關鍵字的搜尋連結**，點下去就能比價；若有查到的台灣正規通路，會另外列出。
> 價格為 2026-12 粗估，下單前以賣場為準。

## 選購通則

- 台灣賣場優先挑：有評價、可開發票、台灣出貨（約 1–3 天到）。
- 淘寶適合：需要**訂做**的零件（雲母加熱片）、小零件湊單。集運約 1–2 週。
- **安全零件（SSR、溫控開關、溫度保險絲、保險絲）不要買最便宜的**；SSR 不建議在淘寶買。
- 第 0 項 SV08 是整台機器的基礎，價格另計；其餘零件合計見 bom.csv。

## 逐項清單

| # | 項目 | 粗估 NT$ | 蝦皮 | 露天 | 淘寶 | 台灣正規通路 | 購買提醒 |
|---|---|---|---|---|---|---|---|
| 0 | 基礎機台（另計）：Sovol SV08 3D 印表機整機 | 18500 | [搜尋](https://shopee.tw/search?keyword=Sovol%20SV08) | [搜尋](https://www.ruten.com.tw/find/?q=Sovol%20SV08) | [搜尋](https://s.taobao.com/search?q=Sovol%20SV08) | [Sovol 官網](https://www.sovol3d.com/collections/3d-printer/products/sovol-sv08-3d-printer) | 沒查到台灣官方代理：優先找有台灣保固的代購／現貨賣家，或官網直購（注意運費、關稅）。電源開關要撥到 115 V |
| 1 | 第二顆 MCU：Raspberry Pi Pico（RP2040）含排針 | 200 | [搜尋](https://shopee.tw/search?keyword=Raspberry%20Pi%20Pico) | [搜尋](https://www.ruten.com.tw/find/?q=Raspberry%20Pi%20Pico) | [搜尋](https://s.taobao.com/search?q=%E6%A0%91%E8%8E%93%E6%B4%BE%20Pico%20RP2040) | — | 買原版 Pico（非 W 也可以），附排針的比較方便 |
| 2 | USB 線：Micro-USB（Pico 用）50 cm 以上 | 100 | [搜尋](https://shopee.tw/search?keyword=Micro%20USB%20%E5%82%B3%E8%BC%B8%E7%B7%9A) | [搜尋](https://www.ruten.com.tw/find/?q=Micro%20USB%20%E5%82%B3%E8%BC%B8%E7%B7%9A) | — | — | 要能傳資料的線，不是只能充電的線 |
| 3 | MOSFET 模組：低壓邏輯（3.3 V 可驅動）MOSFET 模組，例如 AO3400 | 120 | [搜尋](https://shopee.tw/search?keyword=AO3400%20MOSFET%20%E6%A8%A1%E7%B5%84) | [搜尋](https://www.ruten.com.tw/find/?q=AO3400%20MOSFET%20%E6%A8%A1%E7%B5%84) | [搜尋](https://s.taobao.com/search?q=AO3400%20MOS%E7%AE%A1%20%E6%A8%A1%E5%9D%97) | — | 確認標示 3.3 V 邏輯可驅動 |
| 4 | 24 V 小電源：24 V 35 W 機殼型（例如 Mean Well LRS-35-24） | 400 | [搜尋](https://shopee.tw/search?keyword=%E6%98%8E%E7%B7%AF%20LRS-35-24) | [搜尋](https://www.ruten.com.tw/find/?q=%E6%98%8E%E7%B7%AF%20LRS-35-24) | — | — | 明緯是台灣品牌，電子材料行與蝦皮都有 |
| 5 | 固態繼電器 SSR：AC 輸出、零交越、輸入 3–32 VDC、25 A，買正品並裝散熱片 | 600 | [搜尋](https://shopee.tw/search?keyword=%E9%99%BD%E6%98%8E%20SSR-25DA) | [搜尋](https://www.ruten.com.tw/find/?q=%E9%99%BD%E6%98%8E%20SSR-25DA) | — | — | 陽明（FOTEK）是台灣品牌，但網路上仿冒品非常多。優先找電機材料行、有發票的工控賣家；淘寶不建議買 SSR |
| 6 | SSR 散熱片：對應 SSR 尺寸 | 150 | [搜尋](https://shopee.tw/search?keyword=SSR%20%E6%95%A3%E7%86%B1%E7%89%87) | [搜尋](https://www.ruten.com.tw/find/?q=SSR%20%E6%95%A3%E7%86%B1%E7%89%87) | [搜尋](https://s.taobao.com/search?q=SSR%20%E5%9B%BA%E6%80%81%E7%BB%A7%E7%94%B5%E5%99%A8%20%E6%95%A3%E7%83%AD%E5%99%A8) | — |  |
| 7 | 雲母加熱片：200 × 160 mm、110 V、700 W、耐溫 ≥ 300 °C | 800 | [搜尋](https://shopee.tw/search?keyword=%E9%9B%B2%E6%AF%8D%E5%8A%A0%E7%86%B1%E7%89%87%20%E8%A8%82%E5%81%9A%20110V) | [搜尋](https://www.ruten.com.tw/find/?q=%E9%9B%B2%E6%AF%8D%E5%8A%A0%E7%86%B1%E7%89%87%20%E8%A8%82%E5%81%9A%20110V) | [搜尋](https://s.taobao.com/search?q=%E4%BA%91%E6%AF%8D%E5%8A%A0%E7%83%AD%E7%89%87%20%E5%AE%9A%E5%88%B6%20110V%20200%2A160) | — | 大多需要訂做：開規格「200 × 160 mm、110 V、700 W、引線長 50 cm、四角留 Ø4.5 孔」。淘寶訂做選擇最多也最便宜；下單時務必註明 **110 V** |
| 8 | 加熱床鋁板：鑄造鋁板 200 × 160 × 6 mm（平整度好），側面鑽 Ø3 感溫孔 | 500 | [搜尋](https://shopee.tw/search?keyword=%E9%8B%81%E6%9D%BF%20%E8%A3%81%E5%88%87%20%E8%A8%82%E5%81%9A%206mm) | [搜尋](https://www.ruten.com.tw/find/?q=%E9%8B%81%E6%9D%BF%20%E8%A3%81%E5%88%87%20%E8%A8%82%E5%81%9A%206mm) | — | [MISUMI 台灣（可指定尺寸的鋁板）](https://tw.misumi-ec.com/) | 找「鑄造鋁板 / 精密鋁板 / 5083 / MIC-6」平整度較好；蝦皮多數鋁材行接受指定尺寸裁切，也可順便請他們鑽孔 |
| 9 | 壓板：鋁板或鋼板 200 × 160 × 3 mm | 200 | [搜尋](https://shopee.tw/search?keyword=%E9%8B%81%E6%9D%BF%20%E8%A3%81%E5%88%87%203mm) | [搜尋](https://www.ruten.com.tw/find/?q=%E9%8B%81%E6%9D%BF%20%E8%A3%81%E5%88%87%203mm) | — | — | 和第 8 項同一家一起訂 |
| 10 | 隔熱板：陶瓷纖維板 200 × 160 × 10 mm | 200 | [搜尋](https://shopee.tw/search?keyword=%E9%99%B6%E7%93%B7%E7%BA%96%E7%B6%AD%E6%9D%BF%20%E8%80%90%E9%AB%98%E6%BA%AB) | [搜尋](https://www.ruten.com.tw/find/?q=%E9%99%B6%E7%93%B7%E7%BA%96%E7%B6%AD%E6%9D%BF%20%E8%80%90%E9%AB%98%E6%BA%AB) | [搜尋](https://s.taobao.com/search?q=%E9%99%B6%E7%93%B7%E7%BA%A4%E7%BB%B4%E6%9D%BF%20%E8%80%90%E9%AB%98%E6%B8%A9%2010mm) | — | 切割時會有纖維粉塵，戴口罩手套 |
| 11 | PT100 感溫元件：薄膜型 PT100 Class A、可插入 Ø3 孔、耐溫 ≥ 250 °C | 150 | [搜尋](https://shopee.tw/search?keyword=PT100%20%E8%96%84%E8%86%9C%20%E6%84%9F%E6%BA%AB%203mm) | [搜尋](https://www.ruten.com.tw/find/?q=PT100%20%E8%96%84%E8%86%9C%20%E6%84%9F%E6%BA%AB%203mm) | [搜尋](https://s.taobao.com/search?q=PT100%20%E8%96%84%E8%86%9C%20%E9%93%82%E7%94%B5%E9%98%BB%20%E6%8E%A2%E5%A4%B4%203mm) | — | 選不鏽鋼探頭外徑 3 mm、耐溫 ≥ 250 °C、Class A |
| 12 | MAX31865 模組：PT100 版本（參考電阻 430 Ω） | 150 | [搜尋](https://shopee.tw/search?keyword=MAX31865%20%E6%A8%A1%E7%B5%84) | [搜尋](https://www.ruten.com.tw/find/?q=MAX31865%20%E6%A8%A1%E7%B5%84) | [搜尋](https://s.taobao.com/search?q=MAX31865%20%E6%A8%A1%E5%9D%97%20PT100) | [RS 台灣](https://twcn.rs-online.com/web/p/signal-conversion-development-tools/1914224/) | 買 PT100 版本（參考電阻 430 Ω），不要買 PT1000 版（4300 Ω） |
| 13 | 溫控開關：KSD301 常閉、手動復歸、250 °C、10 A 250 V | 100 | [搜尋](https://shopee.tw/search?keyword=KSD301%20250%E5%BA%A6%20%E6%89%8B%E5%8B%95%E5%BE%A9%E6%AD%B8) | [搜尋](https://www.ruten.com.tw/find/?q=KSD301%20250%E5%BA%A6%20%E6%89%8B%E5%8B%95%E5%BE%A9%E6%AD%B8) | [搜尋](https://s.taobao.com/search?q=KSD301%20250%E5%BA%A6%20%E6%89%8B%E5%8A%A8%E5%A4%8D%E4%BD%8D%20%E5%B8%B8%E9%97%AD) | — | 確認是「常閉 NC」「手動復歸」「250 °C」三個條件 |
| 14 | 溫度保險絲：10 A 250 V、280 °C 一次性 | 60 | [搜尋](https://shopee.tw/search?keyword=%E6%BA%AB%E5%BA%A6%E4%BF%9D%E9%9A%AA%E7%B5%B2%20280%E5%BA%A6%2010A) | [搜尋](https://www.ruten.com.tw/find/?q=%E6%BA%AB%E5%BA%A6%E4%BF%9D%E9%9A%AA%E7%B5%B2%20280%E5%BA%A6%2010A) | [搜尋](https://s.taobao.com/search?q=%E6%B8%A9%E5%BA%A6%E4%BF%9D%E9%99%A9%E4%B8%9D%20280%E5%BA%A6%2010A) | — |  |
| 15 | AC 電源座：IEC C14 含保險絲座與開關 | 150 | [搜尋](https://shopee.tw/search?keyword=IEC%20%E9%9B%BB%E6%BA%90%E6%8F%92%E5%BA%A7%20%E4%BF%9D%E9%9A%AA%E7%B5%B2%20%E9%96%8B%E9%97%9C) | [搜尋](https://www.ruten.com.tw/find/?q=IEC%20%E9%9B%BB%E6%BA%90%E6%8F%92%E5%BA%A7%20%E4%BF%9D%E9%9A%AA%E7%B5%B2%20%E9%96%8B%E9%97%9C) | — | — | 選「三合一」：品字插座 + 保險絲座 + 開關 |
| 16 | 保險絲：5 × 20 mm 慢熔 10 A | 50 | [搜尋](https://shopee.tw/search?keyword=5x20%20%E4%BF%9D%E9%9A%AA%E7%B5%B2%20%E6%85%A2%E7%86%94%2010A) | [搜尋](https://www.ruten.com.tw/find/?q=5x20%20%E4%BF%9D%E9%9A%AA%E7%B5%B2%20%E6%85%A2%E7%86%94%2010A) | — | — | 電子材料行都有 |
| 17 | 緊急停止開關：22 mm 蘑菇頭、常閉 | 150 | [搜尋](https://shopee.tw/search?keyword=%E7%B7%8A%E6%80%A5%E5%81%9C%E6%AD%A2%E9%96%8B%E9%97%9C%2022mm) | [搜尋](https://www.ruten.com.tw/find/?q=%E7%B7%8A%E6%80%A5%E5%81%9C%E6%AD%A2%E9%96%8B%E9%97%9C%2022mm) | — | — | 選常閉（NC）觸點 |
| 18 | 冷卻風扇：24 V 120 mm 風扇（或渦輪風扇） | 200 | [搜尋](https://shopee.tw/search?keyword=24V%2012cm%20%E9%A2%A8%E6%89%87) | [搜尋](https://www.ruten.com.tw/find/?q=24V%2012cm%20%E9%A2%A8%E6%89%87) | — | — |  |
| 19 | 電線與端子：18 AWG 矽膠線、加熱區用玻纖套管、O 型端子、管型端子、熱縮套 | 500 | [搜尋](https://shopee.tw/search?keyword=%E7%9F%BD%E8%86%A0%E7%B7%9A%2018AWG) | [搜尋](https://www.ruten.com.tw/find/?q=%E7%9F%BD%E8%86%A0%E7%B7%9A%2018AWG) | [搜尋](https://s.taobao.com/search?q=%E7%8E%BB%E7%BA%A4%E5%A5%97%E7%AE%A1%20%E8%80%90%E9%AB%98%E6%B8%A9) | — | 玻纖套管在台灣較難買，淘寶選擇較多 |
| 20 | 電控盒與支柱：裝 SSR／電源／Pico 的小盒子、4 支陶瓷或不鏽鋼支柱（架在 SV08 熱床上）、M3/M4 螺絲 | 600 | [搜尋](https://shopee.tw/search?keyword=%E5%A1%91%E8%86%A0%20%E9%9B%BB%E6%8E%A7%E7%9B%92) | [搜尋](https://www.ruten.com.tw/find/?q=%E5%A1%91%E8%86%A0%20%E9%9B%BB%E6%8E%A7%E7%9B%92) | — | — | 支柱用陶瓷支柱或 M4 不鏽鋼螺絲柱 + 隔熱墊圈 |
| 21 | 高溫導熱膏：耐溫 ≥ 250 °C | 100 | [搜尋](https://shopee.tw/search?keyword=%E9%AB%98%E6%BA%AB%20%E5%B0%8E%E7%86%B1%E8%86%8F) | [搜尋](https://www.ruten.com.tw/find/?q=%E9%AB%98%E6%BA%AB%20%E5%B0%8E%E7%86%B1%E8%86%8F) | — | — | 一般 CPU 導熱膏耐溫不夠，要選標示 ≥ 250 °C 的 |
| 22 | （選配）板面熱電偶：K 型細線熱電偶 + MAX31855 模組 | 300 | [搜尋](https://shopee.tw/search?keyword=K%E5%9E%8B%E7%86%B1%E9%9B%BB%E5%81%B6%20MAX31855) | [搜尋](https://www.ruten.com.tw/find/?q=K%E5%9E%8B%E7%86%B1%E9%9B%BB%E5%81%B6%20MAX31855) | [搜尋](https://s.taobao.com/search?q=MAX31855%20K%E5%9E%8B%E7%83%AD%E7%94%B5%E5%81%B6%20%E6%A8%A1%E5%9D%97) | — | 選配 |
| 23 | （測試用）低溫錫膏：Sn42/Bi58 針筒裝 Type 4 | 500 | [搜尋](https://shopee.tw/search?keyword=%E4%BD%8E%E6%BA%AB%E9%8C%AB%E8%86%8F%20Sn42Bi58%20%E9%87%9D%E7%AD%92) | [搜尋](https://www.ruten.com.tw/find/?q=%E4%BD%8E%E6%BA%AB%E9%8C%AB%E8%86%8F%20Sn42Bi58%20%E9%87%9D%E7%AD%92) | [搜尋](https://s.taobao.com/search?q=%E4%BD%8E%E6%B8%A9%E9%94%A1%E8%86%8F%20Sn42Bi58%20%E9%92%88%E7%AD%92) | — | 錫膏要冷藏，夏天網購注意運送；台灣買較快、保存較好 |
| 24 | （測試用）真空吸筆：手動真空吸筆 | 200 | [搜尋](https://shopee.tw/search?keyword=%E7%9C%9F%E7%A9%BA%E5%90%B8%E7%AD%86) | [搜尋](https://www.ruten.com.tw/find/?q=%E7%9C%9F%E7%A9%BA%E5%90%B8%E7%AD%86) | — | — |  |

搜尋關鍵字也寫在 [bom.csv](bom.csv) 的「搜尋關鍵字」欄。
