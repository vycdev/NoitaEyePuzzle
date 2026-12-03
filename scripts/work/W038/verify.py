"""Independently replay the W038 receipt, using complete Latin squares."""

from collections import Counter
import hashlib
from itertools import combinations, product
import json
from math import comb, isclose
from pathlib import Path
from random import Random
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
DIRECTORY = ROOT / "results/work/W038"


def square_class(x, order):
    return pow(x, (order - 1) // 2, order) == 1


def replay_draws(cases, order, seed):
    used = {(39, 62), (37, 78), (43, 46), (34, 32), (70, 30), (70, 49), (20, 47), (65, 41)}
    eligible = [(q, n) for q in range(2, order) for n in range(2, order)
                if q != n and square_class(q, order) == square_class(n, order)
                and square_class(q - 1, order) == square_class(n - 1, order) and (q, n) not in used]
    rng = Random(seed)
    labeled = range(order)
    assert len(cases) == 8
    for case, multipliers in zip(cases, rng.sample(eligible, 8)):
        assert case["multipliers"] == list(multipliers)
        assert case["shift"] == rng.randrange(order)
        for axis in ("row", "letter", "symbol"):
            assert case["axes"][axis] == rng.sample(labeled, order)
        assert case["letters"] == sorted(rng.sample(labeled, 6))
        assert set(case["sampled_rows"]) == {str(b) for b in case["letters"]}
        for b in case["letters"]:
            masks = case["sampled_rows"][str(b)]
            assert set(masks) == {"24", "48"}
            for k in (24, 48):
                assert masks[str(k)] == sorted(rng.sample(labeled, k))
    return len(eligible) + len(used), len(eligible)


def reconstruct(case, order):
    labels = range(order)
    axes = case["axes"]
    assert all(sorted(perm) == list(labels) for perm in axes.values())
    row_chart = [axes["row"].index(x) for x in labels]
    letter_chart = [axes["letter"].index(b) for b in labels]
    q, n = case["multipliers"]
    shift = case["shift"]
    cyclic = [[None] * order for _ in labels]
    parker = [[None] * order for _ in labels]
    for x, b in product(labels, repeat=2):
        d = (b - x) % order
        slope = q if square_class(d, order) else n
        field_symbol = (b + shift + (slope - 1) * d) % order
        i, j = row_chart[x], letter_chart[b]
        parker[i][j] = axes["symbol"][field_symbol]
        cyclic[i][j] = axes["symbol"][(b + x) % order]
    for table in (cyclic, parker):
        assert all(sorted(row) == list(labels) for row in table)
        assert all(sorted(column) == list(labels) for column in zip(*table))
    return {"cyclic": cyclic, "parker": parker}


def first_nonassociative_triple(table):
    order = len(table)
    left = {row[0]: x for x, row in enumerate(table)}
    right = {entry: b for b, entry in enumerate(table[0])}
    loop = [[table[left[u]][right[v]] for v in range(order)] for u in range(order)]
    identity = table[0][0]
    assert loop[identity] == list(range(order))
    assert all(row[identity] == u for u, row in enumerate(loop))
    for u, u_row in enumerate(loop):
        for v, v_row in enumerate(loop):
            uv_row = loop[u_row[v]]
            for w, vw in enumerate(v_row):
                if uv_row[w] != u_row[vw]:
                    return {"labels": [u, v, w], "left": uv_row[w], "right": u_row[vw]}
    return None


def full_orbits(left, right, preimage):
    """Follow full ratio orbits on their generating state rows."""
    visited = set()
    orbits = []
    for start in range(len(left)):
        if start in visited:
            continue
        rows = []
        x = start
        while x not in visited:
            rows.append(x)
            visited.add(x)
            x = preimage[left[x]]
        assert x == start
        outputs = tuple(right[x] for x in rows)
        cut = outputs.index(min(outputs))
        orbits.append((outputs[cut:] + outputs[:cut], set(rows)))
    return orbits


def replay_packet(packet, letters, table, masks, counts):
    order = len(table)
    assert len(packet) == comb(len(letters), 2)
    covered_lengths = Counter()
    full_lengths = Counter()
    for record, (b, c) in zip(packet, combinations(letters, 2)):
        assert record["letters"] == [b, c]
        left, right = [row[b] for row in table], [row[c] for row in table]
        preimage = {y: x for x, y in enumerate(right)}
        shared = masks[b] & masks[c]
        assert len(shared) == record["common_rows"]
        all_orbits = full_orbits(left, right, preimage)
        active = [(orbit, rows) for orbit, rows in all_orbits if rows <= shared]
        expected_cycles = {orbit for orbit, _ in active}
        expected_rectangles = {tuple(sorted(rows)) for orbit, rows in active if len(orbit) == 2}

        observed_cycles = [tuple(cycle) for cycle in record["closed_cycles"]]
        observed_rectangles = [tuple(cells) for cells in record["intercalates"]]
        assert len(observed_cycles) == len(expected_cycles) and set(observed_cycles) == expected_cycles
        assert (len(observed_rectangles) == len(expected_rectangles)
                and set(observed_rectangles) == expected_rectangles)
        for cycle in observed_cycles:
            for y, successor in zip(cycle, cycle[1:] + cycle[:1]):
                x = preimage[y]
                assert x in masks[b] and x in masks[c] and left[x] == successor
            counts["cycle_edges"] += len(cycle)
            if len(cycle) < order:
                covered_lengths[len(cycle)] += 1
                counts["proper_cycle_edges"] += len(cycle)
        for x, y in observed_rectangles:
            assert x < y and x in shared and y in shared
            assert left[x] == right[y] and right[x] == left[y] and left[x] != right[x]
            counts["intercalates"] += 1
        full_lengths.update(len(orbit) for orbit, _ in all_orbits if len(orbit) < order)
        counts["pair_disclosures"] += 1
    return covered_lengths, full_lengths


def main():
    start = perf_counter()
    raw = (DIRECTORY / "qualification.json").read_bytes()
    receipt = json.loads(raw)
    assert receipt["field"] == 83 and receipt["seed"] == 20261203038 and receipt["doses"] == [24, 48, 83]
    order, doses = receipt["field"], receipt["doses"]
    n_all, n_fresh = replay_draws(receipt["cases"], order, receipt["seed"])
    assert (n_all, n_fresh) == (receipt["eligible_multiplier_pairs"], receipt["eligible_fresh_multiplier_pairs"])

    counts = Counter()
    associativity = []
    findings = {arm: {k: [] for k in doses} for arm in ("cyclic", "parker")}
    for index, case in enumerate(receipt["cases"]):
        letters = case["letters"]
        tables = reconstruct(case, order)
        associativity.append({arm: first_nonassociative_triple(table) for arm, table in tables.items()})
        counts["full_latin_cells"] += len(tables) * order ** 2
        for k in doses:
            masks = {b: set(case["sampled_rows"][str(b)][str(k)]) if k < order else set(range(order))
                     for b in letters}
            for arm, table in tables.items():
                packet = case["arms"][arm][str(k)]
                visible, full = replay_packet(packet, letters, table, masks, counts)
                summary = receipt["summary"][arm][str(k)]
                expected = sum(n * (comb(k, size) / comb(order, size)) ** 2
                               for size, n in full.items() if size <= k)
                assert summary["proper_cycles_per_case"][index] == sum(visible.values())
                assert summary["intercalates_per_case"][index] == visible[2]
                assert isclose(summary["expected_proper_cycles_per_case"][index], expected, rel_tol=1e-12)
                findings[arm][k].append(bool(visible))

    passing_cases = {arm: {k: sum(results) for k, results in by_dose.items()}
                     for arm, by_dose in findings.items()}
    assert all(passing_cases[arm][k] == receipt["summary"][arm][str(k)]["cases_with_either"]
               for arm in passing_cases for k in doses)
    classified = all(case["cyclic"] is None and case["parker"] is not None for case in associativity)
    if not classified or any(passing_cases["cyclic"].values()):
        verdict = "UNCLEAR"
    elif passing_cases["parker"][48] >= 6:
        verdict = "SIGNAL"
    elif passing_cases["parker"][order] == 0:
        verdict = "NOTHING"
    else:
        verdict = "UNCLEAR"

    audit = {"verdict": verdict, "qualification_sha256": hashlib.sha256(raw).hexdigest(),
             "seed_replayed_pairs": len(receipt["cases"]), "replayed": dict(counts),
             "first_nonassociative_triples": associativity, "cases_with_either": passing_cases,
             "seconds": perf_counter() - start}
    data = json.dumps(audit, indent=2) + "\n"
    (DIRECTORY / "verification.json").write_text(data, encoding="utf-8")
    print(data, end="")


if __name__ == "__main__":
    main()
