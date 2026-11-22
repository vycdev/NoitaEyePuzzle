"""Own-child watchdog and staged receipts for the free-reader practice runs."""
from dataclasses import dataclass, field
from hashlib import sha256
from pathlib import Path
import ctypes
import os
import shutil
import signal
import subprocess
from time import sleep

from fm1577_common import GIB, PYTHON, ROOT, awake, read, replay, utc, write
from wr1580_runtime import resident

WORK = ROOT / "generated/lf1591"
OUT = ROOT / "results/freelean29_1591_20261122"
INPUT = ROOT / "generated/wr1580/inputs"
PRIOR = ROOT / "results/w4freeread29_1587_20261122"
WORKER = ROOT / "scripts/lf1591_worker.py"
LIMIT = 10800
RESERVE = 120
MEMORY = 4 * GIB


def interrupted(*_):
    raise InterruptedError("FREELEAN29 controller interrupted")


def setup():
    for folder in (OUT, WORK / "tmp", WORK / "cache", WORK / "runs", WORK / "packets"):
        folder.mkdir(parents=True, exist_ok=True)
    (WORK / ".gitignore").write_text("*\n")
    os.environ.update({name: str(WORK / "tmp") for name in ("TMPDIR", "TMP", "TEMP")})
    os.environ.update(PYTHONHASHSEED="0", PYTHONDONTWRITEBYTECODE="1",
                      XDG_CACHE_HOME=str(WORK / "cache"), VECLIB_MAXIMUM_THREADS="1")
    for name in ("OMP", "OPENBLAS", "MKL", "NUMEXPR", "BLIS", "RAYON"):
        os.environ[f"{name}_NUM_THREADS"] = "1"
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    signal.signal(signal.SIGTERM, interrupted)


def origin():
    return read(OUT / "START.json")["awake_origin"]


def pin(path):
    path = Path(path)
    body = path.read_bytes()
    return dict(path=str(path.relative_to(ROOT)), bytes=len(body), sha256=sha256(body).hexdigest())


def free_disk():
    return shutil.disk_usage(WORK).free


def available():
    lines = subprocess.check_output(["/usr/bin/vm_stat"], text=True, timeout=5).splitlines()
    page_size = int(lines[0].split("page size of ")[1].split()[0])
    fields = dict(line.split(":", 1) for line in lines[1:] if ":" in line)
    return page_size * sum(int(fields[name].strip().rstrip("."))
                           for name in ("Pages free", "Pages inactive"))


def checkpoint(name, **fields):
    spent = awake() - origin()
    write(OUT / f"{name}.json",
          dict(utc=utc(), awake_seconds=spent, remaining_seconds=LIMIT-spent,
               free_disk_bytes=free_disk(), **fields))
    print(name, fields.get("status", ""), f"{spent:.2f}s since start", flush=True)


@dataclass(frozen=True)
class Job:
    tag: str
    arm: str
    mode: str
    cap: int
    packet: Path
    extra: Path | None = None

    @property
    def output(self):
        return WORK / "runs" / f"{self.tag}.json"


@dataclass
class Running:
    job: Job
    proc: subprocess.Popen
    start: float
    launched: str
    free_memory: int
    free_disk: int
    peak: int = 0
    next_sample: float = 0
    rss: list = field(default_factory=list)


