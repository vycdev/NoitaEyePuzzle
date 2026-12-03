#!/usr/bin/env python3
"""Sample relaxed run rotations conditional on atlas maximality and cuts."""

import argparse
import hashlib
import json
import math
import random
import runpy
import subprocess
import time
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product

from audit import replay_rows
from relaxed import checked_witness, constraints, core_mask, holds, patched_packet
from screen_wraps import write_receipt
from verify_proposals import direct_cuts
from wraps import OUT, load_inputs, maps, menu, score

from catalogue import ATTEMPT_CAP, BRUTE, CUTS, REPLICATES, WRAPPER, make_catalogue
from catalogue import selector, verify_selector
from flanks import free_runs
from replay import digest
from robust_flanks import partition

ASSIGNMENT_CAP = 1_000_000
SEED = 94102026


def weighted_table(indices, options, allowed):
    counts = []
    cumulative = []
    total = 0
    for keys in product(*(options[i] for i in indices)):
        if allowed(keys):
            total += math.prod(len(options[i][key]) for i, key in zip(indices, keys))
            counts.append(keys)
            cumulative.append(total)
    return counts, cumulative


def weighted_pruned_table(indices, options, factors, permits):
    order = []
    unplaced = set(indices)
    while unplaced:
        placed = set(order)
        variable = min(unplaced, key=lambda i: (
            -sum(i in scope and bool(scope & placed) for scope, _ in factors), len(options[i]), i
        ))
        order.append(variable)
        unplaced.remove(variable)
    position = {run: i for i, run in enumerate(order)}
    test_at = defaultdict(list)
    for scope, factor in factors:
        test_at[max(scope, key=position.get)].append(factor)

    choices = []
    cumulative = []
    chosen = {}
    checked = 0
    total = 0

    def search(depth, weight):
        nonlocal checked, total
        if depth == len(order):
            total += weight
            choices.append(tuple(chosen[i] for i in indices))
            cumulative.append(total)
            return True
        i = order[depth]
        for label, offsets in options[i].items():
            if checked == ASSIGNMENT_CAP:
                return False
            checked += 1
            chosen[i] = label
            if all(permits(factor, chosen) for factor in test_at[i]):
                if not search(depth + 1, weight * len(offsets)):
                    return False
        chosen.pop(i, None)
        return True

    complete = search(0, 1)
    return choices, cumulative, checked, complete


def tiny_controls():
    raw = [(0, 0, 1, 2), (0, 1, 1, 2, 2), (3, 4), (5, 5, 6), (7, 7, 8)]
    options = []
    for seq in raw:
        groups = defaultdict(list)
        for index, value in enumerate(seq):
            groups[(value,)].append(index)
        options.append(dict(groups))
    a = weighted_table((0, 1, 2), options, lambda x: x[0] != x[1] and x[1][0] + x[2][0] == 5)
    b = weighted_table((3,), options, lambda x: x[0][0] == 5)
    actual = Counter()
    for v in product(*raw):
        if v[0] != v[1] and v[1] + v[2] == 5 and v[3] == 5:
            actual[v] += 1
    prefix = a[1][-1] * b[1][-1]
    assert prefix * len(raw[4]) == sum(actual.values())
    synthesized = Counter()
    for i in range(len(a[0])):
        weight_a = a[1][i] - (a[1][i - 1] if i else 0)
        for j in range(len(b[0])):
            weight_b = b[1][j] - (b[1][j - 1] if j else 0)
            v = tuple(k[0] for k in a[0][i] + b[0][j])
            for label in raw[4]:
                synthesized[v + (label,)] += weight_a * weight_b
    assert synthesized == actual
    assert partition(({0, 1}, {1, 2}, {3})) == [(0, 1, 2), (3,)]
    factors = [({0, 1}, 0), ({1, 2}, 1)]

    def permits(factor, keys):
        if factor == 0:
            return keys[0] != keys[1]
        return keys[1][0] + keys[2][0] == 5

    pruned, totals, checked, complete = weighted_pruned_table((0, 1, 2), options, factors, permits)
    assert complete and totals[-1] == a[1][-1]

    def weights(labels, sums):
        return dict(zip(labels, (upper - lower for lower, upper in zip((0, *sums), sums))))

    assert weights(pruned, totals) == weights(*a)
    return {"exhaustive_vectors": math.prod(map(len, raw)), "legal_vectors": sum(actual.values()),
            "distinct_legal_vectors": len(actual), "pruned_partial_assignments": checked}


