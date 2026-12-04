#!/usr/bin/env python3
"""Run the sealed W272 qualification in four stages with a paired CPU budget."""

import argparse
import hashlib
import math
import resource
import signal
import subprocess
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from fixtures import (
    ALPHABET, ARMS, BANK, BANK_SIZE, BULK, CAP, GRIMM, HORIZONS, NOTE, PLAN, READERS, RESULT, ROOT,
    SEEDS, SIZE, TOYS, WIDTH, audit_plant, frozen_bank, menu, model, prepare, select_indices, verify_bank,
)
from forecast import certify, toy_cases
import engine
from exact import NODE_CAP
from run import file_pin, json_bytes, load, save

engine.BULK = BULK
STAGES = ("prepare", "fit", "forecast", "score")
INPUTS = (
    GRIMM,
    "scripts/tier1_affine_rank_insertion.py", "scripts/tier1_insertion_crib_projection.py",
    *(f"scripts/work/W122/{name}.py" for name in (
        "model", "oracle", "slots", "run", "force", "natural_library", "wrong_extension", "continuation",
    )),
    *(f"scripts/work/W240/{name}" for name in ("source.py", "engine.py", "exact.py", "menu.c", "study.py", "stress.py")),
    "scripts/work/W256/prose.py", "scripts/work/W256/audit.py",
    *(f"scripts/work/W272/{name}.py" for name in ("fixtures", "forecast", "study")),
)


def initialize():
    began = time.process_time()
    fixed = NOTE.read_text().split("## Test as fixed before running\n", 1)[1].split("\n## What was run\n", 1)[0]
    save(RESULT / "protocol.json", {
        "files": {path: file_pin(ROOT / path) for path in INPUTS},
        "fixed_note_sha256": hashlib.sha256(fixed.encode()).hexdigest(),
        "native": file_pin(BULK / "menu.so"), "python": sys.version, "seeds": list(SEEDS),
        "toy_seeds": list(TOYS), "cpu_cap_seconds": CAP, "query_node_cap": NODE_CAP,
        "schedule_representatives": len(menu()), "menu_sha256": hashlib.sha256(json_bytes(menu())).hexdigest(),
        "eye_data": False,
    })
    toy_start = time.process_time()
    counts = toy_cases()
    save(RESULT / "toy.json", {"counts": counts, "cpu_seconds": time.process_time() - toy_start})
    bank = frozen_bank()
    assert len(bank["entries"]) == BANK_SIZE
    verify_bank(bank)
    save(BANK, bank)
    pin = file_pin(BANK)
    save(RESULT / "bank.json", {
        "seal": pin, "bins": bank["bins"], "draws": dict(Counter(bank["attempts"])),
        "entries": [{"index": i, "attempt": row["attempt"],
                     "sha256": hashlib.sha256(json_bytes(row["opening"])).hexdigest()}
                    for i, row in enumerate(bank["entries"])],
        "cpu_seconds_including_toys": time.process_time() - began,
    })
    save(PLAN, {"bank": pin, "indices": select_indices()})
    print(f"Sealed {len(bank['entries'])} openings and qualified {counts['packets']} toy banks", flush=True)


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
        checks[arm] = engine.binding_replays(bank, wire, menu(), fits, SIZE, READERS)
        records[arm] = fits
    if "clone" in records:
        assert records["clone"]["separate"] == records["present"]["separate"]
    save(path / "fit.sealed.json.gz", {"prefix": file_pin(prefix_file), "fits": records, "checks": checks})


def forecast(path, seed):
    prefix_file, fit_file, hold_file = (path / name for name in ("prefix.json.gz", "fit.sealed.json.gz", "hold.json.gz"))
    prefix, fitted, held = (load(file) for file in (prefix_file, fit_file, hold_file))
    assert fitted["prefix"] == file_pin(prefix_file) and prefix["bank"] == file_pin(BANK)
    bank = [engine.encode(row["opening"], ALPHABET) for row in load(BANK)["entries"]]
    records = {}
    for arm in ARMS:
        if arm not in held:
            continue
        results = {}
        for horizon in HORIZONS:
            following = [row[:horizon - WIDTH] for row in held[arm]]
            results[str(horizon)] = certify(
                bank, prefix["wires"][arm], following, menu(), fitted["fits"][arm], SIZE, READERS
            )
        records[arm] = results
    if "clone" in records:
        for horizon in map(str, HORIZONS):
            for field in ("forecast",):
                assert records["present"][horizon]["separate"][field] == records["clone"][horizon]["separate"][field]
            for plant, clone in zip(records["present"][horizon]["separate"]["memberships"],
                                    records["clone"][horizon]["separate"]["memberships"]):
                assert all(plant.get(field) == clone.get(field)
                           for field in ("member", "schedule_index", "state", "rows", "unknown_cells"))
    save(path / "forecast.sealed.json.gz", {"fit": file_pin(fit_file), "hold": file_pin(hold_file), "results": records})


