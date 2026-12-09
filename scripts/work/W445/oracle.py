"""Diagnose opportunity and compute exact independent pair-order randomization."""

from collections import Counter
from itertools import combinations, product
import json
import time

from replay import (
    BULK, MARKS, RESULTS, directed_counts, load, pair_sites, partition_fit, sealed_inputs,
)


def structural_ceiling(tapes, pool):
    combined = Counter()
    for tape in tapes:
        combined.update(directed_counts(tape))
    triples = list(combinations(pool, 3))
    record = (0, (), ())
    for a in triples:
        members = set(a)
        contribution = {b: sum(combined[x, b] + combined[b, x] for x in a) for b in pool if b not in members}
        for b in triples:
            if any(label in members for label in b):
                continue
            count = sum(contribution[label] for label in b)
            if count > record[0]:
                record = count, a, b
    observed = sum(len(hits) for tape in tapes for hits in pair_sites(tape, record[1], record[2]))
    assert observed == record[0]
    return record


def supplied_fit_orbit(tape, inventory, truth_roles):
    suffixes = [x[24:] for x in tape]
    directed = [directed_counts(body, 0) for body in suffixes[:6]]
    orbit = Counter()
    for mask in range(64):
        pool = tuple(dict.fromkeys(
            label for index, body in enumerate(suffixes[:6])
            for label in (body[::-1] if mask >> index & 1 else body) if label in inventory
        ))
        skew = [
            [sum((1 - 2 * (mask >> index & 1)) * (counts[a, b] - counts[b, a])
                 for index, counts in enumerate(directed)) for b in pool]
            for a in pool
        ]
        score, a, b = partition_fit(skew)
        selected = tuple(pool[i] for i in a if i >= 0), tuple(pool[i] for i in b if i >= 0)
        pairs = [pair_sites(body, *selected, opening=0) for body in suffixes[6:]]
        signed_by_body = [len(f) - len(r) for f, r in pairs]
        for signs in product((-1, 1), repeat=3):
            orbit[sum(s * value for s, value in zip(signs, signed_by_body))] += 1
        if not mask:
            observed = sum(signed_by_body)
            selected_observed = selected
            training = score
            exposure = sum(len(f) + len(r) for f, r in pairs)
    hits = sum(n for value, n in orbit.items() if value >= observed)
    return {
        "roles": selected_observed,
        "truth": all(set(found) == set(wanted) for found, wanted in zip(selected_observed, truth_roles)),
        "training": training, "d": observed, "n": exposure, "tail_count": hits,
        "call": hits <= 25 and exposure >= 12,
    }


def signed_degree_law(events):
    """For an endpoint edge i<j, its directional contribution is a_i minus a_j."""
    doubled_weights = []
    observed_pairs = []
    literal_edges = []
    for endpoints in events:
        color = {}
        for a, b in endpoints:
            color[a] = 1
            color[b] = 0
        assert len(color) == 2 * len(endpoints)
        degrees = dict.fromkeys(color, 0)
        forward = 0
        reverse = 0
        edges = []
        for i in sorted(color):
            for d in (2, 3, 4):
                j = i + d
                if j not in color:
                    continue
                degrees[i] += 1
                degrees[j] -= 1
                forward += (color[i], color[j]) == (1, 0)
                reverse += (color[i], color[j]) == (0, 1)
                edges.append((i, j))
        doubled_weights.extend(degrees[a] - degrees[b] for a, b in endpoints)
        observed_pairs.append((forward, reverse))
        literal_edges.append(edges)
    observed = sum(f - r for f, r in observed_pairs)
    assert sum(doubled_weights) == 2 * observed
    polynomial = Counter({0: 1})
    for weight in doubled_weights:
        advanced = Counter()
        for score, count in polynomial.items():
            advanced[score + weight] += count
            advanced[score - weight] += count
        polynomial = advanced
    assert all(value % 2 == 0 for value in polynomial)
    exact = {value // 2: count for value, count in polynomial.items()}

    method = "literal enumerator"
    if len(doubled_weights) <= 12:
        independent = Counter()
        for flips in product((False, True), repeat=len(doubled_weights)):
            flip_iter = iter(flips)
            total = 0
            for endpoints, edges in zip(events, literal_edges):
                current_a = {pair[next(flip_iter)] for pair in endpoints}
                total += sum((i in current_a) - (j in current_a) for i, j in edges)
            independent[total] += 1
    else:
        method = "packed product"
        # Pack nonnegative shifted coefficients in base 2^(m+1); coefficients cannot carry.
        width = len(doubled_weights) + 1
        packed = 1
        shift = sum(abs(weight) for weight in doubled_weights)
        for weight in doubled_weights:
            packed *= (1 << (2 * width * abs(weight))) + 1
        numeral_mask = (1 << width) - 1
        # Exponents are in doubled-score units.
        independent = {(2 * i - shift) // 2: (packed >> (2 * i * width)) & numeral_mask
                       for i in range(shift + 1) if (packed >> (2 * i * width)) & numeral_mask}
    assert exact == independent
    return observed_pairs, doubled_weights, exact, method


def arms_events(source_audit, plan, arm):
    bodies = []
    for record, body_plan in zip(source_audit[6:], plan[6:]):
        pairs = []
        for index, (first, last, _) in enumerate(record["arms"][arm]["partner"]):
            swapped = arm == "order" and body_plan["flips"][index]
            pairs.append((last, first) if swapped else (first, last))
        bodies.append(pairs)
    return bodies


def main():
    start = time.monotonic()
    tapes, _, seal = sealed_inputs("main")
    dataset = load(BULK / "main_truth.json")
    primary = load(RESULTS / "main_replay.json")
    assert seal == primary["scores_sha256"]
    records = {}
    methods = Counter()
    for identifier, tape in tapes.items():
        edition, packet, arm = dataset["lookup"][identifier]
        check = primary["rows"][identifier]
        truth = dataset["editions"][edition][packet]
        a = {truth["naming"][tag] for tag in MARKS[:3]}
        b = {truth["naming"][tag] for tag in MARKS[3:]}
        inventory = a | b | {truth["naming"]["D" + tag] for tag in MARKS}
        source = primary["source_audit"][edition][packet]
        events = arms_events(source, truth["bodies"], arm)
        observed, weights, histogram, method = signed_degree_law(events)
        assert [list(pair) for pair in observed] == check["oracle"]
        methods[method] += 1
        statistic = sum(f - r for f, r in observed)
        n = sum(f + r for f, r in observed)
        hits = sum(count for score, count in histogram.items() if score >= statistic)
        total = sum(histogram.values())
        assert total == 2 ** len(weights)
        records[identifier] = {
            "edition": edition, "packet": packet, "arm": arm, "current": check["truth"],
            "ceiling": structural_ceiling(tape[6:], check["pool"]),
            "special_inventory": supplied_fit_orbit(tape, inventory, (a, b)),
            "pair_flip": {"d": statistic, "n": n, "weights2": weights, "hist": histogram,
                          "tail": [hits, total], "call": n >= 12 and 20 * hits <= total,
                          "tail_only": 20 * hits <= total, "check": method},
        }
    with (RESULTS / "opportunity.json").open("x", encoding="utf-8") as file:
        json.dump({"scores_sha256": seal, "independent_checks": methods, "rows": records},
                  file, separators=(",", ":"), sort_keys=True)
        file.write("\n")
    print(f"{len(records)} diagnostics in {time.monotonic() - start:.3f} s, checked via {dict(methods)}")


if __name__ == "__main__":
    main()
