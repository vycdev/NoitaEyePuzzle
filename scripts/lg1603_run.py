"""Stage entry points for the W4 legal-ending development panel."""

import os
import signal
import sys

for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                 "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[variable] = "1"

from lg1603_preflight import replays
from fm1577_common import read
from lg1603_runtime import (
    OLD, OUT, ROOT, ROOTS, assert_pin, before, checkpoint, old_pins, paths, start, timed,
)


def stage0():
    start()
    before(0)
    try:
        pins = old_pins()
        cases = replays()
        run, toy = timed("grader-toy", 120, "lg1603_preflight.py", "toy")
        assert run["status"] == "PASS" and toy["text_queries"] == 64
    except Exception as error:
        checkpoint("STAGE0", status="STAGE0-FAIL", reason=str(error))
        raise
    checkpoint("STAGE0", status="PASS", pins=pins, cases=cases, toy=toy,
               toy_scope="Same gp1581_grade toy checks, scoped away from the 1581 cohort wrapper")


def stage1():
    if not (OUT / "STAGE1_START.json").exists():
        before(1)
    else:
        before("1_RECHECK")
    fixed_checkpoint = OUT / "STAGE1_FIXED.json"
    if fixed_checkpoint.exists():
        rows = read(fixed_checkpoint)["cases"]
    else:
        rows = {}
        for root in ROOTS:
            cell = f"W4-29-{root}-floor"
            lang, tag, _, _ = paths(cell)
            run, data = timed(f"{root}-fixed", 120, "lg1603_diagnose.py", cell, "fixed")
            old_run = read(OLD / f"RUN_{tag}-steer-{lang}.json")
            old_state = read(ROOT / old_run["output"]["path"])
            old = {k: old_run[k] for k in ("child_count", "elapsed_awake_seconds", "cpu_seconds",
                                          "peak_rss_bytes", "legal_texts_found", "frontier", "lower", "upper")}
            old.update(stat=old_state.get("stat", {}))
            rows[root] = dict(fixed=data, fixed_run=run, original=old)
        checkpoint("STAGE1_FIXED", status="PASS", cases=rows)

    def stored(label):
        path = OUT / f"RUN_{label}.json"
        if not path.exists():
            return None
        run = read(path)
        if run["status"] not in ("SAT", "PASS"):
            return None
        output = ROOT / run["output"]["path"]
        assert_pin(output, run["output"])
        return run, read(output)

    for root in ROOTS:
        cell = f"W4-29-{root}-floor"
        for mode, preferred in (("free", "free-phases"), ("fixed-check", "fixed-check-sample")):
            candidates = [f"{root}-{suffix}" for suffix in (mode, mode+"-repeat", preferred)]
            archived = candidates + ([f"{root}-free-hot"] if mode == "free" else [])
            result = next((saved for label in archived if (saved := stored(label))), None)
            if result is None:
                label = candidates[-1]
                if (OUT / f"RUN_{label}.json").exists():
                    label += "-repeat"
                query = preferred if mode == "free" else mode
                result = timed(label, 120, "lg1603_diagnose.py", cell, query)
            run, data = result
            rows[root][mode] = data
            rows[root][f"{mode}_run"] = run
    control = read(OLD / "A_W4-29-EN0-floor-shuffle.json")
    assert control["status"] == "UNSAT"
    checkpoint("STAGE1", status="PASS", cases=rows, control=dict(
        cell="W4-29-EN0-floor-shuffle", phase_a=control["status"],
        seconds=control["elapsed_awake_seconds"], cpu_seconds=control["cpu_seconds"],
        peak_rss_bytes=control["peak_rss_bytes"]))


def stage2():
    from importlib.metadata import version

    from gp1581_runtime import pin
    from lg1603_runtime import ASSETS

    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    before(2)
    frozen = read(ROOT / "results/steerfour29_1593_20261122/STAGE1.json")
    c1 = read(ROOT / "results/cribpool29_1589_20261122/STAGE0.json")["c1"]
    pins = [row for row in frozen["pins"] if (ROOT / row["path"]).parent == ASSETS]
    assert len(pins) == 4
    c1_pins = [*c1["code"], c1["guards"], c1["freeze"]]
    versions = frozen["versions"]
    assert version("numpy") == versions["numpy"]
    assert version("python-sat") == versions["sat"] and sys.version == versions["python"]
    dependencies = [*frozen["source"], versions["native"]]
    for spec in [*pins, *c1_pins, *dependencies]:
        assert_pin(ROOT / spec["path"], spec)
    run, toy = timed("remedy-toys", 600, "lg1603_toys.py")
    assert run["status"] == toy["status"] == "PASS"
    checkpoint("STAGE2", status="PASS", toy=toy, tables=pins, c1=c1_pins,
               plan=pin(OUT / "PLAN.md"), verified_dependency_pins=len(dependencies),
               versions=versions)


def interrupted(signum, _frame):
    raise SystemExit(128 + signum)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, interrupted)
    signal.signal(signal.SIGINT, interrupted)
    from lg1603_panel import legacy, stage3, stage4

    {"0": stage0, "1": stage1, "2": stage2, "3": stage3, "extra": legacy, "4": stage4}[sys.argv[1]]()
