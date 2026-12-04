"""Find a small physical-coordinate obstruction to the untrimmed quota arm."""

import itertools
import json
import math
import sys
import time
from collections import Counter

from calibrate import fast_quotas, follow_cpu, quota_groups
from census import RESULTS, SIGN_MENU, signed
from replay285 import attainable, components, make_graph, membership, physical, physical_buckets, verify_membership


IDS = tuple(range(10, 19))
N, WANT = 83, 42


class Capped(Exception):
    pass


class Budget:
    def __init__(self, maximum):
        self.started = time.process_time()
        self.children = 0.0
        self.maximum = maximum

    def used(self):
        return time.process_time() - self.started + self.children

    def left(self):
        remaining = self.maximum - self.used()
        if remaining <= 0:
            raise Capped
        return remaining


def remaining():
    def receipt(file):
        return json.loads((RESULTS / file).read_text())

    used = receipt("eye_trim0.json")["cpu_seconds"] + receipt("replay_trim0.json")["cpu_seconds"] + follow_cpu(0)
    calibration = receipt("calibration.json")
    used += 150 - calibration["budgets_remaining"]["0"]["native"]
    used += sum(row["cpu_seconds"] for row in calibration["independent_replays"] if row["trim"] == 0)
    for data in ("frontier_first_trim0.json", "frontier_trim0.json"):
        used += sum(run["cpu_seconds"] for row in receipt(data) for run in row["replays"])
    used += sum(row["verification"]["cpu_seconds"] for row in receipt("frontier_tree_trim0.json"))
    return min(120, 900 - used)


def narrow(buckets, scope):
    return tuple(tuple(edge for edge in bucket if edge.coordinates in scope) for bucket in buckets)


def test_scope(buckets, scope, cache, budget):
    if scope in cache:
        return cache[scope]
    chosen = narrow(buckets, scope)
    counts = []
    for signs in SIGN_MENU:
        claim = fast_quotas(quota_groups(chosen, signs), N, WANT, min(5, budget.left()))
        budget.children += claim["cpu_seconds"]
        if not claim["complete"]:
            raise Capped
        counts.append(claim["fit"])
    cache[scope] = counts
    return counts


def direct_replay(buckets, sign_indexes, budget, leading_witness):
    menus = [range(-1, len(bucket)) for bucket in buckets]
    states = []
    for index in sign_indexes:
        signs = SIGN_MENU[index]
        graph = make_graph(buckets, signs, N)
        status = [0, 0, 0]
        for i, policy in enumerate(itertools.product(*menus)):
            if i % 128 == 0:
                budget.left()
            comp = components(graph, policy)
            if comp is None:
                status[0] += 1
            elif WANT not in attainable(comp):
                status[1] += 1
            else:
                status[2] += 1
                if leading_witness:
                    track = membership(comp, WANT)
                    verify_membership(buckets, signs, policy, track, WANT)
                    drops = [buckets[k][j].coordinates for k, j in enumerate(policy) if j >= 0]
                    return {"signs": signs, "deleted": drops, "ones": track}
        assert sum(status) == math.prod(map(len, menus))
        states.append({"signs": signs, "parity_capacity_fit": status})
    return states


def run(buckets, legs, budget, payload):
    cache = {}
    scopes = {}
    whole_legs = []
    for size in range(len(IDS) + 1):
        for chosen in itertools.combinations(IDS, size):
            scope = frozenset(pair for i in chosen for pair in legs[i])
            counts = test_scope(buckets, scope, cache, budget)
            whole_legs.append({"legs": chosen, "coordinates": len(scope), "fits_by_sign": counts})
            scopes[chosen] = scope
    assert len(whole_legs) == 512
    payload["whole_legs"] = whole_legs
    failed = [row for row in whole_legs if not any(row["fits_by_sign"])]
    assert failed
    first = failed[0]
    premise = first["legs"]
    minimum_size = len(premise)
    payload.update({"minimum_legs": minimum_size, "first_minimum_legs": premise,
                    "rejecting_subsets_by_size": dict(sorted(Counter(len(row["legs"]) for row in failed).items()))})
    minimal = []
    starts = [sorted(scopes[premise], reverse=reverse) for reverse in (False, True)]
    for ordering in starts:
        retained = scopes[premise]
        for pair in ordering:
            reduced = retained - {pair}
            if not any(test_scope(buckets, reduced, cache, budget)):
                retained = reduced
        minimal.append(retained)
    candidate = min(minimal, key=lambda scope: (len(scope), sorted(scope)))
    core = narrow(buckets, candidate)
    negative = direct_replay(core, range(4), budget, False)
    assert all(case["parity_capacity_fit"][2] == 0 for case in negative)
    positive = []
    for pair in sorted(candidate):
        reduced = candidate - {pair}
        fits_by_sign = test_scope(buckets, reduced, cache, budget)
        good = next(k for k, count in enumerate(fits_by_sign) if count)
        proof = direct_replay(narrow(buckets, reduced), [good], budget, True)
        assert isinstance(proof, dict)
        positive.append({"extra_pair_removed": pair, **proof})
    earlier = []
    for chosen in itertools.combinations(IDS, minimum_size - 1):
        scope = scopes[chosen]
        counts = cache[scope]
        good = next(k for k, count in enumerate(counts) if count)
        proof = direct_replay(narrow(buckets, scope), [good], budget, True)
        assert isinstance(proof, dict)
        earlier.append({"legs": chosen, **proof})
    payload.update({"complete": True, "catalogue_queries": len(cache), "subset_sizes_before_tie": list(map(len, minimal)),
                    "coordinate_core": [[vars(edge) for edge in bucket] for bucket in core],
                    "core_negative_replay": negative, "core_pair_removal_witnesses": positive,
                    "one_fewer_leg_witnesses": earlier})


