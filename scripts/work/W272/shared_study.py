#!/usr/bin/env python3
"""Fresh W272 qualification with a compiled exact common-reset continuation."""

import argparse
import hashlib
import itertools
import signal
import subprocess
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

import fast_study
import fixtures
from fixtures import ALPHABET, ARMS, BANK, BANK_SIZE, BULK, CAP, HORIZONS, NOTE, READERS, RESULT, ROOT, SIZE, TOYS, WIDTH, anchored, menu, prepare, reencrypt, stream
from fast import FastQueries, separate_forecast
from forecast import brute_plaintext, exhaustive_wire
from shared import ALTERNATIVE_CAP, BASE_CAP, SharedQueries, shared_forecast
from run import file_pin, load, save
import engine
import oracle

SEEDS = range(272410, 272434)
WORK = BULK / "shared"
PLAN = WORK / "present-indices.private.json"
OUT = RESULT / "shared"
fast_study.SEEDS, fast_study.DIRECTORY, fast_study.RESULT, fast_study.PLAN = SEEDS, WORK, OUT, PLAN
fixtures.SEEDS, fixtures.PLAN = SEEDS, PLAN
study = fast_study.study


def forecast(path, seed):
    prefix_file, fit_file, hold_file = (path / n for n in ("prefix.json.gz", "fit.sealed.json.gz", "hold.json.gz"))
    prefix, fitted, held = map(load, (prefix_file, fit_file, hold_file))
    assert fitted["prefix"] == file_pin(prefix_file) and prefix["bank"] == file_pin(BANK)
    bank = [engine.encode(row["opening"], ALPHABET) for row in load(BANK)["entries"]]
    results = {}
    separate_queries = FastQueries(SIZE, READERS)
    for arm in ARMS:
        if arm not in held:
            continue
        results[arm] = {}
        wire = prefix["wires"][arm]
        trace = fitted["fits"][arm]
        earlier = None
        for horizon in HORIZONS:
            following = [row[:horizon - WIDTH] for row in held[arm]]
            exact = shared_forecast(bank, wire, following, menu(), trace["shared"], SIZE, READERS, earlier)
            separate = separate_forecast(bank, wire, following, menu(), trace["separate"], separate_queries)
            results[arm][str(horizon)] = {"shared": exact, "separate": separate}
            earlier = exact
    if "clone" in results:
        for horizon in map(str, HORIZONS):
            primary, clone = (results[arm][horizon]["separate"] for arm in ("present", "clone"))
            assert all(primary[key] == clone[key] for key in primary if key != "work")
    save(path / "forecast.sealed.json.gz", {"fit": file_pin(fit_file), "hold": file_pin(hold_file), "results": results})


