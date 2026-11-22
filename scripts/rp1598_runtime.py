"""Pin and replay the named open practice packets within one awake budget."""
from datetime import datetime, timezone
import os
import sys

from sp1595_runtime import ROOT, SOURCE, awake, digest, physical, pin, read, watchdog, write
from fm1577_common import utc

WORK = ROOT / "generated/rp1598"
OUT = ROOT / "results/returnpath29_1598_20261122"
BUDGET = 12_600
CLOSEOUT = 300


def setup():
    watchdog.WORK = WORK
    watchdog.setup()
    os.environ["MallocSpaceEfficient"] = "1"


def deadline():
    return read(OUT / "START.json")["start_awake"] + BUDGET - CLOSEOUT


def checkpoint(name, **fields):
    now = awake()
    spent = now - read(OUT / "START.json")["start_awake"]
    data = dict(utc=utc(), awake_seconds=spent, remaining_seconds=BUDGET - spent, **fields)
    write(OUT / f"{name}.json", data)
    print(name, round(spent, 3), fields.get("status", ""), flush=True)
    if spent >= BUDGET:
        raise TimeoutError(name)
    return data


def stage0(first):
    if (OUT / "START.json").exists():
        raise FileExistsError(OUT / "START.json")
    start = awake() - (datetime.now(timezone.utc) - first).total_seconds()
    write(OUT / "START.json", dict(start_utc=first.isoformat(), start_awake=start,
                                  clock="CLOCK_UPTIME_RAW", hard_limit_seconds=BUDGET,
                                  resources=watchdog.resources()))
    checkpoint("STAGE0_START", status="STARTED")
    try:
        old = ROOT / "results/supportfirst_1595_20261122"
        fm = ROOT / "results/freemove29_1577_20261122/STAGE0.json"
        kp = ROOT / "results/keypart33_1592_20261122"
        slot = ROOT / "results/w4slot33_1588_20261122/STAGE0.json"
        previous = read(old / "STAGE0.json")["inputs"]
        fm_index = {row["local"]["path"]: row["local"] for row in read(fm)["pins"]
                    if "local" in row}
        kp_index = read(kp / "STAGE0.json")["inputs"]
        slot_index = read(slot)["pins"]["W4-33-EN"]
        inputs = {}
        for tag, expected in previous.items():
            path = ROOT.parent / expected["path"]
            if path.is_relative_to(SOURCE):
                pin(path, fm_index[str(path.relative_to(SOURCE))])
            else:
                role = "plant" if tag == "main_b" else "shuffle"
                pin(path, kp_index[role])
                pin(path, slot_index[role])
            inputs[tag] = pin(path, expected)
        keys = {}
        for tag, name in (("pilot", "W4-en"), ("main_a", "W8-en"), ("main_c", "W8-fi")):
            path = f"generated/fm1577/answers/{name}.json"
            keys[tag] = pin(SOURCE / path, fm_index[path])
        path = ROOT / slot_index["key"]["path"]
        pin(path, kp_index["key"])
        keys["main_b"] = pin(path, slot_index["key"])

        r29, r33 = read(old / "RUN_pilot.json"), read(kp / "RUN_33-K1-plant.json")
        assert r29["input"] == previous["pilot"] and r33["input"] == kp_index["plant"]
        assert r29["status"] == r33["status"] == "SAT"
        p29 = ROOT / r29["certificate_pin"]["path"]
        p33 = ROOT / r33["output"]["path"]
        replays = {
            "1595_pilot": dict(certificate=pin(p29, r29["certificate_pin"]), **physical(
                read(ROOT.parent / inputs["pilot"]["path"]), read(p29), 4)),
            "1592_K1": dict(certificate=pin(p33, r33["output"]), **physical(
                read(ROOT.parent / inputs["main_b"]["path"]), read(p33)["certificate"], 4)),
        }
        assert awake() - start < 900, "Stage 0 exceeded 15 minutes"
        checkpoint("STAGE0", status="PASS", inputs=inputs, grading_keys=keys, replays=replays)
    except Exception as error:
        checkpoint("STAGE0", status="STAGE0-FAIL", error=repr(error))
        raise


if __name__ == "__main__":
    setup()
    stage0(datetime.fromisoformat(sys.argv[1]))
