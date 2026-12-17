import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import ROOT, parse_gcode
from gerber2dispense.cli import convert, main
from gerber2dispense.config import e_per_mm3, load_config


@pytest.fixture
def cfg():
    return load_config()


def _quiet(*a, **k):
    pass


@pytest.mark.parametrize("section", ["ink", "paste"])
def test_gcode_safety_invariants(demo, cfg, section):
    cu, paste, edge = demo
    plan, st, text = convert(section, cu if section == "ink" else paste, edge, cfg, log=_quiet)
    moves = parse_gcode(text)
    gap = cfg[section]["gap"]
    travel_z = cfg["machine"]["travel_z"]
    zs = {m[3] for m in moves if m[3] is not None}
    # Z 只會出現：安全高度、移動高度、點膠高度
    assert zs <= {cfg["machine"]["safe_z"], travel_z, gap}
    for cmd, x, y, z, e, xy in moves:
        if xy and e:
            assert z == gap, "只有在點膠高度才能邊走邊出膠"
        if cmd == "G0":
            assert z >= travel_z and e == 0, "空跑時不能在板面高度、不能出膠"
        if e > 0 and not xy:
            assert z == gap or section == "paste", "預推 / 出膠只能在點膠高度"


def test_gcode_is_ascii(demo, cfg):
    for section, g in (("ink", demo[0]), ("paste", demo[1])):
        _, _, text = convert(section, g, demo[2], cfg, log=_quiet)
        text.encode("ascii")


def test_gcode_volume_matches_plan(demo, cfg):
    for section, g in (("ink", demo[0]), ("paste", demo[1])):
        plan, st, text = convert(section, g, demo[2], cfg, log=_quiet)
        moves = parse_gcode(text)
        e_sum = sum(m[4] for m in moves)
        expected = plan.volume * e_per_mm3(cfg)
        if section == "ink":
            expected -= cfg["ink"]["retract"] * e_per_mm3(cfg)  # 最後一筆回抽後沒有再補回
        assert e_sum == pytest.approx(expected, rel=1e-3, abs=2e-6)


def test_origin_and_mirror(demo, cfg):
    cu, _, edge = demo
    _, st, _ = convert("ink", cu, edge, cfg, origin=(150, 130), log=_quiet)
    # 外框左下角 (100, -125) → (150, 130)；最左邊的銅是 J1（x=103），最下面是 J1.2 焊盤（y=-121.5，填充內縮 bead/2）
    assert st.bbox[0] == pytest.approx(150 + 3.0, abs=0.3)
    assert st.bbox[1] == pytest.approx(130 + 3.65, abs=0.05)
    _, stm, _ = convert("ink", cu, edge, cfg, origin=(150, 130), mirror=True, log=_quiet)
    # 鏡像後 J1 跑到右邊：最右邊 = 150 + 40 - 3
    assert stm.bbox[2] == pytest.approx(150 + 37.0, abs=0.3)


def test_out_of_work_area_is_error(demo, cfg):
    plan, _, _ = convert("ink", demo[0], demo[2], cfg, log=_quiet)
    assert not plan.errors
    plan, _, _ = convert("ink", demo[0], demo[2], cfg, origin=(180, 150), log=_quiet)
    assert any("超出" in e for e in plan.errors)
    with pytest.raises(SystemExit):
        convert("ink", demo[0], demo[2], cfg, origin=(180, 150), strict=True, log=_quiet)


def test_default_coordinates_are_board_relative(demo, cfg):
    _, st, text = convert("ink", demo[0], demo[2], cfg, log=_quiet)
    assert 0 <= st.bbox[0] < 5 and 0 <= st.bbox[1] < 5
    assert st.bbox[2] <= 40 and st.bbox[3] <= 25
    assert "DISPENSER_ON ID=9.6 PA=0" in text


def test_plunger_mm_units(demo, cfg):
    cfg["machine"]["e_unit"] = "plunger_mm"
    plan, _, text = convert("paste", demo[1], demo[2], cfg, log=_quiet)
    e_sum = sum(m[4] for m in parse_gcode(text))
    area = 3.141592653589793 * 9.6 ** 2 / 4
    assert e_sum == pytest.approx(plan.volume / area, rel=1e-3)


