"""Independent checks for the motif, learning mask, physical cells and null draws."""

import csv
import json
from collections import Counter
from itertools import combinations, permutations, product

from scan import CUT, HOLD, NAMES, TRAIN, WIDTH, Score, motif

REPEAT_PAIRS = {(0, 5), (2, 4)}


def kernel(seq):
    return {(i, j) for i, j in combinations(range(len(seq)), 2) if seq[i] == seq[j]}


def tiny_patterns():
    count = accepted = 0
    for word in product(range(5), repeat=WIDTH):
        expected = kernel(word) == REPEAT_PAIRS
        assert motif(word) == expected
        count += 1
        accepted += expected
    return {"words": count, "motifs": accepted}


def retained_pairs(left, right, offset):
    return [(x, y) for j, (x, y) in enumerate(zip(left, right))
            if j < offset or j >= offset + WIDTH]


def predicts_all(source, target, keep):
    return all(
        {y for x, y in keep if x == a} == {b}
        and {x for x, y in keep if y == b} == {a}
        for a, b in zip(source, target)
    )


def independent_score(bodies, atlas):
    # Enumerate candidate windows from the equality relation, then enumerate atlas
    # opportunities independently of the primary detector's chart dictionaries.
    all_hits = {name: {} for name in NAMES}
    training = []
    for name, body in bodies.items():
        for end in range(CUT + WIDTH, len(body) + 1):
            window = tuple(body[end - WIDTH:end])
            if kernel(window) == REPEAT_PAIRS:
                all_hits[name][end - WIDTH] = window
                if name in TRAIN:
                    training.append(window)
    support = {
        mid: {candidate[0] for candidate in training if candidate[1:5] == mid}
        for mid in {window[1:5] for window in training}
    }
    nominees = tuple(sorted(mid for mid, xs in support.items() if len(xs) >= 3))
    literal = {
        (name, at, window[1:5])
        for name in HOLD for at, window in all_hits[name].items() if window[1:5] in nominees
    }

    alignment = []
    for row in atlas:
        pid, a, a0, b, b0, size = row
        if b not in HOLD:
            continue
        left, right = bodies[a][a0:a0 + size], bodies[b][b0:b0 + size]
        if kernel(left) != kernel(right):
            continue
        for at in range(size - WIDTH + 1):
            x = all_hits[a].get(a0 + at)
            y = all_hits[b].get(b0 + at)
            if x and y:
                check = predicts_all(x, y, retained_pairs(left, right, at))
                alignment.append((pid, a, a0 + at, b, b0 + at, x, y, check))

    cross_cut = {
        (pid, a, start, b, end, x[1:5], "mapped")
        for pid, a, start, b, end, x, _, mapped in alignment
        if a in TRAIN and mapped and x[1:5] in nominees
    }
    licensed = literal | {(b, end, mid) for _, _, _, b, end, mid, _ in cross_cut}
    replay = set()
    for pid, a, start, b, end, x, y, mapped in alignment:
        if a not in HOLD:
            continue
        modes = [mode for mode, ok in (("literal", x == y), ("mapped", mapped)) if ok]
        for mid in nominees:
            for mode in modes:
                if (a, start, mid) in licensed:
                    replay.add((pid, a, start, b, end, mid, mode))
                if (b, end, mid) in licensed:
                    replay.add((pid, b, end, a, start, mid, mode))
    return Score(all_hits, support, nominees, literal, cross_cut, replay)


def digits(value):
    high, rest = divmod(value, 25)
    middle, low = divmod(rest, 5)
    return high, middle, low


def read_physical(json_path, csv_path, full):
    by_message = json.loads(json_path.read_text())["messages"]
    triples = {}
    coordinates = {}
    canonical = {}
    for name in NAMES:
        side = "east" if name[0] == "E" else "west"
        long = side + name[1:]
        record = by_message[long]
        canonical[long] = name
        raw_rows = record["rendered_stream"].split("5")
        assert raw_rows.pop() == ""
        rows = [list(map(int, row)) for row in raw_rows]
        assert rows == record["rows"]
        cells = []
        all_points = []
        for upper in range(0, len(rows), 2):
            # Attempt every complete triangle in physical left-to-right order.
            for center in range(len(rows[upper])):
                if center % 3 == 0:
                    points = ((upper, center), (upper, center + 1), (upper + 1, center))
                elif center % 3 == 2:
                    points = ((upper + 1, center), (upper + 1, center - 1), (upper, center))
                else:
                    continue
                assert all(0 <= c < len(rows[r]) for r, c in points)
                all_points.append(points)
                cells.append(tuple(rows[r][c] for r, c in points))
        flat = [point for triangle in all_points for point in triangle]
        assert len(flat) == len(set(flat)) == sum(map(len, rows))
        assert cells == [tuple(cell["digits"]) for cell in record["trigrams"]]
        assert all_points == [tuple(map(tuple, cell["coordinates"])) for cell in record["trigrams"]]
        numbers = [sum(x * 5 ** (2 - k) for k, x in enumerate(triple)) for triple in cells]
        assert numbers == record["values"] == full[name]
        coordinates[name] = all_points[1:]
        triples[name] = cells[1:]

    with csv_path.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == sum(map(len, full.values()))
    for cell in rows:
        number = full[canonical[cell["message"]]][int(cell["index"])]
        assert digits(number) == tuple(map(int, cell["digits_base5"]))
    return triples, coordinates


