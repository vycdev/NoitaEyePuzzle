"""Reproduce the fixed W439 qualification and atlas screen."""

import argparse
from collections import Counter
from itertools import combinations, permutations
from pathlib import Path
from random import Random
import time

from common import (
    ATLAS, CAP, CSV, GENERATED, MESSAGES, OUTPUT, Q, REFERENCE, SEED, SOURCE,
    cheap, complete, digests, native, product, read, registered, total_cpu, write,
)
from replay import affine_cost, cover, csv_atlas, independent_agreement, replay_product

CONTROL_CPU = 800


def small(q, rng):
    maps = list(permutations(range(q)))
    whole = {p: affine_cost(q, p) for p in maps if complete(q, p)}
    sizes = {d: list(combinations(range(q), d)) for d in range(q + 1)}

    def observe(perm, xs):
        return tuple((x, perm[x]) for x in xs)

    if q == 5:
        cases = {observe(p, xs) for p in maps for domain in sizes.values() for xs in domain}
        assert len(cases) == 1546
    else:
        cases = {
            observe(rng.choice(maps), sorted(rng.sample(range(q), d)))
            for d in sizes for _ in range(24)
        }
    truth = {}
    for perm, cost in whole.items():
        for domain in sizes.values():
            for xs in domain:
                pairs = observe(perm, xs)
                if pairs in cases:
                    truth[pairs] = min(cost, truth.get(pairs, 2 * q))
    batch = [(cap, pairs) for pairs in sorted(cases) for cap in range(max(whole.values()) + 1)]
    outcomes = native(q, batch)
    sat = 0
    for (cap, pairs), row in zip(batch, outcomes):
        expected = "SAT" if truth.get(pairs, 2 * q) <= cap else "UNSAT"
        assert row["status"] == expected
        if expected == "SAT":
            replay_product(q, row["permutation"], pairs, row["product"], cap)
            sat += 1
    return {"field": q, "all_permutations": len(maps), "complete": len(whole),
            "partial_cases": len(cases), "exact_min_cost_distribution": Counter(truth.values()),
            "caps_per_case": max(whole.values()) + 1, "checks": len(batch), "sat": sat}


def historical(deadline):
    grow = read(REFERENCE / "grow_cover.json")
    exposure = read(REFERENCE / "exposure.json")["witnesses"]
    chosen = {}
    for cell in grow["frontier"]:
        cap = 2 * cell["length"]
        for row in cell["checks"]:
            status = row["status"]
            if (status == "SAT" and cap == 16) or (status == "UNSAT" and cap in (12, 14)):
                chosen.setdefault(status, (cell["order"], cap, row))
    assert set(chosen) == {"SAT", "UNSAT"}
    checks = []
    for order, cap, first in chosen.values():
        d = first["exposure"]
        pairs = tuple(map(tuple, exposure[order]["arrows"][:d]))
        [exact] = native(Q, [(cap, pairs)], cpu_allowance(deadline))
        recovered = cover(Q, pairs, cap, deadline)
        assert exact["status"] == recovered["status"] == first["status"]
        if exact["status"] == "SAT":
            replay_product(Q, exact["permutation"], pairs, exact["product"], cap)
            assert complete(Q, recovered["permutation"])
            assert all(recovered["permutation"][x] == y for x, y in pairs)
            assert affine_cost(Q, recovered["permutation"]) <= cap
        checks.append({"order": order, "cap": cap, "arrows": pairs,
                       "published": first["status"], "native": exact, "replay": recovered})
    return checks


def cpu_allowance(deadline):
    remaining = int(deadline - total_cpu())
    if remaining < 1:
        raise RuntimeError("The aggregate controls and replay CPU allowance has expired")
    return min(140, remaining)


def qualify():
    begun = time.monotonic()
    cpu_begin = total_cpu()
    deadline = cpu_begin + CONTROL_CPU
    paths = [Path(__file__).with_name(name) for name in ("common.py", "replay.py", "run.py")]
    paths += [SOURCE / "grow_cover.cpp", SOURCE / "core.py", SOURCE / "joint.py",
              REFERENCE / "grow_cover.json", REFERENCE / "exposure.json",
              REFERENCE / "sharpness.json"]
    write("implementation.json", {"sha256": digests(paths), "seed": SEED,
                                  "target_cpu_per_map": 140, "control_cpu": CONTROL_CPU})
    rng = Random(SEED + 3)
    tiny = [small(q, rng) for q in (5, 7)]
    witnesses = historical(deadline)
    write("qualification.json", {"tiny": tiny, "historical": witnesses,
                                 "cpu_seconds": total_cpu() - cpu_begin,
                                 "seconds": time.monotonic() - begun})


def decide(pairs, deadline, cap=CAP, target=False):
    bounds = cheap(Q, pairs, cap)
    assert len(pairs) - bounds["min_disagreements"] == independent_agreement(Q, pairs)
    record = {"bounds": bounds}
    if bounds["first_fail"] is None:
        [exact] = native(Q, [(cap, pairs)], 140 if target else cpu_allowance(deadline))
        record["native"] = exact
        if exact["status"] == "SAT":
            assert exact["eligible_charts"] == bounds["stages"]["cycle"]
            record["word_replay"] = replay_product(Q, exact["permutation"], pairs,
                                                   exact["product"], cap)
            record["decision"] = "SAT"
            return record
        if exact["status"] == "UNKNOWN":
            record["decision"] = "UNKNOWN"
            return record
        assert exact["eligible_charts"] == bounds["stages"]["cycle"]
    proof = cover(Q, pairs, cap, deadline)
    assert proof["status"] != "SAT", "The independent route found a satisfying completion"
    if proof["status"] == "UNSAT" and not bounds["sum_conflicts"]:
        assert proof["charts"] == bounds["stages"]
    record.update(decision=proof["status"], replay=proof)
    return record