def test_cli_ink_and_paste(demo, tmp_path):
    cu, paste, edge = demo
    assert main(["ink", str(cu), "--outline", str(edge), "-o", str(tmp_path / "a.gcode"),
                 "--svg", str(tmp_path / "a.svg")]) == 0
    assert main(["paste", str(paste), "--outline", str(edge), "-o", str(tmp_path / "b.gcode")]) == 0
    t = (tmp_path / "a.gcode").read_text(encoding="utf-8")
    assert "DISPENSER_ON" in t and t.rstrip().endswith("DISPENSER_OFF")
    assert (tmp_path / "a.svg").read_text(encoding="utf-8").startswith("<svg")


def test_config_override(tmp_path, demo):
    p = tmp_path / "c.toml"
    p.write_text('[ink]\nbead_width = 0.4\n[machine]\nsyringe_inner_diameter = 4.7\n', encoding="utf-8")
    cfg = load_config(p)
    assert cfg["ink"]["bead_width"] == 0.4 and cfg["ink"]["speed"] == 8.0
    p.write_text('[ink]\nno_such_key = 1\n', encoding="utf-8")
    with pytest.raises(KeyError):
        load_config(p)


def test_profile_file_loads():
    cfg = load_config(ROOT / "tools" / "gerber2dispense" / "profiles" / "sv08.toml")
    assert cfg["machine"]["syringe_inner_diameter"] > 0


@pytest.mark.skipif(not shutil.which("kicad-cli"), reason="沒有安裝 KiCad")
def test_kicad_end_to_end(tmp_path):
    board = ROOT / "test-boards" / "demo-led" / "demo-led.kicad_pcb"
    assert main(["kicad", str(board), "-o", str(tmp_path), "--strict"]) == 0
    for suffix in ("ink.gcode", "paste.gcode", "ink.svg", "paste.svg", "report.txt"):
        assert (tmp_path / f"demo-led-{suffix}").exists()


# ---------------------------------------------------------------- Klipper 批次模式
#
# 用 Klipper 的批次模式（Linux 程序 MCU）實際「跑」G-code：Klipper 會做完整的運動規劃，
# 把步進指令寫進檔案而不是送給真的 MCU。這能抓到行程超出、擠出限制、巨集錯誤等問題，
# 並可解碼出點膠頭實際走了幾步。

KLIPPER = os.environ.get("KLIPPER_DIR")
SIMDIR = Path(__file__).parent / "klipper"
needs_klipper = pytest.mark.skipif(
    not KLIPPER or not Path(KLIPPER, "out", "klipper.dict").exists(),
    reason="設定 KLIPPER_DIR 並編好 Linux MCU（out/klipper.dict）才會跑；見 scripts/klipper-sim.sh")


def _dispenser_dir():
    """點膠頭設定：環境變數 DISPENSER_CFG_DIR > repo 的 config/klipper > 替身。"""
    for d in (os.environ.get("DISPENSER_CFG_DIR"), ROOT / "config" / "klipper"):
        if d and Path(d, "dispenser.cfg").exists() and Path(d, "macros", "dispense.cfg").exists():
            return Path(d)
    return None


def run_klipper(tmp_path, gcode_text):
    (tmp_path / "vars.cfg").write_text("[Variables]\nneedle_x = 120.0\nneedle_y = 120.0\nneedle_z = 0.5\n")
    ddir = _dispenser_dir()
    inc = ([f"[include {ddir / 'dispenser.cfg'}]", f"[include {ddir / 'macros' / 'dispense.cfg'}]"] if ddir
           else [f"[include {SIMDIR / 'sim-dispenser-stub.cfg'}]"])
    cfgfile = tmp_path / "printer.cfg"
    cfgfile.write_text("\n".join([f"[include {SIMDIR / 'sim-sv08.cfg'}]",
                                   "[save_variables]", f"filename: {tmp_path / 'vars.cfg'}", *inc, ""]))
    gcode = tmp_path / "in.gcode"
    gcode.write_text("G28\nBED_MESH_PROFILE LOAD=pcb\n" + gcode_text, encoding="ascii")
    log = tmp_path / "klippy.log"
    r = subprocess.run([sys.executable, "klippy/klippy.py", str(cfgfile), "-i", str(gcode),
                        "-o", str(tmp_path / "out.serial"), "-v", "-d", "out/klipper.dict",
                        "-d", "pcb=out/klipper.dict", "-l", str(log)],
                       cwd=KLIPPER, capture_output=True, text=True, timeout=600)
    return r.returncode, log.read_text(encoding="utf-8"), ddir