def physical_certificate(bodies, atlas, result, triples, coords):
    hits = {}
    for name, windows in result.hits.items():
        for start, value in windows.items():
            pupil = triples[name][start:start + WIDTH]
            assert kernel(pupil) == REPEAT_PAIRS
            assert tuple(map(digits, value)) == tuple(pupil)
            hits[name, start] = {
                "body": name, "start": start, "values": value, "pupils": pupil,
                "coordinates": coords[name][start:start + WIDTH],
            }

    rows = {row[0]: row[1:] for row in atlas}
    witnesses = []
    for item in sorted(result.cross_cut | result.replay):
        pid, source, at, target, target_at, mid, mode = item
        a, a0, b, b0, width = rows[pid]
        if source == b:
            a, a0, b, b0 = b, b0, a, a0
        assert (a, b) == (source, target)
        assert at - a0 == target_at - b0
        x, y = hits[source, at]["pupils"], hits[target, target_at]["pupils"]
        if mode == "mapped":
            rest = retained_pairs(triples[a][a0:a0 + width], triples[b][b0:b0 + width], at - a0)
            assert predicts_all(x, y, rest)
            inverse = {t: s for s, t in rest}
        else:
            assert x == y
            inverse = dict(zip(y, y))
        assert [inverse[cell] for cell in y] == x
        assert [digits(v) for v in bodies[source][at:at + WIDTH]] == x
        witnesses.append({"replay": item, "inverse_arrows": sorted(set((t, inverse[t]) for t in y))})
    return {"occurrences": list(hits.values()), "replays": witnesses}


def independently_protected(bodies, atlas):
    protected = {name: set(range(CUT)) for name in NAMES}
    guards, boundaries = [], []
    for pid, a, a0, b, b0, size in atlas:
        left, right = bodies[a][a0:a0 + size], bodies[b][b0:b0 + size]
        assert kernel(left) == kernel(right)
        for name, start in ((a, a0), (b, b0)):
            protected[name].update(range(start, start + size))
        for offset in (-1, size):
            x, y = a0 + offset, b0 + offset
            if not (0 <= x < len(bodies[a]) and 0 <= y < len(bodies[b])):
                boundaries.append((pid, a, x, b, y))
                continue
            conflicts = [
                j for j in range(size)
                if (bodies[a][x] == left[j]) != (bodies[b][y] == right[j])
            ]
            assert conflicts
            protected[a].add(x)
            protected[b].add(y)
            guards.append((pid, a, x, b, y, conflicts[0]))
    free = []
    for name in NAMES:
        start = None
        for at in range(len(bodies[name]) + 1):
            if at < len(bodies[name]) and at not in protected[name]:
                if start is None:
                    start = at
            elif start is not None:
                free.append((name, start, at))
                start = None
    return protected, free, guards, boundaries


def no_double(seq):
    return all(seq[i] != seq[i - 1] for i in range(1, len(seq)))


def check_null(original, packet, protected, free):
    for name in NAMES:
        assert len(packet[name]) == len(original[name])
        for pos in protected[name]:
            assert original[name][pos] == packet[name][pos]
        assert no_double(packet[name])
    for name, lo, hi in free:
        assert sorted(original[name][lo:hi]) == sorted(packet[name][lo:hi])


def legal_weights():
    # Orderings of tagged indices are equiprobable. Check that projecting
    # duplicate indices to values preserves uniformity after boundary rejection.
    cases = (
        ((0,), (), (1,)), ((0, 0, 1, 2), (1,), (2,)),
        ((1, 2, 1, 2, 3), (3,), (2,)), ((1, 0), (1,), (0,)),
        ((0, 1, 0, 1, 2, 2), (1,), (0,)), ((0, 1), (2,), (2,)),
    )
    report = []
    for values, before, after in cases:
        weights = Counter()
        for order in permutations(range(len(values))):
            candidate = tuple(values[i] for i in order)
            if no_double(before + candidate + after):
                weights[candidate] += 1
        distinct = {seq for seq in set(permutations(values)) if no_double(before + seq + after)}
        assert weights.keys() == distinct and len(set(weights.values())) == 1
        report.append({"run": values, "legal_orders": len(distinct), "per_order_weight": next(iter(weights.values()))})
    return report


def certify_mobility(bodies, free, samples):
    reports = []
    for name, lo, hi in free:
        values = tuple(bodies[name][lo:hi])
        before = tuple(bodies[name][max(0, lo - 1):lo])
        after = tuple(bodies[name][hi:hi + 1])
        changed = {
            cell for candidate in samples[name, lo, hi]
            for cell, label in enumerate(candidate) if label != values[cell]
        }
        witnessed = set(changed)
        for i, j in combinations(range(len(values)), 2):
            if values[i] == values[j] or {i, j} <= witnessed:
                continue
            candidate = list(values)
            candidate[i], candidate[j] = candidate[j], candidate[i]
            if no_double(before + tuple(candidate) + after):
                witnessed.update((i, j))
        still = set(range(len(values))) - witnessed
        fixed = set()
        if still and len(set(values)) == 1:
            fixed = still
        elif still and len(values) <= 8:
            candidate_moves = {
                i for candidate in set(permutations(values)) if no_double(before + candidate + after)
                for i in still if candidate[i] != values[i]
            }
            witnessed.update(candidate_moves)
            fixed = still - candidate_moves
        reports.append({
            "body": name, "span": [lo, hi], "distinct_sampled_orders": len(samples[name, lo, hi]),
            "sampled_movable": sorted(lo + i for i in changed),
            "certified_movable": sorted(lo + i for i in witnessed),
            "certified_fixed": sorted(lo + i for i in fixed),
            "unresolved": sorted(lo + i for i in set(range(len(values))) - witnessed - fixed),
        })
    return reports
