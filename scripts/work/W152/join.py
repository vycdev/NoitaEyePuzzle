"""Shared action/anchor census using two independently projected linear systems."""

import argparse
import itertools
import json
import random
from collections import Counter, defaultdict, deque

from anchors import Anchored, check
from census import INDICES
from study import (
    CPU_CAP, EXCLUDED, GENERATED, IDS, Native, P, PAIRS, RESULTS, fields, read_eye,
    read_json, registered_case, save, sha256,
)

SEED = 202612031523


def insert(basis, terms, rhs, p):
    """Sparse modular echelon insertion into a left-pivot basis."""
    terms = {j: value % p for j, value in terms.items() if value % p}
    rhs %= p
    while terms:
        lead = min(terms)
        coefficient = terms[lead]
        if lead not in basis:
            scale = pow(coefficient, -1, p)
            basis[lead] = ({j: value * scale % p for j, value in terms.items()}, rhs * scale % p)
            return True
        pivot, value = basis[lead]
        for j, entry in pivot.items():
            remainder = (terms.get(j, 0) - coefficient * entry) % p
            if remainder:
                terms[j] = remainder
            else:
                terms.pop(j, None)
        rhs = (rhs - coefficient * value) % p
    return rhs == 0


class Direct:
    """Eliminate only from literal edge equations in separate chart variables."""

    def __init__(self, p, alphabet, arrows, slopes):
        self.p = p
        self.rank = {x: j for j, x in enumerate(alphabet)}
        self.base = {}
        self.consistent = True
        for direction, (a, group) in enumerate(zip(slopes, arrows)):
            for x, y in group:
                left, right = self.rank[x], self.rank[y]
                terms = {left: -a, right: 1, p + direction: -1}
                if left == right:
                    terms[left] = 1 - a
                if not insert(self.base, terms, 0, p):
                    self.consistent = False

    def project(self, anchors):
        basis = self.base.copy()
        p = self.p
        if not self.consistent:
            return [(0, 0, 1)]
        for label, value in zip(anchors, (0, 1)):
            if not insert(basis, {self.rank[label]: 1}, value, p):
                return [(0, 0, 1)]
        return [(row.get(p, 0), row.get(p + 1, 0), rhs) for j, (row, rhs) in basis.items() if j >= p]


class Forest:
    """Derive anchor constraints by propagating one root per connected component."""

    def __init__(self, p, alphabet, arrows, slopes):
        self.p = p
        adjacency = defaultdict(list)
        for group, (a, edges) in enumerate(zip(slopes, arrows)):
            for x, y in edges:
                adjacency[x].append((y, group, a, 1))
                inverse = pow(a, -1, p)
                adjacency[y].append((x, group, inverse, -inverse))
        self.form = {}
        self.pivots = {}
        for label in alphabet:
            if label in self.form:
                continue
            self.form[label] = (label, 1, 0, 0)
            queue = deque([label])
            while queue:
                current = queue.popleft()
                root, multiplier, c0, c1 = self.form[current]
                for neighbor, group, scale, shift in adjacency[current]:
                    if neighbor in self.form:
                        continue
                    self.form[neighbor] = (
                        root, multiplier * scale % p,
                        (c0 * scale + (shift if group == 0 else 0)) % p,
                        (c1 * scale + (shift if group == 1 else 0)) % p,
                    )
                    queue.append(neighbor)
        residual = []
        for group, (a, edges) in enumerate(zip(slopes, arrows)):
            for x, y in edges:
                root, mx, x0, x1 = self.form[x]
                other, my, y0, y1 = self.form[y]
                assert root == other
                residual.append((root, my - a * mx, y0 - a * x0 - (group == 0),
                                 y1 - a * x1 - (group == 1), 0))
        self.rows = []
        for root, coefficient, c0, c1, rhs in residual:
            projected = self.eliminate_root(self.pivots, root, coefficient, c0, c1, rhs)
            if projected is not None and any(projected):
                self.rows.append(projected)

    def eliminate_root(self, pivots, root, coefficient, c0, c1, rhs):
        p = self.p
        coefficient %= p
        if not coefficient:
            return c0 % p, c1 % p, rhs % p
        if root in pivots:
            v0, v1, value = pivots[root]
            return (c0 - coefficient * v0) % p, (c1 - coefficient * v1) % p, (rhs - coefficient * value) % p
        scale = pow(coefficient, -1, p)
        pivots[root] = c0 * scale % p, c1 * scale % p, rhs * scale % p
        return None

    def project(self, anchors):
        projected = list(self.rows)
        pivots = dict(self.pivots)
        for label, value in zip(anchors, (0, 1)):
            root, m, c0, c1 = self.form[label]
            row = self.eliminate_root(pivots, root, m, c0, c1, value)
            if row is not None and any(row):
                projected.append(row)
        return projected


