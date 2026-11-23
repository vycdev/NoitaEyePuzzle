"""Supervise at most one local puzzle worker and publish stage receipts."""
import os
import shutil
import subprocess
import sys
from time import sleep

from fc1684_common import GIB, LANE3, OUT, PYTHON, ROOT, WORK, awake, checkpoint, pin, read, utc, write

from wd1579_run import resident

START = read(OUT / "START.json")
GLOBAL_STOP = START["start_awake"] + START["hard_awake_seconds"]
MEMORY = 5 * GIB
DISK = 6 * GIB
FALLBACK = LANE3 / "generated/fallback770_1660/tmp"
PROBE = LANE3 / "generated/rung800b_1678/tmp"
CUBE = ROOT / "generated/lengthstaged1649"
CASES = {
    "en770": (FALLBACK / "trial-en0-crop.json",
              "fallback770_1660_20261123/PREFIX_A-trial-en0.json", "first_verified_prefix_seconds"),
    "en780": (PROBE / "probe780-en0-prefix-input.json",
              "rung800b_1678_20261123/PREFIX_probe780-en0.json", "first_verified_awake_seconds"),
    "en31": (CUBE / "inputs/W4-31-EN1649-floor-prefix.json",
             "cubefinish31_1654_20261123/EN31.json", "prefix.time_to_verified_seconds"),
    "fi780": (PROBE / "probe780-fi0-prefix-input.json",
              "rung800b_1678_20261123/PREFIX_probe780-fi0.json", "first_verified_awake_seconds"),
}


def child(tag, entry, stop, *args):
    out = WORK / "outputs" / (tag + ".json")
    log = WORK / "logs" / (tag + ".log")
    stop = min(stop, GLOBAL_STOP - 120)
    free, start, stamp = shutil.disk_usage(WORK).free, awake(), utc()
    if free < DISK or start >= stop - .8:
        return checkpoint("RUN_" + tag, status="DISK_FLOOR" if free < DISK else "TIME_CAP",
                          launched=False, free_disk_bytes=free), {}
    assert not out.exists() and not log.exists(), tag
    env = os.environ | {name: "1" for name in (
        "PYTHONDONTWRITEBYTECODE", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS",
        "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS")}
    env.update({name: str(WORK / "tmp") for name in ("TMPDIR", "TMP", "TEMP")})
    env.update({name: str(WORK / "cache") for name in ("XDG_CACHE_HOME", "PYTHONPYCACHEPREFIX",
                                                      "CLANG_MODULE_CACHE_PATH")})
    argv = [str(x) for x in (PYTHON, "-B", entry, out, stop - .3, *args)]
    print(f"{stamp} launch {tag}", flush=True)
    peak, stop_reason = 0, None
    with log.open("x") as stream:
        process = subprocess.Popen(argv, cwd=ROOT, env=env, stdout=stream, stderr=subprocess.STDOUT)
        reaped = False
        try:
            while True:
                pid, code, usage = os.wait4(process.pid, os.WNOHANG)
                if pid:
                    reaped = True
                    break
                peak = max(peak, resident(process.pid))
                if peak >= MEMORY or awake() >= stop:
                    stop_reason = "MEMORY_CAP" if peak >= MEMORY else "TIME_CAP"
                    process.kill()
                    _, code, usage = os.wait4(process.pid, 0)
                    reaped = True
                    break
                sleep(.15)
        finally:
            if not reaped:
                process.kill()
                _, code, usage = os.wait4(process.pid, 0)
            process.returncode = os.waitstatus_to_exitcode(code)
    output = read(out) if out.exists() else {}
    peak = max(peak, usage.ru_maxrss)
    status = "MEMORY_CAP" if peak >= MEMORY else (
        stop_reason or ("ERROR" if process.returncode else output.get("status", "EXIT")))
    receipt = checkpoint("RUN_" + tag, status=status, launched=True, reaped=True, started=stamp,
                         awake_deadline=stop, started_awake=start, awake_seconds=awake()-start,
                         cpu_seconds=usage.ru_utime+usage.ru_stime, exit=process.returncode,
                         peak_rss_bytes=peak, free_disk_bytes=free,
                         output=pin(out) if output else None)
    print(f"{tag} {status} {receipt['awake_seconds']:.3f}s "
          f"{peak / GIB:.2f} GiB {output.get('sizes', {})}", flush=True)
    if status == "ERROR":
        print(log.read_text()[-4000:], file=sys.stderr, flush=True)
    return receipt, output


