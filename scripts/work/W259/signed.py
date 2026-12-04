"""Stress the membership-only certificate on the trimmed disjoint triple."""

import itertools
import json
import math
import time
from collections import Counter, defaultdict, deque

from replay import OUTPUT, leg_pairs, physical_labels


LEGS = (10, 11, 18)


def union_groups(edges, n):
    parent = list(range(n))
    delta = [0] * n
    sizes = [1] * n

    def root(x):
        value = 0
        while parent[x] != x:
            value ^= delta[x]
            x = parent[x]
        return x, value

    for a, b, odd in edges:
        ra, pa = root(a)
        rb, pb = root(b)
        relation = pa ^ pb ^ odd
        if ra == rb:
            if relation:
                return None
            continue
        if sizes[ra] > sizes[rb]:
            ra, rb = rb, ra
        parent[ra] = rb
        delta[ra] = relation
        sizes[rb] += sizes[ra]
    weights = defaultdict(lambda: [0, 0])
    for node in range(n):
        base, parity = root(node)
        weights[base][parity] += 1
    return tuple(tuple(group) for group in weights.values())


def bfs_groups(edges, n):
    graph = [[] for _ in range(n)]
    for i, (a, b, odd) in enumerate(edges):
        graph[a].append((b, odd, i))
        graph[b].append((a, odd, i))
    sides = {}
    paths = {}
    groups = []
    for start in range(n):
        if start in sides:
            continue
        sides[start] = 0
        paths[start] = frozenset()
        frontier = deque([start])
        weights = [0, 0]
        while frontier:
            u = frontier.popleft()
            weights[sides[u]] += 1
            for v, odd, i in graph[u]:
                needed = sides[u] ^ odd
                if v not in sides:
                    sides[v] = needed
                    paths[v] = paths[u] | {i}
                    frontier.append(v)
                elif sides[v] != needed:
                    cycle = sorted(paths[u] ^ paths[v] ^ {i})
                    parity = sum(edges[j][2] for j in cycle) % 2
                    degrees = Counter(node for j in cycle for node in edges[j][:2])
                    assert parity == 1 and all(count % 2 == 0 for count in degrees.values())
                    return None, cycle
        groups.append(tuple(weights))
    return groups, []


def exact_unions(groups, desired):
    if groups is None:
        return 0
    minimum = sum(min(a, b) for a, b in groups)
    goal = desired - minimum
    if goal < 0:
        return 0
    counts = [1] + [0] * goal
    for a, b in groups:
        extra = abs(a - b)
        for total in range(goal, extra - 1, -1):
            counts[total] += counts[total - extra]
    return counts[goal]


def exact_orientations(groups, desired):
    if groups is None:
        return 0
    counts = {0: 1}
    for group in groups:
        updated = Counter()
        for subtotal, number in counts.items():
            for choice in group:
                if subtotal + choice <= desired:
                    updated[subtotal + choice] += number
        counts = updated
    return counts.get(desired, 0)


def can_fit(groups, desired):
    if groups is None:
        return False
    sums = 1
    for a, b in groups:
        sums = (sums << a) | (sums << b)
    return bool(sums & (1 << desired))


def verify_graph(edges, n, desired):
    groups, cycle = bfs_groups(edges, n)
    union = union_groups(edges, n)
    assert (groups is None) == (union is None)
    if groups is not None:
        assert sorted(tuple(sorted(weights)) for weights in groups) == sorted(tuple(sorted(weights)) for weights in union)
    count = exact_unions(union, desired)
    assert count == exact_orientations(groups, desired) and bool(count) == can_fit(groups, desired)
    return count, groups, cycle