class ProjectionCache:
    def __init__(self, p, alphabet, maps):
        self.p = p
        self.alphabet = alphabet
        self.maps = maps
        self.models = {}

    def fetch(self, pair, slopes):
        local = tuple(slopes[i] for i in pair)
        key = pair, local
        if key not in self.models:
            packet = tuple(tuple(dict.fromkeys(self.maps[i])) for i in pair)
            self.models[key] = (Forest(self.p, self.alphabet, packet, local),
                                Direct(self.p, self.alphabet, packet, local))
        return self.models[key]

    def project(self, slopes, anchors):
        compose = {8: (1, 0, 0), 10: (slopes[14], 1, 0), 14: (0, 1, 0), 17: (0, 0, 1)}
        equations = [], []
        for left, right in PAIRS:
            components = self.fetch((left, right), slopes)
            for route, model in enumerate(components):
                for a, b, rhs in model.project(anchors):
                    row = tuple(a * u + b * v for u, v in zip(compose[left], compose[right]))
                    equations[route].append((*row, rhs))
        return tuple(canonical(rows, self.p) for rows in equations)


def canonical(rows, p):
    basis = {}
    for c0, c1, c2, rhs in rows:
        if not insert(basis, {0: c0, 1: c1, 2: c2}, rhs, p):
            return None
    rref = []
    for lead in sorted(basis, reverse=True):
        terms, value = basis[lead]
        terms = terms.copy()
        for other, row, rhs in rref:
            scale = terms.get(other, 0)
            if scale:
                for j, coefficient in enumerate(row):
                    terms[j] = (terms.get(j, 0) - scale * coefficient) % p
                value = (value - scale * rhs) % p
        rref.append((lead, tuple(terms.get(j, 0) for j in range(3)), value))
    return tuple(reversed(rref))


def solve_rows(space, p):
    if space is None:
        return ()
    pivots = {j for j, _, _ in space}
    free = sorted(set(range(3)) - pivots)
    possible = []
    for values in itertools.product(range(p), repeat=len(free)):
        b = [0, 0, 0]
        for j, value in zip(free, values):
            b[j] = value
        for lead, row, rhs in reversed(space):
            b[lead] = (rhs - sum(x * y for x, y in zip(row, b))) % p
        possible.append(tuple(b))
    return tuple(sorted(possible))


def joined_shifts(b, slopes, p):
    b8, b14, b17 = b
    return dict(zip(IDS, (b8, (slopes[14] * b8 + b14) % p, b14, b17)))