def dispenser_net_steps(tmp_path, real):
    """解碼送給 MCU 的步進指令，回傳點膠馬達的淨步數。"""
    serial, pin = (tmp_path / "out.serial-pcb", "gpio2") if real else (tmp_path / "out.serial", "gpio12")
    dump = subprocess.run([sys.executable, "klippy/parsedump.py", "out/klipper.dict", str(serial)],
                          cwd=KLIPPER, capture_output=True, text=True, timeout=600).stdout.splitlines()
    oid = next(re.search(r"oid=(\d+)", l).group(1) for l in dump
               if l.startswith("config_stepper ") and f"step_pin=gpiochip0/{pin} " in l)
    direction, net = 1, 0
    for l in dump:
        m = re.search(r"oid=(\d+)", l)
        if not m or m.group(1) != oid:
            continue
        if l.startswith("set_next_step_dir"):
            direction = 1 if re.search(r"dir=(\d)", l).group(1) == "1" else -1
        elif l.startswith("queue_step"):
            net += direction * int(re.search(r"count=(\d+)", l).group(1))
    return net


def steps_per_mm3(log_text, ddir):
    if ddir is None:
        return 16 * 200 / 4.6  # sim-sv08.cfg 的 [extruder]
    cfg = (ddir / "dispenser.cfg").read_text(encoding="utf-8")
    micro = int(re.search(r"^microsteps:\s*(\d+)", cfg, re.M).group(1))
    full = int(re.search(r"^full_steps_per_rotation:\s*(\d+)", cfg, re.M).group(1))
    a, b = re.search(r"^gear_ratio:\s*([\d.]+):([\d.]+)", cfg, re.M).groups()
    rd = float(re.findall(r"'dispenser' rotation distance set to ([\d.]+)", log_text)[-1])
    return micro * full * float(a) / float(b) / rd


@needs_klipper
@pytest.mark.parametrize("board,section", [("demo-led", "ink"), ("demo-led", "paste"),
                                           ("line-test", "ink"), ("line-test", "paste")])
def test_klipper_runs_gcode(tmp_path, board, section, cfg):
    g = ROOT / "test-boards" / board / "gerber"
    layer = {"ink": "F_Cu.gtl", "paste": "F_Paste.gtp"}[section]
    _, _, text = convert(section, g / f"{board}-{layer}", g / f"{board}-Edge_Cuts.gm1", cfg, log=_quiet)
    rc, log_text, ddir = run_klipper(tmp_path, text)
    assert rc == 0, log_text[-3000:]
    # 批次模式下有些 G-code 錯誤不會讓結束碼非 0，所以也檢查記錄檔裡設定載入後的部分
    tail = log_text[log_text.find("Mesh Range"):]
    for bad in ("Traceback", "Error", "error", "Must home", "out of range", "below minimum"):
        assert bad not in tail, tail[-3000:]
    assert "Exiting (print time" in tail
    if ddir:
        assert "'dispenser' now syncing with 'extruder'" in tail

    # 點膠馬達實際步數 = G-code 的 E 總和 × 每 mm³ 步數
    e_sum = sum(m[4] for m in parse_gcode(text))
    net = dispenser_net_steps(tmp_path, ddir is not None)
    assert net == pytest.approx(e_sum * steps_per_mm3(log_text, ddir), abs=2)


@needs_klipper
def test_klipper_rejects_out_of_range(tmp_path, demo, cfg):
    """反向測試：故意把板子放到行程外，模擬必須失敗，證明這個模擬真的會抓錯。"""
    _, _, text = convert("ink", demo[0], demo[2], cfg, origin=(300, 0), log=_quiet)
    rc, log_text, _ = run_klipper(tmp_path, text)
    assert rc != 0
    assert "Move out of range" in log_text
