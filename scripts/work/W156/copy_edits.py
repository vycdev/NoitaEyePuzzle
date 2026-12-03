"""Bound disagreements in registered copies under progressive strip mixing."""

import json
import time
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, product

import trial
import projective
import replay
import transport


@lru_cache(maxsize=32_768)
def cover(conflicts):
    if not conflicts:
        return 0
    a, b = conflicts[0]
    return 1 + min(cover(tuple(edge for edge in conflicts if a not in edge)),
                   cover(tuple(edge for edge in conflicts if b not in edge)))


@lru_cache(maxsize=32_768)
def maximum_matching(left, right):
    weights = Counter(zip(left, right))
    neighbors_a, neighbors_b = defaultdict(set), defaultdict(set)
    for a, b in weights:
        neighbors_a[a].add(b)
        neighbors_b[b].add(a)
    unseen = set(neighbors_a)
    total = 0
    while unseen:
        pending = [min(unseen)]
        group_a, group_b = set(), set()
        while pending:
            a = pending.pop()
            if a in group_a:
                continue
            group_a.add(a)
            for b in neighbors_a[a] - group_b:
                group_b.add(b)
                pending.extend(neighbors_b[b] - group_a)
        unseen -= group_a
        columns = {b: i for i, b in enumerate(sorted(group_b))}
        rows = [tuple((1 << columns[b], weights[a, b]) for b in sorted(neighbors_a[a]))
                for a in sorted(group_a)]
        if len(rows) == 1:
            total += max(weight for _, weight in rows[0])
            continue

        @lru_cache(maxsize=None)
        def component(index, used):
            if index == len(rows):
                return 0
            best = component(index + 1, used)
            for bit, weight in rows[index]:
                if not bit & used:
                    best = max(best, weight + component(index + 1, used | bit))
            return best

        total += component(0, 0)
    return total


@lru_cache(maxsize=65_536)
def equality_cost(left, right):
    conflicts = tuple(
        (i, j) for i, j in combinations(range(len(left)), 2)
        if (left[i] == left[j]) != (right[i] == right[j])
    )
    cost = cover(conflicts)
    assert cost == len(left) - maximum_matching(left, right)
    return cost


def rotation_cost(edges, size):
    @lru_cache(maxsize=None)
    def remove(remaining):
        category, certificate = transport.graph_check(remaining, size)
        if category in transport.CLASS_OK:
            return 0
        return min(remaining.count(edge) + remove(tuple(e for e in remaining if e != edge))
                   for edge in certificate)

    cost = remove(edges)
    for drop_count in range(len(edges) + 1):
        if any(transport.independent_ok(
            (edge for i, edge in enumerate(edges) if i not in discarded), size
        ) for discarded in map(set, combinations(range(len(edges)), drop_count))):
            assert cost == drop_count
            return cost
    raise AssertionError("The empty local map must pass")


def tiny_controls():
    cases = 0
    for width in range(5):
        for edges in product(tuple(product(range(3), repeat=2)), repeat=width):
            left = projective.canonical_labels(a for a, _ in edges)
            right = projective.canonical_labels(b for _, b in edges)
            cost = equality_cost(left, right)
            # Enumerate explicit permutations and count unchanged rows.
            shifts = product(range(3), repeat=3)
            expected = min(sum(p[a] != b for a, b in edges)
                           for p in shifts if len(set(p)) == 3)
            assert cost == expected
            rotation = rotation_cost(edges, 3)
            expected_rotation = min(sum((a + shift) % 3 != b for a, b in edges) for shift in range(3))
            assert rotation == expected_rotation
            cases += 1
    return cases


def projections(cells, direction, side):
    return [projective.project(row[side], direction) for row in cells]


def lane_costs(cells, even):
    count = len(projective.DIRECTIONS)
    lhs = [projections(cells, d, 2) for d in range(count)]
    rhs = [projections(cells, d, 3) for d in range(count)]
    left = [projective.canonical_labels(seq) for seq in lhs]
    right = [projective.canonical_labels(seq) for seq in rhs]
    if even:
        eq = {(d, d): equality_cost(left[d], right[d]) for d in range(count)}
        rotation = {d: rotation_cost(tuple(zip(lhs[d], rhs[d])), 83) for d in range(count)}
        assert all(rotation[d] >= eq[d, d] for d in range(count))
    else:
        eq = {(d, e): equality_cost(left[d], right[e]) for d, e in product(range(count), repeat=2)}
        rotation = {}
    return eq, rotation


def row_tables(ranks, physical_ranks, windows, origin):
    rows = []
    for label, left, a, right, b, width in windows:
        primary = projective.source_pairs(ranks, left, a, right, b, width, origin)
        independently = projective.independent_pairs(physical_ranks, left, a, right, b, width, origin)
        assert primary == independently
        even = (b - a) % 2 == 0
        lane = [lane_costs(cells, even) for cells in primary]
        coordinates = {
            tuple(sorted(((left, i), (right, j)))) for cells in primary for i, j, _, _ in cells
        }
        rows.append({"id": label, "even": even, "lane": lane, "coordinates": coordinates})
    return rows


def settings_cost(rows, directions, require_rotation):
    a, b = directions
    costs = []
    for row in rows:
        left, right = row["lane"]
        if row["even"] and require_rotation:
            costs.append(left[1][a] + right[1][b])
        elif row["even"]:
            costs.append(left[0][a, a] + right[0][b, b])
        else:
            costs.append(left[0][a, b] + right[0][b, a])
    return costs


