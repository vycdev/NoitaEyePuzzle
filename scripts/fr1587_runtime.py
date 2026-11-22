"""Single-thread solver watchdog and awake-time receipts for step 1587."""
from dataclasses import dataclass
from datetime import datetime
from hashlib import sha256
from pathlib import Path
import ctypes
import os
import shutil
import signal
import subprocess
from time import sleep

from fm1577_common import GIB, PYTHON, ROOT, awake, read, replay, utc, write
from wl1585_runtime import available
from wr1580_runtime import resident

WORK = ROOT / "generated/fr1587"
OUT = ROOT / "results/w4freeread29_1587_20261122"
INPUT = ROOT / "generated/wr1580/inputs"
REFUTER = ROOT / "results/w4readers29_1580_20261122"
PRIOR = ROOT / "results/w4layout29_1585_20261122"
LIMIT = 12_600
RESERVE = 180
MEMORY = 4 * GIB
WORKER = ROOT / "scripts/fr1587_worker.py"


class SoundnessAlarm(RuntimeError):
    pass


def setup():
    for leaf in ("tmp", "cache", "runs", "packets"):
        (WORK / leaf).mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    os.environ.update({name: str(WORK / "tmp") for name in ("TMPDIR", "TMP", "TEMP")})
    os.environ.update(PYTHONHASHSEED="0", PYTHONDONTWRITEBYTECODE="1",
                      XDG_CACHE_HOME=str(WORK / "cache"), VECLIB_MAXIMUM_THREADS="1")
    for name in ("OMP", "OPENBLAS", "MKL", "NUMEXPR", "BLIS", "RAYON"):
        os.environ[f"{name}_NUM_THREADS"] = "1"
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    signal.signal(signal.SIGTERM, stop)


def stop(*_):
    raise InterruptedError("Step 1587 controller received SIGTERM")


def initialize(start_utc, initial_df_kib):
    now = awake()
    delta = (datetime.fromisoformat(utc()) - datetime.fromisoformat(start_utc)).total_seconds()
    write(OUT / "START.json", dict(start_utc=start_utc, awake_origin=now-delta,
                                  origin_calibration="UTC/uptime alignment on the always-awake Mac",
                                  clock="CLOCK_UPTIME_RAW", limit_seconds=LIMIT,
                                  start_disk_free_bytes=initial_df_kib*1024))


def elapsed():
    return awake() - read(OUT / "START.json")["awake_origin"]


def remaining():
    return LIMIT - elapsed()


def disk():
    free = shutil.disk_usage(WORK).free
    if free < 6 * GIB:
        raise OSError("Free disk is below six GiB")
    return free


def checkpoint(name, **data):
    spent = elapsed()
    write(OUT / (name + ".json"), dict(utc=utc(), awake_seconds=spent,
          remaining_seconds=LIMIT-spent, free_disk_bytes=shutil.disk_usage(WORK).free, **data))
    print(name, data.get("status", ""), f"{spent:.2f}s", flush=True)


def pin(path):
    body = path.read_bytes()
    return dict(path=str(path.relative_to(ROOT)), bytes=len(body), sha256=sha256(body).hexdigest())


@dataclass(frozen=True)
class Job:
    tag: str
    arm: str
    cap: float
    packet: Path

    @property
    def output(self):
        return WORK / "runs" / (self.tag + ".json")


@dataclass
class Running:
    job: Job
    proc: subprocess.Popen
    start: float
    launched: str
    free_memory: int
    free_disk: int
    peak: int = 0


