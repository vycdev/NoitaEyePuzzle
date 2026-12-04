#!/usr/bin/env python3
"""Fresh fixed-bank qualification with faster audits of separate resets."""

import argparse
import hashlib
import importlib.util
import itertools
import signal
import subprocess
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

import fixtures
from fixtures import (
    ALPHABET, ARMS, BANK, BANK_SIZE, BULK, CAP, HORIZONS, NOTE, READERS, RESULT, ROOT,
    SIZE, TOYS, WIDTH, anchored, audit_plant, menu, model, prepare, reencrypt, stream,
)
from fast import FastQueries, physical_bindings, separate_forecast
from forecast import brute_plaintext, certify, exhaustive_wire
from run import file_pin, load, save
import engine
import oracle

# W240's exact solver imports its own module named study.
controller = importlib.util.spec_from_file_location("w272_study", ROOT / "scripts/work/W272/study.py")
study = importlib.util.module_from_spec(controller)
controller.loader.exec_module(study)

SEEDS = range(272110, 272134)
DIRECTORY = BULK / "fast"
PLAN = DIRECTORY / "present-indices.private.json"
fixtures.SEEDS, fixtures.PLAN = SEEDS, PLAN


def ticket(seed):
    return DIRECTORY / f"ticket-{seed}"


def fit(path, seed):
    prefix_file = path / "prefix.json.gz"
    prefix = load(prefix_file)
    assert prefix["bank"] == file_pin(BANK)
    bank = [engine.encode(row["opening"], ALPHABET) for row in load(BANK)["entries"]]
    records, checks = {}, {}
    for arm in ARMS:
        if arm not in prefix["wires"]:
            continue
        wire = prefix["wires"][arm]
        fits = engine.census(bank, wire, menu(), SIZE, READERS)
        checks[arm] = physical_bindings(bank, wire, menu(), fits, SIZE, READERS)
        records[arm] = fits
    if "clone" in records:
        assert records["clone"]["separate"] == records["present"]["separate"]
    save(path / "fit.sealed.json.gz", {"prefix": file_pin(prefix_file), "fits": records, "checks": checks})


def forecast(path, seed):
    prefix_file, fit_file, hold_file = (path / name for name in ("prefix.json.gz", "fit.sealed.json.gz", "hold.json.gz"))
    prefix, fitted, held = (load(file) for file in (prefix_file, fit_file, hold_file))
    assert fitted["prefix"] == file_pin(prefix_file) and prefix["bank"] == file_pin(BANK)
    bank = [engine.encode(row["opening"], ALPHABET) for row in load(BANK)["entries"]]
    results = {}
    queries = FastQueries(SIZE, READERS)
    for arm in ARMS:
        if arm not in held:
            continue
        results[arm] = {}
        wire = prefix["wires"][arm]
        trace = fitted["fits"][arm]
        for horizon in HORIZONS:
            following = [row[:horizon - WIDTH] for row in held[arm]]
            only_shared = {"shared": trace["shared"], "separate": [[] for _ in bank]}
            shared = certify(bank, wire, following, menu(), only_shared, SIZE, READERS)["shared"]
            separate = separate_forecast(bank, wire, following, menu(), trace["separate"], queries)
            results[arm][str(horizon)] = {"shared": shared, "separate": separate}
    if "clone" in results:
        for horizon in map(str, HORIZONS):
            primary, clone = (results[arm][horizon]["separate"] for arm in ("present", "clone"))
            assert all(primary[key] == clone[key] for key in primary if key != "work")
    save(path / "forecast.sealed.json.gz", {"fit": file_pin(fit_file), "hold": file_pin(hold_file), "results": results})


