"""Verify the named completion guides and freeze the selected experiments."""
from pathlib import Path
import shutil
import sys

from fm1577_common import ROOT, read
from fp1602_panel import GUIDES, UNION
from fp1602_runtime import OUT, WORK, checkpoint, pin, timed
from fp1602_stage0 import LANE1, SF, compact_pin


def prepare_extras():
    specs = {row["path"]: row for row in read(SF / "RETENTION.json")["files"]}
    pins = []
    for target in (*GUIDES, UNION):
        path = "generated/sf1593/" + str(target.relative_to(WORK))
        source = LANE1 / path
        assert compact_pin(pin(source)) == compact_pin(specs[path])
        shutil.copyfile(source, target)
        spec = pin(target)
        assert compact_pin(spec) == compact_pin(specs[path])
        pins.append(spec)
    return pins


def stage2():
    assert (OUT / "PLAN.md").is_file()
    checked = read(OUT / "STAGE0.json")
    assert checked["status"] == "PASS"
    for row in checked["input_pins"]:
        spec = row["local"]
        assert pin(ROOT / spec["path"]) == spec
    extras = prepare_extras()
    out = OUT / "TOYS.json"
    try:
        receipt, raw = timed("remedy-toys", 300, lambda _output, _end: ("fp1602_toys.py", out), output=out)
        if receipt["status"] != "PASS":
            checkpoint("STAGE2", status="INCOMPLETE", toy_run=receipt)
            return
    except RuntimeError as error:
        checkpoint("STAGE2", status="TOY_FAILURE", error=str(error))
        raise
    assert raw["cases"] == 84
    paths = set((ROOT / "scripts").glob("fp1602_*"))
    for module in tuple(sys.modules.values()):
        filename = getattr(module, "__file__", None)
        if filename and Path(filename).is_relative_to(ROOT / "scripts"):
            paths.add(Path(filename))
    paths.update(ROOT / "scripts" / name for name in ("sf1593_worker.py", "pf1474_select.py",
                                                      "cs1590_worker.py", "cs1590_toys.py"))
    checkpoint("STAGE2", status="FROZEN", plan=pin(OUT / "PLAN.md"), toy_receipt=pin(out),
               code=[pin(path) for path in sorted(paths) if path.is_file()], extra_pins=extras,
               native=read(OUT / "STAGE1_START.json")["native"], telemetry=pin(WORK / "cache/learned.dylib"))


if __name__ == "__main__":
    stage2()
