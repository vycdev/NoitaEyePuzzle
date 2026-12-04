"""Certify tandem phase incompatibilities on the fixed passage atlas."""

import argparse
import json
import random
import time
from collections import Counter, defaultdict
from itertools import combinations, permutations, product

import independent
from screen import (GENERATED, HITT, KRYHA, MENU, read_protocol, RESULTS, ROOT, WIDTH, dump, pin,
                    read_inputs, utc)
from trial import atlas_rows

ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
ORIGINS = tuple(product((1, -1), range(23), range(17)))
COPY_SEED = 20263203224


def phase_path(sign, h_origin, k_origin, length):
    phase = 0
    path = []
    for t in range(length):
        path.append(phase)
        phase = (phase + HITT[(t + h_origin) % 23] + sign * KRYHA[(t + k_origin) % 17]) % WIDTH
    return path


def qualify_origins(length):
    phases = {origin: phase_path(*origin, length) for origin in ORIGINS}
    for (sign, h, k), phases_here in phases.items():
        assert phases_here == [independent.displacement(t, 1, sign, h, k) for t in range(length)]
        successor = phases[sign, (h + 1) % 23, (k + 1) % 17]
        constant = HITT[h] + sign * KRYHA[k]
        assert successor == [(independent.displacement(t + 1, 1, sign, h, k) - constant) % WIDTH
                             for t in range(length)]
    return phases


def equation_rows(raw, registration, phases):
    _, a, start_a, b, start_b, length = registration
    return [(raw[a][start_a + i + 1], raw[b][start_b + i + 1],
             (phases[start_b + i] - phases[start_a + i]) % WIDTH) for i in range(length)]


def tree_path(tree, start, end):
    queue = [start]
    previous = {start: None}
    for node in queue:
        if node == end:
            break
        for other, idx, direction in tree[node]:
            if other not in previous:
                previous[other] = node, idx, direction
                queue.append(other)
    witness = []
    while end != start:
        end, idx, direction = previous[end]
        witness.append((idx, direction))
    return tuple(reversed(witness))


def contradiction(rows, omitted, width):
    graph = defaultdict(list)
    for i, (a, b, delta) in enumerate(rows):
        if i in omitted:
            continue
        if (a == b) != (delta == 0):
            return ((i, 1),)
        if a != b:
            graph[a].append((b, delta, i, 1))
            graph[b].append((a, -delta, i, -1))
    potential = {}
    tree = defaultdict(list)
    for root in graph:
        if root in potential:
            continue
        queue = [root]
        potential[root] = 0
        site = {0: root}
        for a in queue:
            for b, delta, i, sign in graph[a]:
                slot = (potential[a] + delta) % width
                if b in potential:
                    if potential[b] != slot:
                        return tree_path(tree, a, b) + ((i, -sign),)
                    continue
                tree[a].append((b, i, sign))
                tree[b].append((a, i, -sign))
                if slot in site:
                    return tree_path(tree, site[slot], b)
                potential[b] = slot
                site[slot] = b
                queue.append(b)
    return ()


def deletion_test(rows, omitted, budget, width):
    witness = contradiction(rows, omitted, width)
    if not witness:
        return sorted(omitted), None
    children = []
    if budget:
        for index, _ in witness:
            survivor, proof = deletion_test(rows, omitted | {index}, budget - 1, width)
            if survivor is not None:
                return survivor, None
            children.append(proof)
    return None, (witness, children)


def lower_bound(rows, width=WIDTH):
    proof = None
    for budget in range(3):
        survivor, rejected = deletion_test(rows, frozenset(), budget, width)
        if survivor is not None:
            return budget, survivor, proof
        proof = rejected
    return 3, None, proof


def verify_proof(rows, proof, omitted, budget, width):
    witness, children = proof
    labels = []
    total = 0
    positions = [i for i, _ in witness]
    assert len(positions) == len(set(positions)) and not (set(positions) & omitted)
    for i, direction in witness:
        a, b, delta = rows[i]
        assert direction in (1, -1)
        first, last = (a, b) if direction == 1 else (b, a)
        if not labels:
            labels.append(first)
        assert labels[-1] == first
        labels.append(last)
        total += direction * delta
    assert (labels[0] == labels[-1]) != (total % width == 0)
    assert len(children) == (len(positions) if budget else 0)
    return 1 + sum(verify_proof(rows, child, omitted | {position}, budget - 1, width)
                   for position, child in zip(positions, children))


