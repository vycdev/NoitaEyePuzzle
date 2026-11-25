"""Local clock, receipts and single-child limits for the copy-trim pilot."""

from pathlib import Path
import resource
import subprocess
import sys

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, write

WORK = ROOT / "generated/copytrim_1760"
OUT = ROOT / "results/copytrim_1760_20261125"
DEV = ROOT / "generated/copyzero_1759"
MEMORY = 5 << 30


def setup():
    for directory in ("packets", "bin", "runs", "sources"):
        (WORK / directory).mkdir(parents=True, exist_ok=True)
    environment(WORK / "cache")


def remaining(reserve=90):
    start = read(OUT / "START.json")
    seconds = start["start_awake"] + start["hard_awake_seconds"] - awake() - reserve
    if seconds <= 0:
        raise TimeoutError("The 9,000-second awake budget reached the closeout reserve")
    return seconds


def checkpoint(name, **fields):
    start = read(OUT / "START.json")
    row = dict(utc=utc(), awake_seconds=round(awake() - start["start_awake"], 3), **fields)
    if row["awake_seconds"] >= start["hard_awake_seconds"]:
        raise TimeoutError("The 9,000-second awake budget expired")
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), row["awake_seconds"], flush=True)
    return row


def invoke(args, **options):
    free_disk()
    return subprocess.run(args, cwd=ROOT, timeout=remaining(), check=True, **options)


def build_guards():
    for flags, name in (([], "footprint"), (["-dynamiclib", "-DSH1723_LIBRARY"], "footprint.dylib")):
        path = WORK / "bin" / name
        if not path.exists():
            invoke(["clang", "-O2", *flags, "scripts/sh1723_footprint.c", "-o", path])


def worker(label, mode, *arguments, cpu=120, script="cz1759_worker.py"):
    free = free_disk()
    left = remaining()
    log = WORK / "runs" / f"{label}.log"
    output = log.with_suffix(".json")
    bins = WORK / "bin"
    command = [bins / "footprint", str(MEMORY), str(cpu), sys.executable, "-B",
               ROOT / "scripts" / script, bins / "footprint.dylib", str(MEMORY), mode, output, *arguments]
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    began = awake()
    timed_out = False
    with log.open("w") as stream:
        try:
            child = subprocess.run(command, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT,
                                   timeout=left)
        except subprocess.TimeoutExpired:
            timed_out = True
    final = resource.getrusage(resource.RUSAGE_CHILDREN)
    timing = dict(cpu_seconds=round(final.ru_utime - usage.ru_utime
                                   + final.ru_stime - usage.ru_stime, 6),
                  awake_seconds=round(awake() - began, 6), free_bytes=free,
                  requested_footprint_bytes=MEMORY, cpu_limit_seconds=cpu,
                  returncode=None if timed_out else child.returncode)
    if f"FOOTPRINT_ACTIVE {MEMORY}" not in log.read_text():
        raise RuntimeError(f"Pre-exec footprint verification failed for {label}: {timing}; {log}")
    return read(output), timing


def packet_file(label, suffix, directory=WORK):
    return directory / "packets" / f"{label}.{suffix}.json"
