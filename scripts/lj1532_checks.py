"""Repeat the frozen Scale31 checks across all opened practice texts."""
from itertools import product
from pathlib import Path
import shutil
import sys
import time

from lj1532_runtime import OUT, PYTHON, START, WORK, awake, checkpoint, handle_signals, setup, utc, write


def supplied_key(packet, root_path, answer, out):
    from pysat.solvers import Cadical300
    from cl1466_engine import load_case
    from ds1484_packets import replay
    from sc1409_replay_io import read, text_hash
    from sc1409_sat import SEED
    from sc1527_checks import assumptions, engine

    case, root, truth = load_case(packet), read(root_path), read(answer)
    assert len(replay(case.packet(), truth)) == 1027
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        encoding = engine.build(solver, case, root, "E+P")
        solver.set_phases(encoding.formula.phases)
        assert solver.solve(assumptions=assumptions(encoding, truth, False))
        decoded, _ = engine.decode(encoding, set(solver.get_model()))
        assert decoded == {field: truth[field] for field in decoded}
    write(Path(out), dict(status="PASS", cards=case.n, exact_messages=9,
                          text_sha256=text_hash(decoded["plaintext"])))


def stage0():
    from sc1409_replay_io import pin, read, verify
    from sc1527_measure import assess, candidates, result_path, run_job, verify_plan
    from sc1527_prepare import CHECKS
    from sc1527_runtime import Child, Job

    deadline = read(START)["awake_origin"] + 1800
    checkpoint("STAGE0_START", status="RUNNING", deadline_awake=deadline)
    reports, timings, active = {}, {}, {}
    try:
        plan = verify_plan()
        archived_freeze = read("generated/sc1527/archive/GATE_FREEZE.json")
        for entry in archived_freeze["solver_stack"]:
            verify(entry)
        assert Path("scripts/ep1490_engine.py").read_bytes() == Path("scripts/es1487_engine.py").read_bytes()
        intake = read("generated/sc1527/intake.json")
        reference = intake["archive_reference"]
        archive = verify(intake["archive_files"]["long_fi1_25_00.json"])
        fi31 = plan["cases"]["31_fi1"]
        jobs = [Job("archive_fi1", 180, lambda _: [
            PYTHON, "-B", CHECKS, "archive-witness", result_path(WORK, "archive_fi1"),
            fi31["clause"]["path"], fi31["root"]["path"], archive["path"],
            reference["slot"], reference["glyph"]])]
        for cards, label in product((29, 30, 31), ("en0", "en1", "fi0", "fi1")):
            name = f"{cards}_{label}"
            entry = plan["cases"][name]
            paths = [entry[k]["path"] for k in ("clause", "root", "answer")]
            target = result_path(WORK, name)
            if label == "en0":
                donor = plan["cases"][f"{cards}_en1"]["answer"]["path"]
                argv = [PYTHON, "-B", CHECKS, "check", target, *paths, donor]
            else:
                argv = [PYTHON, "-B", __file__, "--supplied", *paths, target]
            jobs.append(Job(name, 180, lambda _, argv=argv: argv))

        def watch(jobs, workers):
            pending = iter(jobs)
            while True:
                while len(active) < workers and (job := next(pending, None)) is not None:
                    active[job.name] = Child(job, WORK, deadline)
                if not active:
                    return
                for name, child in list(active.items()):
                    if (timing := child.poll()) is not None:
                        del active[name]
                        timings[name] = timing
                        clean_exit = timing["returncode"] == 0 and timing["watchdog"] is None
                        reached_short_cap = name == "short_fi1" and timing["watchdog"] == "time"
                        assert clean_exit or reached_short_cap, timing
                        reports[name] = read(result_path(WORK, name))
                        print(f"Reaped {name} in {timing['awake_seconds']:.1f}s", flush=True)
                if active:
                    time.sleep(.5)

        watch(jobs, 2)
        assert all(row["status"] == "PASS" and row["exact_messages"] == 9 for row in reports.values())
        assert all(reports[f"{cards}_en0"]["wrong_row_formula"] == "UNSAT" for cards in (29, 30, 31))
        assert reports["archive_fi1"]["text_sha256"] == reference["expected"]
        entry = plan["cases"]["29_fi1"]
        watch([run_job("short_fi1", entry, 300, plan["text_limit"], WORK)], 1)
        raw = reports.pop("short_fi1")
        records = candidates(raw, 300, plan["watchdog_bytes"])
        assert records and raw["replay_rejections"] == 0
        result = assess(entry, records, plan, include_text=False)
        result.update(first_certificate_seconds=records[0]["seconds"] + raw["solver_startup_seconds"],
                      status=raw["status"], output=pin(result_path(WORK, "short_fi1")))
        checkpoint("STAGE0", status="PASS", supplied_key_messages=108, checks=reports,
                   archived_certificate=archive, short_fi1=result, timings=timings)
    except BaseException as error:
        for name, child in active.items():
            timings[name] = child.poll("interrupted")
        checkpoint("STAGE0", status="FAIL", reason=repr(error), checks=reports, timings=timings)
        raise


if __name__ == "__main__":
    if sys.argv[1:2] == ["--supplied"]:
        supplied_key(*sys.argv[2:])
    else:
        setup()
        if not START.exists():
            # The initial observation preceded setup on this owner-declared nonsleeping Mac.
            from datetime import datetime
            start = datetime.fromisoformat("2026-11-20T21:38:34+00:00")
            elapsed = (datetime.fromisoformat(utc()) - start).total_seconds()
            write(START, dict(utc=start.isoformat(), awake_origin=awake() - elapsed,
                              free_bytes=148800000 * 1024, free_bytes_at_record=shutil.disk_usage(WORK).free,
                              hard_limit_seconds=9000, awake_clock="CLOCK_UPTIME_RAW"))
        handle_signals(defer=False)
        stage0()
