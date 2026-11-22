"""Own-child watchdog and staged receipts for the rotation-fixed practice runs."""
from dataclasses import dataclass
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

WORK = ROOT / "generated/rf1594"
OUT = ROOT / "results/freerot29_1594_20261122"
WORKER = ROOT / "scripts/rf1594_worker.py"
LIMIT = 12600
RESERVE = 120
MEMORY = 4 * GIB


def interrupted(*_):
    raise InterruptedError("FREEROT29 controller interrupted")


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
    domains: Path | None = None
    min_free_memory: int = 0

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
    if run.job.mode == "domains" and status == "PASS":
        path = OUT / f"DOMAINS_{run.job.tag}.json"
        write(path, payload)
        row.update(table=pin(path), solver={k: v for k, v in payload.items() if k not in {"pairs", "domains"}})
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


def run_job(job):
    deadline = origin()+LIMIT-RESERVE
    disk = free_disk()
    if disk < 6*GIB:
        return dict(tag=job.tag, status="DISK_NOT_LAUNCHED", free_disk_bytes=disk)
    memory = available()
    disk = free_disk()
    if disk < 6*GIB:
        return dict(tag=job.tag, status="DISK_NOT_LAUNCHED", free_disk_bytes=disk)
    if memory < job.min_free_memory:
        return dict(tag=job.tag, status="MEMORY_NOT_LAUNCHED", free_plus_inactive_bytes=memory)
    if awake()+job.cap > deadline:
        return dict(tag=job.tag, status="DEADLINE_NOT_LAUNCHED", free_disk_bytes=disk)
    if job.output.exists():
        raise FileExistsError(job.output)
    environment = os.environ.copy()
    environment["MallocSpaceEfficient"] = "1"
    with (WORK / "tmp" / f"{job.tag}.log").open("w") as log:
        start = awake()
        child = subprocess.Popen([PYTHON, "-B", WORKER, job.arm, job.mode, job.packet,
                                  job.output, str(start), str(job.cap), job.extra or "-",
                                  job.domains or "-"], env=environment, stdout=log,
                                 stderr=subprocess.STDOUT)
    run = Running(job, child, start, utc(), memory, disk)
    try:
        print(f"Started {job.tag} with {job.cap}s budget", flush=True)
        while True:
            ready = os.wait4(child.pid, os.WNOHANG)
            if ready[0]:
                return collect(run, ready=ready)
            run.peak = max(run.peak, resident(child.pid))
            if run.peak >= MEMORY:
                return collect(run, "MEMORY_CAP")
            seconds_left = min(deadline, start+job.cap)-awake()
            if seconds_left <= 0:
                return collect(run, "TIME_CAP")
            sleep(min(.25, seconds_left))
    finally:
        if child.returncode is None:
            ready = os.wait4(child.pid, os.WNOHANG)
            collect(run, "CONTROLLER_STOP", ready if ready[0] else None)
