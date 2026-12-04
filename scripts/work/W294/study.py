#!/usr/bin/env python3
"""Staged, CPU-budgeted W294 comparison and fresh crib qualification."""

import argparse
import hashlib
import importlib.util
import math
import resource
import signal
import subprocess
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache

from solver import BANK, BULK, NOTE, RESULT, ROOT, engine, fast, fixtures, separate_forecast, shared_forecast
from fixtures import ALPHABET, ARMS, BANK_SIZE, HORIZONS, READERS, SIZE, WIDTH, menu
from run import file_pin, json_bytes, load, save

W272 = ROOT / "scripts/work/W272"
spec = importlib.util.spec_from_file_location("w272_metrics", W272 / "study.py")
historical = importlib.util.module_from_spec(spec)
spec.loader.exec_module(historical)
engine.BULK = BULK

FRESH = range(294010, 294034)
DEV = range(294110, 294118)
CPU = 75.0
STAGES = ("prepare", "fit", "forecast", "score")
PINNED = ROOT / "results/work/W272"


@lru_cache(maxsize=1)
def encoded_bank():
    return [engine.encode(row["opening"], ALPHABET) for row in load(BANK)["entries"]]


def directory(cohort, seed, variant="batch"):
    return BULK / cohort / variant / f"ticket-{seed}"


def prepare(path, cohort, seed, variant):
    assert variant == "batch"
    fixtures.BANK = BANK
    fixtures.SEEDS = DEV if cohort == "dev" else FRESH
    fixtures.PLAN = BULK / cohort / "indices.private.json"
    fixtures.prepare(path, seed)


def fit(path, *_):
    prefix_file = path / "prefix.json.gz"
    prefix = load(prefix_file)
    assert prefix["bank"] == file_pin(BANK)
    fits, checks = {}, {}
    bank, settings = encoded_bank(), menu()
    for arm, wire in prefix["wires"].items():
        fits[arm] = engine.census(bank, wire, settings, SIZE, READERS)
        checks[arm] = fast.physical_bindings(bank, wire, settings, fits[arm], SIZE, READERS)
    if "clone" in fits:
        assert fits["clone"]["separate"] == fits["present"]["separate"]
    save(path / "fit.sealed.json.gz", {"prefix": file_pin(prefix_file), "fits": fits, "checks": checks})


def forecast(path, cohort, seed, variant):
    prefix_path, fit_path, hold_path = (path / n for n in ("prefix.json.gz", "fit.sealed.json.gz", "hold.json.gz"))
    prefix, fitted, held = map(load, (prefix_path, fit_path, hold_path))
    assert fitted["prefix"] == file_pin(prefix_path) and prefix["bank"] == file_pin(BANK)
    queries = fast.FastQueries(SIZE, READERS)
    bank, settings = encoded_bank(), menu()
    results = {}
    for arm in ARMS:
        if arm not in held:
            continue
        results[arm], prior = {}, None
        wire, trace = prefix["wires"][arm], fitted["fits"][arm]
        for horizon in HORIZONS:
            following = [row[:horizon - WIDTH] for row in held[arm]]
            prior = shared_forecast(bank, wire, following, settings, trace["shared"], SIZE, READERS,
                                    prior=prior, legacy=variant == "single")
            separate = separate_forecast(bank, wire, following, settings, trace["separate"], queries)
            results[arm][str(horizon)] = {"shared": prior, "separate": separate}
    if "clone" in results:
        for horizon in map(str, HORIZONS):
            plant, clone = (results[arm][horizon]["separate"] for arm in ("present", "clone"))
            assert all(plant[key] == clone[key] for key in plant if key != "work")
    save(path / "forecast.sealed.json.gz", {
        "fit": file_pin(fit_path), "hold": file_pin(hold_path), "results": results, "solver": variant,
    })


