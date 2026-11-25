"""Run the exact Eye crib reach count and the known-key practice comparison."""

from argparse import ArgumentParser

from cr1768_geometry import geometry, reach
from ft1578_runtime import ROOT, awake, environment, read, utc, write

OUT = ROOT / "results/cribreach_1768_20261125"
WORK = ROOT / "generated/cribreach_1768"
START = None


def tick():
    seconds = awake() - START["start_awake"]
    if not 0 <= seconds < START["hard_awake_seconds"]:
        raise TimeoutError(f"Awake deadline reached at {seconds:.3f} s")
    return seconds


def record(name, **data):
    write(OUT / f"{name}.json", dict(utc=utc(), awake_seconds=round(tick(), 3), **data))
    print(name, flush=True)


def run(stage):
    verified_geo, cells, labels, info = geometry(tick)
    if stage == "gate":
        record("STAGE0", status="PASS", **info)
    elif stage == "reach":
        record("STAGE1", status="PASS", **reach(verified_geo, cells, labels, tick, OUT))
    elif stage == "verify":
        from cr1768_check import check
        check(verified_geo, cells, labels, OUT, record, tick)
    else:
        from cr1768_practice import practice
        practice(verified_geo, cells, labels, read(OUT / "STAGE1.json"), OUT, record, tick)


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--replay", action="store_true", help="Write to ignored scratch with a fresh clock.")
    cli.add_argument("stage", choices=("gate", "reach", "practice", "verify", "closeout"))
    args = cli.parse_args()
    stage = args.stage
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / ".gitignore").write_text("*\n")
    environment(WORK / "tmp")
    if args.replay:
        OUT = WORK / "replay"
        OUT.mkdir(exist_ok=True)
        if stage == "gate":
            write(OUT / "START.json", dict(
                utc=utc(), start_awake=awake(), hard_awake_seconds=7200, workers=1))
    START = read(OUT / "START.json")
    if stage == "closeout":
        record("CLOSEOUT", status="PASS", raw_eye_inputs=0, eye_letter_assignments=0,
               solvers_run=0, recovery_gate_credit=0, scratch_bytes=sum(
                   file.stat().st_size for file in WORK.rglob("*") if file.is_file()))
    else:
        number = {"gate": 0, "reach": 1, "practice": 2, "verify": 3}[stage]
        if number or args.replay:
            record(f"STAGE{number}_START", status="RUNNING")
        try:
            run(stage)
        except (AssertionError, OSError, ValueError, TimeoutError) as error:
            # Keep the clock and the last successful stage even when a gate stops.
            write(OUT / f"STAGE{number}_STOP.json", dict(
                utc=utc(), awake_seconds=round(awake() - START["start_awake"], 3),
                status="STOP", problem=f"{type(error).__name__}: {error}"))
            raise