def verify_toys():
    size, readers, width = 5, 3, 4
    settings = oracle.menu(size, readers)
    keys = list(itertools.permutations(range(size)))
    stats = Counter()
    for seed in TOYS:
        rng = stream(seed, "shared-toy")

        def opening():
            common = tuple(rng.randrange(readers) for _ in range(2))
            return tuple(common + (p, rng.randrange(readers)) for p in rng.sample(range(readers), readers))

        bank = []
        while len(bank) < 4:
            member = opening()
            if member not in bank:
                bank.append(member)
        if seed % 2:
            crib = opening()
            while crib in bank:
                crib = opening()
        else:
            crib = rng.choice(bank)
        bodies = [row + tuple(rng.randrange(readers) for _ in range(8)) for row in crib]
        schedule, deck = rng.choice(settings), list(rng.choice(keys))
        wire = [reencrypt(row, deck, schedule) for row in bodies]
        clone, _ = anchored(seed, wire, size, [2] * readers)
        for observed in (wire, clone):
            prior = None
            for horizon in (8, 12):
                prefix, held = [row[:width] for row in observed], [row[width:horizon] for row in observed]
                exact, fits = exhaustive_wire(bank, prefix, held, settings, keys, readers, stats)
                forecast = shared_forecast(bank, prefix, held, settings, fits["shared"], size, readers, prior)
                assert forecast["forecast"] == exact["shared"]["forecast"]
                for recorded, expected in zip(forecast["memberships"], exact["shared"]["memberships"]):
                    assert all(recorded.get(field) == expected.get(field) for field in ("member", "state", "rows", "schedule_index"))
                    cribs, setting = bank[recorded["member"]], settings[recorded["schedule_index"]]
                    instance = SharedQueries(cribs, prefix, held, setting, size, readers)
                    legal = []
                    for key in keys:
                        texts = [brute_plaintext(part, first + extra, key, setting, readers)
                                 for part, first, extra in zip(cribs, prefix, held)]
                        if all(row is not None for row in texts):
                            legal.append(texts)
                    checks = [(-1, -1, -1), *itertools.product(range(readers), range(horizon - width), range(readers))]
                    for panel, cell, p in checks:
                        feasible = any(panel < 0 or rows[panel][cell] != p for rows in legal)
                        for route in (0, 1):
                            confirmed, _ = instance.route((panel, cell, p), None, ALTERNATIVE_CAP, route)
                            assert confirmed == feasible
                            stats["independent_shared_queries"] += 1
                    stats.update({"inherited_cells": recorded["stats"].get("inherited_cells", 0),
                                  "inherited_exclusions": recorded["stats"].get("inherited_exclusions", 0)})
                prior = forecast
        stats["packets"] += 1
    return stats


def initialize():
    WORK.mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    fixed = NOTE.read_text().split("### Follow-up 3", 1)[1].split("\n## Results\n", 1)[0]
    paths = (*study.INPUTS, *(f"scripts/work/W272/{name}" for name in (
        "fast.c", "fast.py", "fast_study.py", "shared.c", "shared.py", "shared_study.py",
    )))
    save(OUT / "protocol.json", {
        "files": {path: file_pin(ROOT / path) for path in paths}, "follow_up_sha256": hashlib.sha256(fixed.encode()).hexdigest(),
        "native": file_pin(BULK / "shared.so"), "bank": file_pin(BANK), "seeds": list(SEEDS),
        "paired_cpu_cap": CAP, "shared_node_caps": {"base": BASE_CAP, "alternative": ALTERNATIVE_CAP},
    })
    before = time.process_time()
    results = verify_toys()
    save(OUT / "toy.json", {"counts": results, "cpu_seconds": time.process_time() - before})
    save(PLAN, {"bank": file_pin(BANK), "indices": stream(272400, "truth-index").sample(range(BANK_SIZE), len(SEEDS))})
    print("Common-reset independent oracle", results["packets"], results["independent_shared_queries"], flush=True)


def launch(stage, seed):
    path = fast_study.ticket(seed)
    if (path / "cap.json").exists() or (path / f"{stage}.time.json").exists():
        return
    child = subprocess.run([sys.executable, "-B", __file__, stage, "--seed", str(seed)])
    if child.returncode in (124, -signal.SIGXCPU):
        save(path / "cap.json", {"stage": stage, "cpu_cap": CAP})
        print(stage, seed, "CPU cap", flush=True)
    else:
        child.check_returncode()
        print(stage, seed, f"{load(path / (stage + '.time.json'))['cpu_seconds']:.3f} CPU s", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("run", *study.STAGES, "init", "summarize"))
    parser.add_argument("--seed", type=int, choices=SEEDS)
    args = parser.parse_args()
    if args.seed is not None:
        study.ticket = fast_study.ticket
        study.OPERATIONS = dict(zip(study.STAGES, (prepare, fast_study.fit, forecast, fast_study.score)))
        return study.run_worker(args.stage, args.seed)
    if args.stage in ("init", "run"):
        initialize()
    for stage in study.STAGES:
        if args.stage in (stage, "run"):
            with ThreadPoolExecutor(max_workers=2) as pool:
                list(pool.map(lambda seed: launch(stage, seed), SEEDS))
    if args.stage in ("summarize", "run"):
        fast_study.summarize()
    return 0


if __name__ == "__main__":
    sys.exit(main())
