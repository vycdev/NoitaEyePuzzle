"""Source-free proof of strict, two-panel wheel increment incompatibility."""

import json
import random
from collections import Counter, defaultdict
from itertools import combinations
from time import perf_counter

from chart_certificate import PrefixVerifier, RowSpace, add_scaled, equality
from replay import OUT, P, PANELS, physical_bodies
from threshold_controls import independent_capacity


THRESHOLD = 12
NODE_CAP = 25_000


def group_forecasts(left, pair, ignored):
    groups = defaultdict(lambda: [False, False])
    first = {}
    for k in range(1, len(left)):
        train_edge = left[k - 1], left[k]
        for i, holdout in enumerate(pair):
            edge = holdout[k - 1], holdout[k]
            if edge in ignored:
                continue
            equations = train_edge, edge
            groups[equations][i] = True
            first.setdefault(equations, 2 * k + i)
    return sorted(groups.items(), key=lambda item: (-sum(item[1]), first[item[0]]))


def direct_increment(training, transfer):
    row = {}
    for symbol, coefficient in zip((*transfer, *training), (-1, 1, 1, -1)):
        add_scaled(row, {symbol: 1}, coefficient, P)
    return row


def offset_increment(training, transfer):
    begin = {} if transfer[0] == training[0] else equality(transfer[0], training[0])
    end = {} if transfer[1] == training[1] else equality(transfer[1], training[1])
    add_scaled(end, begin, -1, P)
    return end


def pair_status(left, pair):
    calibration = set(zip(left[:2], left[1:3]))
    groups = group_forecasts(left, pair, calibration)
    raw_sets = [set(zip(wire, wire[1:])) - calibration for wire in pair]
    raw_capacity = independent_capacity(*raw_sets)
    counts = Counter()

    def compatible(records):
        space = RowSpace([direct_increment(*record) for record in records], P)
        used = sorted({v for record in records for edge in record for v in edge})
        for a, b in combinations(used, 2):
            target = equality(a, b)
            if not space.project(target):
                verifier = PrefixVerifier([offset_increment(*record) for record in records], P)
                verifier.witness(target, [])
                counts["verified_glyph_collisions"] += 1
                return False
        return True

    active = []
    for record, support in groups:
        if compatible([record]):
            edge = record[1]
            active.append((record, tuple(frozenset({edge}) if observed else frozenset() for observed in support)))
        else:
            counts["blocked_individually"] += 1
    suffix = [(frozenset(), frozenset()) for _ in range(len(active) + 1)]
    for i in range(len(active) - 1, -1, -1):
        lset, rset = active[i][1]
        suffix[i] = lset | suffix[i + 1][0], rset | suffix[i + 1][1]

    picked = []

    def visit(i, first, second):
        if counts["nodes"] >= NODE_CAP:
            return "cap"
        counts["nodes"] += 1
        if independent_capacity(first, second) >= THRESHOLD:
            return "unresolved"
        future_first, future_second = suffix[i]
        if independent_capacity(first | future_first, second | future_second) < THRESHOLD:
            counts["capacity_prunes"] += 1
            return "excluded"
        record, (lset, rset) = active[i]
        picked.append(record)
        if compatible(picked):
            included = visit(i + 1, first | lset, second | rset)
            if included != "excluded":
                picked.pop()
                return included
        picked.pop()
        return visit(i + 1, first, second)

    outcome = visit(0, frozenset(), frozenset())
    return {"status": outcome, "raw_capacity": raw_capacity, "single_event_ceiling": independent_capacity(*suffix[0]),
            "checks": counts}


def controls():
    rng = random.Random(4201209)
    scans = Counter()
    for _ in range(24):
        for _attempt in range(100):
            numeric = rng.sample(range(P), 20)
            chart = list(range(P))
            rng.shuffle(chart)
            left = [chart[v] for v in numeric]
            offsets = rng.sample(range(1, P), 3)
            positives = [[chart[(v + move) % P] for v in numeric] for move in offsets]
            ignored = set(zip(left[:2], left[1:3]))
            sets = [set(zip(wire, wire[1:])) - ignored for wire in positives[:2]]
            if independent_capacity(*sets) >= THRESHOLD:
                break
        else:
            raise AssertionError("could not generate disjoint support")
        assert pair_status(left, positives[:2])["status"] == "unresolved"
        scans["positives_survive"] += 1
        odd = iter(rng.sample(sorted(set(range(P)) - set(left)), 30))
        shams = [[v if i % 2 == 0 else next(odd) for i, v in enumerate(left)] for _ in range(3)]
        assert all(all(a != b for a, b in zip(wire, wire[1:])) for wire in shams)
        for pair in combinations(shams, 2):
            verdict = pair_status(left, pair)
            assert verdict["raw_capacity"] >= THRESHOLD and verdict["single_event_ceiling"] == 0
            assert verdict["status"] == "excluded"
            scans["sham_pairs_excluded"] += 1
    return scans


def main():
    begun = perf_counter()
    supplied = controls()
    bodies, _ = physical_bodies()
    start = 9
    length = 19
    windows = {panel: bodies[panel][start - 1:start + length] for panel in PANELS}
    rows = []
    for left, right in combinations(PANELS[1:], 2):
        rows.append({"holdouts": [left, right], **pair_status(windows["east1"], (windows[left], windows[right]))})
    result = {"controls": supplied, "body_start": start, "length": length, "pairs": rows,
              "node_cap_per_pair": NODE_CAP, "seconds": perf_counter() - begun}
    (OUT / "source_free_disjoint.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