def cube_child(tag, mode, stop, packet, arm_path, extra="-"):
    return child(tag, OUT / "fc1684_worker.py", stop, mode, packet, arm_path, extra)


def case_inputs():
    records = {}
    for label, (packet, old, field) in CASES.items():
        old = ROOT / "results" / old
        stock = read(old)
        for name in field.split("."):
            stock = stock[name]
        records[label] = dict(packet=pin(packet), baseline=pin(old), stock_verified_seconds=stock)
    return records


def arm_file(label, depth):
    return WORK / "outputs" / f"{label}-arms-depth{depth}.json"


def census():
    stop = START["start_awake"] + START["stage0_seconds"]
    assert awake() < stop
    inputs = case_inputs()
    checkpoint("STAGE0_START", inputs=inputs, deadline=stop,
               prior_check="Ledger full/complete move mentions inspected. No exact W4 complete-row cubing measurement found.")
    rows = {}
    for i, (label, (packet, _, _)) in enumerate(CASES.items()):
        stage = awake() + (stop - 20 - awake()) / (len(CASES)-i)
        run, result = child("up-" + label, OUT / "fc1684_census.py", stage,
                            packet, 200001, arm_file(label, 1))
        rows[label] = dict(sizes=result.get("sizes"), run=run,
                           stock_formula=result.get("initial_cnf"),
                           frequent=result.get("most_frequent"),
                           static_one=result.get("static_one"), static_two=result.get("static_two"),
                           parity=result.get("stock_propagation_spot_checks"))
        checkpoint("CENSUS", cases=rows, complete=False)
    checkpoint("CENSUS", cases=rows, complete=True)


if __name__ == "__main__":
    if sys.argv[1] == "census":
        census()


def finish_census():
    stop = START["start_awake"] + START["stage0_seconds"]
    assert awake() < stop
    pending = ["en770", "en31", "fi780"]
    for label in pending:
        (WORK / "outputs" / f"{label}-arms-depth1.json").unlink(missing_ok=True)
    for index, label in enumerate(pending):
        packet = CASES[label][0]
        stage = min(awake() + 110, stop - 273) if label == "en770" else (
            awake() + (stop - 8 - awake()) / (len(pending) - index))
        resume = WORK / "outputs/up-en770.json" if label == "en770" else "-"
        reserve = 36 if label == "en770" else 24
        child("finish-" + label, OUT / "fc1684_census.py", stage,
              packet, 200001, arm_file(label, 1), reserve, resume)
        update_census(False)
    update_census(True)


def update_census(finished):
    records = {}
    for label in CASES:
        tags = ["one-" + label, "up-" + label, "finish-" + label]
        runs = {}
        for tag in tags:
            path = WORK / "outputs" / f"{tag}.json"
            if path.exists():
                result = read(path)
                run = OUT / f"RUN_{tag}.json"
                runs[tag] = dict(result=result, receipt=pin(run) if run.exists() else None)
        if not runs:
            continue
        sizes = {}
        for record in runs.values():
            for kind, current in record["result"].get("sizes", {}).items():
                existing = sizes.get(kind)
                if existing is None or (not existing["exact"] and (
                        current["exact"] or current["count"] > existing["count"])):
                    sizes[kind] = current
        records[label] = dict(sizes=sizes, runs=runs)
    return checkpoint("CENSUS", cases=records, complete=finished)


if __name__ == "__main__" and sys.argv[1] == "finish":
    finish_census()