def tiny_check():
    rng = random.Random(SEED)
    p = 5
    alphabet = tuple(range(p))
    all_coordinates = [(0, 1, *free) for free in itertools.product(alphabet, repeat=3)]
    inputs = []
    for i in range(16):
        chart = rng.sample(alphabet, p)
        inverse = {x: j for j, x in enumerate(chart)}
        truth = {j: (rng.randrange(1, p), rng.randrange(p)) for j in (8, 14, 17)}
        a, b = truth[14]
        c, d = truth[8]
        truth[10] = (a * c % p, (a * d + b) % p)
        maps = {}
        for j in IDS:
            a, b = truth[j]
            image = [inverse[(a * x + b) % p] for x in chart] if i < 8 else rng.sample(alphabet, p)
            support = rng.sample(alphabet, rng.randrange(p + 1))
            maps[j] = tuple((x, image[x]) for x in support)
        inputs.append((maps, truth if i < 8 else {}, chart))
    combined = Counter()
    for maps, truth, chart in inputs:
        projected = ProjectionCache(p, alphabet, maps)
        oracle = {}
        for left, right in PAIRS:
            for a, b in itertools.product(range(1, p), repeat=2):
                allowed = set()
                for guessed in all_coordinates:
                    shifts = []
                    for slope, passage in ((a, left), (b, right)):
                        values = {(guessed[y] - slope * guessed[x]) % p for x, y in maps[passage]}
                        shifts.append(alphabet if not values else values if len(values) == 1 else ())
                    allowed.update(itertools.product(*shifts))
                oracle[(left, right), a, b] = allowed
        for a8, a14, a17 in itertools.product(range(1, p), repeat=3):
            slopes = dict(zip(IDS, (a8, a14 * a8 % p, a14, a17)))
            answer = set()
            pairwise = [(pair, oracle[pair, slopes[pair[0]], slopes[pair[1]]]) for pair in PAIRS]
            for b in itertools.product(alphabet, repeat=3):
                shifts = joined_shifts(b, slopes, p)
                if all((shifts[left], shifts[right]) in allowed for (left, right), allowed in pairwise):
                    answer.add(b)
            first, second = projected.project(slopes, (0, 1))
            assert first == second and set(solve_rows(first, p)) == answer
            combined["slope_profiles"] += 1
            combined["intercept_profiles"] += p**3
            combined["verified_linear_feasible"] += len(answer)
            if truth and all(slopes[j] == truth[j][0] for j in IDS):
                scale = pow((chart[1] - chart[0]) % p, -1, p)
                planted = tuple((truth[j][1] + (truth[j][0] - 1) * chart[0]) * scale % p
                                for j in (8, 14, 17))
                assert planted in answer
                combined["planted_profiles_replayed"] += 1
    return dict(combined)


def candidate_slopes(family="QR"):
    trace = read_json(RESULTS / "census.json")
    traces = {pair: trace["pairs"][f"{pair[0]}.{pair[1]}"]["combined"] for pair in PAIRS}
    assert all(set(r) <= {"S", "X"} for r in traces.values())
    selected = []
    for a8, a14, a17 in itertools.product(fields(P, family), repeat=3):
        slopes = dict(zip(IDS, (a8, a14 * a8 % P, a14, a17)))
        if all(traces[left, right][INDICES[slopes[left], slopes[right]]] == "S" for left, right in PAIRS):
            selected.append(slopes)
    expected = trace["shared_composition_slopes"]["verified"] if family == "QR" else 4903
    assert len(selected) == expected
    return selected


def candidate_pack(native, cases, pair_shifts, executable):
    primary = check(native, cases, "primary", allowance=25, executable=executable)
    cover = check(native, cases, "cover", allowance=25, executable=executable)
    solved = {}
    for pair, group in zip(PAIRS, cases):
        x, y = primary[group.case.name], cover[group.case.name]
        table = {}
        for i, shifts in enumerate(pair_shifts[pair]):
            a, b = x["trace"][i], y["trace"][i]
            assert not (a == "S" and b in EXCLUDED) and not (b == "S" and a in EXCLUDED)
            if a == "S" or b == "S":
                witness = x["witnesses"].get(i) or y["witnesses"][i]
                table[shifts] = "S", witness
            elif a in EXCLUDED and b in EXCLUDED:
                table[shifts] = "X", None
            else:
                table[shifts] = "U", None
        solved[pair] = table
    return solved


