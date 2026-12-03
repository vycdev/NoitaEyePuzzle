"""Independent bit-grid replay of the exceptional two-anchor exclusions."""

import argparse
import itertools
import random
from collections import Counter, defaultdict

from audit import sources
from collision import explicit_coordinates
from join import ProjectionCache, candidate_slopes, joined_shifts
from study import CPU_CAP, GENERATED, Native, P, PAIRS, RESULTS, fields, read_json, save

SEED = 202612031525
ANCHORS = (54, 62)


def bit_grid(lines, p):
    full = (1 << p) - 1
    rows = [0] * p
    diagonals = defaultdict(set)
    for constant, a, b in lines:
        if b:
            inverse = pow(b, -1, p)
            diagonals[(-a * inverse) % p].add((-constant * inverse) % p)
        elif a:
            rows[-constant * pow(a, -1, p) % p] = full
        elif constant == 0:
            return p * p, "uniform"
    if all(row == full for row in rows) or any(len(offsets) == p for offsets in diagonals.values()):
        return p * p, "parallel_class"
    for step, offsets in diagonals.items():
        for start in offsets:
            y = start
            for x in range(p):
                rows[x] |= 1 << y
                y = (y + step) % p
        if all(row == full for row in rows):
            return p * p, "union"
    return sum(bin(row).count("1") for row in rows), "partial"


def tiny_grid():
    rng = random.Random(SEED)
    values = range(5)
    counts = Counter()
    for _ in range(128):
        lines = [tuple(rng.randrange(5) for _ in range(3)) for _ in range(rng.randrange(38))]
        literal = sum(any((c + a*x + b*y) % 5 == 0 for c, a, b in lines)
                      for x, y in itertools.product(values, repeat=2))
        checked, kind = bit_grid(lines, 5)
        assert literal == checked
        counts[kind] += 1
    return dict(counts)


def make_points(space):
    pivots = {j for j, _, _ in space}
    free = sorted(set(range(3)) - pivots)
    assert len(free) == 2, space
    for x, y in ((0, 0), (1, 0), (0, 1)):
        point = [0, 0, 0]
        point[free[0]], point[free[1]] = x, y
        for lead, row, rhs in reversed(space):
            point[lead] = (rhs - sum(row[j] * point[j] for j in free)) % P
        yield point


def local_lines(cache, slopes, samples):
    lines = set()
    for pair in PAIRS:
        _, direct = cache.fetch(pair, slopes)
        numbers = [(point[pair[0]], point[pair[1]]) for point in samples]
        groups = defaultdict(list)
        for _, signature, (a, b, constant) in explicit_coordinates(direct, ANCHORS):
            coordinates = tuple((a*x + b*y + constant) % P for x, y in numbers)
            groups[signature].append(coordinates)
        for group in groups.values():
            for left, right in itertools.combinations(group, 2):
                zero, x, y = ((v - w) % P for v, w in zip(left, right))
                row = zero, (x - zero) % P, (y - zero) % P
                if row == (0, 0, 0):
                    return (row,)
                lines.add(row)
    return lines


def verify(native, alphabet, windows, receipt, profiles):
    info = read_json(RESULTS / receipt)["anchors"]["54.62"]
    trace = read_json(GENERATED / info["bulk"]["file"])
    cache = ProjectionCache(P, alphabet, windows)
    counts = Counter()
    for row in trace:
        if native.cpu > CPU_CAP - 25:
            counts["unverified_profiles"] = len(trace) - counts["profiles"]
            break
        slopes = profiles[row["slope_index"]]
        samples = [joined_shifts(b, slopes, P) for b in make_points(row["space"])]
        covered, kind = bit_grid(local_lines(cache, slopes, samples), P)
        assert covered == row["packing"].get("forced_collisions", 0), (receipt, row, covered)
        counts["profiles"] += 1
        counts["covered_intercepts"] += covered
        counts[kind] += 1
        if counts["profiles"] % 1024 == 0:
            print(f"{receipt}: {dict(counts)} at {native.cpu:.2f} CPU s", flush=True)
    return dict(counts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prior-cpu", required=True, type=float)
    args = parser.parse_args()
    native = Native(args.prior_cpu)
    controls = tiny_grid()
    alphabet, windows, _ = sources()
    qr = candidate_slopes()
    squares = set(fields(P, "QR"))
    additional = [a for a in candidate_slopes("AGL") if not set(a.values()) <= squares]
    results = {"QR": verify(native, tuple(sorted(alphabet)), windows, "anchor_space.json", qr),
               "additional_AGL": verify(native, tuple(sorted(alphabet)), windows, "two_anchor_agl.json",
                                        additional)}
    save("plane_replay", {"seed": SEED, "tiny_grids": controls, "results": results, **native.checkpoint()})
    print(results, flush=True)


if __name__ == "__main__":
    main()
