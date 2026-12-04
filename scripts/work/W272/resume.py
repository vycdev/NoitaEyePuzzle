#!/usr/bin/env python3
"""Resume the recorded W272 stages without opening archived evaluator files."""

import argparse
import os
import resource
import signal
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import fast_study
import fixtures
from fixtures import ARMS, BANK, BANK_SIZE, BULK, LENGTHS, RESULT, audit_plant, draw_source, plant, stream
from run import file_pin, load, save

EVALUATOR = BULK / "fast-evaluator"
REGENERATED_PLAN = EVALUATOR / "present-indices.private.json"
INTERRUPTED = (272122, 272123)
PRIMARY_SEEDS = range(272010, 272034)
PRIMARY_REPLAY_CAP = 15


def evaluation_plan():
    return {"bank": file_pin(BANK), "indices": stream(272100, "truth-index").sample(range(BANK_SIZE), 24)}


def score_earlier_forecast(original, seed):
    target = EVALUATOR / original.name
    target.mkdir()
    fixtures.PLAN = REGENERATED_PLAN
    fixtures.prepare(target, seed)
    for name in ("prefix.json.gz", "hold.json.gz"):
        assert file_pin(target / name) == file_pin(original / name), (seed, name)
    for name in ("fit.sealed.json.gz", "forecast.sealed.json.gz"):
        os.link(original / name, target / name)
    fast_study.score(target, seed)
    os.link(target / "score.json", original / "score.json")


def resume_fast():
    for seed in INTERRUPTED:
        path = fast_study.ticket(seed)
        assert (path / "fit.time.json").exists()
        assert not any((path / name).exists() for name in ("forecast.sealed.json.gz", "forecast.time.json", "score.json"))
        save(path / "cap.json", {"stage": "forecast", "reason": "interrupted before resume; spent CPU unknown"})
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(lambda seed: fast_study.launch("forecast", seed), fast_study.SEEDS))
    EVALUATOR.mkdir()
    save(REGENERATED_PLAN, evaluation_plan())
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(launch_score, fast_study.SEEDS))
    fast_study.PLAN = REGENERATED_PLAN
    fast_study.summarize()


def launch_score(seed):
    path = fast_study.ticket(seed)
    if (path / "cap.json").exists():
        return
    assert (path / "forecast.time.json").exists()
    child = subprocess.run([sys.executable, "-B", __file__, "fast-score", "--seed", str(seed)])
    if child.returncode in (124, -signal.SIGXCPU):
        save(path / "cap.json", {"stage": "score", "cpu_cap": fast_study.CAP})
    else:
        child.check_returncode()
    print("fast-score", seed, child.returncode, flush=True)


def replay_primary(seed):
    began = time.process_time()
    resource.setrlimit(resource.RLIMIT_CPU, (PRIMARY_REPLAY_CAP, PRIMARY_REPLAY_CAP + 1))
    bank = load(BANK)
    index = stream(272000, "truth-index").sample(range(BANK_SIZE), 24)[PRIMARY_SEEDS.index(seed)]
    path = BULK / f"ticket-{seed}"
    prefix, hold = load(path / "prefix.json.gz"), load(path / "hold.json.gz")
    assert prefix["bank"] == file_pin(BANK)
    records = {arm: draw_source(seed, arm, bank["entries"], index) for arm in ("present", "absent")}
    for arm, record in records.items():
        if "bodies" in record:
            plant(seed, arm, record)
    checked = {}
    for arm in ARMS:
        source = records["present" if arm == "clone" else arm]
        assert ("bodies" in source) == (arm in prefix["wires"]) == (arm in hold)
        if arm in hold:
            audit_plant(source, bank, arm, prefix["wires"][arm], hold[arm])
            checked[arm] = {"keys": 9 if arm == "clone" else 1, "cells_per_orientation": sum(LENGTHS)}
    cpu = time.process_time() - began
    if cpu > PRIMARY_REPLAY_CAP:
        return 124
    save(BULK / "primary-replay" / f"{seed}.json", {"seed": seed, "checked": checked, "cpu_seconds": cpu})
    return 0


def run_primary_replay():
    out = BULK / "primary-replay"
    out.mkdir()

    def launch(seed):
        child = subprocess.run([sys.executable, "-B", __file__, "replay-case", "--seed", str(seed)])
        if child.returncode in (124, -signal.SIGXCPU):
            return {"seed": seed, "capped": True}
        child.check_returncode()
        return load(out / f"{seed}.json")

    rows = [launch(seed) for seed in PRIMARY_SEEDS]
    save(RESULT / "primary_replay.json", {"rows": rows, "cpu_cap_per_ticket": PRIMARY_REPLAY_CAP, "bank": file_pin(BANK)})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("fast", "fast-score", "replay", "replay-case"))
    parser.add_argument("--seed", type=int)
    args = parser.parse_args()
    if args.stage == "fast-score":
        study = fast_study.study
        study.ticket = fast_study.ticket
        study.OPERATIONS["score"] = score_earlier_forecast
        return study.run_worker("score", args.seed)
    if args.stage == "replay-case":
        return replay_primary(args.seed)
    if args.stage == "fast":
        resume_fast()
    if args.stage == "replay":
        run_primary_replay()
    return 0


if __name__ == "__main__":
    sys.exit(main())