def score(path, cohort, seed, variant):
    names = ("prefix", "hold", "fit.sealed", "forecast.sealed", "answers.private")
    paths = {name: path / f"{name}.json.gz" for name in names}
    pins = {name: file_pin(file) for name, file in paths.items()}
    prefix, held, fitted, forecasts, answers = [load(paths[name]) for name in names]
    assert fitted["prefix"] == pins["prefix"] and forecasts["fit"] == pins["fit.sealed"]
    assert forecasts["hold"] == pins["hold"] and prefix["bank"] == file_pin(BANK)
    assert variant == forecasts["solver"]
    bank = load(BANK)
    records = {}
    for arm in ARMS:
        if arm not in prefix["wires"]:
            continue
        plant = answers["present" if arm == "clone" else arm]
        code = fixtures.audit_plant(plant, bank, arm, prefix["wires"][arm], held[arm])
        horizon_rows = forecasts["results"][arm]
        for stages in horizon_rows.values():
            for record in stages["separate"]["memberships"]:
                record["stats"] = {}
        records[arm] = historical.arm_metrics(fitted["fits"][arm], horizon_rows, bank["entries"], code,
                                              plant["index"], arm, menu().index(tuple(plant["schedule"])))
        for horizon, stages in horizon_rows.items():
            result = records[arm]["separate"]["horizons"][horizon]
            result["work"] = stages["separate"]["work"]
            result["unknown_cells"] = stages["separate"]["unknown_cells"]
        for result in records[arm].values():
            for member in result["members"]:
                member["schedule_count"] = len(member.pop("schedules"))
    origins = {arm: [row["suffix_origins"].get(str(panel)) for panel in range(len(fixtures.LENGTHS))]
               for arm, row in answers.items() if "suffix_origins" in row}
    save(path / "score.json", {
        "seed": seed, "arms": records, "source_attempts": {arm: row["attempts"] for arm, row in answers.items()},
        "source_origins": origins, "truth_index": answers["present"].get("index"),
        "checks": fitted["checks"], "pins": pins,
        "completed_decks": sum(9 if arm == "clone" else 1 for arm in records),
        "full_body_cells_replayed_per_orientation": sum(fixtures.LENGTHS) * len(records),
    })


OPERATIONS = dict(zip(STAGES, (prepare, fit, forecast, score)))


class CpuCap(Exception):
    pass


def on_cpu_cap(signum, frame):
    raise CpuCap()


def timed(path, stage, prior, operation, limit):
    used = sum(load(path / f"{phase}.time.json")["cpu_seconds"] for phase in prior)
    began_cpu, began_wall = time.process_time(), time.monotonic()
    remaining = limit - used - began_cpu
    if remaining <= 0:
        return 124
    signal.signal(signal.SIGPROF, on_cpu_cap)
    signal.setitimer(signal.ITIMER_PROF, remaining)
    seconds = math.ceil(began_cpu + remaining)
    resource.setrlimit(resource.RLIMIT_CPU, (seconds, seconds + 1))
    try:
        operation()
    except CpuCap:
        return 124
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    cpu = time.process_time()
    if cpu + used > limit:
        return 124
    save(path / f"{stage}.time.json", {"cpu_seconds": cpu, "wall_seconds": time.monotonic() - began_wall})
    return 0


def fork_worker(arguments, path, stage, limit, label):
    cap, done = path / f"{stage}.cap.json", path / f"{stage}.time.json"
    if done.exists() or cap.exists():
        return
    result = subprocess.run([sys.executable, "-B", __file__, *arguments])
    if result.returncode in (124, -signal.SIGXCPU):
        save(cap, {"stage": stage, "cpu_cap": limit})
        print(label, stage, "CPU cap", flush=True)
    else:
        result.check_returncode()
        print(label, stage, f"{load(done)['cpu_seconds']:.3f} CPU s", flush=True)


def launch(job):
    cohort, variant, seed, stage = job
    path = directory(cohort, seed, variant)
    if any((path / f"{phase}.cap.json").exists() for phase in STAGES[:STAGES.index(stage)]):
        return
    fork_worker(["worker", cohort, variant, str(seed), stage], path, stage, CPU, f"{cohort}/{variant}/{seed}")


