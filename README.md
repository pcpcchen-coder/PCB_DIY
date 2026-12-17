# PCB_DIY

在桌上自己做 PCB 電路板，並把電子元件焊上去的 DIY 設備。
零廢液、安靜、不用雷射。

## 文件

- **v0 設計規劃（現行）**：[docs/v0/design.md](docs/v0/design.md)
- 方案比較：[docs/v0/alternatives.md](docs/v0/alternatives.md)
- **M0 加熱床（零件清單、線路圖、測試）**：[hardware/heated-bed/README.md](hardware/heated-bed/README.md)
- Klipper 設定：[config/klipper/](config/klipper/)
- 已棄用的雷射＋蝕刻方案：[docs/v0/archive/design-laser-etch.md](docs/v0/archive/design-laser-etch.md)

## v0 概念

一台像 3D 印表機的龍門機台（Klipper 控制），所有步驟都在同一塊加熱床上完成：

1. 點膠頭在空白 FR-4 上**畫導電銀漿線路**
2. 加熱床**固化**銀漿
3. 換針筒**點低溫錫膏**
4. 擺放元件（v0 人工，v1 自動取放）
5. 加熱床**回流焊**

v1 加上真空吸嘴與相機後，同一台機器也能替板廠打樣的板子做自動取放與焊接。

## 里程碑

M0 加熱床 → M1 龍門 + Klipper + 探針 → M2 點膠頭 + 錫膏 → M3 銀漿線路 + 轉檔軟體 → M4 整合驗收 → v1 自動取放