def pack_candidates(native, alphabet, rows, physical, anchors, slopes, points, executable="anchored"):
    if native.cpu > CPU_CAP - 50:
        return {"unknown": len(points)}, None
    joined = tuple(joined_shifts(b, slopes, P) for b in points)
    pair_shifts = {pair: tuple(sorted({(shifts[pair[0]], shifts[pair[1]]) for shifts in joined}))
                   for pair in PAIRS}
    cases = []
    for left, right in PAIRS:
        case = registered_case(f"joined.{left}.{right}", alphabet, rows, physical, (left, right), "W")
        cases.append(Anchored(case, anchors, (slopes[left], slopes[right]), pair_shifts[left, right]))
    table = candidate_pack(native, cases, pair_shifts, executable)
    first, outcomes = None, Counter()
    for shifts in joined:
        checked = {pair: table[pair][shifts[pair[0]], shifts[pair[1]]] for pair in PAIRS}
        statuses = {result[0] for result in checked.values()}
        if "X" in statuses:
            outcomes["packing_rejected"] += 1
        elif "U" in statuses:
            outcomes["unknown"] += 1
        else:
            outcomes["witnessed"] += 1
            if first is None:
                first = {"shifts": shifts, "charts": {f"{a}.{b}": checked[a, b][1] for a, b in PAIRS}}
    return dict(outcomes), first


def store_space(label, record):
    hull = record.pop("linear_survivors")
    path = GENERATED / f"intercept_space_{label}.json"
    path.write_text(json.dumps(hull, separators=(",", ":")) + "\n")
    return {**record, "retained_linear_profiles": len(hull),
            "bulk": {"file": path.name, "size": path.stat().st_size, "sha256": sha256(path)}}


def shape_census(native, alphabet, rows, physical, resume):
    common = sorted(set.intersection(*(set(itertools.chain.from_iterable(rows[i])) for i in IDS)))
    selected = candidate_slopes()
    cached = ProjectionCache(P, alphabet, rows)
    details = {}
    if resume:
        previous = read_json(RESULTS / "anchor_space.json")
        assert previous["common_labels"] == common and previous["slope_profiles"] == len(selected)
        details = {label: store_space(label, record) if "linear_survivors" in record else record
                   for label, record in previous["anchors"].items()
                   if not record["summary"].get("unrun") and not record["summary"].get("unknown")}
    for anchors in itertools.combinations(common, 2):
        label = f"{anchors[0]}.{anchors[1]}"
        if label in details:
            continue
        counts, hull, retained_witness = Counter(), [], None
        for index, slopes in enumerate(selected):
            if native.cpu >= CPU_CAP - 30:
                counts["unrun"] = len(selected) - index
                break
            first, independent = cached.project(slopes, anchors)
            assert first == independent, (anchors, slopes, first, independent)
            if first is None:
                counts["linear_rejected"] += 1
                continue
            points = solve_rows(first, P)
            assert points
            counts["linear_feasible"] += 1
            outcomes, witness = pack_candidates(native, alphabet, rows, physical, anchors, slopes, points)
            counts.update({"shifts_" + k: v for k, v in outcomes.items()})
            if outcomes.get("witnessed"):
                counts["witnessed"] += 1
                if retained_witness is None:
                    retained_witness = {"slopes": slopes, **witness}
            elif outcomes.get("unknown"):
                counts["unknown"] += 1
            else:
                counts["packing_rejected"] += 1
            hull.append({"slope_index": index, "space": first, "count": len(points), "packing": outcomes})
        details[label] = store_space(label, {"summary": counts, "linear_survivors": hull,
                                            "first_witness": retained_witness})
        save("anchor_space", {"common_labels": common, "slope_profiles": len(selected),
                              "anchors": details, **native.checkpoint()})
        print(f"Common anchor {anchors}: {dict(counts)} at {native.cpu:.2f} CPU s", flush=True)
    tested = details[f"{common[0]}.{common[1]}"]
    previous = read_json(RESULTS / "anchors.json")["tuples"]
    if not tested["summary"].get("unrun"):
        trace = read_json(GENERATED / tested["bulk"]["file"])
        residual = {row["slope_index"]: row["packing"] for row in trace}
        for i, original in enumerate(previous):
            assert not original["possible"]
            assert not any(residual.get(i, {}).get(k) for k in ("witnessed", "unknown"))
    return details


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prior-cpu", type=float, required=True)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    native = Native(args.prior_cpu)
    if not args.resume:
        controls = tiny_check()
        save("join_controls", {"seed": SEED, "controls": controls, **native.checkpoint()})
        print(f"Linear anchor projection controls: {controls}", flush=True)
    alphabet, rows, physical, _ = read_eye()
    shape_census(native, alphabet, rows, physical, args.resume)


if __name__ == "__main__":
    main()
