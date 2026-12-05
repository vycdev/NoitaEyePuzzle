"""Certify sharp affine agreement limits for complete F83 short words."""

from itertools import combinations, permutations
import time

from core import complete, interpolation, native, replay_rank, replay_word
from run import write

Q = 83


def partitions(total, lower=2):
    if total == 0:
        yield ()
    for first in range(lower, total + 1):
        for tail in partitions(total - first, first):
            yield (first,) + tail


def cycle_successor(extents):
    order = []
    start = 0
    for extent in extents:
        stop = start + extent
        order.extend(range(start + 1, stop))
        order.append(start)
        start = stop
    return tuple(order)


def reduced_system(successor, h, slope, q):
    n = len(successor)
    rows = [[0] * (n + 1) for _ in range(n + 2)]
    rows[-2][0] = 1
    rows[-1][1] = rows[-1][-1] = 1
    for i, row in enumerate(rows[:n]):
        row[i] = 1
        row[successor[i]] = slope
        row[h[i]] = (-1 - slope) % q
    pivot_columns = []
    for column in range(n):
        index = len(pivot_columns)
        pivot = next((i for i in range(index, n + 2) if rows[i][column]), None)
        if pivot is None:
            continue
        pivot_columns.append(column)
        rows[pivot], rows[index] = rows[index], rows[pivot]
        factor = pow(rows[index][column], -1, q)
        basis = [v * factor % q for v in rows[index]]
        rows[index] = basis
        for i, row in enumerate(rows):
            if i != index and row[column]:
                rows[i] = [(v - row[column] * w) % q for v, w in zip(row, basis)]
    if any(row[-1] for row in rows[len(pivot_columns):]):
        return None
    free = sorted(set(range(n)) - set(pivot_columns))
    forms = [None] * n
    for i, col in enumerate(free):
        forms[col] = [0] + [int(i == j) for j in range(len(free))]
    for col, row in zip(pivot_columns, rows):
        forms[col] = [row[-1]] + [-row[c] % q for c in free]
    return forms


def distinct_instance(forms, q):
    differences = [[(a - b) % q for a, b in zip(left, right)]
                   for left, right in combinations(forms, 2)]
    if any(not any(diff) for diff in differences):
        return None
    assert len(differences) < q
    assignments = []
    for i in range(1, len(forms[0])):
        forbidden = {(-v[0] * pow(v[i], -1, q)) % q
                     for v in differences if v[i] and not any(v[i + 1:])}
        x = next(k for k in range(q) if k not in forbidden)
        assignments.append(x)
        for diff in differences:
            diff[0] = (diff[0] + x * diff[i]) % q
    return tuple((f[0] + sum(c * x for c, x in zip(f[1:], assignments))) % q for f in forms)


def seed_search(q, extents, cap=None, stop_at_first=False):
    successor = cycle_successor(extents)
    n = len(successor)
    systems = CounterReceipt(extents)
    for slope in range(1, q - 1):
        for h in sum_permutations(successor):
            if systems.count == cap:
                return systems.finish(capped=True)
            systems.count += 1
            forms = reduced_system(successor, h, slope, q)
            if forms is None:
                continue
            systems.consistent += 1
            systems.free += len(forms[0]) > 1
            points = distinct_instance(forms, q)
            if points is None:
                continue
            assert len(set(points)) == n and points[0] == 0 and points[1] == 1
            assert all((points[i] + slope * points[successor[i]] - (1 + slope) * points[h[i]]) % q == 0
                       for i in range(n))
            systems.feasible += 1
            if systems.witness is None:
                systems.witness = {"slope": slope, "points": points, "successor": successor, "sum_indices": h}
            if stop_at_first:
                return systems.finish(capped=False)
    return systems.finish(capped=False)


def sum_permutations(successor):
    n = len(successor)
    return (h for h in permutations(range(n))
            if all(j not in (i, successor[i]) for i, j in enumerate(h)))


class CounterReceipt:
    def __init__(self, extents):
        self.extents = extents
        self.count = self.consistent = self.free = self.feasible = 0
        self.witness = None

    def finish(self, capped):
        return {"partition": self.extents, "systems": self.count, "consistent": self.consistent,
                "rank_deficient_consistent": self.free, "feasible": self.feasible,
                "first_witness": self.witness, "capped": capped}