def disjoint_choices(rows):
    overlaps = {
        i: {j for j in range(len(rows)) if i != j and row["coordinates"] & rows[j]["coordinates"]}
        for i, row in enumerate(rows)
    }
    remaining = set(overlaps)
    choices = []
    while remaining:
        run = [min(remaining)]
        group = set()
        while run:
            i = run.pop()
            if i not in group:
                group.add(i)
                run.extend(sorted(overlaps[i] - group))
        remaining -= group
        choices.append([
            subset for n in range(len(group) + 1) for subset in combinations(sorted(group), n)
            if not any(j in overlaps[i] for i, j in combinations(subset, 2))
        ])
    return choices


def largest_bound(costs, choices):
    chosen = []
    for group in choices:
        best = max(group, key=lambda row: (sum(costs[i] for i in row), -len(row), row))
        chosen.extend(best)
    return sum(costs[i] for i in chosen), sorted(chosen)


def audit_bound(costs, rows):
    # Independent depth-first enumeration of row subsets using literal masks.
    def recurse(index, used):
        if index == len(rows):
            return 0
        skip = recurse(index + 1, used)
        new = rows[index]["coordinates"]
        if costs[index] and not used & new:
            return max(skip, costs[index] + recurse(index + 1, used | new))
        return skip

    return recurse(0, set())


def plant_check(projected, windows):
    checked = 0
    for record in projected["plants"]:
        origin, slope = record["origin"], record["slope"]
        ranks = projective.build_plant(record["seed"], windows, origin, slope, record["matrix"])
        directions = record["supplied_directions"]
        for _, left, a, right, b, width in windows:
            if (b - a) % 2 and slope < 0:
                continue
            lanes = projective.source_pairs(ranks, left, a, right, b, width, origin)
            for lane, cells in enumerate(lanes):
                opposite = lane ^ ((b - a) % 2)
                lhs = projections(cells, directions[lane], 2)
                rhs = projections(cells, directions[opposite], 3)
                assert equality_cost(projective.canonical_labels(lhs), projective.canonical_labels(rhs)) == 0
                if opposite == lane:
                    assert rotation_cost(tuple(zip(lhs, rhs)), 83) == 0
                checked += 1
    return checked


def study(rows, projected, origin, slope, require_rotation):
    eligible = rows if slope == 1 else [row for row in rows if row["even"]]
    choices = disjoint_choices(eligible)
    literal = projective.inverse_directions(((1, 1), (1, 2)))
    scores = {}
    for pair in sorted(projective.PAIR_MENU):
        costs = settings_cost(eligible, pair, require_rotation)
        bound, included = largest_bound(costs, choices)
        scores[pair] = bound, included, costs
    if not require_rotation:
        assert {pair for pair, (cost, _, _) in scores.items() if not cost} == {
            tuple(x) for x in projected["slopes"][str(slope)]["survivors"]
        }

    def describe(pair):
        cost, disjoint, costs = scores[pair]
        assert cost == audit_bound(costs, eligible)
        return {
            "directions": pair, "bound": cost, "rows": [eligible[i]["id"] for i in disjoint],
            "per_row": {row["id"]: c for row, c in zip(eligible, costs)},
        }

    def summarize(menu):
        best = min(scores[pair][0] for pair in menu)
        minimizers = sorted(pair for pair in menu if scores[pair][0] == best)
        return {"minimum": best, "minimizers": len(minimizers), "example": describe(minimizers[0]),
                "histogram": dict(sorted(Counter(scores[pair][0] for pair in menu).items()))}

    return {
        "origin": origin, "slope": slope, "local_rotation_required": require_rotation,
        "eligible_unduplicated": len(set.union(*(row["coordinates"] for row in eligible))),
        "all": summarize(projective.PAIR_MENU),
        "genuinely_mixed": summarize(projective.PAIR_MENU - projective.AXIS_PAIRS),
        "w156_matrix": describe(literal),
        "coordinate_only": [describe(pair) for pair in sorted(projective.AXIS_PAIRS)],
    }


def main():
    started = trial.utc()
    timer = time.perf_counter()
    small = tiny_controls()
    windows = trial.read_atlas()
    projected = json.loads((trial.RESULTS / "projective.json").read_text(encoding="utf-8"))
    planted = plant_check(projected, windows)
    primary = json.loads((trial.RESULTS / "trial.json").read_text(encoding="utf-8"))
    csv_bytes, json_bytes = trial.CSV.read_bytes(), trial.JSON.read_bytes()
    for path, data in ((trial.CSV, csv_bytes), (trial.JSON, json_bytes),
                       (trial.ATLAS, trial.ATLAS.read_bytes())):
        assert trial.digest(data) == primary["inputs_sha256"][str(path.relative_to(trial.ROOT))]
    sequences = trial.read_eye(csv_bytes)
    physical = replay.read_physical(csv_bytes, json_bytes)
    chart = primary["chart"]
    ranks = {name: [chart.index(x) for x in values[1:]] for name, values in sequences.items()}
    physical_ranks = {
        name: [chart.index(slot["value"]) for slot in slots[1:]]
        for name, (_, slots, _) in physical.items()
    }
    results = []
    for row in projected["eye"]:
        origin = row["origin"]
        tables = row_tables(ranks, physical_ranks, windows, origin)
        for slope, rotation in product((1, -1), (False, True)):
            results.append(study(tables, row, origin, slope, rotation))
    receipt = {
        "started_utc": started, "complete_utc": trial.utc(),
        "runtime_seconds": time.perf_counter() - timer,
        "command": "python3 -B scripts/work/W156/copy_edits.py",
        "tiny_controls": small, "planted_lanes": planted, "eye": results,
    }
    trial.save_json(trial.RESULTS / "copy_edits.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key != "eye"}, indent=2))
    for row in results:
        print(row["origin"], row["slope"], row["local_rotation_required"], row["eligible_unduplicated"],
              row["all"]["minimum"], row["genuinely_mixed"]["minimum"], row["w156_matrix"]["bound"])


if __name__ == "__main__":
    main()
