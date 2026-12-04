"""Find the minimum number of row-local chart groups with free origins."""

import json
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, permutations
from random import Random
from time import perf_counter

from origin_map_replay import graph, verify_given
from replay import physical_bodies
from screen import ORDER, OUTPUT, write_receipt


def bits(indices):
    return sum(1 << i for i in indices)


def mask_size(mask):
    return bin(mask).count("1")


def track_masks(bundle):
    return bits(i for i, _, _, _ in bundle), bits(j for _, _, j, _ in bundle)


def cover(n, bundles):
    full = (1 << n) - 1
    by_track = defaultdict(dict)
    for bundle in bundles:
        source, target = track_masks(bundle)
        moved = sum(i != j for i, _, j, _ in bundle)
        for i, _, _, _ in bundle:
            previous = by_track[i].get((source, target), (-1, ()))
            if moved > previous[0]:
                by_track[i][source, target] = moved, bundle

    @lru_cache(maxsize=None)
    def choose(used_source, used_target):
        if used_source == full:
            return (0, 0), ()
        pivot = (full ^ used_source)
        i = (pivot & -pivot).bit_length() - 1
        outcome = None
        for (source, target), (moved, bundle) in by_track[i].items():
            if (source & used_source) or (target & used_target):
                continue
            suffix = choose(used_source | source, used_target | target)
            if suffix is not None:
                score, rest = suffix
                updated = (score[0] + 1, score[1] - moved)
                if outcome is None or updated < outcome[0]:
                    outcome = updated, (bundle, *rest)
        return outcome

    answer = choose(0, 0)
    return answer, choose.cache_info().currsize


def hall(n, singles):
    available = [0] * n
    for i, _, j, _ in singles:
        available[i] |= 1 << j
    best = None
    for selected in range(1, 1 << n):
        touched = 0
        for i, mask in enumerate(available):
            if selected & (1 << i):
                touched |= mask
        deficiency = mask_size(selected) - mask_size(touched)
        if best is None or deficiency > best[0]:
            best = deficiency, selected, touched
    return best


def residual_matching(n, singles, left, right):
    neighbors = [[] for _ in range(n)]
    for i, _, j, _ in singles:
        if not (left & (1 << i) or right & (1 << j)) and j not in neighbors[i]:
            neighbors[i].append(j)
    owner = {}

    def try_add(i, seen):
        for j in neighbors[i]:
            if j in seen:
                continue
            seen.add(j)
            if j not in owner or try_add(owner[j], seen):
                owner[j] = i
                return True
        return False

    return all(try_add(i, set()) for i in range(n) if not (left & (1 << i)))


def packing_oracle(n, singles, pairs):
    allocations = {track_masks(group) for group in pairs}
    states = {(0, 0)}
    for left, right in allocations:
        extended = {(bits_l | left, bits_r | right) for bits_l, bits_r in states
                    if not (bits_l & left or bits_r & right)}
        states.update(extended)
    optimum = None
    replay = []
    for left, right in sorted(states):
        complete = residual_matching(n, singles, left, right)
        replay.append([left, right, complete])
        if complete:
            groups = n - mask_size(left) // 2
            optimum = groups if optimum is None else min(optimum, groups)
    return optimum, replay


def exhaustive_tiny(n, singles, pairs):
    single = {(i, j) for i, _, j, _ in singles}
    best = None
    for permutation in permutations(range(n)):
        if not all((i, j) in single for i, j in enumerate(permutation)):
            continue
        can_pair = {track_masks(bundle)[0] for bundle in pairs
                    if all(permutation[i] == j for i, _, j, _ in bundle)}
        allowed = {0}
        for group in can_pair:
            allowed.update({used | group for used in allowed if not used & group})
        score = n - max(map(mask_size, allowed)) // 2
        best = score if best is None else min(best, score)
    return best


def synthetic_fixture(n, singles, pairs, expected):
    one = [(i, 0, j, 1) for i, j in singles]
    two = [tuple((i, 0, j, 1) for i, j in edges) for edges in pairs]
    fitted, _ = cover(n, [*((edge,) for edge in one), *two])
    cover_value = None if fitted is None else fitted[0][0]
    # Deficiency is the exact number of unmatched tracks in the unrestricted
    # singleton graph. Pairs only group already admissible singleton edges.
    defect, _, _ = hall(n, one)
    assert (defect > 0) == (expected is None)
    found, _ = packing_oracle(n, one, two)
    assert expected == cover_value == found == exhaustive_tiny(n, one, two)


