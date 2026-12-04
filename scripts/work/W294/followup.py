#!/usr/bin/env python3
"""Verify split batches and exact side-list projection on new paired tickets."""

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
from pathlib import Path

from solver import BANK, BULK, NOTE, RESULT, engine, fixtures, oracle
from forecast import brute_plaintext, exhaustive_wire
from run import file_pin, load, save
from separate import SideQueries, side_forecast
from split import SplitQueries, split_forecast

spec = importlib.util.spec_from_file_location("w294_study", Path(__file__).with_name("study.py"))
study = importlib.util.module_from_spec(spec)
spec.loader.exec_module(study)

DEV = study.DEV
FRESH = range(294210, 294234)
TOYS = range(294800, 294824)
PHASES = study.STAGES
DEV_COHORT, FRESH_COHORT = "split_dev", "split_fresh"


def audit_toys():
    size, readers, width = 5, 3, 4
    settings = oracle.menu(size, readers)
    keys = list(itertools.permutations(range(size)))
    counts = Counter()
    normal_limit = SplitQueries.WIDE_NODES
    SplitQueries.WIDE_NODES = 0  # Exercise the split path even on tiny well-conditioned instances.
    for seed in TOYS:
        rng = fixtures.stream(seed, "split-and-side-toy")

        def opening():
            common = tuple(rng.randrange(readers) for _ in range(2))
            return tuple(common + (p, rng.randrange(readers)) for p in rng.sample(range(readers), readers))

        bank = []
        while len(bank) < 4:
            proposal = opening()
            if proposal not in bank:
                bank.append(proposal)
        if seed % 2:
            crib = opening()
            while crib in bank:
                crib = opening()
        else:
            crib = rng.choice(bank)
        bodies = [row + tuple(rng.randrange(readers) for _ in range(8)) for row in crib]
        schedule, deck = rng.choice(settings), list(rng.choice(keys))
        wire = [fixtures.reencrypt(row, deck, schedule) for row in bodies]
        clone, _ = fixtures.anchored(seed, wire, size, [2] * readers)
        side = SideQueries(size, readers)
        for observed in (wire, clone):
            prior = None
            for horizon in (8, 12):
                first, held = [row[:width] for row in observed], [row[width:horizon] for row in observed]
                exact, fits = exhaustive_wire(bank, first, held, settings, keys, readers, counts)
                prior = split_forecast(bank, first, held, settings, fits["shared"], size, readers, prior)
                assert prior["forecast"] == exact["shared"]["forecast"]
                for a, b in zip(prior["memberships"], exact["shared"]["memberships"]):
                    assert all(a.get(k) == b.get(k) for k in ("member", "schedule_index", "state", "rows"))
                    counts["forced_split_disjunctions"] += a["stats"].get("split_disjunctions", 0)
                projected = side_forecast(bank, first, held, settings, fits["separate"], side)
                assert projected["forecast"] == exact["separate"]["forecast"]
                assert [(r["member"], r["schedule_index"], r["state"]) for r in projected["memberships"]] == [
                    (r["member"], r["schedule_index"], r["state"]) for r in exact["separate"]["memberships"]
                ]
                counts["aggregate_forecast_parity"] += 2
                for member, indices in enumerate(fits["separate"]):
                    for index, panel in itertools.product(indices, range(readers)):
                        args = list(map(bytes, (bank[member][panel], first[panel], held[panel], settings[index])))
                        hold = list(args[2])
                        results = [brute_plaintext(args[0], list(args[1]) + hold, key, settings[index], readers) for key in keys]
                        legal = sorted({row for row in results if row is not None})
                        references = [None]
                        if legal:
                            ref = legal[0]
                            references.append(bytes(ref))
                            references.extend(bytes(p if i == j else 255 for i, p in enumerate(ref)) for j in range(len(ref)))
                            for j, p in enumerate(ref):
                                rank = (settings[index][0] * p + settings[index][1]) % size
                                if hold[j] not in list(args[1]) + hold[:j] and any(
                                    row[j] != p and
                                    (((settings[index][0] * row[j] + settings[index][1]) % size < settings[index][2])
                                     == (rank < settings[index][2])) for row in legal
                                ):
                                    counts["same_side_rank_alternatives"] += 1
                        for ref, route in itertools.product(references, (0, 1)):
                            expected = any(ref is None or any(p != 255 and p != q for p, q in zip(ref, row))
                                           for row in legal)
                            actual, _ = side.route(*args, ref, route)
                            assert actual == expected
                            counts["direct_side_decisions"] += 1
                            counts["side_multi_target_decisions"] += ref is not None and sum(x != 255 for x in ref) > 1
                        if panel == 0:
                            corrupt = bytes((args[1][-1],)) + args[2][1:]
                            for route in (0, 1):
                                actual, _ = side.route(args[0], args[1], corrupt, args[3], None, route)
                                assert actual == 0
                                counts["illegal_repeat_controls"] += 1
        counts["packets"] += 1
    same_side = SideQueries(size, readers)
    sample = (b"\x00", b"\x00", b"\x01", bytes((1, 0, 4)))
    legal = [brute_plaintext([0], [0, 1], key, (1, 0, 4), readers) for key in keys]
    assert {row for row in legal if row is not None} == {(0,), (1,), (2,)}
    for route, p in itertools.product((0, 1), range(readers)):
        status, tail = same_side.route(*sample, bytes((p,)), route)
        assert status == 1 and tail[0] != p
        counts["constructed_same_side_checks"] += 1
    SplitQueries.WIDE_NODES = normal_limit
    assert counts["forced_split_disjunctions"]
    return counts