def compact_summary(cohort, variant):
    seeds = DEV if cohort == "dev" else FRESH
    rows, incomplete = [], []
    for seed in seeds:
        path = directory(cohort, seed, variant)
        caps = [phase for phase in STAGES if (path / f"{phase}.cap.json").exists()]
        if caps or not (path / "score.time.json").exists():
            incomplete.append({"seed": seed, "capped": caps,
                               "finished_stages": [s for s in STAGES if (path / f"{s}.time.json").exists()]})
            continue
        row = load(path / "score.json")
        row["timing"] = {stage: load(path / f"{stage}.time.json") for stage in STAGES}
        rows.append(row)
        if set(row["arms"]) != set(ARMS):
            incomplete.append({"seed": seed, "available": sorted(row["arms"])})
    totals = {arm: {mode: historical.aggregate(rows, arm, mode) for mode in engine.MODES} for arm in ARMS}
    present, absent = totals["present"]["shared"], totals["absent"]["shared"]
    rule = {"all_tickets_finished": not incomplete, "present_sole_true": present["counts"].get("sole_true", 0) >= 18,
            "absent_false_singleton": absent["counts"].get("sole_wrong", 0) <= 2,
            "present_supported_at_40": present["horizons"]["40"]["counts"].get("supported", 0) >= 16,
            "no_wrong_forecasts": not any(g["horizons"][str(h)]["counts"].get("wrong", 0)
                                          for g in (present, absent) for h in HORIZONS)}
    closure = {}
    for mode in engine.MODES:
        closure[mode] = sum(set(row["arms"]) == set(ARMS) and all(
            not hold["statuses"].get("unknown") and not hold["work"].get("unresolved_queries")
            for arm in row["arms"].values() for hold in arm[mode]["horizons"].values()) for row in rows)
    output = {"incomplete": incomplete, "planned": len(seeds), "totals": totals, "rows": rows,
              "settled_tickets_by_mode": closure, "qualified": all(rule.values()), "checks_for_24_ticket_rule": rule,
              "bank": file_pin(BANK), "index_seal": file_pin(BULK / cohort / "indices.private.json"),
              "menu_comparisons_per_route_on_scored_tickets": sum(len(r["arms"]) for r in rows) * BANK_SIZE * len(menu()),
              "cpu_seconds_scored": sum(x["cpu_seconds"] for row in rows for x in row["timing"].values())}
    save(RESULT / f"{cohort}_{variant}.json", output)
    print(cohort, variant, "finished", len(seeds) - len(incomplete), "qualified", all(rule.values()), flush=True)


def compare_development():
    counts, records = Counter(), []
    for seed in DEV:
        b, s = (directory("dev", seed, variant) for variant in ("batch", "single"))
        row = {"seed": seed}
        for label, path in (("batch", b), ("single", s)):
            row[label] = {phase: load(path / f"{phase}.time.json")["cpu_seconds"]
                          for phase in STAGES if (path / f"{phase}.time.json").exists()}
        records.append(row)
        if not all("forecast" in row[label] for label in ("single", "batch")):
            continue
        batch, single = (load(path / "forecast.sealed.json.gz") for path in (b, s))
        assert all(batch[k] == single[k] for k in ("fit", "hold"))
        counts["matched_forecast_tickets"] += 1
        for arm, stages in batch["results"].items():
            for horizon, results in stages.items():
                other = single["results"][arm][horizon]
                assert results["separate"] == other["separate"]
                lhs, rhs = results["shared"], other["shared"]
                proof = {"batch": Counter(), "single": Counter()}
                for label, record in (("batch", lhs), ("single", rhs)):
                    for membership in record["memberships"]:
                        proof[label].update(membership["stats"])
                    proof[label]["released_cells"] = sum(p is not None for line in record["forecast"] for p in line)
                row[f"{arm}_{horizon}"] = proof
                assert len(lhs["memberships"]) == len(rhs["memberships"])
                for first, second in zip(lhs["memberships"], rhs["memberships"]):
                    assert all(first[k] == second[k] for k in ("member", "schedule_index"))
                    if "unknown" not in (first["state"], second["state"]):
                        assert first["state"] == second["state"]
                    counts["matching_membership_pairs"] += 1
                    if first["state"] != "feasible" or second["state"] != "feasible":
                        continue
                    a_rows, b_rows = first["rows"], second["rows"]
                    for a_line, b_line in zip(a_rows, b_rows):
                        for a, b in zip(a_line, b_line):
                            assert a is None or b is None or a == b
                            counts["overlapping_member_certificates"] += a is not None and b is not None
                    if not any(r.get("unknown_cells", 0) for r in (first, second)):
                        assert a_rows == b_rows
                        counts["identical_complete_member_proofs"] += 1
                for a_line, b_line in zip(lhs["forecast"], rhs["forecast"]):
                    for a, b in zip(a_line, b_line):
                        assert a is None or b is None or a == b
                        counts["overlapping_bank_certificates"] += a is not None and b is not None
                        counts["batch_only_bank_certificates"] += a is not None and b is None
                        counts["single_only_bank_certificates"] += b is not None and a is None
    save(RESULT / "comparison.json", {"counts": counts, "rows": records})