def verify_relaxed_consistency(rows, omitted, width):
    """Merge disjoint coordinate systems and check their relative assignments."""
    nodes = sorted({glyph for i, (a, b, _) in enumerate(rows) if i not in omitted for glyph in (a, b)})
    groups = {node: {node} for node in nodes}
    coordinates = dict.fromkeys(nodes, 0)
    for i, (a, b, difference) in enumerate(rows):
        if i in omitted:
            continue
        translation = (difference + coordinates[a] - coordinates[b]) % width
        left, right = groups[a], groups[b]
        if left is right:
            if translation:
                return False
        else:
            for node in right:
                coordinates[node] = (coordinates[node] + translation) % width
                groups[node] = left
            left.update(right)
    slots = {(min(groups[node]), coordinates[node]) for node in nodes}
    return len(slots) == len(nodes)


def certified(rows, width=WIDTH):
    result, omitted, proof = lower_bound(rows, width)
    if omitted is not None:
        assert result == len(omitted) and verify_relaxed_consistency(rows, set(omitted), width)
    assert (proof is not None) == bool(result)
    nodes = verify_proof(rows, proof, frozenset(), result - 1, width) if result else 0
    return result, omitted, proof, nodes


def oracle_feasible(rows, width):
    """Exhaust coordinate permutations within each connected component."""
    unassigned = {glyph for a, b, _ in rows for glyph in (a, b)}
    while unassigned:
        component = {min(unassigned)}
        while True:
            expanded = component | {glyph for a, b, _ in rows if a in component or b in component
                                    for glyph in (a, b)}
            if expanded == component:
                break
            component = expanded
        vertices = sorted(component)
        edges = [(vertices.index(a), vertices.index(b), delta) for a, b, delta in rows if a in component]
        for tail in permutations(range(1, width), len(vertices) - 1):
            slots = (0, *tail)
            if all((slots[b] - slots[a]) % width == delta for a, b, delta in edges):
                break
        else:
            return False
        unassigned.difference_update(component)
    return True


def qualify_search():
    rng = random.Random(COPY_SEED)
    grades = Counter()
    tested = 0
    for width in (5, 7):
        for _ in range(128):
            count = rng.randint(2, 8)
            rows = [(rng.randrange(width), rng.randrange(width), rng.randrange(width))
                    for _ in range(count)]
            level = 3
            for depth in range(3):
                if any(oracle_feasible([row for i, row in enumerate(rows) if i not in omitted], width)
                       for omitted in combinations(range(count), depth)):
                    level = depth
                    break
            actual, _, _, _ = certified(rows, width)
            assert actual == level
            grades[actual] += 1
            tested += 1
    planted = Counter()
    for case in range(16):
        sign = (-1, 1)[case % 2]
        h, k = rng.randrange(23), rng.randrange(17)
        before = case % 2
        chart = rng.sample(range(WIDTH), WIDTH)
        left, right, length = 11 + case, 367 + case, 59
        source = [rng.randrange(WIDTH) for _ in range(length)]
        for changes in (0, 1, 2):
            other = source.copy()
            for index in rng.sample(range(length), changes):
                other[index] = (source[index] + rng.randrange(1, WIDTH)) % WIDTH
            phases_a = [independent.displacement(left + i + before, 1, sign, h, k) for i in range(length)]
            phases_b = [independent.displacement(right + i + before, 1, sign, h, k) for i in range(length)]
            rows = [(chart[(p + a) % WIDTH], chart[(q + b) % WIDTH], (b - a) % WIDTH)
                    for p, q, a, b in zip(source, other, phases_a, phases_b)]
            actual, _, _, _ = certified(rows)
            assert actual <= changes
            planted[changes, actual] += 1
    actual, _, proof, nodes = certified([(0, 0, 1), (1, 1, 2), (2, 3, 0)])
    assert actual == nodes == 3 and proof
    return {"exhaustive_tiny_cases": tested, "tiny_grades": sorted(grades.items()),
            "supplied_chart_plants": [[expected, actual, count] for (expected, actual), count in sorted(planted.items())],
            "forced_three_difference_fixture": 1}