def forecast(path, cohort, seed, variant):
    cpu = Counter()

    def shared_timed(*args, **kwargs):
        then = time.process_time()
        report = split_forecast(*args, **kwargs)
        cpu["shared"] += time.process_time() - then
        return report

    def separate_timed(*args, **kwargs):
        then = time.process_time()
        report = side_forecast(*args, **kwargs)
        cpu["separate"] += time.process_time() - then
        return report

    study.shared_forecast = shared_timed
    study.fast.FastQueries = SideQueries
    study.separate_forecast = separate_timed
    study.forecast(path, cohort, seed, variant)
    save(path / "mode_cpu.json", cpu)


def work(cohort, seed, stage):
    path = study.directory(cohort, seed)
    path.mkdir(parents=True, exist_ok=True)
    study.FRESH = FRESH
    operations = {**study.OPERATIONS, "forecast": forecast}
    return study.timed(path, stage, PHASES[:PHASES.index(stage)],
                       lambda: operations[stage](path, cohort, seed, "batch"), study.CPU)


def launch(cohort, seed, stage):
    path = study.directory(cohort, seed)
    if any((path / f"{prev}.cap.json").exists() for prev in PHASES[:PHASES.index(stage)]):
        return
    result = subprocess.run([sys.executable, "-B", __file__, "--cohort", cohort, "--seed", str(seed), "--stage", stage])
    if result.returncode in (124, -signal.SIGXCPU):
        save(path / f"{stage}.cap.json", {"stage": stage, "cpu_cap": study.CPU})
        print(cohort, seed, stage, "CPU cap", flush=True)
    else:
        result.check_returncode()
        print(cohort, seed, stage, load(path / f"{stage}.time.json")["cpu_seconds"], flush=True)