def qualify():
    possible = tuple(itertools.combinations(range(4), 2))
    for state in itertools.product((None, 0, 1), repeat=len(possible)):
        signed = tuple((a, b, tag) for (a, b), tag in zip(possible, state) if tag is not None)
        count, _, _ = verify_graph(signed, 4, 2)
        brute_force = 0
        for chosen in itertools.combinations(range(4), 2):
            membership = {node: int(node in chosen) for node in range(4)}
            brute_force += all(membership[a] ^ membership[b] == s for a, b, s in signed)
        assert count == brute_force
    opposite_path = [(i, i + 1, 1) for i in range(82)]
    assert verify_graph(opposite_path, 83, 42)[0] == 1
    assert verify_graph(opposite_path + [(0, 0, 1)], 83, 42)[2] == [82]
    same_path = [(i, i + 1, 0) for i in range(82)]
    count, weights, cycle = verify_graph(same_path, 83, 42)
    assert count == 0 and weights == [(83, 0)] and not cycle


def erasure_levels(edges, started):
    levels = []
    first_removal = None
    for removals in range(1, 4):
        done = 0
        admissible = 0
        for dropped in itertools.combinations(range(len(edges)), removals):
            if done % 128 == 0 and time.process_time() - started > 120:
                return levels + [{"removed": removals, "tested": done, "feasible": admissible, "complete": False}], first_removal
            excluded = set(dropped)
            rest = tuple(edge for index, edge in enumerate(edges) if index not in excluded)
            done += 1
            allowed = can_fit(union_groups(rest, 83), 42)
            if allowed:
                admissible += 1
                count, _, _ = verify_graph(rest, 83, 42)
                assert count > 0
                if first_removal is None:
                    first_removal = (dropped, count)
        assert done == math.comb(len(edges), removals)
        levels.append({"removed": removals, "tested": done, "feasible": admissible, "complete": True})
        if admissible:
            break
    return levels, first_removal


def read_certificate():
    all_arms = json.loads((OUTPUT / "disjoint_eye.json").read_text())
    trimmed = next(arm for arm in all_arms if arm["trim_at_each_end"] == 4)
    witness = trimmed["subset_census"]["smallest_incompatible"]
    assert tuple(witness["legs"]) == LEGS and witness["component_sizes"][0] == 47
    assert sum(trimmed["subset_census"]["cell_disjoint_incompatible_by_number_of_legs"]) == 1
    rows = leg_pairs()
    cells = physical_labels()
    origins = [(leg, pair) for leg in LEGS for pair in rows[leg][4:-4]]
    raw = [(cells[left], cells[right]) for _, (left, right) in origins]
    assert len(origins) == len(raw) == 68 and len({cell for _, pair in origins for cell in pair}) == 136
    origin_set = {pair for _, pair in origins}
    for a, b, pair in witness["oversized_component_edges"]:
        replayed = tuple(map(tuple, pair))
        assert replayed in origin_set and {a, b} == {cells[cell] for cell in replayed}
    return origins, raw


def cycle_basis(origins):
    adjacency = defaultdict(list)
    for index, (_, a, b) in enumerate(origins):
        adjacency[a].append((b, index))
        adjacency[b].append((a, index))
    paths = {}
    for glyph in sorted(adjacency):
        if glyph in paths:
            continue
        paths[glyph] = frozenset()
        frontier = [glyph]
        while frontier:
            a = frontier.pop()
            for b, edge in adjacency[a]:
                if b not in paths:
                    paths[b] = paths[a] | {edge}
                    frontier.append(b)
    basis = {}
    circuits = []
    for i, (_, a, b) in enumerate(origins):
        circuit = sorted(paths[a] ^ paths[b] ^ {i})
        coefficients = 0
        for index in circuit:
            coefficients ^= 1 << origins[index][0]
        reduced = coefficients
        while reduced:
            pivot = reduced.bit_length() - 1
            old = basis.get(pivot)
            if old:
                reduced ^= old
                continue
            basis[pivot] = reduced
            degrees = Counter(node for index in circuit for node in origins[index][1:])
            assert degrees and all(degree % 2 == 0 for degree in degrees.values())
            circuits.append({"coefficient_mask": coefficients, "comparison_indices": circuit})
            break
    return circuits