def initialize():
    from toys import SEEDS, run_toys

    original = load(PINNED / "protocol.json")
    for relative, expected in original["files"].items():
        assert file_pin(ROOT / relative) == expected, relative
    extra = (
        "notes/work/WORK_W272.md", "results/work/W272/bank.json", "results/work/W272/protocol.json",
        "results/work/W272/near.json", "scripts/work/W272/fast.c", "scripts/work/W272/fast.py",
        "scripts/work/W272/shared.c", "scripts/work/W272/shared.py", "scripts/work/W272/near.py",
        "scripts/work/W272/population.py", "scripts/work/W272/profiles.py",
    )
    own = tuple(f"scripts/work/W294/{name}" for name in ("continuation.c", "solver.py", "study.py", "toys.py", "late_openers.py"))
    fixed = NOTE.read_text().split("## Test as fixed before running\n", 1)[1].split("\n## What was run\n", 1)[0]
    menu_hash = hashlib.sha256(json_bytes(menu())).hexdigest()
    assert menu_hash == original["menu_sha256"] and len(menu()) == original["schedule_representatives"]
    save(RESULT / "protocol.json", {
        "files": {**original["files"], **{rel: file_pin(ROOT / rel) for rel in (*extra, *own)}},
        "native": {name: file_pin(BULK / name) for name in ("batch.so", "fast.so", "menu.so", "shared.so")},
        "fixed_note_sha256": hashlib.sha256(fixed.encode()).hexdigest(), "menu_sha256": menu_hash,
        "schedule_representatives": len(menu()), "paired_cpu_cap": CPU, "fresh_tickets": list(FRESH),
        "development_tickets": list(DEV), "toy_seeds": list(SEEDS), "eye_data": False, "python": sys.version,
    })
    then = time.process_time()
    bank = fixtures.frozen_bank()
    fixtures.verify_bank(bank)
    receipt = load(PINNED / "bank.json")
    assert json_bytes(bank["bins"]) == json_bytes(receipt["bins"])
    for index, (entry, expected) in enumerate(zip(bank["entries"], receipt["entries"])):
        assert expected["index"] == index and expected["attempt"] == entry["attempt"]
        assert hashlib.sha256(json_bytes(entry["opening"])).hexdigest() == expected["sha256"]
    if not BANK.exists():
        save(BANK, bank)
    assert file_pin(BANK) == receipt["seal"]
    stats = run_toys()
    save(RESULT / "toys.json", {"counts": stats, "cpu_seconds_including_bank": time.process_time() - then})
    print("bank and toy audit verified", stats["packets"], flush=True)
    for cohort, seeds, seed in (("dev", DEV, 294100), ("fresh", FRESH, 294000)):
        (BULK / cohort).mkdir(exist_ok=True)
        indices = fixtures.stream(seed, "truth-index").sample(range(BANK_SIZE), len(seeds))
        save(BULK / cohort / "indices.private.json", {"bank": file_pin(BANK), "indices": indices})


def run_cohort(cohort):
    seeds, variants = (DEV, ("batch", "single")) if cohort == "dev" else (FRESH, ("batch",))
    with ThreadPoolExecutor(max_workers=2) as pool:
        for stage in STAGES:
            jobs = [(cohort, variant, seed, stage) for seed in seeds
                    for variant in (variants if stage in ("forecast", "score") else ("batch",))]
            list(pool.map(launch, jobs))
            if cohort == "dev" and stage == "fit":
                for seed in seeds:
                    original, other = (directory(cohort, seed, v) for v in variants)
                    other.mkdir(parents=True, exist_ok=True)
                    for name in ("prepare.time.json", "fit.time.json", "prepare.cap.json", "fit.cap.json",
                                 "prefix.json.gz", "hold.json.gz", "answers.private.json.gz", "fit.sealed.json.gz"):
                        if (original / name).exists() and not (other / name).exists():
                            (other / name).write_bytes((original / name).read_bytes())
    for variant in variants:
        compact_summary(cohort, variant)
    if cohort == "dev":
        compare_development()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("init", "dev", "fresh", "stress", "run"):
        commands.add_parser(command)
    worker = commands.add_parser("worker")
    worker.add_argument("cohort", choices=("dev", "fresh", "stress"))
    worker.add_argument("variant", choices=("batch", "single"))
    worker.add_argument("seed", type=int)
    worker.add_argument("stage")
    args = parser.parse_args()
    if args.command == "worker":
        if args.cohort == "stress":
            from late_openers import work
            return work(args.seed, args.stage, timed, encoded_bank, historical.grade)
        path = directory(args.cohort, args.seed, args.variant)
        path.mkdir(parents=True, exist_ok=True)
        return timed(path, args.stage, STAGES[:STAGES.index(args.stage)],
                     lambda: OPERATIONS[args.stage](path, args.cohort, args.seed, args.variant), CPU)
    if args.command in ("init", "run"):
        initialize()
    for cohort in ("dev", "fresh"):
        if args.command in (cohort, "run"):
            run_cohort(cohort)
    if args.command in ("stress", "run"):
        from late_openers import run_stress
        run_stress(fork_worker)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
