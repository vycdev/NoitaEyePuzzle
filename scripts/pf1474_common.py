"""Clock, pins and owned worker watchdog for PROOFSEL."""
import ctypes
from dataclasses import dataclass
from hashlib import sha256
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "generated/pf1474"
OUT = ROOT / "results/proofsel_1474_20261119"
START = OUT / "START.json"
LIMIT = 12600
GIB = 1 << 30
PYTHON = "/Users/vycdev/eyeloop/venv/bin/python"
LANE2 = ROOT.with_name("NoitaEyePuzzle-lane2")
LANE3 = ROOT.with_name("NoitaEyePuzzle-lane3")
ASSETS = ROOT / "generated/lf1458/assets"
FE = ROOT / "results/frontentry_1469_20261119"
CL = ROOT / "results/clauselean_1466_20261119"
SG = ROOT / "results/structgate716_1470_20261119"
DISTANCE = 20
PROOF_CAP = 600
FRONT_CAP = 1200

# Set limits before importing modules that can load NumPy.
for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
            "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[key] = "1"
for key in ("TMPDIR", "TMP", "TEMP"):
    os.environ[key] = str(WORK / "tmp")
os.environ["XDG_CACHE_HOME"] = str(WORK / "cache")
os.environ["CLANG_MODULE_CACHE_PATH"] = str(WORK / "cache/clang")
sys.dont_write_bytecode = True

from lb1394_common import awake, load, pin, utc, verify_pin, write
from cn1420_run import resident


def setup():
    for path in (OUT, WORK / "tmp", WORK / "cache"):
        path.mkdir(parents=True, exist_ok=True)
    if not START.exists():
        elapsed_wall = time.time() - 1795104376
        write(START, dict(utc="2026-11-19T16:06:16Z", clock="CLOCK_UPTIME_RAW",
                          awake_clock=awake() - max(0, elapsed_wall), limit_seconds=LIMIT,
                          start_disk_bytes=88_064_000_000, current_disk_bytes=shutil.disk_usage(ROOT).free,
                          step=1474, lane=1))
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)

    def interrupt(signum, frame):
        raise KeyboardInterrupt(f"Received signal {signum}")

    for signum in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(signum, interrupt)


def remaining():
    return LIMIT - (awake() - load(START)["awake_clock"])


def checkpoint(name, **fields):
    left = remaining()
    data = dict(utc=utc(), awake_seconds=LIMIT - left, remaining_seconds=left,
                free_bytes=shutil.disk_usage(ROOT).free, **fields)
    write(OUT / f"{name}.json", data)
    print(name, data.get("status", ""), f"{data['awake_seconds']:.1f}s", flush=True)
    if left <= 0:
        raise TimeoutError("The 12,600-second awake limit was reached")
    return data


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, timeout=60)


def committed(path, rev):
    return git("show", f"{rev}:{path.relative_to(ROOT)}") == path.read_bytes()


def archive_pin(spec, *repos):
    for repo in repos:
        path = repo / spec["path"]
        if path.is_file():
            verify_pin(spec, path)
            return path
    raise FileNotFoundError(spec["path"])


def job(directory, cap, command):
    return Job(directory, cap, command if callable(command) else lambda _: command)


def children(*jobs):
    return supervise(*(_single(item) for item in jobs))


def clean(report):
    if report["returncode"] != 0 or report["watchdog"]:
        raise RuntimeError(f"Required worker failed: {report}")


def digest(data):
    return sha256(data).hexdigest()


@dataclass
class Job:
    directory: Path
    cap: float
    command: object


class Child:
    def __init__(self, item):
        self.directory = item.directory
        free = shutil.disk_usage(ROOT).free
        if free < 6 * GIB:
            raise RuntimeError(f"Disk floor before {self.directory}: {free} bytes free")
        if remaining() < item.cap:
            raise TimeoutError(f"Awake deadline prevents launching {self.directory}")
        self.directory.mkdir(parents=True, exist_ok=False)
        self.began = awake()
        self.launch = dict(argv=list(map(str, item.command(self.began))), cap_seconds=item.cap,
                           free_bytes=free, launched_utc=utc())
        write(self.directory / "launch.json", self.launch)
        with (self.directory / "log").open("wb") as stream:
            self.proc = subprocess.Popen(self.launch["argv"], cwd=ROOT, stdin=subprocess.DEVNULL,
                                         stdout=stream, stderr=stream, process_group=0)
        self.peak, self.next_sample, self.samples = 0, 0, []

    def kill(self):
        try:
            self.proc.kill()
        except ProcessLookupError:
            pass

    def poll(self):
        rss = resident(self.proc.pid)
        self.peak = max(self.peak, rss)
        elapsed = awake() - self.began
        pid, status, usage = os.wait4(self.proc.pid, os.WNOHANG)
        reason = None
        if not pid:
            if self.peak >= 4 * GIB:
                reason = "RSS_4_GiB"
            elif elapsed >= self.launch["cap_seconds"]:
                reason = "AWAKE_TIMEOUT"
            if reason:
                self.kill()
                pid, status, usage = os.wait4(self.proc.pid, 0)
        if pid:
            self.proc.returncode = os.waitstatus_to_exitcode(status)
            self.peak = max(self.peak, usage.ru_maxrss)
            if self.peak >= 4 * GIB:
                reason = "RSS_4_GiB"
        if elapsed >= self.next_sample or pid:
            self.samples.append([round(elapsed, 3), rss, self.peak])
            self.next_sample = elapsed + 1
        if not pid:
            return None
        write(self.directory / "rss.json", self.samples)
        receipt = dict(self.launch, reaped=True, returncode=self.proc.returncode, watchdog=reason,
                       awake_seconds=elapsed, peak_rss_bytes=self.peak,
                       log=pin(self.directory / "log"), rss=pin(self.directory / "rss.json"))
        write(self.directory / "child.json", receipt)
        return receipt

    def stop(self):
        if self.proc.returncode is None:
            self.kill()
            self.proc.wait()


def _single(item):
    return (yield item)


def supervise(*lanes):
    """Advance up to two queues while all owned worker PIDs stay supervised."""
    if not 1 <= len(lanes) <= 2:
        raise ValueError("Expected one or two worker queues")
    active, results = {}, {}

    def advance(index, report):
        try:
            next_job = lanes[index].send(report)
        except StopIteration as done:
            results[index] = done.value
        else:
            active[index] = Child(next_job)

    try:
        for index in range(len(lanes)):
            advance(index, None)
        while active:
            for index, worker in list(active.items()):
                report = worker.poll()
                if report is not None:
                    del active[index]
                    advance(index, report)
            if active:
                time.sleep(.15)
    finally:
        for worker in active.values():
            worker.stop()
    return [results[i] for i in range(len(lanes))]


def verify_key(case, key):
    from rv1454_grade import verify
    packet = dict(crib=[[-1 if x is None else x for x in row] for row in case.crib],
                  ciphertext=case.ciphertext)
    assert tuple(key.get("readers", case.readers)) == tuple(case.readers)
    return verify(dict(key, readers=case.readers), packet, "clamped")
