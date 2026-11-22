"""Run the committed eager W4 worker one child at a time on development cases."""
import ctypes
import os
from pathlib import Path
import signal
import subprocess
import sys
from time import sleep

from fm1577_common import GIB, PYTHON, awake, utc
from gp1581_grade import committed_freeze, grade_null, grade_plant
from gp1581_pack import DEV, DEVELOPMENT, candidate_layouts, materialize
from gp1581_runtime import OUT, ROOT, WORK, begin, checkpoint, pin, read, resources, setup, write

SOLVER = ROOT / "scripts/fm1577_worker.py"
RUNS = WORK / "runs"
ROOT_CAP, NULL_CAP, WAIT_CAP = 1800, 300, 300
LIBPROC = ctypes.CDLL("/usr/lib/libproc.dylib")
LIBPROC.proc_pidinfo.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_uint64,
                                ctypes.c_void_p, ctypes.c_int]


def resident(pid):
    buffer = ctypes.create_string_buffer(256)
    size = LIBPROC.proc_pidinfo(pid, 4, 0, buffer, len(buffer))
    return int.from_bytes(buffer.raw[8:16], "little") if size >= 16 else 0


def child(packet_path, output, cap, deadline, wait_cap=WAIT_CAP):
    """Supervise just the child we launched, with an awake and a sampled RSS cap."""
    wait_start = awake()
    wait_until = min(wait_start + wait_cap, deadline - cap - 1)
    if wait_start + cap + 1 > deadline:
        return dict(status="SKIPPED_TIME", cap_seconds=cap, launched=False)
    stats = resources()
    while min(stats["disk_free_bytes"], stats["free_plus_inactive_bytes"]) < 6 * GIB:
        if awake() >= wait_until:
            return dict(status="SKIPPED_RESOURCES", cap_seconds=cap, launched=False,
                        resources=stats, waited_seconds=awake() - wait_start)
        sleep(min(10, max(0, wait_until - awake())))
        stats = resources()
    if awake() + cap + 1 > deadline:
        return dict(status="SKIPPED_TIME", cap_seconds=cap, launched=False, resources=stats)
    if output.exists():
        raise FileExistsError(output)
    log = output.with_suffix(".log")
    launched_utc, started = utc(), awake()
    argv = list(map(str, [PYTHON, "-B", SOLVER, "W4", packet_path, output, started, cap, "-", "-"]))
    watchdog, peak = None, 0
    print("Launching", output.stem, cap, "seconds", flush=True)
    with log.open("wb") as stream:
        process = subprocess.Popen(argv, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
        try:
            while True:
                stopped, os_status, usage = os.wait4(process.pid, os.WNOHANG)
                if stopped:
                    break
                peak = max(peak, resident(process.pid))
                if peak >= 4 * GIB or awake() - started >= cap:
                    watchdog = "memory" if peak >= 4 * GIB else "time"
                    process.kill()
                    _, os_status, usage = os.wait4(process.pid, 0)
                    break
                sleep(.2)
            process.returncode = os.waitstatus_to_exitcode(os_status)
        finally:
            if process.returncode is None:
                process.kill()
                process.wait()
    elapsed = awake() - started
    peak = max(peak, usage.ru_maxrss)
    raw = read(output) if output.exists() else {}
    status = raw.get("status", "ERROR")
    if peak >= 4 * GIB or watchdog == "memory":
        status = "MEMORY_CAP"
    elif watchdog == "time" or status == "CAPPED":
        status = "TIME_CAP"
    elif process.returncode != 0 or status not in {"SAT", "UNSAT", "UNSAT_ROOT"}:
        status = "ERROR"
    return dict(status=status, launched=True, cap_seconds=cap, launch_utc=launched_utc,
                finish_utc=utc(), launch_resources=stats, elapsed_seconds=elapsed,
                waited_seconds=started - wait_start, cpu_seconds=usage.ru_utime + usage.ru_stime,
                first_certificate_seconds=raw.get("first_model_seconds"), peak_rss_bytes=peak,
                exit_code=process.returncode, reaped=True, watchdog=watchdog, log=pin(log),
                raw_status=raw.get("status"), initial_cnf=raw.get("initial_cnf"),
                output=pin(output) if output.exists() else None)


def bounded_search(packet, text, label):
    """Use the existing solver for a failed explicit witness, within one query cap."""
    if packet["n"] > 64:
        return "CAP", None  # The pinned worker's prefix bit masks are 64-bit.
    path = WORK / "tmp" / f"equiv-{label}"
    path.mkdir(exist_ok=False, mode=0o700)
    layouts = candidate_layouts(packet["n"], packet["a"], packet["reader_condition"])
    deadline = awake() + ROOT_CAP
    cap = (ROOT_CAP - 10 - 2*len(layouts)) / len(layouts)
    complete = True
    for i, readers in enumerate(layouts):
        query, answer = path / f"in-{i}.json", path / f"out-{i}.json"
        write(query, materialize(packet, text, readers))
        result = child(query, answer, cap, deadline, wait_cap=0)
        if result["status"] == "SAT":
            return "SAT", dict(read(answer)["certificate"], sites=readers)
        complete &= result["status"] in {"UNSAT", "UNSAT_ROOT"}
    return ("UNSAT" if complete else "CAP"), None


def verify_worker():
    freeze = read(ROOT / "results/freemove29_1577_20261122/STAGE1.json")
    for record in freeze["files"]:
        assert pin(ROOT / record["path"]) == record
    from importlib.metadata import version
    import pysolvers
    deps = freeze["dependencies"]
    assert pin(pysolvers.__file__)["sha256"] == deps["native"]["sha256"]
    assert version("python-sat") == deps["python_sat"]
    assert version("numpy") == deps["numpy"]
    return pin(SOLVER)


def stage3():
    plan = committed_freeze()
    assert read(OUT / "STAGE2.json")["status"] == "PASS"
    stage1 = read(OUT / "STAGE1.json")
    deadline = begin(3)
    worker = verify_worker()
    RUNS.mkdir(exist_ok=True, mode=0o700)
    timings, packets = {}, {}
    for label in DEVELOPMENT:
        root = f"W4-29-{label}-floor"
        plant_path = DEV / f"{root}.json"
        answer_path = DEV / f"{root}.answer.json"
        assert pin(plant_path) == stage1["packets"][root] and pin(answer_path) == stage1["answers"][root]
        supplied = read(answer_path)["plaintext"]  # Stage 3 intentionally supplies the whole development text.
        if awake() + ROOT_CAP + NULL_CAP + 5 > deadline and label == "FIdev":
            for name in (root, root + "-shuffle"):
                timings[name] = dict(status="SKIPPED_TIME", launched=False)
            break
        for tag, cap in ((root, ROOT_CAP), (root + "-shuffle", NULL_CAP)):
            packet_path = DEV / f"{tag}.json"
            assert pin(packet_path) == stage1["packets"][tag]
            packet = read(packet_path)
            packets[tag] = packet
            inputs = RUNS / f"{tag}.input.json"
            write(inputs, materialize(packet, supplied, packet["sites"]))
            output = RUNS / f"{tag}.json"
            timings[tag] = child(inputs, output, cap, deadline)
            checkpoint(f"PILOT_{tag}", **timings[tag])
    outputs = {tag: item.get("output") for tag, item in timings.items()}
    seal = checkpoint("PILOT_SEAL", status="SEALED_FOR_GRADING", outputs=outputs, timings=timings)
    grades = {}
    for tag, timing in timings.items():
        raw = {}
        if outputs[tag]:
            file = ROOT / outputs[tag]["path"]
            assert pin(file) == seal["outputs"][tag]
            raw = read(file)
        if tag.endswith("-shuffle"):
            packet = packets.get(tag) or read(DEV / f"{tag}.json")
            grades[tag] = grade_null(packet, raw, timing["status"])
        elif raw.get("certificate"):
            answer_path = DEV / f"{tag}.answer.json"
            key = raw["certificate"]
            grades[tag] = grade_plant(packets[tag], read(answer_path), key, key["plaintext"], 1027)
        else:
            grades[tag] = dict(passed=False, status=timing["status"])
    ready = all(timings[tag]["status"] == "SAT" and grades[tag]["passed"] and grades[tag+"-shuffle"]["silent"]
                for tag in (f"W4-29-{label}-floor" for label in DEVELOPMENT))
    checkpoint("STAGE3", status="COMPLETE", verdict="PACK-READY" if ready else "PACK-HARD",
               solver=worker, plan=plan, seal=pin(OUT / "PILOT_SEAL.json"), timings=timings, grades=grades)


if __name__ == "__main__":
    setup()

    def interrupted(signum, frame):
        raise KeyboardInterrupt(f"Received signal {signum}")

    for sig in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, interrupted)
    stage3()
