"""Regenerate the four opened Separator16 cases in a task-owned directory."""
from datetime import datetime
import shutil
import sys

from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write
import sh1950_intake as intake

OUT = ROOT / "results/movefree_1956_20261127"
WORK = OUT / "generated"
START_UTC = "2026-11-27T20:58:21Z"


def run(start_utc):
    now = awake()
    began = datetime.fromisoformat(start_utc)
    estimate = now - (datetime.fromisoformat(utc()) - began).total_seconds()
    environment(WORK)
    lane2 = ROOT.with_name("NoitaEyePuzzle-lane2")
    history = lane2 / intake.HIST.relative_to(ROOT)
    intake.OUT, intake.WORK = OUT, WORK
    intake.PRACTICE = history / "generated/practice"
    write(OUT / "START.json", dict(
        start_utc=start_utc, start_awake_clock_estimate=estimate,
        awake_deadline=estimate + 12600, intake_deadline=estimate + 1200,
        worker_limit=2, free_bytes=shutil.disk_usage(ROOT).free,
        calibration="UTC start paired to macOS CLOCK_UPTIME_RAW; Mac stays awake",
    ))
    intake.clock(estimate + 1200)
    plan = read(intake.HIST / "PRACTICE_FREEZE.json")
    rank = ROOT / plan["rank_table"]["path"]
    rank_local = WORK / rank.name
    copy = history / "generated" / rank.name
    verify(plan["rank_table"], copy)
    shutil.copyfile(copy, rank_local)
    # sh1950 verifies all generator pins. Redirect only its rank-table path.
    original_read = intake.read

    def read_plan(path):
        value = original_read(path)
        if path == intake.HIST / "PRACTICE_FREEZE.json":
            value["rank_table"] = pin(rank_local)
        return value

    intake.read = read_plan
    for source in plan["book_pins"].values():
        name = f"pg{source['id']}.txt"
        old = lane2 / "results/sitehit_1950_20261127/generated" / name
        if old.is_file():
            verify(source["raw"], old)
            shutil.copyfile(old, WORK / name)
    intake.run()
    previous = read(ROOT / "results/sitehit_1950_20261127/STAGE0.json")
    controls = {}
    for tag in ("EN1", "FI1"):
        entry = previous["plants"][tag]
        controls[tag] = {
            law: verify(entry["packets"][law], WORK / f"{tag}-{law}.json")
            for law in ("W4", "L1249", "shuffle")
        }
    write(OUT / "INTAKE_CONTROLS.json", dict(
        status="PASS", finish=intake.clock(estimate + 1200), packets=controls,
        lane2_inputs=["four opened answers", "eight 120-letter plant/shuffle packets",
                      "pinned public editions", "pinned practice rank table"],
    ))


if __name__ == "__main__":
    try:
        run(sys.argv[1] if len(sys.argv) > 1 else START_UTC)
    except Exception as error:
        OUT.mkdir(parents=True, exist_ok=True)
        write(OUT / "INTAKE_STOP.json", dict(status="FAIL", utc=utc(), error=repr(error)))
        raise
