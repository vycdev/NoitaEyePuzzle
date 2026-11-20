"""Run frozen E+P on the paired Noita practice puzzles under an awake clock."""
from datetime import datetime, timezone
from hashlib import file_digest, sha256
from importlib.metadata import version
from pathlib import Path
import ctypes
import json
import os
import shutil
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "generated/sp1515"
OUT = ROOT / "results/stallpair29_1515_20261120"
LB = ROOT / "results/langblind29_1510_20261120"
PYTHON = Path.home() / "eyeloop/venv/bin/python"
LIMIT = 12600
GIB = 1 << 30
CAP = 900
TEXT_CAP = 400
MINIMUM = 1007


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def read(path):
    return json.loads(path.read_bytes())


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    pending = path.with_suffix(path.suffix + ".writing")
    pending.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    pending.replace(path)


def pin(path):
    with path.open("rb") as stream:
        return dict(path=str(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path),
                    bytes=os.fstat(stream.fileno()).st_size, sha256=file_digest(stream, "sha256").hexdigest())


def verify(spec, path=None):
    path = ROOT / spec["path"] if path is None else path
    actual = pin(path)
    assert all(actual[key] == spec[key] for key in ("bytes", "sha256")), (actual, spec)
    return path


def configure():
    for name in ("TMPDIR", "TMP", "TEMP"):
        os.environ[name] = str(WORK / "tmp")
    for name in ("XDG_CACHE_HOME", "PYTHONPYCACHEPREFIX", "CLANG_MODULE_CACHE_PATH"):
        os.environ[name] = str(WORK / "cache")
    for name in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS",
                 "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
        os.environ[name] = "1"
    os.environ.pop("PYTHONPATH", None)
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    sys.dont_write_bytecode = True
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)


def elapsed():
    return awake() - read(OUT / "START.json")["start_awake"]


def headroom(seconds=0):
    free = shutil.disk_usage(WORK).free
    if free < 6 * GIB:
        raise RuntimeError(f"Only {free / GIB:.2f} GiB free, below the 6 GiB launch floor")
    if LIMIT - elapsed() < seconds:
        raise TimeoutError(f"{LIMIT - elapsed():.2f} awake seconds left, {seconds} required")
    return free


def checkpoint(name, **fields):
    spent = elapsed()
    receipt = dict(utc=datetime.now(timezone.utc).isoformat(), awake_seconds=round(spent, 3),
                   remaining_seconds=round(LIMIT - spent, 3), free_bytes=shutil.disk_usage(WORK).free,
                   **fields)
    write(OUT / (name + ".json"), receipt)
    print(name, round(spent, 2), fields.get("status", ""), flush=True)
    return receipt


def child(directory, cap, command, *, cwd=WORK / "solver"):
    from cn1420_run import resident

    free = headroom(cap + 120)
    directory.mkdir(parents=True, exist_ok=False)
    start = awake()
    argv = [str(arg) for arg in command(start)]
    launch = dict(argv=argv, utc=datetime.now(timezone.utc).isoformat(), cap=cap,
                  free_bytes_before=free, rss_limit_bytes=4 * GIB)
    write(directory / "launch.json", launch)
    log = directory / "log"
    peak, reason, usage = 0, None, None
    with log.open("wb") as stream:
        proc = subprocess.Popen(argv, cwd=cwd, stdin=subprocess.DEVNULL, stdout=stream, stderr=stream)
    try:
        while True:
            peak = max(peak, resident(proc.pid))
            pid, status, usage = os.wait4(proc.pid, os.WNOHANG)
            if pid:
                break
            if peak >= 4 * GIB or awake() - start >= cap:
                reason = "memory" if peak >= 4 * GIB else "time"
                proc.kill()
                pid, status, usage = os.wait4(proc.pid, 0)
                break
            time.sleep(.2)
        proc.returncode = os.waitstatus_to_exitcode(status)
    finally:
        if proc.returncode is None:
            proc.kill()
            proc.wait()
    peak = max(peak, usage.ru_maxrss)
    if peak >= 4 * GIB:
        reason = "memory"
    row = dict(launch, reaped=True, returncode=proc.returncode, watchdog=reason,
               awake_seconds=round(awake() - start, 4), peak_rss_bytes=peak, log=pin(log))
    write(directory / "child.json", row)
    return row