def first_difference(pairs):
    return min((cell for _, cell, claimed, actual in pairs if claimed != actual), default=None)


def grade(rows, actual, shift=0):
    entries = [(panel, WIDTH + shift + cell + 1, guess, truth)
               for panel, (guesses, source) in enumerate(zip(rows, actual))
               for cell, (guess, truth) in enumerate(zip(guesses, source)) if guess is not None]
    correct = [row for row in entries if row[2] == row[3]]
    return {
        "forecast_cells": len(entries), "correct": len(correct), "wrong": len(entries) - len(correct),
        "correct_bodies": len({row[0] for row in correct}), "first_wrong": first_difference(entries),
        "wrong_cells": [{"body": model.NAMES[panel], "cell": cell, "forecast": ALPHABET[guess], "truth": ALPHABET[truth]}
                        for panel, cell, guess, truth in entries if guess != truth],
        "fragments": ["".join("·" if p is None else ALPHABET[p] for p in row) for row in rows],
    }


def arm_metrics(fitted, forecasts, bank, code, truth_index, arm, planted_schedule):
    actual = [row[WIDTH:HORIZONS[-1]] for row in code]
    output = {}
    for mode in engine.MODES:
        fits = fitted[mode]
        members = [i for i, schedules in enumerate(fits) if schedules]
        if truth_index is not None and (arm != "clone" or mode == "separate"):
            assert planted_schedule in fits[truth_index]
        metrics = {
            "members": [{"index": i, "schedules": fits[i]} for i in members],
            "sole_true": truth_index is not None and members == [truth_index],
            "sole_wrong": len(members) == 1 and members[0] != truth_index,
            "truth_survives": truth_index in members,
            "wrong_members": sum(i != truth_index for i in members),
            "first_opener_disagreement": None, "opening_hamming": None,
            "horizons": {},
        }
        if metrics["sole_wrong"]:
            wrong = engine.encode(bank[members[0]]["opening"], ALPHABET)
            pairs = [(panel, cell + 1, p, q) for panel, (candidate, actual_row) in enumerate(zip(wrong, code))
                     for cell, (p, q) in enumerate(zip(candidate, actual_row))]
            metrics["first_opener_disagreement"] = first_difference(pairs)
            metrics["opening_hamming"] = sum(p != q for _, _, p, q in pairs)
        for horizon in HORIZONS:
            selected = forecasts[str(horizon)][mode]
            rows = selected["forecast"]
            records = selected["memberships"]
            assert {(row["member"], row["schedule_index"]) for row in records} == {
                (member, index) for member in members for index in fits[member]
            }
            statuses = Counter(row["state"] for row in records)
            work = Counter()
            for row in records:
                work.update(row["stats"])
            width = horizon - WIDTH
            overall = grade(rows, [row[:width] for row in actual])
            blocks = [grade([row[shift:shift + 8] for row in rows], [row[shift:shift + 8] for row in actual], shift)
                      for shift in range(0, width, 8)]
            metrics["horizons"][str(horizon)] = {
                "all": overall, "blocks": blocks, "statuses": statuses, "work": work,
                "unknown_cells": sum(row.get("unknown_cells", 0) for row in records),
                "supported": overall["correct"] >= 8 and overall["correct_bodies"] >= 3 and not overall["wrong"],
            }
        output[mode] = metrics
    return output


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
        records[arm] = arm_metrics(fitted["fits"][arm], forecasts["results"][arm], bank["entries"],
                                   code, plant["index"], arm, menu().index(tuple(plant["schedule"])))
    save(path / "score.json", {
        "seed": seed, "arms": records, "source_attempts": {arm: row["attempts"] for arm, row in answers.items()},
        "truth_index": answers["present"].get("index"), "checks": fitted["checks"], "pins": pins,
        "complete_keys": {arm: 9 if arm == "clone" else 1 for arm in records},
        "full_body_cells_replayed_per_orientation": sum(model.LENGTHS) * len(records),
    })


OPERATIONS = dict(zip(STAGES, (prepare, fit, forecast, score)))


class CpuCap(Exception):
    pass


def cap_alarm(signum, frame):
    raise CpuCap()


def ticket(seed):
    return BULK / f"ticket-{seed}"


