"""Literal full-menu prefix replay and a short independent 14-set membership proof."""

from argparse import ArgumentParser
from collections import Counter
import hashlib
from itertools import product
import time

from catalog import BULK, OUT, physical_bodies, read_json, write_json
from certify import OffsetOracle
from check import make_witness
from interface import load_menu, mask
from model import Packet
from phase import initial_counts
from replay import csv_bodies, spread_at_prefixes, verify_witness


def finite_start(matrix, group, lead):
    chosen = []

    def advance(i):
        if i == len(group):
            return True
        a = group[i]
        lower, upper = 0, lead
        for b, value in zip(group, chosen):
            lower = max(lower, value - lead + matrix[b][a])
            upper = min(upper, value + lead - matrix[a][b])
        for value in range(lower, upper + 1):
            chosen.append(value)
            if advance(i + 1):
                return True
            chosen.pop()
        return False

    assert advance(0)
    floor = min(chosen)
    return tuple(value - floor for value in chosen)


def physical_spread(body, group, initial):
    offsets = dict(zip(group, range(len(group)), strict=True))
    counts = list(initial)
    largest = max(counts) - min(counts)
    for symbol in body:
        index = offsets.get(symbol)
        if index is not None:
            counts[index] += 1
            largest = max(largest, max(counts) - min(counts))
    return largest


def prove_catalog(utc, cpu):
    start = time.process_time()
    deadline = start + cpu
    n, _, _, _, _, strict, broad = load_menu(BULK / "checked.txt")
    bodies, csv = physical_bodies(), csv_bodies()
    assert bodies == csv
    packet = Packet(bodies, n, deadline)
    independent = OffsetOracle(csv, n, deadline)
    catalog = sorted(packet.strict_catalog(5, deadline))
    assert len(catalog) == 35291 and set(strict) <= set(catalog)
    assert not set(broad) & set(catalog)
    sig = hashlib.sha256()
    checked = Counter()
    refuted = Counter()
    for menu, threshold in ((catalog, 1), (broad, 2)):
        for group in menu:
            if time.process_time() >= deadline:
                raise TimeoutError("literal prefix replay CPU cap")
            first_failure = None
            for i, body in enumerate(bodies):
                first = initial_counts(packet.matrices[i], group, threshold)
                second = finite_start(independent.matrices[i], group, threshold)
                assert first is not None and min(first) == min(second) == 0
                largest_physical = physical_spread(body, group, first)
                largest_csv = spread_at_prefixes(csv[i], group, second)
                assert largest_physical <= threshold and largest_csv <= threshold
                sig.update(bytes([threshold, len(group), *group, i, *first, *second,
                                  largest_physical, largest_csv]))
                checked[threshold] += 1 + len(body)
                if threshold == 2 and first_failure is None:
                    if initial_counts(packet.matrices[i], group, 1) is None:
                        first_failure = i
            if threshold == 2:
                assert first_failure is not None
                for vector in product(range(2), repeat=len(group)):
                    if min(vector) == 0:
                        assert physical_spread(bodies[first_failure], group, vector) > 1
                        assert spread_at_prefixes(csv[first_failure], group, vector) > 1
                        refuted[len(group)] += 1
    output = {"utc": utc, "literal_catalog_digest": sig.hexdigest(),
              "full_strict_bags": len(catalog), "retained_strict_bags": len(strict),
              "exceptional_bags_by_size": Counter(map(len, broad)), "prefixes_per_source": checked,
              "failed_one_lead_starts_per_source": refuted,
              "cpu_seconds": time.process_time() - start}
    write_json(OUT / "literal_catalog.json", output)
    print(output, flush=True)


