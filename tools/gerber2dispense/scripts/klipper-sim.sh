#!/usr/bin/env bash
# 下載並編譯 Klipper（Linux 程序 MCU，只為了取得資料字典 out/klipper.dict），然後跑全部測試，
# 包含用 Klipper 批次模式實際執行範例 G-code。
#
#   scripts/klipper-sim.sh [Klipper 存放路徑，預設 ~/.cache/pcb_diy/klipper]
#
# 需要：git、make、gcc、Python 3.11+（已 pip install -e '.[test]'）
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
KDIR="${1:-$HOME/.cache/pcb_diy/klipper}"

if [ ! -d "$KDIR/.git" ]; then
    git clone --depth 1 https://github.com/Klipper3d/klipper.git "$KDIR"
fi
if [ ! -f "$KDIR/out/klipper.dict" ]; then
    printf 'CONFIG_MACH_LINUX=y\n' > "$KDIR/.config"
    make -C "$KDIR" olddefconfig >/dev/null
    make -C "$KDIR" -j"$(nproc 2>/dev/null || echo 2)" >/dev/null
fi
# klippy 本身需要的套件
python3 -m pip install -q cffi greenlet jinja2 pyserial markupsafe

cd "$HERE"
KLIPPER_DIR="$KDIR" python3 -m pytest -v tests
