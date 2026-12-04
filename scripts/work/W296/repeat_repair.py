"""Price dropping the repeated-label equalities while retaining the copy geometry."""

import argparse
from collections import defaultdict
from itertools import combinations
import json
import random
import resource
from time import monotonic, process_time
import warnings

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

from algebra import Arrow, set_bits, xor_columns, xor_rows
from inputs import RESULTS, eyes, retained_ids, save
from joint_repair import lp_certificate, matrix, verify_dual

SEED = 2026120429613


def packet(records, row_count):
    """The input record keeps the global physical incidence ID and both ends."""
    known = {}
    for _, _, ends in records:
        for panel, body, label in ends:
            assert known.setdefault((panel, body), label) == label
    ordered = sorted(known)
    to_id = {key: i for i, key in enumerate(ordered)}
    nodes = [(panel, body, known[panel, body]) for panel, body in ordered]
    fixed = [Arrow(row, index, to_id[tuple(a[:2])], to_id[tuple(b[:2])])
             for index, row, (a, b) in records]
    # The additional row is a zero-mask equality row. Include a self-loop to
    # impose zero in the reducer, then discard that artificial row in replay.
    fixed.append(Arrow(row_count, -1, 0, 0))
    labels = defaultdict(list)
    for i, (panel, _, label) in enumerate(nodes):
        labels[panel, label].append(i)
    active = [group for group in labels.values() if len(group) > 1]
    optional = sorted(i for group in active for i in group)
    return fixed, nodes, active, optional


def equations(fixed, groups, optional, released):
    marked = {optional[i] for i in released}
    output = fixed.copy()
    equality_row = fixed[-1].row
    for group in groups:
        first = None
        for second in group:
            if second not in marked:
                if first is None:
                    first = second
                else:
                    output.append(Arrow(equality_row, -1, first, second))
    return output


def forbidden(classes, nodes):
    for group_index, group in enumerate(classes):
        for i, j in combinations(range(len(group)), 2):
            a, b = group[i], group[j]
            if nodes[a][0] == nodes[b][0] and nodes[a][2] != nodes[b][2]:
                yield group_index, i, j, a, b


def upper(fixed, groups, nodes, optional, released):
    arrows = equations(fixed, groups, optional, set(released))
    _, clashes = xor_columns(arrows, len(nodes), fixed[-1].row + 1, list(range(len(arrows) - 1, -1, -1)))
    assert not list(forbidden(clashes, nodes))
    return len(released)


def replay_support(fixed, nodes, proof):
    original = {a.offset: a for a in fixed if a.offset != -1}
    coords = {(p, i): node for node, (p, i, _) in enumerate(nodes)}
    endpoints = set()
    row_masks = set()
    equality_ends = set()
    for ref in proof["physical_incidences"]:
        a = original[ref]
        endpoints ^= {a.source} ^ {a.target}
        row_masks ^= {a.row}
    for left, right in proof["repeat_links"]:
        a, b = coords[tuple(left)], coords[tuple(right)]
        assert nodes[a][0] == nodes[b][0] and nodes[a][2] == nodes[b][2] and a != b
        endpoints ^= {a} ^ {b}
        equality_ends.update((a, b))
    a, b = (coords[tuple(w)] for w in proof["collision"])
    assert nodes[a][0] == nodes[b][0] and nodes[a][2] != nodes[b][2] and a != b
    assert endpoints == {a, b} and not row_masks and equality_ends
    return equality_ends


def separation(fixed, nodes, groups, optional, released, already):
    arrows = equations(fixed, groups, optional, released)
    _, classes, traces = xor_rows(arrows, len(nodes), list(range(len(arrows))))
    option = {i: j for j, i in enumerate(optional)}
    supports = {}
    for g, i, j, a, b in forbidden(classes, nodes):
        trace = (traces[g][i - 1] if i else 0) ^ traces[g][j - 1]
        incidences = []
        repeat_links = []
        for index in set_bits(trace):
            edge = arrows[index]
            if index < len(fixed) - 1:
                incidences.append(edge.offset)
            elif index >= len(fixed):
                repeat_links.append([nodes[edge.source][:2], nodes[edge.target][:2]])
        proof = {"physical_incidences": incidences, "repeat_links": repeat_links,
                 "collision": [nodes[a][:2], nodes[b][:2]]}
        used = replay_support(fixed, nodes, proof)
        clause = tuple(sorted(option[node] for node in used))
        assert not set(clause) & released and clause not in already
        supports.setdefault(clause, proof)
    return [(clause, supports[clause]) for clause in sorted(supports, key=lambda x: (len(x), x))[:128]]