def grade_fast(fits, horizons, bank, code, truth, arm, schedule):
    proof = {horizon: {"shared": rows["shared"]} for horizon, rows in horizons.items()}
    for horizon, rows in horizons.items():
        separate = rows["separate"]
        examined = {(row["member"], row["schedule_index"]): row for row in separate["memberships"]}
        enriched = []
        for member, indices in enumerate(fits["separate"]):
            for index in indices:
                observed = examined.get((member, index))
                state = observed["state"] if observed is not None else "unexamined"
                enriched.append({"member": member, "schedule_index": index, "state": state, "stats": {}})
        assert sum(row["state"] == "unexamined" for row in enriched) == separate["unexamined"]
        proof[horizon]["separate"] = {"memberships": enriched, "forecast": separate["forecast"]}
    metrics = study.arm_metrics(fits, proof, bank, code, truth, arm, schedule)
    for horizon, rows in horizons.items():
        stage = metrics["separate"]["horizons"][horizon]
        separate = rows["separate"]
        stage["work"] = separate["work"]
        stage["unknown_cells"] = separate["unknown_cells"]
        stage["proved_ambiguous_cells"] = separate["ambiguous_cells"]
    for result in metrics.values():
        for row in result["members"]:
            row["schedule_count"] = len(row.pop("schedules"))
    return metrics


def score(path, seed):
    names = ("prefix", "hold", "fit.sealed", "forecast.sealed", "answers.private")
    paths = {name: path / f"{name}.json.gz" for name in names}
    pins = {name: file_pin(file) for name, file in paths.items()}
    prefix, held, fitted, forecasts, answers = [load(paths[name]) for name in names]
    assert fitted["prefix"] == pins["prefix"] and forecasts["fit"] == pins["fit.sealed"]
    assert forecasts["hold"] == pins["hold"] and prefix["bank"] == file_pin(BANK)
    bank = load(BANK)
    records = {}
    for arm in ARMS:
        if arm not in prefix["wires"]:
            continue
        plant = answers["present" if arm == "clone" else arm]
        code = audit_plant(plant, bank, arm, prefix["wires"][arm], held[arm])
        records[arm] = grade_fast(fitted["fits"][arm], forecasts["results"][arm], bank["entries"],
                                  code, plant["index"], arm, menu().index(tuple(plant["schedule"])))
    save(path / "score.json", {
        "seed": seed, "arms": records, "source_attempts": {arm: row["attempts"] for arm, row in answers.items()},
        "truth_index": answers["present"].get("index"), "checks": fitted["checks"], "pins": pins,
        "complete_keys": {arm: 9 if arm == "clone" else 1 for arm in records},
        "full_body_cells_replayed_per_orientation": sum(model.LENGTHS) * len(records),
    })


def fast_toys():
    size, readers, width = 5, 3, 4
    keys = list(itertools.permutations(range(size)))
    settings = oracle.menu(size, readers)
    counts = Counter()
    for seed in TOYS:
        rng = stream(seed, "tiny")

        def opening():
            head = tuple(rng.randrange(readers) for _ in range(2))
            return tuple(head + (fork, rng.randrange(readers)) for fork in rng.sample(range(readers), readers))

        bank = []
        while len(bank) < 4:
            rival = opening()
            if rival not in bank:
                bank.append(rival)
        if seed % 2:
            crib = opening()
            while crib in bank:
                crib = opening()
        else:
            crib = rng.choice(bank)
        bodies = [row + tuple(rng.randrange(readers) for _ in range(8)) for row in crib]
        schedule, deck = rng.choice(settings), list(rng.choice(keys))
        native_wire = [reencrypt(row, deck, schedule) for row in bodies]
        clone, _ = anchored(seed, native_wire, size, [2] * readers)
        queries = FastQueries(size, readers)
        for rows, horizon in itertools.product((native_wire, clone), (8, 12)):
            prefix, following = [row[:width] for row in rows], [row[width:horizon] for row in rows]
            exact, fits = exhaustive_wire(bank, prefix, following, settings, keys, readers, counts)
            counts.update(physical_bindings(bank, prefix, settings, fits, size, readers))
            separate = separate_forecast(bank, prefix, following, settings, fits["separate"], queries)
            assert separate["forecast"] == exact["separate"]["forecast"]
            for member, indices in enumerate(fits["separate"]):
                for index in indices:
                    setting = settings[index]
                    for part, first, held in zip(bank[member], prefix, following):
                        solutions = [decoded for key in keys
                                     if (decoded := brute_plaintext(part, first + held, key, setting, readers)) is not None]
                        checks = [(-1, -1), *itertools.product(range(len(held)), range(readers))]
                        for cell, p in checks:
                            expected = any(cell < 0 or tail[cell] != p for tail in solutions)
                            for route in (0, 1):
                                actual, _ = queries.route(bytes(part), bytes(first), bytes(held), bytes(setting), (cell, p), route)
                                assert actual == expected
                                counts["individual_native_checks"] += 1
            counts["aggregate_forecast_comparisons"] += 1
        counts["packets"] += 1
    return counts


