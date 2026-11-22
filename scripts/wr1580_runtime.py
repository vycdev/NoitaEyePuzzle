"""Single-threaded child budgets and durable practice-run receipts."""
import ctypes
import os
from pathlib import Path
import shutil
import signal
import subprocess
from time import sleep

from fm1577_common import GIB, PYTHON, ROOT, awake, read, replay, utc, write
from wr1580_pins import OUT, WORK, stamp
from wr1580_plants import relpin

CLOSEOUT = 180
REFUTE_CAP = 35
PER_LAYOUT_CAP = 1800
PER_PLANT_CPU = 3600
PILOT_CAP = 900
HIDDEN_CAP = 1800
WORKER = ROOT / "scripts/wr1580_refute.py"
LIBPROC = ctypes.CDLL("/usr/lib/libproc.dylib")
LIBPROC.proc_pidinfo.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_uint64,
                                ctypes.c_void_p, ctypes.c_int]


def setup():
    for folder in ("pins", "inputs", "answers", "sources", "runs", "runs/packets", "tmp", "cache"):
        (WORK / folder).mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    os.environ.update({name: str(WORK / "tmp") for name in ("TMPDIR", "TMP", "TEMP")})
    os.environ.update(PYTHONHASHSEED="0", PYTHONDONTWRITEBYTECODE="1",
                      XDG_CACHE_HOME=str(WORK / "cache"), VECLIB_MAXIMUM_THREADS="1",
                      UV_THREADPOOL_SIZE="1")
    for name in ("OMP", "OPENBLAS", "MKL", "NUMEXPR", "BLIS", "RAYON"):
        os.environ[f"{name}_NUM_THREADS"] = "1"
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    signal.signal(signal.SIGTERM, lambda *_: interrupt())


def interrupt():
    raise InterruptedError("Controller received SIGTERM")


def remaining():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"] - awake()


def begin(name, **data):
    if stamp(f"{name}_START", status="RUNNING", **data) <= CLOSEOUT:
        raise TimeoutError(f"{name}: reached the awake-time closeout reserve")
    if shutil.disk_usage(WORK).free < 6 * GIB:
        raise OSError(f"{name}: free disk is below six GiB")


def resident(pid):
    buffer = ctypes.create_string_buffer(256)
    size = LIBPROC.proc_pidinfo(pid, 4, 0, buffer, len(buffer))
    return int.from_bytes(buffer.raw[8:16], "little") if size >= 16 else 0


def job(phase, mode, case, base, layout, cap, gib=4):
    tag = f"{phase}-{case}-{layout['id']}"
    packet = WORK / "runs/packets" / f"{tag}.json"
    output = WORK / "runs" / f"{tag}.json"
    write(packet, base | {"sites": layout["readers"]})
    return dict(tag=tag, mode=mode, case=case, layout=layout["id"], packet=packet, output=output,
                cap=cap, memory_bytes=gib*GIB)


def collect(task, timing):
    output = task["output"]
    sealed = relpin(output) if output.exists() else None
    run = read(output) if sealed else {}
    certificate = run.pop("certificate", None)
    status = run.get("status")
    if timing["watchdog"] == "memory":
        status = "MEMORY_CAP"
    elif timing["watchdog"] == "time" or status == "CAPPED":
        status = "TIME_CAP"
    elif timing["exit_code"] != 0 or not status:
        status = "ERROR"
    receipt = dict(tag=task["tag"], case=task["case"], layout=task["layout"], status=status,
                   timing=timing, solver=run, sealed_output=sealed)
    if certificate is not None:
        with_readers = certificate | {"layout": task["layout"], "readers": read(task["packet"])["sites"]}
        assert replay(read(task["packet"]), with_readers, "W4") == 9
        path = OUT / f"CERT_{task['tag']}.json"
        write(path, with_readers)
        receipt.update(certificate=relpin(path), replayed_messages=9)
    # The full SAT and refuter output has been hashed. Keep a separate compact
    # receipt for recovery if the controller is interrupted between batches.
    write(WORK / "runs" / f"{task['tag']}.receipt.json", receipt)
    return receipt


def launch(tasks):
    assert 1 <= len(tasks) <= 2
    active, timings = {}, {}
    try:
        for task in tasks:
            tag = task["tag"]
            disk = shutil.disk_usage(WORK).free
            if disk < 6 * GIB:
                raise OSError(f"{tag}: free disk is below six GiB")
            cap = min(task["cap"], remaining()-CLOSEOUT)
            if cap < 1:
                raise TimeoutError(f"{tag}: no useful awake time left for the child")
            output = task["output"]
            if output.exists():
                raise FileExistsError(f"Existing sealed or interrupted output for {tag}")
            log = WORK / "tmp" / f"{tag}.log"
            start, launch_utc = awake(), utc()
            command = [PYTHON, "-B", WORKER, task["mode"], task["packet"], output, str(start), str(cap)]
            with log.open("w") as stream:
                proc = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT)
            active[tag] = (proc, start, launch_utc, log, disk, cap, task["memory_bytes"], 0)
        while active:
            for tag, (proc, start, launched, log, disk, cap, mem_limit, peak) in list(active.items()):
                pid, status, usage = os.wait4(proc.pid, os.WNOHANG)
                reason = None
                if not pid:
                    peak = max(peak, resident(proc.pid))
                    if peak >= mem_limit:
                        reason = "memory"
                    elif awake() - start >= cap:
                        reason = "time"
                    else:
                        active[tag] = (proc, start, launched, log, disk, cap, mem_limit, peak)
                        continue
                    proc.kill()
                    _, status, usage = os.wait4(proc.pid, 0)
                proc.returncode = os.waitstatus_to_exitcode(status)
                del active[tag]
                peak = max(peak, usage.ru_maxrss)
                timings[tag] = dict(launched_utc=launched, finished_utc=utc(), budget_seconds=cap,
                                    awake_seconds=awake()-start, cpu_seconds=usage.ru_utime+usage.ru_stime,
                                    peak_rss_bytes=peak, memory_limit_bytes=mem_limit,
                                    watchdog="memory" if peak >= mem_limit else reason,
                                    exit_code=proc.returncode, reaped=True, free_bytes=disk, log=relpin(log))
            if active:
                sleep(.15)
    finally:
        for proc, *_ in active.values():
            proc.kill()
            proc.wait()
    return [collect(task, timings[task["tag"]]) for task in tasks]
