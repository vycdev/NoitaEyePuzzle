"""Reduce a candidate's guard path to the forward orbit of site zero."""

import json
from collections import Counter
from fractions import Fraction
from itertools import cycle, permutations
from math import factorial, log2
from statistics import median
from time import perf_counter

from model import index_steps, probe, utc
from screen import ARMS, FIRST_WIDTH, RESULTS, candidates, dump, load_inputs, make_plant


def iterate_zero(base):
    site = 0
    while True:
        site = base[site]
        yield site


def prefix(base, width):
    sites = []
    for site in iterate_zero(base):
        sites.append(site)
        if site == 0 or len(sites) == width:
            return tuple(sites)


def completion_count(sites, n, bank):
    if sites[-1] == 0:
        predecessor = sites[-2] if len(sites) > 1 else 0
        return factorial(n - len(sites)) if predecessor not in bank else 0
    assigned = {0, *sites[:-1]}
    allowed = sum(site not in bank and site not in assigned for site in range(n))
    return allowed * factorial(n - len(assigned) - 1)


def absolute_guards(reset, wire, successive_sites):
    rename = list(range(len(reset)))
    backwards = rename.copy()
    guards = []
    for output, site in zip(wire, successive_sites):
        loc = reset[site]
        guard = rename[loc]
        guards.append(guard)
        peer = backwards[output]
        rename[loc], rename[peer] = output, guard
        backwards[output], backwards[guard] = loc, peer
    return tuple(guards)


def small_count():
    audit = Counter()
    for n in range(2, 6):
        bases = list(permutations(range(n)))
        for mask in range(1 << (n - 1)):
            bank = {site for site in range(1, n) if mask & (1 << (site - 1))}
            legal = [base for base in bases if base.index(0) not in bank]
            for width in range(1, n + 2):
                counted = Counter(prefix(base, width) for base in bases)
                expected = Counter(prefix(base, width) for base in legal)
                assert sum(expected.values()) == (n - len(bank)) * factorial(n - 1)
                for sites in counted:
                    assert completion_count(sites, n, bank) == expected[sites]
                    audit["tiny_prefix_classes"] += 1
    return audit


def passing(table, guard_path, head_count):
    first_guard = guard_path[0] if head_count else "None"
    if head_count:
        first_guard = str(first_guard)
    branch_guard = guard_path[head_count + FIRST_WIDTH]
    return first_guard in table, bool(table.get(first_guard, 0) & (1 << branch_guard))


def grade_orbit(plant, orbit, tables):
    result = {}
    for framing in ("raw", "headless", "deleted"):
        raw = int(framing == "raw")
        left, _ = plant.arms[f"{framing}_true"]
        guards = absolute_guards(plant.reset, left[:raw + FIRST_WIDTH + 1], cycle(orbit))
        for suffix in ("true", "wrong"):
            arm = f"{framing}_{suffix}"
            result[arm] = passing(tables[arm], guards, raw)
    return result


def legal_cycles(n, bank):
    yield 1, [(0,)]
    yield 2, [(site, 0) for site in range(1, n) if site not in bank]
    yield 3, [(a, b, 0) for a, b in permutations(range(1, n), 2) if b not in bank]


def make_cycle_base(orbit, n):
    base = list(range(n))
    for domain, image in zip((0,) + orbit[:-1], orbit):
        base[domain] = image
    assert sorted(base) == list(range(n))
    return base


def main():
    start_utc, start = utc(), perf_counter()
    stored = json.loads((RESULTS / "guards.json").read_text(encoding="utf-8"))["rows"]
    audit = small_count()
    lengths, trie, depths, runes = load_inputs()
    rows = []
    for i, (rune, text) in enumerate(runes):
        plant = make_plant(i, lengths, trie, depths, rune, text)
        n = len(plant.base)
        bank = set(plant.bank)
        population = (n - len(bank)) * factorial(n - 1)
        table = {arm: {k: int(v, 16) for k, v in info["joint_bitsets_hex"].items()}
                 for arm, info in stored[i]["arms"].items()}
        for base in candidates(plant, i):
            for framing in ("raw", "headless", "deleted"):
                raw = int(framing == "raw")
                left, right = plant.arms[f"{framing}_true"]
                trace = absolute_guards(plant.reset, left, iterate_zero(base))
                observed = tuple(step[2] for step in index_steps(base, plant.reset, left, right))
                assert trace == observed
                audit["fixed_candidate_guard_clocks_checked"] += len(trace)
                for suffix in ("true", "wrong"):
                    arm = f"{framing}_{suffix}"
                    left, right = plant.arms[arm]
                    first, _, joint = probe(base, plant.reset, left, right, raw, FIRST_WIDTH)[5]
                    assert passing(table[arm], trace, raw) == (first, joint)
                    audit["fixed_candidate_pair_grades_checked"] += 1
        cycles = []
        weighted_joint = Counter()
        for k, orbits in legal_cycles(n, bank):
            first_pass, joint_pass = Counter(), Counter()
            for j, orbit in enumerate(orbits):
                grades = grade_orbit(plant, orbit, table)
                for arm, (first, joint) in grades.items():
                    first_pass[arm] += first
                    joint_pass[arm] += joint
                    if j in (0, len(orbits) - 1):
                        base = make_cycle_base(orbit, n)
                        assert base.index(0) not in bank
                        left, right = plant.arms[arm]
                        physical = probe(base, plant.reset, left, right, int(arm.startswith("raw")), FIRST_WIDTH)[5]
                        assert (first, joint) == (physical[0], physical[2])
                        audit["short_cycle_representative_replays"] += 1
                audit["short_cycles_graded"] += 1
            cardinality = factorial(n - k)
            for arm in ARMS:
                weighted_joint[arm] += joint_pass[arm] * cardinality
            cycles.append({"length": k, "legal_cycles": len(orbits), "first": first_pass,
                           "joint": joint_pass, "completions_per_cycle": cardinality})
        true_prefix = prefix(plant.base, FIRST_WIDTH + 2)
        true_count = completion_count(true_prefix, n, bank)
        rows.append({"packet": i + 1, "raw_generating_orbit_prefix": true_prefix,
                     "raw_generating_prefix_completion_count": true_count,
                     "short_cycles": cycles, "contribution_to_joint_probability": {
                         arm: str(Fraction(weighted_joint[arm], population)) for arm in ARMS}})
        print(f"Packet {i + 1:02d}: exact short-cycle raw joint mass "
              f"{float(Fraction(weighted_joint['raw_true'], population)):.6f}", flush=True)
    summary = {"median_log2_generating_prefix_completion_count":
               median(log2(row["raw_generating_prefix_completion_count"]) for row in rows),
               "short_cycle_joint_mass_means": {
                   arm: float(sum(Fraction(row["contribution_to_joint_probability"][arm]) for row in rows) / len(rows))
                   for arm in ARMS}}
    dump("orbits.json", {"utc_start": start_utc, "utc_end": utc(), "elapsed_seconds": perf_counter() - start,
                         "summary": summary, "audit": audit, "rows": rows})
    print(json.dumps({"summary": summary, "audit": audit}, indent=2))


if __name__ == "__main__":
    main()