def run_worker(stage, seed):
    path = ticket(seed)
    path.mkdir(exist_ok=True)
    elapsed = sum(load(path / f"{phase}.time.json")["cpu_seconds"] for phase in STAGES[:STAGES.index(stage)])
    started_cpu = time.process_time()
    started_wall = time.monotonic()
    remaining = CAP - elapsed - started_cpu
    if remaining <= 0:
        return 124
    signal.signal(signal.SIGPROF, cap_alarm)
    signal.setitimer(signal.ITIMER_PROF, remaining)
    resource.setrlimit(resource.RLIMIT_CPU, (math.ceil(started_cpu + remaining), math.ceil(started_cpu + remaining) + 1))
    try:
        OPERATIONS[stage](path, seed)
    except CpuCap:
        return 124
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    cpu = time.process_time()
    if cpu + elapsed > CAP:
        return 124
    save(path / f"{stage}.time.json", {"cpu_seconds": cpu, "wall_seconds": time.monotonic() - started_wall})
    return 0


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


def aggregate(rows, arm, mode):
    records = [row["arms"][arm][mode] for row in rows if arm in row["arms"]]
    count = Counter()
    for record in records:
        count["available"] += 1
        count["empty"] += not record["members"]
        count["sole_true"] += record["sole_true"]
        count["sole_wrong"] += record["sole_wrong"]
        count["multiple"] += len(record["members"]) > 1
        count["wrong_members"] += record["wrong_members"]
        count["wrong_sole_first_opening_disagreement_at_20_or_later"] += (
            (record["first_opener_disagreement"] or 0) >= 20
        )
    horizons = {}
    for horizon in map(str, HORIZONS):
        stats, work, statuses, block_totals = Counter(), Counter(), Counter(), [Counter() for _ in range((int(horizon) - WIDTH) // 8)]
        for record in records:
            result = record["horizons"][horizon]
            stats["supported"] += result["supported"]
            stats["unknown_cells"] += result["unknown_cells"]
            for field in ("forecast_cells", "correct", "wrong"):
                stats[field] += result["all"][field]
            statuses.update(result["statuses"])
            work.update(result["work"])
            for totals, block in zip(block_totals, result["blocks"]):
                for field in ("forecast_cells", "correct", "wrong"):
                    totals[field] += block[field]
                totals["full_eight_cell_panels"] += sum("·" not in cells for cells in block["fragments"])
            if record["sole_wrong"]:
                stats["wrong_singletons_proved_feasible"] += result["statuses"].get("feasible", 0) > 0
                stats["wrong_singletons_first_error_in_cells_33_to_40"] += (result["all"]["first_wrong"] or 0) >= 33
        horizons[horizon] = {"counts": stats, "statuses": statuses, "work": work, "blocks": block_totals}
    return {"counts": count, "horizons": horizons}


def summarize():
    rows, incomplete = [], []
    for seed in SEEDS:
        path = ticket(seed)
        if (path / "cap.json").exists():
            incomplete.append({"seed": seed, **load(path / "cap.json")})
            continue
        row = load(path / "score.json")
        row["timing"] = {stage: load(path / f"{stage}.time.json") for stage in STAGES}
        rows.append(row)
        if set(row["arms"]) != set(ARMS):
            incomplete.append({"seed": seed, "unavailable": sorted(set(ARMS) - set(row["arms"]))})
    totals = {arm: {mode: aggregate(rows, arm, mode) for mode in engine.MODES} for arm in ARMS}
    present, absent = totals["present"]["shared"], totals["absent"]["shared"]
    qualified = (not incomplete and present["counts"]["sole_true"] >= 18 and absent["counts"]["sole_wrong"] <= 2
                 and present["horizons"]["40"]["counts"]["supported"] >= 16
                 and not any(group["horizons"][str(h)]["counts"]["wrong"] for group in (present, absent) for h in HORIZONS))
    checks = Counter()
    for row in rows:
        for details in row["checks"].values():
            checks.update(details)
    comparisons = sum(len(row["arms"]) for row in rows) * BANK_SIZE * len(menu())
    save(RESULT / "primary.json", {
        "qualified": qualified, "totals": totals, "incomplete": incomplete, "rows": rows,
        "menu_comparisons_per_route": comparisons, "binding_replays": checks,
        "cpu_seconds_completed_tickets": sum(d["cpu_seconds"] for row in rows for d in row["timing"].values()),
        "full_body_cells_replayed_per_orientation": sum(row["full_body_cells_replayed_per_orientation"] for row in rows),
        "bank_seal": file_pin(BANK), "index_seal": file_pin(PLAN),
    })
    print("qualification", qualified, "present", present["counts"], "absent", absent["counts"], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("run", *STAGES, "init", "summarize"))
    parser.add_argument("--seed", type=int, choices=SEEDS)
    args = parser.parse_args()
    if args.seed is not None:
        return run_worker(args.stage, args.seed)
    if args.stage in ("init", "run"):
        initialize()
    for stage in STAGES:
        if args.stage in (stage, "run"):
            with ThreadPoolExecutor(max_workers=2) as pool:
                list(pool.map(lambda seed: launch(stage, seed), SEEDS))
    if args.stage in ("summarize", "run"):
        summarize()
    return 0


if __name__ == "__main__":
    sys.exit(main())