def build_plan(bodies, runs, rules, prune):
    lookup = {(run["name"], p): (index, p - run["lo"])
              for index, run in enumerate(runs) for p in range(run["lo"], run["hi"])}
    live = {}
    for _, first, second, chart in rules:
        assert holds(bodies[first[0]][first[1]], bodies[second[0]][second[1]], chart)
        for cell in (first, second):
            if cell in lookup:
                i, pos = lookup[cell]
                if len({values[pos] for _, values in runs[i]["rotations"]}) > 1:
                    live[cell] = lookup[cell]

    scopes = [{live[c][0] for c in (a, b) if c in live} for _, a, b, _ in rules]
    parts = partition(scopes)
    touched = set(live.values())
    coordinates = {i: sorted(pos for run, pos in touched if run == i) for i in range(len(runs))}
    options = {i: defaultdict(list) for i in range(len(runs)) if coordinates[i]}
    view = {}
    for i, domain in options.items():
        for offset_index, (_, values) in enumerate(runs[i]["rotations"]):
            key = tuple(values[pos] for pos in coordinates[i])
            domain[key].append(offset_index)
        for cell, (run, pos) in live.items():
            if run == i:
                view[cell] = i, coordinates[i].index(pos)

    tables = []
    metadata = []
    for component in parts:
        factors = [(scope, rule) for rule, scope in zip(rules, scopes) if scope and scope <= set(component)]
        count = math.prod(len(options[i]) for i in component)
        row = {"runs": component, "rules": [factor[0] for _, factor in factors], "projections": count,
               "unconditioned_vectors": math.prod(len(runs[i]["rotations"]) for i in component)}

        def permits(rule, chosen):
            def at(cell):
                if cell not in view:
                    return bodies[cell[0]][cell[1]]
                run, pos = view[cell]
                return chosen[run][pos]

            _, a, b, chart = rule
            return holds(at(a), at(b), chart)

        if prune:
            labels, weights, checked, complete = weighted_pruned_table(component, options, factors, permits)
            row["partial_assignments_checked"] = checked
            if not complete:
                metadata.append({**row, "status": "capped"})
                continue
        elif count <= ASSIGNMENT_CAP:
            def combine(keys):
                chosen = dict(zip(component, keys))
                return all(permits(factor, chosen) for _, factor in factors)

            labels, weights = weighted_table(component, options, combine)
        else:
            metadata.append({**row, "status": "capped"})
            continue
        assert weights and 0 < weights[-1] <= row["unconditioned_vectors"]
        tables.append((component, labels, weights))
        metadata.append({**row, "status": "complete", "viable_projections": len(labels),
                         "viable_vectors": weights[-1]})

    free = sorted(set(range(len(runs))) - set(options))
    complete = len(tables) == len(parts)
    all_vectors = math.prod(len(run["rotations"]) for run in runs)
    unrestricted = math.prod(len(runs[i]["rotations"]) for i in free)
    conditioned = unrestricted * math.prod(weights[-1] for _, _, weights in tables) if complete else None
    report = {"constraints": len(rules), "fixed_constraints": sum(not scope for scope in scopes),
              "components": metadata, "unconstrained_runs": free, "vectors": all_vectors,
              "conditioned_vectors": conditioned, "necessary_event_rate": str(Fraction(conditioned, all_vectors))
              if complete else None}
    return tables, options, free, complete, report


def sample_vector(runs, plan, options, free, rng):
    indices = {}
    for component, keys, cumulative in plan:
        projected = keys[bisect_right(cumulative, rng.randrange(cumulative[-1]))]
        for index, key in zip(component, projected):
            indices[index] = rng.choice(options[index][key])
    indices.update({i: rng.randrange(len(runs[i]["rotations"])) for i in free})
    assert len(indices) == len(runs)
    return indices