def collect(run, reason=None, ready=None):
    if ready is None:
        run.proc.kill()
        ready = os.wait4(run.proc.pid, 0)
    _, code, usage = ready
    run.proc.returncode = os.waitstatus_to_exitcode(code)
    payload = read(run.job.output) if run.job.output.exists() else {}
    certificate = payload.pop("certificate", None)
    peak = max(run.peak, usage.ru_maxrss)
    status = reason or payload.get("status", "ERROR")
    if peak >= MEMORY:
        status = "MEMORY_CAP"
    elif run.proc.returncode and not reason:
        status = "ERROR"
    elif status == "CAPPED":
        status = "TIME_CAP"
    row = dict(tag=run.job.tag, remedy=run.job.arm, mode=run.job.mode,
               packet=pin(run.job.packet), status=status, budget_seconds=run.job.cap,
               awake_seconds=awake()-run.start, cpu_seconds=usage.ru_utime+usage.ru_stime,
               peak_rss_bytes=peak, launched_utc=run.launched, finished_utc=utc(),
               exit_code=run.proc.returncode, reaped=True, free_plus_inactive_bytes=run.free_memory,
               free_disk_bytes=run.free_disk, solver=payload)
    if run.job.mode == "diagnose":
        row["rss_samples"] = run.rss
    if status == "SAT":
        packet = read(run.job.packet)
        assert certificate is not None
        count = replay(packet | {"sites": certificate["readers"]}, certificate, "W4")
        assert count == 9
        path = OUT / f"CERT_{run.job.tag}.json"
        write(path, certificate)
        row.update(certificate=pin(path), replayed_messages=count)
    write(WORK / "runs" / f"{run.job.tag}.receipt.json", row)
    print(f"{run.job.tag} {status} {row['awake_seconds']:.2f}s awake, "
          f"{row['cpu_seconds']:.2f}s CPU, {peak/GIB:.3f} GiB", flush=True)
    return row


def run_jobs(jobs, deadline=None):
    assert 0 < len(jobs) <= 2
    deadline = min(deadline or float("inf"), origin()+LIMIT-RESERVE)
    pending, active, results = list(jobs), {}, {}
    next_memory_check = 0
    try:
        while pending or active:
            now = awake()
            for job, run in list(active.items()):
                ready = os.wait4(run.proc.pid, os.WNOHANG)
                reason = None
                if not ready[0]:
                    rss = resident(run.proc.pid)
                    run.peak = max(run.peak, rss)
                    if job.mode == "diagnose" and now >= run.next_sample:
                        run.rss.append([round(now-run.start, 3), rss])
                        run.next_sample += 1
                    if rss >= MEMORY:
                        reason = "MEMORY_CAP"
                    elif now >= deadline:
                        reason = "DEADLINE"
                    elif now-run.start >= job.cap:
                        reason = "TIME_CAP"
                    if not reason:
                        continue
                del active[job]
                results[job] = collect(run, reason, ready if ready[0] else None)
            if pending and (not active or now >= next_memory_check):
                job = pending[0]
                memory = available()
                if not active or memory >= 10 * GIB:
                    pending.pop(0)
                    disk = free_disk()
                    if awake()+job.cap > deadline or disk < 6*GIB:
                        status = "DISK_NOT_LAUNCHED" if disk < 6*GIB else "DEADLINE_NOT_LAUNCHED"
                        results[job] = dict(tag=job.tag, status=status, free_disk_bytes=disk)
                        continue
                    if job.output.exists():
                        raise FileExistsError(job.output)
                    start = awake()
                    environment = os.environ.copy()
                    if job.arm.partition("+")[0] == "space-efficient":
                        environment["MallocSpaceEfficient"] = "1"
                    with (WORK / "tmp" / f"{job.tag}.log").open("w") as log:
                        child = subprocess.Popen([PYTHON, "-B", WORKER, job.arm, job.mode,
                                                  job.packet, job.output, str(start), str(job.cap),
                                                  job.extra or "-"], env=environment,
                                                 stdout=log, stderr=subprocess.STDOUT)
                    active[job] = Running(job, child, start, utc(), memory, disk, next_sample=start)
                    print(f"Started {job.tag} with {job.cap}s budget", flush=True)
                else:
                    next_memory_check = now+5
            if active:
                sleep(.25)
    finally:
        for run in active.values():
            ready = os.wait4(run.proc.pid, os.WNOHANG)
            collect(run, "CONTROLLER_STOP", ready if ready[0] else None)
    return [results[job] for job in jobs]
