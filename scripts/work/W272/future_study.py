#!/usr/bin/env python3
"""Run a fresh bank qualification with verified future-rank bounds."""

import argparse
import ctypes
import hashlib
import signal
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache

import fast_study
import fixtures
import shared
import shared_study
from fixtures import BANK, BANK_SIZE, BULK, CAP, NOTE, RESULT, ROOT, prepare, stream
from run import file_pin, load, save

SEEDS = range(272510, 272534)
WORK = BULK / "future"
PLAN = WORK / "present-indices.private.json"
OUT = RESULT / "future"
study = shared_study.study
fast_study.SEEDS, fast_study.DIRECTORY, fast_study.RESULT, fast_study.PLAN = SEEDS, WORK, OUT, PLAN
fixtures.SEEDS, fixtures.PLAN = SEEDS, PLAN


@lru_cache(maxsize=1)
def native():
    query = ctypes.CDLL(str(BULK / "future.so")).continue_future
    query.argtypes = [ctypes.c_char_p] * 7 + [ctypes.POINTER(ctypes.c_int)] + [ctypes.c_int] * 10
    query.restype = ctypes.c_int
    return query


def initialize():
    WORK.mkdir()
    OUT.mkdir()
    fixed = NOTE.read_text().split("### Follow-up 5", 1)[1].split("<!-- End of Follow-up 5 protocol. -->", 1)[0]
    paths = (*study.INPUTS, *(f"scripts/work/W272/{name}" for name in (
        "fast.c", "fast.py", "fast_study.py", "shared.c", "shared.py", "shared_study.py", "future.c", "future_study.py",
    )))
    save(OUT / "protocol.json", {
        "files": {path: file_pin(ROOT / path) for path in paths}, "follow_up_sha256": hashlib.sha256(fixed.encode()).hexdigest(),
        "native": {name: file_pin(BULK / name) for name in ("menu.so", "fast.so", "future.so")},
        "bank": file_pin(BANK), "seeds": list(SEEDS), "paired_cpu_cap": CAP,
        "shared_node_caps": {"base": shared.BASE_CAP, "alternative": shared.ALTERNATIVE_CAP},
    })
    start = time.process_time()
    counts = shared_study.verify_toys()
    save(OUT / "toy.json", {"counts": counts, "cpu_seconds": time.process_time() - start})
    save(PLAN, {"bank": file_pin(BANK), "indices": stream(272500, "truth-index").sample(range(BANK_SIZE), len(SEEDS))})
    print("Future-rank oracle", counts["packets"], counts["independent_shared_queries"], flush=True)


def launch(stage, seed):
    path = fast_study.ticket(seed)
    if (path / "cap.json").exists():
        return
    child = subprocess.run([sys.executable, "-B", __file__, stage, "--seed", str(seed)])
    if child.returncode in (124, -signal.SIGXCPU):
        save(path / "cap.json", {"stage": stage, "cpu_cap": CAP})
        print(stage, seed, "CPU cap", flush=True)
    else:
        child.check_returncode()
        duration = load(path / f"{stage}.time.json")["cpu_seconds"]
        print(stage, seed, f"{duration:.3f} CPU s", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("init", "run", *study.STAGES))
    parser.add_argument("--seed", type=int, choices=SEEDS)
    args = parser.parse_args()
    shared.native = native
    if args.seed is not None:
        study.ticket = fast_study.ticket
        study.OPERATIONS = dict(zip(study.STAGES, (prepare, fast_study.fit, shared_study.forecast, fast_study.score)))
        return study.run_worker(args.stage, args.seed)
    if args.stage == "init":
        initialize()
        return 0
    assert args.stage == "run"
    if not PLAN.exists():
        initialize()
    for stage in study.STAGES:
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(lambda seed: launch(stage, seed), SEEDS))
    fast_study.summarize()
    return 0


if __name__ == "__main__":
    sys.exit(main())
