"""Independently verify the wider dictionary and partial-chart follow-ups."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
from itertools import permutations, product
import json
from math import comb, factorial, prod
from time import perf_counter

from replay import ORDER, OUT, ROOT, catalogue, fit, full_edges, physical_sheet, pooled_counts, window


def packets(file_details):
    source = ROOT / file_details["path"]
    content = source.read_bytes()
    assert len(content) == file_details["bytes"]
    assert hashlib.sha256(content).hexdigest() == file_details["sha256"]
    for i, line in enumerate(content.splitlines()):
        row = json.loads(line)
        assert row["draw"] == i
        yield row


def exact_probability(hits, marker_n, pair_n, total_n):
    j = pair_n - hits
    favorable = sum(comb(marker_n, pair_n - k) * comb(total_n - marker_n, k)
                    for k in range(j + 1)
                    if 0 <= pair_n - k <= marker_n and k <= total_n - marker_n)
    return Fraction(favorable, comb(total_n, pair_n))


def scores(bodies, choices):
    records = []
    for marker, pairs in sorted(choices.items()):
        (hits, n, other_hits, other_n), _ = pooled_counts(bodies, marker, pairs)
        pair_n = hits + other_hits
        tail = (
            exact_probability(hits, n, pair_n, n + other_n)
            if hits * other_n > other_hits * n else Fraction(1)
        )
        best = exact_probability(min(n, pair_n), n, pair_n, n + other_n)
        records.append({
            "marker": marker, "marker_hits": hits, "marker_opportunities": n, "other_hits": other_hits,
            "other_opportunities": other_n, "tail": [tail.numerator, tail.denominator],
            "best_case": [best.numerator, best.denominator],
        })
    return records


def sequences_with_edge_counts(start, end, edges):
    remaining = Counter(edges)

    def paths(path):
        if len(path) == len(edges) + 1:
            if path[-1] == end:
                yield tuple(path)
            return
        for pair in remaining:
            a, b = pair
            if a != path[-1] or not remaining[pair]:
                continue
            remaining[pair] -= 1
            yield from paths([*path, b])
            remaining[pair] += 1

    return set(paths([start]))


def uniformity_oracle():
    cases = set()
    for length in range(2, 8):
        for path in product(range(3), repeat=length):
            edges = tuple(sorted(zip(path, path[1:])))
            if all(a != b for a, b in edges):
                cases.add((path[0], path[-1], edges))
    count = Counter()
    for start, end, edges in sorted(cases):
        tails = defaultdict(list)
        for edge_id, (src, _) in enumerate(edges):
            tails[src].append(edge_id)
        vertices = sorted(tails)
        found = Counter()
        for order_vectors in product(*(permutations(tails[v]) for v in vertices)):
            pending = {v: iter(es) for v, es in zip(vertices, order_vectors)}
            path = [start]
            for _ in edges:
                choice = next(pending.get(path[-1], iter(())), None)
                if choice is None:
                    break
                path.append(edges[choice][1])
            if len(path) == len(edges) + 1:
                assert path[-1] == end
                found[tuple(path)] += 1
            count["ordered_edge_lists"] += 1
        exactly = sequences_with_edge_counts(start, end, edges)
        assert found.keys() == exactly
        multiplier = prod(factorial(n) for n in Counter(edges).values())
        assert set(found.values()) == {multiplier}
        count["trail_instances"] += len(exactly)
        count["tiny_graphs"] += 1
    return count


def pair_menu():
    observed_bodies, _, _ = physical_sheet()
    trained = fit(observed_bodies)
    targets = defaultdict(set)
    for marker, pair, _, _ in trained["menu"]:
        targets[marker].add(tuple(pair))
    receipt = json.loads((OUT / "pair_menu.json").read_text())
    observed = scores(observed_bodies, targets)
    assert receipt["observed"] == observed and receipt["dictionaries"] == len(targets)
    assert receipt["menu_pairs"] == sum(map(len, targets.values()))
    assert receipt["dictionaries_with_fisher_power"] == sum(
        Fraction(*row["best_case"]) <= Fraction(1, 20) for row in observed
    )
    assert receipt["dictionaries_with_pair_opportunities"] == sum(
        row["marker_hits"] + row["other_hits"] > 0 for row in observed
    )
    fixed_min = min(Fraction(*row["tail"]) for row in observed)
    assert Fraction(*receipt["minimum_tail"]) == fixed_min
    assert receipt["minimizers"] == [r["marker"] for r in observed if Fraction(*r["tail"]) == fixed_min < 1]
    pairs = set().union(*targets.values())
    available = {tuple(observed_bodies[p][i:i + 2]) for p in ORDER[6:]
                 for i in range(25, len(observed_bodies[p]) - 1)}
    assert receipt["available_pairs"] == [list(pair) for pair in sorted(available & pairs)]
    margins = {m: pooled_counts(observed_bodies, m, lookup)[1] for m, lookup in targets.items()}
    counts = Counter()
    for mode in ("suffix", "transition"):
        expected = receipt[mode]
        minima = Counter()
        for draw in packets(expected["bulk"]):
            bodies = draw["bodies"]
            for panel in ORDER[6:]:
                orig, new = observed_bodies[panel], bodies[panel]
                assert new[:24] == orig[:24] and Counter(new[24:]) == Counter(orig[24:])
                assert all(a != b for a, b in zip(new, new[1:]))
                if mode == "transition":
                    assert new[:26] == orig[:26] and new[-2:] == orig[-2:]
                    assert Counter(zip(new, new[1:])) == Counter(zip(orig, orig[1:]))
                counts[f"{mode}_panels"] += 1
            if mode == "transition":
                for marker, pairs in targets.items():
                    _, ref = pooled_counts(bodies, marker, pairs)
                    for panel, (h, n, other_h, other_n) in ref.items():
                        old_h, old_n, old_other_h, old_other_n = margins[marker][panel]
                        assert (n, other_n, h + other_h) == (old_n, old_other_n, old_h + old_other_h)
                        counts["conserved_dictionary_margins"] += 1
            minimum = min(Fraction(*row["tail"]) for row in scores(bodies, targets))
            minima[minimum] += 1
        assert sum(minima.values()) == 399
        assert expected["minima"] == [[p.numerator, p.denominator, n] for p, n in sorted(minima.items())]
        numerator = 1 + sum(n for p, n in minima.items() if p <= fixed_min)
        assert expected["tail"] == [numerator, 400]
    return {"counts": counts, "tiny": uniformity_oracle()}


def equality_prefix(core, aligned, allowance):
    added, registered = set(), set()
    for length, ((i, a), (j, b)) in enumerate(aligned):
        pair = (a, b)
        if pair in core:
            registered.add(pair)
            continue
        forward = any(a == x and b != y for x, y in core | added)
        inverse = any(b == y and a != x for x, y in core | added)
        if forward or inverse:
            return length, len(registered), len(added), ("conflict", i, j, a, b, forward, inverse)
        if pair not in added and allowance is not None and len(added) == allowance:
            return length, len(registered), len(added), ("fresh_limit", i, j, a, b)
        added.add(pair)
    return len(aligned), len(registered), len(added), ("end",)


def check_geometry(bodies, rows):
    h = hashlib.sha256()
    count = Counter()
    pair_support = defaultdict(set)
    tally = defaultdict(Counter)
    for width in (8, 12, 16):
        for row, bounds in rows:
            pair = tuple(sorted(panel for panel, _, _ in bounds))
            core = full_edges(*(bodies[panel][a:b] for panel, a, b in bounds))
            for direction in ("left", "right"):
                flanks = window(bodies, bounds, direction, width)
                caps = (0, 1, None)
                baselines = [equality_prefix(core, list(zip(*flanks)), cap)[0] for cap in caps]
                for side, (panel, _, _) in enumerate(bounds):
                    if panel in ORDER[:6]:
                        continue
                    for index, _ in flanks[side]:
                        trimmed = [[entry for entry in end if s != side or entry[0] != index]
                                   for s, end in enumerate(flanks)]
                        alignment = list(zip(*trimmed))
                        for cap, baseline in zip(caps, baselines):
                            n, inherited, fresh, stop = equality_prefix(core, alignment, cap)
                            visited = [cells[side][0] for cells in alignment[:n]]
                            crossed = any((pos < index) == (direction == "left") for pos in visited)
                            success = crossed and n >= baseline + 2 and inherited >= 2
                            if success:
                                pair_support[width, cap].add(pair)
                            tally[width, cap].update({"masks": 1, "successes": int(success)})
                            verdict = (width, row, direction, panel, index, cap, baseline,
                                       n, inherited, fresh, stop, success)
                            h.update(repr(verdict).encode() + b"\n")
                            count["prefix_replays"] += 1
    statistic = max(map(len, pair_support.values()), default=0)
    return h.hexdigest(), statistic, tally, count


def geometry():
    bodies, _, _ = physical_sheet()
    rows = catalogue()
    receipt = json.loads((OUT / "geometry.json").read_text())
    protected = {p: set(range(24)) for p in ORDER[6:]}
    for _, bounds in rows:
        for panel, lo, hi in bounds:
            if panel in protected:
                protected[panel].update(range(lo, hi))
    count = Counter()
    h, score, tally, observed_counts = check_geometry(bodies, rows[5:])
    count.update(observed_counts)
    assert (h, score) == (receipt["observed"]["sha256"], receipt["observed"]["statistic"])
    for setting in receipt["observed"]["settings"]:
        check = tally[setting["width"], setting["cap"]]
        assert (check["masks"], check["successes"]) == (setting["mask_count"], setting["wins"])
    null = Counter()
    for trial in packets(receipt["bulk"]):
        for panel, frozen in protected.items():
            original, candidate = bodies[panel], trial["bodies"][panel]
            assert len(candidate) == len(original)
            assert all(candidate[i] == original[i] for i in frozen)
            free = sorted(set(range(len(candidate))) - frozen)
            assert Counter(candidate[i] for i in free) == Counter(original[i] for i in free)
            assert all(a != b for a, b in zip(candidate, candidate[1:]))
            count["panels_checked"] += 1
        digest, statistic, _, trial_counts = check_geometry({**bodies, **trial["bodies"]}, rows[5:])
        count.update(trial_counts)
        assert (digest, statistic) == (trial["sha256"], trial["statistic"])
        null[statistic] += 1
    assert sorted(null.items()) == [tuple(rec) for rec in receipt["null_stats"]]
    if receipt["unknown"] is None:
        assert sum(null.values()) == 399
        assert receipt["tail"] == [1 + sum(n for k, n in null.items() if k >= score), 400]
    return {"counts": count, "witnesses": len(receipt["observed"]["witnesses"])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("pair_menu", "geometry"))
    args = parser.parse_args()
    start = perf_counter()
    result = pair_menu() if args.stage == "pair_menu" else geometry()
    (OUT / f"{args.stage}_replay.json").write_text(json.dumps(result, sort_keys=True) + "\n")
    print(json.dumps({**result, "seconds": perf_counter() - start}))


if __name__ == "__main__":
    main()
