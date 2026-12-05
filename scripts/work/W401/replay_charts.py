"""Rebuild optical charts by pairwise tuple order and independently verify them."""

import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from itertools import permutations
from time import perf_counter

from replay import FIELD, OUTPUT, ROOT, load_csv_geometry, weighed_sum
from replay_relax import rebuild
from replay_robust import reverse_dependencies


def alternate_charts():
    seen_digits = {}
    with (ROOT / "data/derived/trigrams.csv").open(newline="") as handle:
        for row in csv.DictReader(handle):
            value = int(row["value"])
            triplet = tuple(map(int, row["digits_base5"]))
            assert seen_digits.setdefault(value, triplet) == triplet
    assert set(seen_digits) == set(range(FIELD))
    menu = []
    for rename in permutations(range(5)):
        for positions in permutations(range(3)):
            sequence = [tuple(rename[seen_digits[g][p]] for p in positions) for g in range(FIELD)]
            ranks = [sum(candidate < anchor for candidate in sequence) for anchor in sequence]
            assert sorted(ranks) == list(range(FIELD))
            menu.append((rename, positions, ranks))
    return menu


def verify_menu(menu, expected):
    unique = {tuple(rank) for _, _, rank in menu}
    groups = set()
    for rank in unique:
        intercept = rank[0]
        slope = (rank[1] - intercept) % FIELD
        normalized = tuple(next(y for y in range(FIELD) if (slope * y + intercept) % FIELD == rank[i])
                           for i in range(FIELD))
        groups.add(normalized)
    assert (len(menu), len(unique), len(groups)) == (
        expected["settings"], expected["distinct_charts"], expected["affine_classes"]
    )
    digest = hashlib.sha256(json.dumps(menu, separators=(",", ":")).encode()).hexdigest()
    assert digest == expected["sha256"]


def glyph_forms(columns, relations, physical):
    compact = []
    for combination in relations:
        coefficients = defaultdict(int)
        for i, weight in combination:
            source, target = columns[i][2:]
            coefficients[physical[target]] += weight
            coefficients[physical[source]] -= weight
        sparse = {g: w % FIELD for g, w in coefficients.items() if w % FIELD}
        compact.append(sparse)
    return compact


def compare_scan(columns, receipt, menu, physical, forward, reverse, tally):
    primary_forms = glyph_forms(columns, forward, physical)
    independent_forms = [r for r in glyph_forms(columns, reverse, physical) if r]
    assert sum(bool(r) for r in primary_forms) == receipt["nontrivial_dependencies"]
    correct = []
    assert len(receipt["certificates"]) == len(menu)
    for index, (_, _, chart) in enumerate(menu):
        clause = receipt["certificates"][index]
        first = next((sum(w * chart[g] for g, w in r.items()) % FIELD
                      for r in independent_forms
                      if sum(w * chart[g] for g, w in r.items()) % FIELD), 0)
        assert bool(first) == (clause is not None)
        if clause is None:
            correct.append(index)
        else:
            j, rhs = clause
            actual = sum(w * chart[g] for g, w in primary_forms[j].items()) % FIELD
            assert rhs == actual != 0
            # Recompute the certificate from physical endpoint values, not the glyph projection.
            replayed = sum(w * (chart[physical[columns[i][3]]] - chart[physical[columns[i][2]]])
                           for i, w in forward[j]) % FIELD
            assert replayed == rhs
            tally["negative_certificates"] += 1
    assert correct == receipt["compatible"]
    tally["settings"] += len(menu)
    tally["survivors"] += len(correct)


def correct_physical(physical, sites, frames):
    tapes = {p: [frames[p]] for p in frames}
    for cell, label in zip(sites, physical):
        tapes[cell[0]].append(label)
    assert set(physical) == set(range(FIELD))
    assert all(tape[1] == 66 and all(a != b for a, b in zip(tape, tape[1:])) for tape in tapes.values())


def verify_phase_embeddings(sites, columns, receipt):
    registered = {i for _, _, a, b in columns for i in (a, b)}
    table = defaultdict(set)
    for i in registered:
        body, local = sites[i][1], sites[i][3]
        table[body].add(local)
    marker = receipt["registered_clock_relation"]
    assert len(registered) == marker["endpoints"] and len(table) == marker["registered_body_times"]
    assert all(locals_ == {(body + marker["phase_shift"]) % marker["modulus"]}
               for body, locals_ in table.items())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eyes", "relabels"))
    args = parser.parse_args()
    start = perf_counter()
    sites, columns, _, frames, _ = load_csv_geometry()
    ranks = [s[-1] for s in sites]
    keys, cells, numeric, _ = rebuild(sites, columns, ranks, "E", list(range(FIELD)))
    reverse, rank = reverse_dependencies(numeric)
    forward = json.loads((OUTPUT / "robust_eyes.json").read_text())["dependencies"]
    assert len(forward) == len(reverse) == len(columns) - rank
    for proof in forward:
        assert not any(weighed_sum(numeric, proof, range(len(columns)))[:-1])
    optical = json.loads((OUTPUT / f"physical_charts_{args.stage}.json").read_text())
    menu = alternate_charts()
    verify_menu(menu, optical["menu"])
    tally = Counter()
    if args.stage == "controls":
        assert len(optical["cases"]) == 12
        for number, pack in enumerate(optical["cases"]):
            index = pack["setting"]
            assert index == 59 * number and pack["seed"] == 40120261600 + number
            chart = menu[index][2]
            key = dict(zip(keys, pack["key"]))
            correct_physical(pack["physical"], sites, frames)
            for source, terms, label in zip(pack["source"], cells, pack["physical"]):
                assert (source + sum(key[k] * w for k, w in terms)) % FIELD == chart[label]
            assert all(pack["source"][a] == pack["source"][b] for _, _, a, b in columns)
            assert index in pack["result"]["compatible"]
            compare_scan(columns, pack["result"], menu, pack["physical"], forward, reverse, tally)
            tally["supplied_cells"] += len(sites)
    elif args.stage == "eyes":
        compare_scan(columns, optical["scan"], menu, ranks, forward, reverse, tally)
        verify_phase_embeddings(sites, columns, optical)
    else:
        nulls = json.loads((OUTPUT / "relax_relabels.json").read_text())["controls"]
        assert len(nulls) == len(optical["scans"]) == 12
        for case, scan in zip(nulls, optical["scans"]):
            physical = [case["mapping"][g] for g in ranks]
            correct_physical(physical, sites, frames)
            compare_scan(columns, scan, menu, physical, forward, reverse, tally)
    tally["coefficient_rank"] = rank
    tally["seconds"] = round(perf_counter() - start, 6)
    (OUTPUT / f"replay_charts_{args.stage}.json").write_text(json.dumps(tally, sort_keys=True) + "\n")
    print(dict(tally))


if __name__ == "__main__":
    main()