def prove_rule(utc):
    start = time.process_time()
    n, _, _, eligible, _, strict, exceptional = load_menu(BULK / "checked.txt")
    joined = read_json(OUT / "join_patterns.json")
    cnf = read_json(OUT / "classify.json")
    published = read_json(OUT / "patterns.json")
    reductions = read_json(OUT / "tightened.json")
    strict_set, exceptional_set = set(strict), set(exceptional)
    eligible = set(eligible)
    mandatory = set(range(n)) - eligible

    # These three mandatory labels force their columns; the first rules out 48's other two columns.
    def forced(label, occupied):
        options = [group for group in strict if label in group and not set(group) & occupied]
        assert len(options) == 1
        return options[0]

    unit_14 = forced(14, set())
    unit_25 = forced(25, set(unit_14))
    unit_48 = forced(48, set(unit_14) | set(unit_25))
    assert (unit_14, unit_25, unit_48) == ((14, 29, 81), (25, 80), (19, 48))

    # When all three labels are exceptional, no other optional bridge remains except (9, 32).
    chosen = (unit_25, unit_48)
    occupied = set().union(*map(set, chosen), set(unit_14))
    triple = {40, 43, 59}
    unused = [group for group in strict if len(group) > 1 and set(group) & eligible
              and not set(group) & (occupied | triple)]
    assert unused == [(9, 32)]
    weights_by_residual = {int(row["original"]): row for row in reductions["rows"]}
    obligations = []
    for bridges in (chosen, (*chosen, unused[0])):
        raw = mandatory - set().union(*map(set, bridges))
        conditioned = raw - set(unit_14)
        statement = weights_by_residual[mask(raw)]
        # Reconstruct the complement directly and replay only its first integer inequality.
        trace = statement["trace"]
        assert len(trace) == 1 and trace[0]["forced"] == []
        columns = [group for group in strict if set(group) <= conditioned]
        assert len(columns) == trace[0]["before"]
        w = dict(zip(sorted(conditioned), trace[0]["weights"], strict=True))
        capacity = max(sum(w[a] for a in group) for group in columns)
        total = sum(w.values())
        assert capacity == trace[0]["capacity"] and total > 13 * capacity
        obligations.append({"bridges": bridges, "strict_columns": len(columns),
                            "capacity": capacity, "target_weight": total,
                            "permitted_weight": 13 * capacity})

    # Read candidate witnesses with grades removed. Directly replay each minimal support needed.
    supports = {}
    for candidate in published["patterns"]:
        if "replay" not in candidate:
            continue
        row = candidate["replay"]
        support = frozenset(a for group in row["strict"] if len(group) > 1
                            for a in group if a in eligible)
        supports.setdefault(support, row)
    minimal = [s for s in supports if not any(t < s for t in supports)]
    assert set(minimal) == {frozenset({19, 80, a}) for a in triple}
    physical, csv = physical_bodies(), csv_bodies()
    bases = []
    for support in sorted(minimal, key=lambda row: tuple(sorted(row))):
        row = supports[support]
        s = list(map(tuple, row["strict"]))
        e = list(map(tuple, row["exceptional"]))
        assert set(s) <= strict_set and set(e) <= exceptional_set
        assert {(a,) for a in eligible} <= strict_set
        assert len(s) == 24 and sorted(map(len, e)) == [4, 5, 5]
        for body_source in (physical, csv):
            cert = make_witness(body_source, s, e)
            audited = verify_witness(body_source, cert, n, 27, 3, 5)
            assert audited["exceptions"] == 3
        bases.append({"required_strict_eligible": sorted(support), "strict": s, "exceptional": e})

    stats, populations = Counter(), Counter()
    assert cnf["patterns"] == [{k: row[k] for k in ("mask", "count", "union", "intersection")}
                                for row in joined["patterns"]]
    for pattern in joined["patterns"]:
        intersection = set(a for i, a in enumerate(joined["interface_labels"])
                           if pattern["mask"] & (1 << i))
        positive = any(not intersection & support for support in minimal)
        negative = bool(intersection & {19, 80}) or triple <= intersection
        assert positive != negative
        population = "feasible" if positive else "impossible"
        stats[population] += 1
        populations[population] += pattern["count"]
    assert stats == {"feasible": 14, "impossible": 34}
    assert populations == {"feasible": 17140, "impossible": 221779}
    output = {"utc": utc, "forced_strict_columns": [unit_14, unit_25, unit_48],
              "negative_bridge_certificates": obligations, "positive_cover_basis": bases,
              "patterns": stats, "sets": populations, "cpu_seconds": time.process_time() - start}
    write_json(OUT / "short_rule.json", output)
    print(stats, populations, flush=True)


def main():
    parser = ArgumentParser()
    parser.add_argument("stage", choices=("literal", "rule"))
    parser.add_argument("--utc", required=True)
    parser.add_argument("--cpu", type=int, default=145)
    args = parser.parse_args()
    if args.stage == "literal":
        prove_catalog(args.utc, args.cpu)
    else:
        prove_rule(args.utc)


if __name__ == "__main__":
    main()