def greedy(fixed, nodes, optional, seed, breadth):
    width = len(nodes) + fixed[-1].row + 1

    def add(forms, a, b, row=None):
        v = forms[a] ^ forms[b]
        if row is not None:
            v ^= forms[len(nodes) + row]
        if v:
            pivot = v & -v
            return tuple(x ^ v if x & pivot else x for x in forms)
        return forms

    forms = tuple(1 << i for i in range(width))
    for a in fixed:
        forms = add(forms, a.source, a.target, a.row)
    label_keys = [(p, label) for p, _, label in nodes]

    def clean(state):
        seen = {}
        for (panel, label), x in zip(label_keys, state):
            if seen.setdefault((panel, x), label) != label:
                return False
        return True

    assert clean(forms)
    rng = random.Random(seed)
    best = tuple(range(len(optional)))
    for _ in range(breadth):
        ordering = list(range(len(optional)))
        rng.shuffle(ordering)
        anchor = {}
        source = forms
        released = []
        for index in ordering:
            node = optional[index]
            previous = anchor.setdefault(label_keys[node], node)
            candidate = add(source, previous, node)
            if clean(candidate):
                source = candidate
            else:
                released.append(index)
        outcome = tuple(sorted(released))
        if (len(outcome), outcome) < (len(best), best):
            best = outcome
    return best


def search(records, row_count, seed, breadth=64, rounds=48, limit=6):
    fixed, nodes, groups, optional = packet(records, row_count)
    weights = [1] * len(optional)
    winner = greedy(fixed, nodes, optional, seed, breadth)
    highest = upper(fixed, groups, nodes, optional, winner)
    first_upper = highest
    cuts = dict(separation(fixed, nodes, groups, optional, set(), {}))
    initial_cuts = len(cuts)

    def constraints():
        return [(tuple((i, 1) for i in support), 1, None) for support in sorted(cuts)]

    least, evidence = lp_certificate(weights, constraints())
    first_lower = least
    calls = []
    stop = "round_cap"

    for ordinal in range(rounds):
        if least == highest:
            stop = "verified_bounds_met"
            break
        model, floors = matrix(constraints() + [(tuple(enumerate(weights)), 0, None)], len(weights))
        floors[-1] = -np.inf
        ends = np.full(len(floors), np.inf)
        ends[-1] = highest - 1
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=RuntimeWarning,
                                    message="Unrecognized options detected.*")
            trial = milp(weights, integrality=np.ones(len(weights)),
                         bounds=Bounds(0, 1), constraints=LinearConstraint(model, floors, ends),
                         options={"threads": 1, "time_limit": limit})
        entry = {"ordinal": ordinal, "status": int(trial.status)}
        calls.append(entry)
        if trial.x is None:
            stop = "no_optimizer_candidate"
            break
        released = {i for i, x in enumerate(np.rint(trial.x)) if x == 1}
        assert len(released) < highest and all(released & set(clause) for clause in cuts)
        new = separation(fixed, nodes, groups, optional, released, cuts)
        entry["candidate_cost"] = len(released)
        entry["new_witnesses"] = len(new)
        if new:
            cuts.update(new)
        else:
            winner = tuple(sorted(released))
            highest = upper(fixed, groups, nodes, optional, winner)

        if ordinal % 4 == 3:
            lb, cert = lp_certificate(weights, constraints())
            if lb > least:
                least, evidence = lb, cert

    lb, cert = lp_certificate(weights, constraints())
    if lb > least:
        least, evidence = lb, cert
    assert least <= highest == upper(fixed, groups, nodes, optional, winner)
    proof = []
    for line in evidence:
        named = tuple(i for i, coeff in line["terms"] if coeff == 1)
        assert len(named) == len(line["terms"])
        proof.append({**line, "collision_proof": cuts[named]})
    return {
        "optional_positions": [nodes[node] for node in optional],
        "initial_lower": first_lower, "initial_upper": first_upper,
        "verified_lower": least, "verified_upper": highest, "released": winner,
        "dual": proof, "initial_witnesses": initial_cuts, "all_witnesses": len(cuts),
        "calls": calls, "stop": stop,
    }


