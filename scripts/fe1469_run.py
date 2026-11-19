"""Run the frozen frontier practice comparisons for FRONTENTRY."""
import sys

import fs1467_run as prior
import ld1460_grade
from lb1394_common import ROOT, load, pin, verify_pin, write

WORK = ROOT / "generated/fe1469"
OUT = ROOT / "results/frontentry_1469_20261119"
START = OUT / "START.json"
BASE = prior.WORK / "build"
guard = prior.guard
CAP = 1200
LIMIT = 12600
EN, FI = "en0_family_gate", "fi0_family_gate"
FLOOR = prior.FLOOR
TRIALS = (EN, FI)
MISSES = ("panel_en0", "panel_en1", "panel_fi0")


def setup():
    guard.WORK, guard.OUT, guard.START, guard.LIMIT = WORK, OUT, START, LIMIT
    guard.setup()
    ld1460_grade.PACKETS = prior.ARCHIVE / "packets"
    ld1460_grade.ANSWERS = prior.ARCHIVE / "answers"
    ld1460_grade.ASSETS = prior.ASSETS
    prior.lf1458_run.PACKETS = ld1460_grade.PACKETS
    prior.lf1458_run.ASSETS = prior.ASSETS


def initialize():
    if not START.exists():
        write(START, dict(utc=guard.utc(), step=1469, lane=1,
                          clock="CLOCK_UPTIME_RAW", time_limit_awake_seconds=LIMIT,
                          awake_clock=prior.awake()))


def assert_pins():
    history = prior.OUT
    original = load(history / "PINS.json")
    fix = load(history / "FIX_FREEZE.json")
    files = [*original["files"], *fix["pins"], fix["evaluator"], fix["protocol"], fix["stage2"]]
    checked = {row["path"]: verify_pin(row) for row in files}
    assert fix["C1_floor"] == -2.46
    return checked


def sequence(directory):
    return load(directory / "native.json.observation.json")


def run_archived(jobs):
    """Run up to two native children, wait for both, and seal before grading."""
    completed = []
    for i in range(0, len(jobs), 2):
        group = []
        active = []
        try:
            for label, directory, binary, flags in jobs[i:i+2]:
                packet, sites, readers = prior.inputs(label, CAP, directory)
                command = [binary, packet, directory / "native.json", "--reader-layout", sites, *flags]
                if (directory / "child.json").exists():
                    finished = load(directory / "child.json")
                    assert finished["reaped"] and finished["argv"] == list(map(str, command))
                    child = (None, directory)
                else:
                    if (directory / "launch.json").exists():
                        raise RuntimeError(f"Native launch has no reaped receipt: {directory}")
                    child = guard.start_child(command, directory, CAP + 3)
                    active.append(child)
                group.append((label, child, readers))
        finally:
            guard.wait_children(active)
        for _, child, _ in group:
            receipt = load(child[1] / "child.json")
            prior.check_child(receipt)
            if receipt["returncode"] != 0:
                raise RuntimeError(f"Native child failed: {child[1]}")
        completed.extend(group)
    return completed


def archived_receipt(label, child, readers, *, grade=True):
    row = prior.summarize(label, CAP, child, readers, grade=grade)
    row["sequence"] = sequence(child[1])
    if grade:
        row["planted_certified"] = row["grade"]["best_certified_correct"] == 1027
    return row


def stage0():
    guard.checkpoint("STAGE0_START")
    pins = assert_pins()
    write(OUT / "PINS.json", dict(files=list(pins.values()), C1_floor=-2.46,
                                 parent_pins=pin(prior.OUT / "PINS.json"),
                                 parent_freeze=pin(prior.OUT / "FIX_FREEZE.json")))
    jobs = [(case, WORK / "stage0" / case, BASE / "fixed", ()) for case in FLOOR]
    cases = {label: archived_receipt(label, child, readers)
             for label, child, readers in run_archived(jobs)}
    passes = all(row["grade"]["correct"] == 1027 and row["grade"]["equivalent"]
                 for row in cases.values())
    guard.checkpoint("STAGE0", status="PASS" if passes else "STOP", cases=cases)
    return passes


if __name__ == "__main__":
    setup()
    initialize()
    if sys.argv[1:] != ["stage0"]:
        raise SystemExit("usage: fe1469_run.py stage0")
    if not stage0():
        raise SystemExit("Pinned floor replay failed")
