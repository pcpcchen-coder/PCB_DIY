import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
BOARDS = ROOT / "test-boards"


@pytest.fixture
def demo():
    g = BOARDS / "demo-led" / "gerber"
    return g / "demo-led-F_Cu.gtl", g / "demo-led-F_Paste.gtp", g / "demo-led-Edge_Cuts.gm1"


@pytest.fixture
def linetest():
    g = BOARDS / "line-test" / "gerber"
    return g / "line-test-F_Cu.gtl", g / "line-test-F_Paste.gtp", g / "line-test-Edge_Cuts.gm1"


WORD = re.compile(r"([A-Z])(-?[\d.]+)")


def parse_gcode(text):
    """簡單的 G-code 模擬器：回傳每個動作 (cmd, x, y, z, e)，座標為絕對、E 為該行增量。"""
    x = y = z = None
    moves = []
    for raw in text.splitlines():
        line = raw.split(";")[0].strip()
        if not line or not line.startswith("G"):
            continue
        words = dict(WORD.findall(line))
        cmd = line.split()[0]
        if cmd in ("G0", "G1"):
            x = float(words.get("X", x)) if "X" in words else x
            y = float(words.get("Y", y)) if "Y" in words else y
            z = float(words.get("Z", z)) if "Z" in words else z
            e = float(words.get("E", 0))
            moves.append((cmd, x, y, z, e, "X" in words or "Y" in words))
    return moves