def compare():
    counts, records = Counter(), []
    for seed in DEV:
        path = study.directory(DEV_COHORT, seed)
        row = {"seed": seed, "earlier": {}}
        records.append(row)
        if not (path / "forecast.time.json").exists():
            row["forecast_capped"] = True
            continue
        current_path = path / "forecast.sealed.json.gz"
        current = load(current_path)
        row["forecast_cpu"] = load(path / "forecast.time.json")["cpu_seconds"]
        row["mode_cpu"] = load(path / "mode_cpu.json")
        for variant in ("batch", "single"):
            earlier_path = study.directory("dev", seed, variant)
            if not (earlier_path / "forecast.time.json").exists():
                continue
            earlier = load(earlier_path / "forecast.sealed.json.gz")
            assert current["fit"] == earlier["fit"] and current["hold"] == earlier["hold"]
            checks = Counter()
            for arm, horizons in current["results"].items():
                for horizon, modes in horizons.items():
                    for mode, proof in modes.items():
                        old = earlier["results"][arm][horizon][mode]
                        assert len(old["memberships"]) == len(proof["memberships"])
                        for before, after in zip(old["memberships"], proof["memberships"]):
                            assert all(before[k] == after[k] for k in ("member", "schedule_index"))
                            assert "unknown" in (before["state"], after["state"]) or before["state"] == after["state"]
                            checks[f"{mode}_membership_pairs"] += 1
                        for a_line, b_line in zip(old["forecast"], proof["forecast"]):
                            for a, b in zip(a_line, b_line):
                                assert a is None or b is None or a == b
                                checks[f"{mode}_overlap"] += a is not None and b is not None
                                checks[f"{mode}_old_only"] += a is not None and b is None
                                checks[f"{mode}_split_only"] += a is None and b is not None
            row["earlier"][variant] = checks
            counts.update({f"{variant}_{key}": val for key, val in checks.items()})
    save(RESULT / "split_comparison.json", {"counts": counts, "rows": records})


def run():
    relative = Path(__file__).parent
    window = NOTE.read_text().split("### Follow-up — Split capped batches", 1)[1].split("\n### Follow-up", 1)[0]
    save(RESULT / "split_protocol.json", {
        "files": {name: file_pin(relative / name) for name in ("followup.py", "split.py", "separate.py", "separate.c")},
        "original": file_pin(RESULT / "protocol.json"), "bank": file_pin(BANK),
        "development": file_pin(RESULT / "comparison.json"), "followup_note_sha256": hashlib.sha256(window.encode()).hexdigest(),
        "native": file_pin(BULK / "separate.so"), "wide_nodes_per_route": SplitQueries.WIDE_NODES,
        "dev_seeds": list(DEV), "fresh_seeds": list(FRESH),
    })
    then = time.process_time()
    save(RESULT / "split_toys.json", {"counts": audit_toys(), "cpu_seconds": time.process_time() - then})
    for cohort, seeds in ((DEV_COHORT, DEV), (FRESH_COHORT, FRESH)):
        base = BULK / cohort
        base.mkdir(exist_ok=True)
        plan = base / "indices.private.json"
        if cohort == DEV_COHORT:
            plan.write_bytes((BULK / "dev/indices.private.json").read_bytes())
            for seed in seeds:
                src, dst = study.directory("dev", seed), study.directory(cohort, seed)
                dst.mkdir(parents=True, exist_ok=True)
                for name in ("prepare.time.json", "fit.time.json", "prepare.cap.json", "fit.cap.json",
                             "prefix.json.gz", "hold.json.gz", "answers.private.json.gz", "fit.sealed.json.gz"):
                    if (src / name).exists():
                        (dst / name).write_bytes((src / name).read_bytes())
        else:
            indices = fixtures.stream(294200, "truth-index").sample(range(fixtures.BANK_SIZE), len(seeds))
            save(plan, {"bank": file_pin(BANK), "indices": indices})
        stages = PHASES[2:] if cohort == DEV_COHORT else PHASES
        with ThreadPoolExecutor(max_workers=2) as pool:
            for stage in stages:
                list(pool.map(lambda seed: launch(cohort, seed, stage), seeds))
        study.FRESH = seeds
        study.compact_summary(cohort, "batch")
        if cohort == DEV_COHORT:
            compare()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cohort", choices=(DEV_COHORT, FRESH_COHORT))
    parser.add_argument("--seed", type=int)
    parser.add_argument("--stage", choices=PHASES)
    args = parser.parse_args()
    return work(args.cohort, args.seed, args.stage) if args.seed is not None else run()


if __name__ == "__main__":
    raise SystemExit(main())