def as_arcs(seed):
    points = seed["points"]
    return {x: points[j] for x, j in zip(points, seed["successor"])}


def successors(q, slope, arcs):
    scale = pow((1 + slope + slope * slope) % q, -1, q)
    for x, y in sorted(arcs.items()):
        u = (x + slope * (1 + slope) * scale * (y - x)) % q
        v = (x + slope * slope * scale * (y - x)) % q
        if u in arcs or v in arcs:
            continue
        assert u != v
        old = [(x + slope * y) % q, (1 + slope) * u % q, (1 + slope) * v % q]
        new = [(x + slope * u) % q, (u + slope * v) % q, (v + slope * y) % q]
        assert sorted(old) == sorted(new)
        yield {**arcs, x: u, u: v, v: y}, (x, y, u, v)


def extend(q, seed, target=39, cap=10_000):
    visited = 0
    best = []

    def visit(path):
        nonlocal visited, best
        if visited == cap:
            return None
        visited += 1
        if len(path) > len(best):
            best = path
        arcs = path[-1][0]
        if len(arcs) == target:
            return path
        for nxt in successors(q, seed["slope"], arcs):
            result = visit(path + [nxt])
            if result is not None:
                return result
        return None

    return visit([(as_arcs(seed), None)]) or best, visited


def main():
    started = time.monotonic()
    census = [seed_search(Q, extents) for t in range(2, 8) for extents in partitions(t)
              if t + len(extents) <= 8]
    odd = next((row["first_witness"] for row in census
                if len(row["partition"]) == 1 and row["partition"][0] % 2 and row["first_witness"]), None)
    if odd is None:
        ninth = seed_search(Q, (9,), cap=200_000, stop_at_first=True)
        census.append(ninth)
        odd = ninth["first_witness"]
    if odd:
        chain, nstates = extend(Q, odd)
    else:
        chain, nstates = [], 0
    entries = [{"arcs": sorted(as_arcs(row["first_witness"]).items()),
                "slope": row["first_witness"]["slope"], "rank_upper": sum(row["partition"]) + len(row["partition"]),
                "kind": "census"} for row in census if row["first_witness"]]
    odd_slope = odd["slope"] if odd else None
    for arcs, inserted in chain:
        entries.append({"arcs": sorted(arcs.items()), "slope": odd_slope, "rank_upper": len(arcs) + 1,
                        "kind": "extension", "inserted": inserted})

    pairs = []
    for entry in entries:
        arcs = dict(entry["arcs"])
        perm = tuple(entry["slope"] * arcs.get(x, x) % Q for x in range(Q))
        assert complete(Q, perm)
        pairs.append(tuple(enumerate(perm)))
    for entry, arrows, scores in zip(entries, pairs, native(Q, pairs)):
        rank = scores["projective"]["rank"]["value"]
        assert rank == scores["affine"]["rank"]["value"] == entry["rank_upper"]
        affine = scores["affine"]["observed"]["value"]
        assert affine == Q - len(entry["arcs"]) == interpolation(Q, arrows)[0][0]
        replay = replay_rank(Q, arrows, scores["projective"]["rank"])
        assert replay_word(Q, replay["finite_word"]) == tuple(y for _, y in arrows)
        entry.update(rank=rank, best_affine=affine, finite_word=replay["finite_word"])

    sharpness = []
    for length in range(21):
        cap = 2 * length
        supported = [row["best_affine"] for row in entries if row["rank"] <= cap] or [Q]
        witness = min(supported)
        theorem = Q - max(0, cap - 1)
        assert witness >= theorem
        sharpness.append({"length": length, "minimum_lower_bound": witness if length <= 4 else theorem,
                          "best_witness": witness, "exact": length <= 4 or witness == theorem})
    write("sharpness.json", {"census": census, "extension_states": nstates, "witnesses": entries,
                             "sharpness": sharpness, "seconds": time.monotonic() - started})


if __name__ == "__main__":
    main()