def audit(records, row_count, result):
    fixed, nodes, groups, optional = packet(records, row_count)
    assert [list(nodes[i]) for i in optional] == [list(v) for v in result["optional_positions"]]
    to_option = {node: i for i, node in enumerate(optional)}
    for entry in result["dual"]:
        support = replay_support(fixed, nodes, entry["collision_proof"])
        assert entry["rhs"] == 1 and all(w == 1 for _, w in entry["terms"])
        assert set(i for i, _ in entry["terms"]) == {to_option[node] for node in support}
    assert verify_dual([1] * len(optional), result["dual"]) == result["verified_lower"]
    assert upper(fixed, groups, nodes, optional, result["released"]) == result["verified_upper"]


def qualification():
    rng = random.Random(SEED)
    subsets = 0
    for ordinal in range(24):
        anchors = ordinal % 3
        records = []
        a, b, c = rng.sample("ABCDEFGHI", 3)
        labels = rng.sample(range(83), 2 * anchors + 4)
        for j in range(anchors + 1):
            left = (a, 2 * j, labels[2 * j])
            right = (a, 2 * j + 1, labels[2 * j] if j < anchors else labels[2 * j + 1])
            middle = [(b, j, j), (c, j, j)]
            edges = [(left, middle[0]), (middle[0], middle[1]), (right, middle[1])]
            records.extend((3 * j + r, r, edge) for r, edge in enumerate(edges))
        fixed, nodes, groups, optional = packet(records, 3)
        best = len(optional)
        for mask in range(1 << len(optional)):
            release = set(set_bits(mask))
            arrows = equations(fixed, groups, optional, release)
            _, clashes = xor_columns(arrows, len(nodes), 4, list(range(len(arrows))))
            if not list(forbidden(clashes, nodes)):
                best = min(best, len(release))
            subsets += 1
        assert best == anchors
        trial = search(records, 3, SEED + ordinal, breadth=16, rounds=16, limit=2)
        assert trial["verified_lower"] == trial["verified_upper"] == best
        audit(records, 3, trial)
    return {"packets": 24, "exhaustive_release_subsets": subsets, "seed": SEED}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true")
    replay = parser.parse_args().replay
    resource.setrlimit(resource.RLIMIT_CPU, (650, 651))
    started, cpu = monotonic(), process_time()
    q = None if replay else qualification()
    if q is not None:
        print("qualification", q, flush=True)
    passages, primary, _, catalogue = eyes()
    output = {}
    for trim in (0, 4):
        ids = retained_ids(primary, passages, trim, -1)
        records = [(i, primary[i].row, [
            (c["panel"], c["body"], c["label"])
            for c in catalogue["incidences_by_id"][i]["cells"]
        ]) for i in ids]
        if replay:
            trial = json.loads((RESULTS / f"repeat_trim{trim}.json").read_text())
        else:
            trial = search(records, len(passages), SEED + trim)
            trial["qualification"] = q
            trial["timing_cumulative"] = {"seconds": monotonic() - started, "cpu_seconds": process_time() - cpu}
            save(f"repeat_trim{trim}.json", trial)
        audit(records, len(passages), trial)
        output[trim] = [trial["verified_lower"], trial["verified_upper"]]
        print(trim, output[trim], trial["stop"], trial["timing_cumulative"], flush=True)
    if replay:
        save("repeat_replay.json", {"verified_intervals": output, "cpu_seconds": process_time() - cpu})


if __name__ == "__main__":
    main()
