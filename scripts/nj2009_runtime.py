"""Task-local CPU and awake-time supervision for synthetic joins."""
import shutil
import subprocess
import sys
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, free_disk, pin, read, utc, write
from jl1966_run import receipt
import mf1956_run as guard

OUT = ROOT / "results/noadjjoin_2009_20261128"
WORK = OUT / "generated"
BUILD = WORK / "build"


def checkpoint(name, status, **fields):
    start = read(OUT / "START.json")
    row = dict(status=status, utc=utc(), awake_seconds=round(awake() - start["start_awake"], 3),
               free_bytes=shutil.disk_usage(ROOT).free, **fields)
    write(OUT / f"{name}.json", row)
    print(name, status, row["awake_seconds"], flush=True)


def stage(name):
    free_disk()
    start = read(OUT / "START.json")
    deadline = start["start_awake"] + start["hard_awake_seconds"] - 120
    checkpoint(f"{name}_START", "RUNNING", deadline_awake=deadline)
    if awake() >= deadline:
        raise TimeoutError(f"Awake deadline reached before {name}")
    return deadline


def launch(args, log, deadline, cap):
    free_disk()
    if awake() >= deadline:
        raise TimeoutError("Awake deadline reached before solver launch")
    path, arm = args
    worker = ["sj1999_worker.py", path, BUILD, "0"] if arm == "A" else [
        "nj2009_worker.py", path, BUILD]
    command = [BUILD / "jl1966_limit", str(5 << 30), str(cap), sys.executable, "-B",
               ROOT / "scripts" / worker[0], *worker[1:]]
    with log.open("xb") as stream:
        child = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT, cwd=ROOT)
    return dict(process=child, utc=utc(), start=awake(), peak=0, threads=0,
                stdout=log, cpu_outer=cap)


def run_jobs(jobs, deadline):
    specs = [(tag, (path, arm), path.with_name("worker.log"), cap)
             for tag, (path, arm, cap) in jobs.items()]
    with patch.object(guard, "launch", launch):
        processes = guard.run_batch(specs, deadline)
    rows = {}
    for tag, (path, arm, cap) in jobs.items():
        process = processes[tag]
        row = receipt(path, process, cap)
        key_cpu = read(path.with_name("first_key_cpu.json"))
        if row["witness_count"]:
            assert row["witness_count"] == 1 and key_cpu is not None
            if arm == "B":
                from nj2009_clauses import obeys_n

                key = read(ROOT / row["witnesses"]["path"])[0]
                assert obeys_n(key["sites"], key["separator_row"])
        row.update(arm=arm, first_key_cpu_seconds=key_cpu)
        rows[tag] = row
        print(tag, row["status"], process.get("process_cpu_seconds"), flush=True)
    return rows
