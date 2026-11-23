"""Time and verify the synthetic 800-letter puzzle benchmark."""

from pathlib import Path
import sys
from unittest.mock import patch

from fm1577_common import ROOT, awake, read, write
import lf1672_panel as panel
import lf1672_run as previous
from lg1603_runtime import verify_commit
import rg1676_run as opened
import sr1652_panel as stack
import sr1652_runtime as runtime

WORK = ROOT / "generated/rung800b_1678"
OUT = ROOT / "results/rung800b_1678_20261123"
FREEZE = OUT / "FREEZE.json"
INPUTS = OUT / "INPUT_SEAL.json"
DECISIONS = OUT / "DECISIONS.json"
OUTPUT_SEAL = OUT / "OUTPUT_SEAL.json"
PLANTS = opened.PLANTS
SHUFFLES = tuple(f"{name}-shuffle" for name in PLANTS)
ROLES = ("null0", "null1", "null0-repeat", "null1-repeat")
CUTS = opened.CUTS
checked, pin = runtime.checked, runtime.pin


def worker(label, script, cap, arguments):
    mode, expected = {"sr1652_prefix": ("prefix", 900), "sr1652_pool": ("pool", 300)}[script]
    assert cap == expected
    return runtime.child(label, lambda stop, budget: [
        sys.executable, "-B", "scripts/rg1678_worker.py", mode, *arguments(stop, budget)
    ], cap, uses_deadline=True, allowed_cap=True)


def configure():
    with patch.multiple(previous, WORK=WORK, OUT=OUT):
        previous.configure()
    stack.crop, stack.worker = opened.crop, worker


def precheck(deadline):
    with patch.multiple(opened, WORK=WORK, OUT=OUT):
        opened.precheck(deadline)
    historical = opened.OUT / "FREEZE.json"
    freeze_pin = verify_commit(historical, "c1b4a9221")
    frozen = read(checked(freeze_pin))
    panel.assert_software(frozen)
    for name in ("precheck", "start", "calibration", "development_inputs", "parent_freeze"):
        checked(frozen[name])
    for spec in frozen["reservations"]:
        checked(spec)
    receipt_path = OUT / "PRECHECK.json"
    receipt = read(receipt_path)
    assert frozen["parent_freeze"] == receipt["parent"]
    assert frozen["models"] == receipt["models"]
    assert frozen["law"]["supplied_cuts"] == list(CUTS)
    assert awake() < deadline
    write(receipt_path, receipt | dict(freeze_1676=freeze_pin, code_pins_1676=len(frozen["code"])))


def published(path):
    return panel.git_published(path)


if __name__ == "__main__":
    configure()
    assert sys.argv[1] == "precheck"
    with previous.stages("Stage 0 checks", 900 - (awake() - runtime.START["start_awake"])) as stop:
        precheck(stop)