def qualify():
    synthetic_fixture(4, [(0, 0), (1, 0), (2, 1), (3, 2), (3, 3)], [], None)
    identity = [(i, i) for i in range(5)]
    synthetic_fixture(5, identity, [(identity[0], identity[1]), (identity[2], identity[3])], 3)
    synthetic_fixture(5, identity, [(identity[0], identity[1]), (identity[1], identity[2])], 4)
    synthetic_fixture(5, identity, [], 5)
    # The pair bundle is feasible in isolation but prevents completing the
    # remaining source/destination assignment at the only displaced tracks.
    cross = [(0, 1), (1, 2), (2, 0)]
    synthetic_fixture(5, identity + cross, [(identity[0], cross[1]), (identity[1], cross[2])], 5)
    outcome = Counter()
    for case in range(144):
        n = 4 + case % 3
        rng = Random(f"W230|chart-cover|{case}")
        one = [(i, 0, j, 1) for i in range(n) for j in range(n) if rng.random() < 0.53]
        two = [(a, b) for a, b in combinations(one, 2)
               if a[0] != b[0] and a[2] != b[2] and rng.random() < .18]
        optimum = exhaustive_tiny(n, one, two)
        synthetic_fixture(n, [(i, j) for i, _, j, _ in one],
                          [[(i, j) for i, _, j, _ in group] for group in two], optimum)
        outcome["infeasible" if optimum is None else "feasible"] += 1
    return outcome


def conflicts(rows, edges):
    arrows = [tuple(dict(zip(rows[i, s][0], rows[j, t][0])).items()) for i, s, j, t in edges]
    tables = [(dict(mapping), {b: a for a, b in mapping}) for mapping in arrows]
    counts = Counter()
    examples = {}
    for a, b in combinations(range(len(edges)), 2):
        if edges[a][0] == edges[b][0] or edges[a][2] == edges[b][2]:
            continue
        f, inv = tables[b]
        forward = next(((x, y, f[x]) for x, y in arrows[a] if x in f and f[x] != y), None)
        inverse = next(((x, y, inv[y]) for x, y in arrows[a] if y in inv and inv[y] != x), None)
        key = ("both" if forward and inverse else "forward_only" if forward else
               "inverse_only" if inverse else "compatible")
        counts[key] += 1
        if key not in examples:
            examples[key] = {"edges": [edges[a], edges[b]], "forward": forward, "inverse": inverse}
    return counts, examples


def independent_conflicts(rows, edges):
    results = Counter()
    projected = [(rows[i, s], rows[j, t]) for i, s, j, t in edges]
    for a, b in combinations(range(len(edges)), 2):
        if edges[a][0] == edges[b][0] or edges[a][2] == edges[b][2]:
            continue
        (source, _), (target, _) = projected[a]
        (_, left), (_, right) = projected[b]
        forward = inverse = False
        for first, second in zip(source, target):
            in_source = left.get(first, 0)
            in_dest = right.get(second, 0)
            forward |= bool(in_source & ~in_dest)
            inverse |= bool(in_dest & ~in_source)
        names = {
            (True, True): "both", (True, False): "forward_only",
            (False, True): "inverse_only", (False, False): "compatible",
        }
        name = names[forward, inverse]
        results[name] += 1
    return results


def main():
    began = perf_counter()
    qualified = qualify()
    old = json.loads((OUTPUT / "origin_map.json").read_text())
    bodies = physical_bodies()
    widths = {}
    for width in (20, 25):
        rows, edges, adjacency, size = graph(bodies, width)
        assert old["eye"][str(width)]["compatible_pairs"] == size
        assert old["eye"][str(width)]["maximum"][0] <= 2
        pairs = []
        for i, edge in enumerate(edges):
            neighbors = adjacency[i] >> (i + 1)
            while neighbors:
                bit = neighbors & -neighbors
                pairs.append((edge, edges[i + bit.bit_length()]))
                neighbors ^= bit
        covered, nstates = cover(len(ORDER), [*((edge,) for edge in edges), *pairs])
        audited, packed_states = packing_oracle(len(ORDER), edges, pairs)
        deficiency, src, dest = hall(len(ORDER), edges)
        if covered is None:
            assert audited is None and deficiency > 0
            best, witness, strict = None, [], False
        else:
            (best, neg_moved), witness = covered
            assert best == audited and deficiency == 0
            total = [edge for bundle in witness for edge in bundle]
            assert len({i for i, _, _, _ in total}) == len({j for _, _, j, _ in total}) == len(ORDER)
            distinct = len({rows[i, s][0] for i, s, _, _ in total})
            moved = sum(i != j for i, _, j, _ in total)
            assert moved == -neg_moved
            for bundle in witness:
                verify_given(rows, bundle)
            strict = distinct >= 7 and moved >= 3
        widths[width] = {"best_relaxed_chart_count": best, "strict_witness": strict,
                         "chart_witness": witness, "cover_states": nstates,
                         "pair_packing_fields": ["used_source_mask", "used_destination_mask",
                                                 "residual_perfect_matching"],
                         "pair_packing_states": packed_states,
                         "hall_deficiency": deficiency, "hall_source_mask": src, "hall_dest_mask": dest}
        if width == 25:
            breakdown, examples = conflicts(rows, edges)
            assert breakdown["compatible"] == size
            assert breakdown == independent_conflicts(rows, edges)
            widths[width].update({"disjoint_pair_conflicts": breakdown, "conflict_examples": examples})
    write_receipt("chart_groups.json", {
        "qualification_menus": qualified, "explicit_fixtures": 5, "conflict_masks_replayed": True,
        "eye": widths, "elapsed_seconds": perf_counter() - began,
    })


if __name__ == "__main__":
    main()
