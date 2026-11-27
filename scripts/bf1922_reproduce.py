"""Replay the frozen pilot in a fresh ignored directory with its original arc cap."""

from datetime import datetime, timezone

import bf1922_pilot as pilot
import bf1922_run as run


def main():
    frozen = run.read(run.receipt("PILOT_FREEZE"))
    for spec in frozen["sources"]:
        run.verify(spec)
    now = datetime.now(timezone.utc)
    out = run.WORK / f"bf1922_reproduce_{now:%Y%m%dT%H%M%S%fZ}"
    work = out / "generated"
    engine = work / "bf1922_score"
    build = run.BUILD.copy()
    build[build.index("-I") + 1] = str(work)
    build[-1] = str(engine)
    for module in (run, pilot):
        module.OUT, module.WORK, module.ENGINE, module.BUILD = out, work, engine, build
    run.environment(work / "bf1922_tmp")
    run.write(run.receipt("START"), dict(utc=now.isoformat(), start_awake=run.awake(),
                                       total_awake_s=10800, worker_limit=2))
    run.intake()
    pilot.build_engine(run.end_for("STAGE0"))
    updated = frozen | dict(native=run.pin(engine), build=build,
                            intake=run.pin(run.receipt("STAGE0_REPLAYS")),
                            generated_includes=[run.pin(work / f"bf1922_{part}.inc")
                                                for part in ("inner", "pool")])
    for field in ("utc", "awake_seconds"):
        del updated[field]
    run.clock("PILOT_FREEZE", **updated)
    run.clock("STAGE0", status="PASS", arc_limit=frozen["arc_limit"], original_calibration=True)
    pilot.pilot()


if __name__ == "__main__":
    main()