def stage0():
    from lo1505_plants import roundtrip

    checkpoint("STAGE0_START", status="RUNNING")
    headroom(300)
    freeze = read(LB / "FREEZE.json")
    binary = verify(freeze["roots"]["search"])
    engine = verify(freeze["engine"])
    versions = dict(python=sys.version.split()[0], pysat=version("python-sat"), numpy=version("numpy"))
    assert versions == read(ROOT / "results/known25_1493_20261120/FREEZE.json")["versions"]
    for spec in freeze["solver_dependencies"]:
        source = verify(spec)
        dest = WORK / "solver/scripts" / source.name
        dest.parent.mkdir(exist_ok=True)
        shutil.copyfile(source, dest)
        verify(spec, dest)
    compare = subprocess.check_output(
        ["git", "show", "67c0e5b66:scripts/ep1490_engine.py"], cwd=ROOT, timeout=30)
    assert sha256(compare).hexdigest() == freeze["engine"]["sha256"]
    round_trip = roundtrip()
    assert round_trip["exact_messages"] == 9 and round_trip["characters"] == 1027
    # These three grade receipts are complete/open. The 1493 fresh intake and
    # all other ungraded packets are outside the stage 0 inventory.
    panels = [
        ("1510", LB / "STAGE2.json"),
        ("1498", ROOT / "results/fresh25_1498_20261120/FRESH_GRADE.json"),
        ("1493-dev", ROOT / "results/known25_1493_20261120/STAGE2.json"),
        ("1493-pilot", ROOT / "results/known25_1493_20261120/STAGE1.json"),
    ]
    inventory = {}
    for panel, receipt in panels:
        rows = read(receipt)["cases"]
        for label, row in rows.items():
            if "null" in label or label == "shuffle":
                continue
            eager = row if panel == "1510" else row["arms"]["eager"]
            correct = eager["best_pool_correct"] if panel == "1510" else eager["best_correct"]
            inventory[panel + "/" + label] = dict(
                panel=panel, case=label, best_correct=correct,
                classification="solve" if correct is not None and correct >= MINIMUM else "stall",
                receipt=str(receipt.relative_to(ROOT)), eager=eager if panel != "1510" else None)
    pilot_inputs = read(LB / "STAGE2_INPUTS.json")["paths"]
    for label in ("p0", "p2"):
        verify(pilot_inputs[label])
    checkpoint("STAGE0", status="PASS", root_binary=pin(binary), engine=pin(engine),
               versions=versions, roundtrip=round_trip, inventory=inventory,
               historical_freeze=pin(LB / "FREEZE.json"))


def root_export(case, directory):
    from cs1464_engine import prefix_packet
    from dataclasses import replace
    from ds1484_packets import graph

    directory.mkdir(parents=True, exist_ok=True)
    base = ROOT / "generated/lb1510/neutral"
    prefix = directory / "prefix.txt"
    root = directory / "root.json"
    # Step 1510 used the stock floor-reader root policy, without an explicit
    # reader argument. The packet still supplies floor readers to E+P.
    prefix_packet(replace(case, lm=str(base / "lm_en.bin"), source_model=str(base / "S_en.bin")),
                  prefix, 60)
    exporter = verify(read(LB / "FREEZE.json")["roots"]["search"])
    timing = child(directory / "root_child", 60, lambda _: [exporter, prefix, root, "root"])
    if timing["returncode"] or timing["watchdog"]:
        raise RuntimeError(f"Root export failed: {timing}")
    raw = read(root)
    assert raw["status"] == "ROOT_COMPLETE"
    assert len(raw["root_domains"]) == (graph(case.packet())[0] + case.a) * case.n
    assert all(0 < mask < (1 << case.n) for mask in raw["root_domains"])
    return root, timing


def solve(label, packet, *, archived_root=None):
    from cl1466_engine import load_case

    directory = WORK / "runs" / label
    saved = directory / "run.json"
    if saved.is_file():
        return read(saved)
    headroom(CAP + 60 + 120)
    case = load_case(packet)
    assert case.n == 29 and case.a == 27 and case.readers == [29*x//27 for x in range(27)]
    assert case.moves == {0: list(range(29))} and not case.names
    root, timing = root_export(case, directory)
    if archived_root:
        assert read(root)["root_domains"] == read(verify(archived_root))["root_domains"]
    output = directory / "pool.json"
    engine = verify(read(LB / "FREEZE.json")["engine"], WORK / "solver/scripts/es1487_engine.py")
    search = child(directory / "search_child", CAP, lambda start: [
        PYTHON, "-B", engine, packet, root, output, start + 899, TEXT_CAP, start, "E+P"])
    row = dict(packet=pin(packet), root=pin(root), root_child=timing, search_child=search,
               output=pin(output) if output.is_file() else None)
    write(saved, row)
    print(label, search["awake_seconds"], search["watchdog"], flush=True)
    return row


def pilot():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_START", status="RUNNING")
    seals = read(LB / "STAGE2_INPUTS.json")["paths"]
    roots = read(LB / "STAGE2_POOLS.json")["cases"]
    runs = {}
    for label, case in (("German1-original", "p0"), ("German2-original", "p2")):
        runs[label] = solve(label, verify(seals[case]), archived_root=roots[case]["root"])
    checkpoint("PILOT_POOLS", status="SEALED", cases=runs)


def interrupt(signum, _):
    raise KeyboardInterrupt(f"Received signal {signum}")


def main():
    configure()
    for name in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
        signal.signal(name, interrupt)
    action, = sys.argv[1:]
    try:
        if action in ("stage0", "pilot"):
            globals()[action]()
        elif action == "report":
            from sp1515_report import report
            report()
        else:
            import sp1515_experiment
            configure()
            getattr(sp1515_experiment, action)()
    except Exception as error:
        checkpoint(action.upper() + "_ERROR", status="ERROR", error=repr(error))
        raise


if __name__ == "__main__":
    sys.modules["sp1515_run"] = sys.modules[__name__]
    main()