def global_flip_census():
    cells = physical_labels()
    atlas = leg_pairs()
    leg_ids = tuple(range(10, 19))
    endpoints = [(atlas[leg][0][0][0], atlas[leg][0][1][0]) for leg in leg_ids]
    bodies = tuple(sorted({body for pair in endpoints for body in pair}))
    assert len(bodies) == 3
    body_conventions = set()
    for flags in itertools.product((0, 1), repeat=2):
        state = dict(zip(bodies, (0, *flags)))
        body_conventions.add(tuple(state[left] ^ state[right] for left, right in endpoints))
    assert len(body_conventions) == 4
    arms = []
    for trim in (0, 4):
        coordinates = [(i, pair) for i, leg in enumerate(leg_ids) for pair in atlas[leg][trim:len(atlas[leg]) - trim]]
        origins = [(i, cells[left], cells[right]) for i, (left, right) in coordinates]
        basis = cycle_basis(origins)
        result = Counter()
        body_result = Counter()
        feasible = []
        for tags in itertools.product((0, 1), repeat=len(leg_ids)):
            edges = tuple((left, right, tags[i]) for i, left, right in origins)
            count, weights, _ = verify_graph(edges, 83, 42)
            mask = sum(tag << i for i, tag in enumerate(tags))
            linear_fit = all(bin(mask & row["coefficient_mask"]).count("1") % 2 == 0 for row in basis)
            assert linear_fit == (weights is not None)
            if weights is None:
                form = "parity_contradiction"
            elif count == 0:
                form = "balance_failure"
            else:
                form = "balanced_feasible"
                feasible.append({"leg_flips": tags, "partitions": count, "body_consistent": tags in body_conventions})
            result[form] += 1
            if tags in body_conventions:
                body_result[form] += 1
        assert sum(result.values()) == 512 and sum(body_result.values()) == 4
        proof = [{"coefficient_mask": row["coefficient_mask"],
                  "cycle": [[leg_ids[origins[i][0]], coordinates[i][1], origins[i][1:]]
                            for i in row["comparison_indices"]]} for row in basis]
        arms.append({"trim_at_each_end": trim, "row_pair_occurrences": len(origins), "classification": dict(result),
                     "body_consistent_classification": dict(body_result), "feasible": feasible,
                     "independent_cycle_basis_rank": len(basis), "cycle_certificates": proof})
    return arms


def main():
    started = time.process_time()
    qualify()
    origins, raw = read_certificate()
    base = []
    for tag in itertools.product((0, 1), repeat=3):
        parity = dict(zip(LEGS, tag))
        edges = tuple((a, b, parity[leg]) for (leg, _), (a, b) in zip(origins, raw))
        count, weights, conflict = verify_graph(edges, 83, 42)
        base.append((tag, edges, count, weights, conflict))
    cases = []
    for tag, edges, count, weights, conflict in base:
        levels, example = ([], None) if count else erasure_levels(edges, started)
        witness = None
        if example:
            dropped, fit = example
            witness = {"discarded_pairs": [[origins[i], raw[i]] for i in dropped], "remaining_track_partitions": fit}
        cases.append({"leg_flips": tag, "zero_erasure_partitions": count, "component_track_weights": weights,
                      "odd_cycle": [[origins[i], edges[i]] for i in conflict], "erasure_levels": levels,
                      "first_erasures_witness": witness})
    result = {"legs": LEGS, "pairs": len(raw), "cases": cases, "global_flip_census": global_flip_census(),
              "small_signed_controls": 729, "full_size_controls": 3}
    (OUTPUT / "signed.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print(json.dumps({"cases": [{k: row[k] for k in ("leg_flips", "zero_erasure_partitions", "erasure_levels")}
                                for row in cases], "global_flip_census": [{k: v for k, v in arm.items()
                                                                         if k != "cycle_certificates"}
                                                                        for arm in result["global_flip_census"]],
                      "elapsed_cpu_seconds": time.process_time() - started}))


if __name__ == "__main__":
    main()