def fixed_menu(raw, chart, registrations):
    samples = json.loads((GENERATED / "outputs.json").read_bytes())["eyes"][:8]
    reports = []
    for setting, sample in zip(MENU[:8], samples):
        assert tuple(sample["setting"]) == setting
        _, keyword, sign, timing = setting
        letters = independent.ALPHABET
        order = sorted(letters, key=lambda char: (char not in keyword,
                       keyword.find(char) if char in keyword else letters.find(char)))
        deck = [chart[letters.index(char)] for char in order]
        phases = [independent.displacement(t + (timing == "before"), 1, sign)
                  for t in range(max(map(len, raw)) - 1)]
        exact = []
        for registration in registrations:
            name, a, left, b, right, length = registration
            rows = equation_rows(raw, registration, phases)
            by_chart = [(deck.index(y) - deck.index(x)) % WIDTH == delta for x, y, delta in rows]
            by_text = [sample["texts"][a][left + i] == sample["texts"][b][right + i] for i in range(length)]
            assert by_chart == by_text
            mismatch = next((i for i, same in enumerate(by_chart) if not same), None)
            first = None if mismatch is None else {"offset": mismatch, "a_cell": left + mismatch,
                    "b_cell": right + mismatch, "a_glyph": rows[mismatch][0], "b_glyph": rows[mismatch][1],
                    "expected_slot_delta": rows[mismatch][2],
                    "actual_slot_delta": (deck.index(rows[mismatch][1]) - deck.index(rows[mismatch][0])) % WIDTH}
            exact.append({"window": name, "length": length, "agreements": sum(by_chart), "first_mismatch": first})
        reports.append({"setting": setting, "windows": exact, "agreements": sum(x["agreements"] for x in exact)})
    return reports


def summary(records, registrations):
    regions = {"all": range(18), "early": range(5), "late": range(5, 18)}
    grouped = {region: {"surviving_common_origins_at_bound": [sum(
        all(record["grades"][i] <= bound for i in group) for record in records) for bound in range(3)],
        "min_disqualified_windows_by_bound": [min(sum(record["grades"][i] > bound for i in group)
            for record in records) for bound in range(3)]} for region, group in regions.items()}
    by_window = {name: [sum(r["grades"][i] == bound for r in records) for bound in range(4)]
                 for i, (name, *_rest) in enumerate(registrations)}
    return grouped, by_window


def run():
    started = utc()
    timer = time.perf_counter()
    protocol = read_protocol(b"### Follow-up 2 ")
    controls = qualify_search()
    atlas = ATLAS.read_bytes()
    registrations = atlas_rows(atlas.decode("utf-8"))
    chart, raw, _, inputs = read_inputs()
    phases = qualify_origins(max(map(len, raw)) - 1)
    literal = fixed_menu(raw, chart, registrations)
    records, proof_records = [], []
    total_nodes = 0
    for origin in ORIGINS:
        checked = [certified(equation_rows(raw, registration, phases[origin])) for registration in registrations]
        records.append({"origin": origin, "grades": [row[0] for row in checked]})
        proof_records.append([row[1:3] for row in checked])
        total_nodes += sum(row[3] for row in checked)
    groups, windows = summary(records, registrations)
    cases = dump(GENERATED / "copy_certificates.json", {"rows": records, "certificates": proof_records})
    receipt = {"started": started, "ended": utc(), "seconds": time.perf_counter() - timer,
               "protocol": pin(protocol), "inputs": inputs, "atlas": pin(atlas), "controls": controls,
               "registrations": registrations, "origins": len(ORIGINS),
               "checks": len(ORIGINS) * len(registrations), "signed_proof_nodes": total_nodes,
               "fixed_menu": literal, "groups": groups, "windows": windows, "certificates": cases}
    print(json.dumps(dump(RESULTS / "copies.json", receipt), indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("run",))
    parser.parse_args()
    run()
