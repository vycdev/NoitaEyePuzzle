"""Replay both pinned solvers on the opened English plant."""
from pathlib import Path
from shutil import copyfile
import sys

from ld1460_common import (
    ANSWERS, ASSETS, FG_OUT, LF, LF_OUT, OUT, PACKETS, ROOT, RS, RS_OUT,
    WORK, check_child, guard, launch_clause, launch_fg, load, pin, setup, verify_pin, write,
)
from lb1394_common import READERS, parse_packet
from lf1458_grade import grade
from rv1454_grade import verify
import lf1458_grade


def check_pins():
    correction = load(LF_OUT / "ADAPTER_CORRECTION.json")
    read_protocol = load(RS_OUT / "PROTOCOL.json")
    read_root = load(RS_OUT / "STAGE1.json")["clamped"]["opened_root"]
    archive = load(LF_OUT / "STAGE0_PINS.json")
    pins = [correction[k] for k in ("source", "binary", "correction")]
    pins += [read_root["input"], read_root["output"], *read_protocol["sources"]]
    for name in ("S_en.bin", "S_fi.bin", "lm_en.bin", "lm_fi.bin"):
        expected = next(item for item in load(FG_OUT / "RUN_FREEZE.json")["assets"]
                        if Path(item["path"]).name == name)
        for folder in (ASSETS, RS / "assets"):
            verify_pin(expected, folder / name)
            pins.append(pin(folder / name))
    from rv1454_grade import GUARDS
    expected = pin(RS / "assets/GUARD_THRESHOLDS.json")
    verify_pin(expected, GUARDS)
    pins += [expected, pin(GUARDS), *archive["selection"]]
    pins += [archive["inputs"]["en0"][k] for k in ("packet", "answer")]
    pins.append(load(RS_OUT / "STAGE0.json")["inputs"]["en0"]["runtime"])
    for item in pins:
        verify_pin(item)
    guard.checkpoint("STAGE0_PINS", adapter_commit="9b5abab64", files=pins,
                     C1=[pin(ROOT / f"scripts/{name}.py") for name in
                         ("lb1394_common", "lf1458_grade", "lr1434_score", "rv1454_grade",
                          "cn1420_stages")])


def run():
    setup()
    guard.checkpoint("STAGE0_START")
    check_pins()
    for label in ("en0", "family_en0"):
        copyfile(LF / "packets" / f"{label}.txt", PACKETS / f"{label}.txt")
        copyfile(LF / "answers" / f"{label}.json", ANSWERS / f"{label}.json")
    family = load(ANSWERS / "family_en0.json")
    assert len(verify(family, parse_packet(PACKETS / "family_en0.txt"), "clamped")) == 1027
    directory = WORK / "replay"
    active = []
    try:
        active.append(launch_fg("en0", READERS, 600, directory / "fg"))
        active.append(launch_clause(RS / "runtime/en0.txt", RS / "en0.root.json",
                                    600, directory / "clause"))
    finally:
        receipts = guard.wait_children(active)
    for receipt in receipts.values():
        check_child(receipt)
    lf1458_grade.PACKETS, lf1458_grade.ANSWERS = PACKETS, ANSWERS
    native = directory / "fg/native.json"
    fg = grade("en0", [dict(id="floor-00", output=str(native.relative_to(ROOT)),
                           readers=READERS, budget=600, child=receipts[native.parent])], native.parent)
    from rs1455_run import grade as clause_grade
    sat = clause_grade("en0", directory / "clause/native.json", 600)
    passes = fg["correct"] == 1027 and (sat["selected"] or {}).get("correct") == 1027
    guard.checkpoint("STAGE0", status="PASS" if passes else "FAIL", fg=fg, clause=sat,
                     family_roundtrip_messages=9, children=list(receipts.values()))
    if not passes:
        sys.exit("Opened en0 did not replay exactly in both engines")


if __name__ == "__main__":
    run()