def main():
    legs, cells = physical.leg_pairs(), physical.physical_labels()
    buckets = physical_buckets(legs, cells, 0)
    budget = Budget(remaining())
    payload = {"complete": False}
    try:
        run(buckets, legs, budget, payload)
    except Capped:
        payload["reason"] = "cpu"
    payload["cpu_seconds"] = budget.used()
    (RESULTS / "certificate.json").write_text(json.dumps(payload, separators=(",", ":")) + "\n")
    summary = {k: v for k, v in payload.items() if k not in (
        "whole_legs", "coordinate_core", "core_pair_removal_witnesses", "one_fewer_leg_witnesses")}
    summary["core_edges"] = sum(map(len, payload.get("coordinate_core", [])))
    summary["positive_replays"] = [len(payload.get(key, [])) for key in ("core_pair_removal_witnesses",
                                                                        "one_fewer_leg_witnesses")]
    print(json.dumps(summary))


def proof_audit():
    source = json.loads((RESULTS / "certificate.json").read_text())
    assert source["complete"]
    budget = Budget(min(30, remaining() - source["cpu_seconds"]))
    legs, cells = physical.leg_pairs(), physical.physical_labels()
    full = physical_buckets(legs, cells, 0)
    scope = {tuple(tuple(cell) for cell in edge["coordinates"]) for group in source["coordinate_core"] for edge in group}
    core = narrow(full, scope)
    assert json.dumps([[vars(edge) for edge in group] for group in core]) == json.dumps(source["coordinate_core"])
    policies = list(itertools.product(*(range(-1, len(bucket)) for bucket in core)))
    zero = make_graph(core, (0, 0, 0), N)
    largest = Counter()
    universal = set(range(N))
    unique = 0
    for policy in policies:
        budget.left()
        groups = components(zero, policy)
        assert groups is not None and WANT not in attainable(groups)
        size = max(len(left) for left, _ in groups)
        largest[size] += 1
        top = [set(left) for left, _ in groups if len(left) == size]
        if len(top) == 1:
            unique += 1
            universal.intersection_update(top[0])

    coordinates = [edge.coordinates for group in core for edge in group]
    starts = [0, len(core[0]), len(core[0]) + len(core[1])]
    removed = [frozenset(starts[k] + j for k, j in enumerate(policy) if j >= 0) for policy in policies]
    summaries = []
    for signs in SIGN_MENU[1:]:
        arrows = [edge for group in quota_groups(core, signs) for edge in group]
        candidates = set()
        for dropped in removed:
            budget.left()
            keep = [i for i in range(len(arrows)) if i not in dropped]
            groups, circuit = signed.bfs_groups([arrows[i] for i in keep], N)
            assert groups is None and circuit
            candidates.add(tuple(keep[j] for j in circuit))
        covered = {circuit: {i for i, dropped in enumerate(removed) if dropped.isdisjoint(circuit)}
                   for circuit in candidates}
        unresolved = set(range(len(policies)))
        selected = []
        while unresolved:
            budget.left()
            cycle = min(covered, key=lambda ids: (-len(covered[ids] & unresolved), len(ids),
                                                  tuple(coordinates[i] for i in ids)))
            fresh = covered[cycle] & unresolved
            assert fresh
            degrees = Counter(node for i in cycle for node in arrows[i][:2])
            assert sum(arrows[i][2] for i in cycle) % 2 == 1 and all(n % 2 == 0 for n in degrees.values())
            selected.append({"coordinates": [coordinates[i] for i in cycle], "glyph_edges": [arrows[i] for i in cycle],
                             "total_policies_covered": len(covered[cycle]), "additional_coverage": len(fresh)})
            unresolved -= fresh
        assert sum(entry["additional_coverage"] for entry in selected) == len(policies)
        summaries.append({"signs": signs, "distinct_circuits_recovered": len(candidates), "cover": selected})
    payload = {"zero_largest_component_histogram": dict(sorted(largest.items())),
               "zero_policies_unique_largest": unique, "zero_largest_intersection": sorted(universal),
               "parity_circuit_covers": summaries, "policies_per_sign": len(policies),
               "cpu_seconds": budget.used()}
    (RESULTS / "certificate_audit.json").write_text(json.dumps(payload, separators=(",", ":")) + "\n")
    print(json.dumps({**payload, "parity_circuit_covers": [len(row["cover"]) for row in summaries]}))


if __name__ == "__main__":
    if sys.argv[1:] == ["audit"]:
        proof_audit()
    else:
        main()