def sample_null(process, brute, bodies, entries, charts, protected, runs, plan, options, free):
    rng = random.Random(SEED)
    expected = make_catalogue(entries)
    expected_set = set(expected)
    trials = menu(entries)
    stats = Counter()
    records = []
    stream = hashlib.sha256()
    independent = []
    rejects = 0
    for attempt in range(1, ATTEMPT_CAP + 1):
        offsets = sample_vector(runs, plan, options, free, rng)
        updates = {index: runs[index]["rotations"][j][1] for index, j in offsets.items()}
        packet = patched_packet(bodies, runs, updates)
        cuts, endpoints = selector(process, packet)
        assert cuts == CUTS == direct_cuts(packet) and expected_set <= set(endpoints)
        row = {"attempt": attempt, "digest": digest(packet), "accepted": endpoints == expected}
        if attempt <= 2:
            assert verify_selector(brute, packet, endpoints)
            independent.append(attempt)
        if row["accepted"]:
            result = score(packet, trials, charts)
            stats[result["T"]] += 1
            row.update({"T": result["T"], "hits": result["hits"]})
            if result["T"] > 0:
                assert checked_witness(process, brute, packet, bodies, protected, runs, "rotation", expected)
                replay_rows(packet, trials, result)
                if attempt not in independent:
                    independent.append(attempt)
        else:
            rejects += 1
        stream.update((json.dumps(row, separators=(",", ":")) + "\n").encode())
        if row["accepted"] or attempt <= 2:
            records.append(row)
        if sum(stats.values()) == REPLICATES:
            break
    return {"seed": SEED, "T_histogram": stats, "accepted": sum(stats.values()), "rejected": rejects,
            "checked_by_independent_selector": independent, "retained_proposals": records,
            "proposal_stream_sha256": stream.hexdigest()}


def main(plan_only, prune):
    started = time.monotonic()
    controls = tiny_controls()
    bodies, entries = load_inputs()
    charts = maps(bodies, entries)
    protected = core_mask(bodies, entries)
    runs, _ = free_runs(bodies, protected)
    rules = constraints(bodies, entries, charts)
    plan, options, free, complete, report = build_plan(bodies, runs, rules, prune)
    print(json.dumps({"controls": controls, "plan": report}), flush=True)
    if plan_only:
        return
    result = {"controls": controls, "plan": report, "complete": complete}
    if complete:
        expected = make_catalogue(entries)
        brute = runpy.run_path(str(BRUTE))["brute_detector"]
        record = json.loads((OUT / "relaxed.json").read_text())
        old = next(row for row in record["laws"]["rotation"]["support"]["merged"] if row["passes_catalogue"])
        packet = patched_packet(bodies, runs, {int(i): values for i, values in old["updates"].items()})
        assert digest(packet) == old["digest"]
        assert all(holds(packet[a[0]][a[1]], packet[b[0]][b[1]], chart) for _, a, b, chart in rules)
        assert replay_rows(packet, menu(entries))[1] == old["T"] >= 2
        with subprocess.Popen(["node", str(WRAPPER)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              text=True) as process:
            assert checked_witness(process, brute, packet, bodies, protected, runs, "rotation", expected)
            result["reference"] = sample_null(process, brute, bodies, entries, charts, protected,
                                              runs, plan, options, free)
        assert process.returncode == 0
        result["known_two_hit_witness"] = old["digest"]
        result["complete"] = result["reference"]["accepted"] == REPLICATES
        print(json.dumps({k: v for k, v in result["reference"].items() if k != "retained_proposals"}), flush=True)
    result["wall_seconds"] = round(time.monotonic() - started, 6)
    write_receipt("local_condition_pruned.json" if prune else "local_condition.json", result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan-only", action="store_true")
    parser.add_argument("--prune", action="store_true")
    args = parser.parse_args()
    main(args.plan_only, args.prune)