def initialize():
    DIRECTORY.mkdir(exist_ok=True)
    fixed = NOTE.read_text().split("### Follow-up 1", 1)[1].split("\n### ", 1)[0].split("\n## Results\n", 1)[0]
    save(RESULT / "fast_protocol.json", {
        "files": {path: file_pin(ROOT / path) for path in (*study.INPUTS, *(f"scripts/work/W272/{name}"
                                                                          for name in ("fast.c", "fast.py", "fast_study.py")))},
        "follow_up_sha256": hashlib.sha256(fixed.encode()).hexdigest(), "native": file_pin(BULK / "fast.so"),
        "bank": file_pin(BANK), "seeds": list(SEEDS), "paired_cpu_cap": CAP, "query_node_cap": 25000,
    })
    start = time.process_time()
    toys = fast_toys()
    save(RESULT / "fast_toy.json", {"counts": toys, "cpu_seconds": time.process_time() - start})
    save(PLAN, {"bank": file_pin(BANK), "indices": stream(272100, "truth-index").sample(range(BANK_SIZE), len(SEEDS))})
    print("Fast independent oracle", toys["packets"], toys["individual_native_checks"], flush=True)


def summarize():
    rows, incomplete = [], []
    for seed in SEEDS:
        path = ticket(seed)
        if (path / "cap.json").exists():
            incomplete.append({"seed": seed, **load(path / "cap.json")})
            continue
        row = load(path / "score.json")
        row["timing"] = {stage: load(path / f"{stage}.time.json") for stage in study.STAGES}
        rows.append(row)
        if set(row["arms"]) != set(ARMS):
            incomplete.append({"seed": seed, "available": sorted(row["arms"])})
    totals = {arm: {mode: study.aggregate(rows, arm, mode) for mode in engine.MODES} for arm in ARMS}
    present, absent = totals["present"]["shared"], totals["absent"]["shared"]
    qualified = (not incomplete and present["counts"]["sole_true"] >= 18 and absent["counts"]["sole_wrong"] <= 2
                 and present["horizons"]["40"]["counts"]["supported"] >= 16
                 and not any(group["horizons"][str(h)]["counts"]["wrong"] for group in (present, absent) for h in HORIZONS))
    audits = Counter()
    for row in rows:
        for checked in row["checks"].values():
            audits.update(checked)
    save(RESULT / "fast.json", {
        "qualified": qualified, "totals": totals, "incomplete": incomplete, "rows": rows, "audits": audits,
        "menu_comparisons_per_route": sum(len(row["arms"]) for row in rows) * BANK_SIZE * len(menu()),
        "cpu_seconds_completed_tickets": sum(d["cpu_seconds"] for row in rows for d in row["timing"].values()),
        "full_body_cells_replayed_per_orientation": sum(row["full_body_cells_replayed_per_orientation"] for row in rows),
        "bank_seal": file_pin(BANK), "index_seal": file_pin(PLAN),
    })
    print("Fast qualification", qualified, "present", present["counts"], "absent", absent["counts"], flush=True)


def launch(stage, seed):
    path = ticket(seed)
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
        study.ticket = ticket
        study.OPERATIONS = dict(zip(study.STAGES, (prepare, fit, forecast, score)))
        return study.run_worker(args.stage, args.seed)
    if args.stage in ("init", "run"):
        initialize()
    for stage in study.STAGES:
        if args.stage in (stage, "run"):
            with ThreadPoolExecutor(max_workers=2) as pool:
                list(pool.map(lambda seed: launch(stage, seed), SEEDS))
    if args.stage in ("summarize", "run"):
        summarize()
    return 0


if __name__ == "__main__":
    sys.exit(main())