def collect(run, reason=None, ready=None):
    if ready is None:
        run.proc.kill()
        _, status, usage = os.wait4(run.proc.pid, 0)
    else:
        _, status, usage = ready
    run.proc.returncode = os.waitstatus_to_exitcode(status)
    seconds = awake()-run.start
    peak = max(run.peak, usage.ru_maxrss)
    payload = read(run.job.output) if run.job.output.exists() else {}
    certificate = payload.pop("certificate", None)
    status = payload.get("status")
    if reason:
        status = reason
    elif peak >= MEMORY:
        status = "MEMORY_CAP"
    elif run.proc.returncode or not status:
        status = "ERROR"
    elif status == "CAPPED":
        status = "TIME_CAP"
    row = dict(tag=run.job.tag, arm=run.job.arm, packet=pin(run.job.packet), status=status,
               budget_seconds=run.job.cap, awake_seconds=seconds,
               cpu_seconds=usage.ru_utime+usage.ru_stime, peak_rss_bytes=peak,
               launched_utc=run.launched, finished_utc=utc(), exit_code=run.proc.returncode,
               reaped=True, free_plus_inactive_bytes=run.free_memory, free_disk_bytes=run.free_disk,
               solver=payload)
    if status == "SAT":
        assert certificate is not None
        packet = read(run.job.packet)
        readers = certificate["readers"]
        assert packet["sites"] is None or packet["sites"] == readers
        assert replay(packet | {"sites": readers}, certificate, "W4") == 9
        path = OUT / f"CERT_{run.job.tag}.json"
        write(path, certificate)
        row.update(certificate=pin(path), replayed_messages=9)
    write(WORK / "runs" / f"{run.job.tag}.receipt.json", row)
    print(f"Finished {run.job.tag} {status} awake {seconds:.2f}s CPU {row['cpu_seconds']:.2f}s",
          flush=True)
    return row


def run_jobs(jobs, deadline, race=False, shuffle=False):
    """Run a bounded batch. Wait for readable outcomes before launching siblings."""
    assert 0 < len(jobs) <= 2
    pending = list(jobs)
    active, results = {}, {}
    memory_retry = 0
    winner = None
    try:
        while active or pending:
            for name, child in list(active.items()):
                ready = os.wait4(child.proc.pid, os.WNOHANG)
                reason = None
                if not ready[0]:
                    child.peak = max(child.peak, resident(child.proc.pid))
                    if winner:
                        reason = "PEER_CERTIFIED"
                    elif child.peak >= MEMORY:
                        reason = "MEMORY_CAP"
                    elif awake() >= deadline:
                        reason = "DEADLINE"
                    elif awake()-child.start >= child.job.cap:
                        reason = "TIME_CAP"
                    else:
                        continue
                    ready = None
                del active[name]
                results[name] = collect(child, reason, ready)
                if results[name]["status"] == "SAT":
                    if shuffle:
                        raise SoundnessAlarm(name)
                    if race:
                        winner = name
            if pending and (not active or awake() >= memory_retry):
                job = pending[0]
                if winner:
                    pending.pop(0)
                    results[job.tag] = dict(tag=job.tag, arm=job.arm, status="PEER_CERTIFIED_NOT_LAUNCHED")
                elif awake() + job.cap > deadline:
                    pending.pop(0)
                    results[job.tag] = dict(tag=job.tag, arm=job.arm, status="DEADLINE_NOT_LAUNCHED")
                else:
                    memory = available()
                    if not active or memory >= 10 * GIB:
                        pending.pop(0)
                        free_disk = disk()
                        if job.output.exists():
                            raise FileExistsError(job.output)
                        start, launched = awake(), utc()
                        with (WORK / "tmp" / (job.tag + ".log")).open("w") as log:
                            child = subprocess.Popen([PYTHON, "-B", WORKER, job.arm, job.packet,
                                                      job.output, str(start), str(job.cap)],
                                                     stdout=log, stderr=subprocess.STDOUT)
                        active[job.tag] = Running(job, child, start, launched, memory, free_disk)
                        print(f"Started {job.tag} up to {job.cap}s with {memory/GIB:.2f} GiB free+inactive",
                              flush=True)
                    else:
                        memory_retry = awake()+5
            if active:
                sleep(.25)
    finally:
        for child in active.values():
            ready = os.wait4(child.proc.pid, os.WNOHANG)
            collect(child, "CONTROLLER_STOP", ready if ready[0] else None)
    return [results[job.tag] for job in jobs]