def checked_rows():
    main = registered()
    second = csv_atlas()
    assert sum(len(row["arrows"]) for row in main) == 440
    assert sum(len(row["aligned"]) for row in main) == 515
    for row in main:
        assert all(row[field] == second[row["id"]][field] for field in ("arrows", "aligned"))
    return main


def target():
    began = time.monotonic()
    cpu_start = total_cpu()
    charged = 0.0
    spent = read(OUTPUT / "qualification.json")["cpu_seconds"]
    rows = checked_rows()
    results = []
    for row in rows:
        deadline = cpu_start + CONTROL_CPU - spent + charged
        outcome = decide(row["arrows"], deadline, target=True)
        charged += outcome.get("native", {}).get("cpu_seconds", 0.0)
        results.append({**row, **outcome})
    write("atlas.json", {"inputs": digests([ATLAS, MESSAGES, CSV]),
                         "cpu_seconds": total_cpu() - cpu_start, "target_search_cpu": charged,
                         "control_budget_cpu": total_cpu() - cpu_start - charged,
                         "seconds": time.monotonic() - began, "rows": results})


def plant(rank, rng, bases, seen):
    if rank == 0:
        arcs = {}
        slope = rng.randrange(1, Q - 1)
    else:
        arcs = dict(bases[rank]["arcs"])
        slope = bases[rank]["slope"]
    for _ in range(1000):
        t, v, b = rng.randrange(Q), rng.randrange(1, Q), rng.randrange(Q)
        # Conjugate the source by T and then add an independent output translation.
        residual = {(t + v * x) % Q: (t + v * y) % Q for x, y in arcs.items()}
        intercept = (t * (1 - slope) + b) % Q
        perm = tuple((slope * residual.get(x, x) + intercept) % Q for x in range(Q))
        if perm not in seen:
            break
    else:
        raise RuntimeError("Control generation could not draw a new complete word")
    seen.add(perm)
    word = product(Q, perm, slope, intercept)
    assert complete(Q, perm) and word["rank_upper"] == rank
    replay_product(Q, perm, (), word, rank)
    return perm, {"supplied_product": word, "supplied_affine": [slope, intercept],
                  "transform": [t, v, b], "supplied_rank": rank}


def controls():
    began = time.monotonic()
    cpu_start = total_cpu()
    spent = sum((
        read(OUTPUT / "qualification.json")["cpu_seconds"],
        read(OUTPUT / "atlas.json")["control_budget_cpu"],
    ))
    deadline = cpu_start + CONTROL_CPU - spent
    rows = checked_rows()
    first_of_size = {}
    for i, row in enumerate(rows):
        first_of_size.setdefault(len(row["arrows"]), i)
    selected = list(first_of_size.values())
    selected.extend(i for i in range(len(rows)) if i not in first_of_size.values())
    selection = sorted(selected[:16])
    assert len(selection) == 16

    witnesses = read(REFERENCE / "sharpness.json")["witnesses"]
    bases = {entry["rank"]: entry for entry in witnesses if entry["kind"] == "extension"}
    assert set(range(8, 41, 2)) <= bases.keys()
    short_rng, long_rng, shuffle_rng = [Random(SEED + i) for i in range(3)]
    short_ranks = [r for r in (0, 8, 12, 16) for _ in range(4)]
    short_rng.shuffle(short_ranks)
    long_ranks = [long_rng.choice(range(18, 41, 2)) for _ in selection]
    cohorts = {}
    for name, ranks, rng in (("short", short_ranks, short_rng), ("long", long_ranks, long_rng)):
        seen = set()
        cohort = []
        for i, rank in zip(selection, ranks):
            row = rows[i]
            perm, supplied = plant(rank, rng, bases, seen)
            pairs = [(x, perm[x]) for x, _ in row["arrows"]]
            decision = decide(pairs, deadline)
            if name == "short":
                assert decision["bounds"]["first_fail"] is None and decision["decision"] != "UNSAT"
            cohort.append({"matched_row": row["id"], "arrows": pairs, **supplied, **decision})
        cohorts[name] = cohort

    nulls = {}
    for d in sorted(first_of_size):
        cases = []
        for _ in range(39):
            xs, ys = (shuffle_rng.sample(range(Q), d) for _ in range(2))
            pairs = sorted(zip(xs, ys))
            bounds = cheap(Q, pairs)
            cases.append({"arrows": pairs, "bounds": bounds})
        nulls[d] = cases
    write("controls.json", {"cohorts": cohorts, "shuffles": nulls,
                            "cpu_seconds": total_cpu() - cpu_start,
                            "seconds": time.monotonic() - began})


if __name__ == "__main__":
    menu = {"qualify": qualify, "target": target, "controls": controls}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=menu)
    assert GENERATED.is_dir()
    menu[parser.parse_args().stage]()
