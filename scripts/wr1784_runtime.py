"""Local awake deadline, owned children and compact practice receipts."""

import os
from pathlib import Path
from shutil import copy2
import subprocess
import sys
from time import sleep

from ft1578_runtime import GIB, ROOT, awake, environment, free_disk, interruptible, pin, read, task_info, utc, verify, write
import hw1772_runtime as stock
from se1731_panel import confirm_pushed, git
from sw1777_integrity import good_worker
from wr1784_rule import ASSETS, OUT, SOUND_ROOT, WORK, rank_source, root_source

PRIOR = ROOT / "results/layoutw4_1780_20261125"
PRIOR_WORK = ROOT / "generated/layoutw4_1780"
STARTS, CUTS = stock.STARTS, stock.CUTS
RESERVE = 240


def remaining():
    clock = read(OUT / "START.json")
    return clock["start_awake"] + clock["hard_awake_seconds"] - awake()


def checkpoint(label, **fields):
    left = remaining()
    row = dict(utc=utc(), awake_seconds=round(12600 - left, 3),
               remaining_awake_seconds=round(left, 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, row.get("status"), row["awake_seconds"], flush=True)
    return row


def begin(label):
    if remaining() <= RESERVE:
        raise TimeoutError("Reached the awake time reserved for closeout")
    checkpoint(label + "_START", status="RUNNING", free_bytes=free_disk())


def setup():
    from lw1780_layout import install

    install()
    environment(WORK / "tmp")
    interruptible()
    stock.frozen.SOLVER = WORK / "logs"
    stock.remaining = remaining

    def command(phase, cap, *args):
        memory = 5 * GIB
        worker = (sys.executable, "-B", ROOT / "scripts/wr1784_worker.py", memory, phase, *args)
        guard = "footprint-2400" if cap is not None and cap > 1500 else "sh1723_footprint"
        launcher = ((ASSETS / "proposal-footprint", memory) if cap is None else
                    (ASSETS / guard, memory, cap))
        return list(map(str, (*launcher, *worker)))

    stock.frozen.command = command


def build():
    prior = read(PRIOR / "PINS.json")
    assets = prior["inherited_assets"] | {"w4-root.dylib": prior["adapted_root"]["library"]}
    inherited = []
    for name, spec in assets.items():
        source = ROOT / verify(spec)["path"]
        destination = ASSETS / name
        copy2(source, destination)
        inherited.append(verify(spec, destination))
    source = ASSETS / "sound-root.cpp"
    old_root = ROOT / verify(prior["adapted_root"]["source"])["path"]
    source.write_text(root_source(old_root.read_text()))
    rank = ASSETS / "sound-rank.cpp"
    rank.write_text(rank_source())
    for path, output in ((source, SOUND_ROOT), (rank, ASSETS / "sound-rank.dylib")):
        free_disk()
        subprocess.run(["clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations",
                        "-dynamiclib", "-I", str(ROOT / "scripts"), str(path), "-o", str(output)],
                       check=True, timeout=120)
    return dict(inherited_receipt=pin(PRIOR / "PINS.json"), inherited=inherited,
                built=[pin(p) for p in (source, rank, SOUND_ROOT, ASSETS / "sound-rank.dylib")])


def extend_launcher():
    """Retain the pre-exec XNU memory limit with a higher allowed CPU argument."""
    from w83_1758_build import replace_once

    source = ASSETS / "footprint-2400.c"
    original = (ROOT / "scripts/sh1723_footprint.c").read_text()
    source.write_text(replace_once(original, "seconds <= 1500", "seconds <= 2400"))
    launcher = ASSETS / "sh1723_footprint"
    free_disk()
    target = ASSETS / "footprint-2400"
    subprocess.run(["clang", "-O2", str(source), "-o", str(target)], check=True, timeout=120)
    return dict(source=pin(source), launcher=pin(target), original=pin(launcher))


def wait(job):
    try:
        while (timing := job.poll()) is None:
            sleep(.5)
    finally:
        if job.child.returncode is None:
            job.poll(True)
    good_worker(timing)
    if timing["status"] == "SESSION_LIMIT":
        raise TimeoutError("The reader reached the awake closeout reserve")
    return timing


class BudgetWorker(stock.Worker):
    """Stop close to the charged CPU ceiling even if a kernel signal arrives late."""

    def __init__(self, tag, phase, cap, args, cpu_ceiling):
        self.cpu_ceiling = cpu_ceiling
        super().__init__(tag, phase, cap, args)

    def poll(self, stop=False):
        live_cpu = task_info(self.child.pid)[1] if self.cpu_ceiling is not None else None
        cpu_stop = (live_cpu is not None and live_cpu >= self.cpu_ceiling - 1.0
                    and not stop and remaining() > RESERVE)
        result = super().poll(stop or cpu_stop)
        if result is not None and cpu_stop and result["status"] == "SESSION_LIMIT":
            result.update(status="CPU_CAP", sampled_cpu_at_stop=round(live_cpu, 6))
        return result


def worker(tag, phase, cap, args, *, cpu_ceiling=None):
    if remaining() <= RESERVE:
        raise TimeoutError("Awake limit reached before child launch")
    return BudgetWorker(tag, phase, cap, args, cpu_ceiling)


def export_root(tag, packet, *, old=False):
    destination = WORK / "inputs" / f"{tag}.root.json"
    args = ("B", packet, destination) if old else (packet, destination)
    timing = wait(worker(tag + "-root", "old-root" if old else "root", 100, args))
    root = read(destination)
    assert timing["status"] == "FINISHED" and root["root_complete"], timing
    return destination, timing


def push(title, paths):
    """Push only owned changes, with a pull and rebase before each attempt."""
    if git("diff", "--cached", "--name-only").stdout:
        raise RuntimeError("Unexpected staged files before this step's commit")
    git("add", "-A", "--", *paths)
    subprocess.run([sys.executable, "-B", "scripts/check_artifact_budget.py"], check=True)
    git("commit", "-m", title)
    for _ in range(8):
        git("pull", "--rebase", "origin", "main")
        result = git("push", "origin", "main", check=False)
        if result.returncode == 0:
            return confirm_pushed(next(path for path in paths if path.is_file()))
        print(result.stderr.decode().strip(), flush=True)
        sleep(1)
    raise RuntimeError("Origin rejected eight pull/rebase/push attempts")
