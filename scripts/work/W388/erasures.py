"""Exact early cross-branch glyph-shape distances and two-erasure certificates."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
from math import inf
from random import Random
from time import perf_counter

from cycles import direct_pair_replay, local_domains, residue_domains, same_shape
from drift import rank_options, window_catalog
from replay import load_physical, pattern, reconstitute
from run import revalue
from screen import ARMS, GLYPHS, MAXIM, PANEL_NAMES, RANK, RESULTS, WIDTHS
from screen import branch_labels, freeze_digest, load_csv, placements


SEED = 2026120538810
DOSE = 2


def matching_distance(left, right):
    counts = Counter(zip(left, right))
    rows, columns = sorted(set(left)), sorted(set(right))
    if len(rows) > len(columns):
        return matching_distance(right, left)

    # Rectangular assignment. Zero-weight edges let every partial matching extend.
    cost = [[-counts[a, b] for b in columns] for a in rows]
    n, m = len(rows), len(columns)
    u, v = [0] * (n + 1), [0] * (m + 1)
    assigned, predecessor = [0] * (m + 1), [0] * (m + 1)
    for i in range(1, n + 1):
        assigned[0] = i
        j = 0
        reduced = [inf] * (m + 1)
        in_tree = [False] * (m + 1)
        while assigned[j] != 0:
            in_tree[j] = True
            active = assigned[j]
            delta, entering = inf, 0
            for k in range(1, m + 1):
                if in_tree[k]:
                    continue
                edge = cost[active-1][k-1] - u[active] - v[k]
                if edge < reduced[k]:
                    reduced[k] = edge
                    predecessor[k] = j
                if reduced[k] < delta:
                    delta, entering = reduced[k], k
            for k in range(m + 1):
                if in_tree[k]:
                    u[assigned[k]] += delta
                    v[k] -= delta
                else:
                    reduced[k] -= delta
            j = entering
        while j:
            parent = predecessor[j]
            assigned[j] = assigned[parent]
            j = parent

    witness = [(i-1, j-1) for j, i in enumerate(assigned[1:], 1) if i]
    optimum = sum(cost[i][j] for i, j in witness)
    # Check the primal and dual independently of the augmenting path history.
    assert sorted(i for i, _ in witness) == list(range(n))
    assert len({j for _, j in witness}) == n
    assert all(vj <= 0 for vj in v[1:])
    assert all(cost[i][j] >= u[i+1] + v[j+1] for i in range(n) for j in range(m))
    assert optimum == sum(u[1:]) + sum(v[1:])
    return len(left) + optimum


def conflicts(left, right):
    return tuple((1 << i) | (1 << j) for i, j in combinations(range(len(left)), 2)
                 if (left[i] == left[j]) != (right[i] == right[j]))


def branch_masks(edges, width):
    masks = set()

    def visit(used, mask):
        missing = next((edge for edge in edges if not edge & mask), 0)
        if not missing:
            live = [1 << i for i in range(width) if not mask & (1 << i)]
            for extra in range(DOSE - used + 1):
                for fillers in combinations(live, extra):
                    masks.add(mask | sum(fillers))
            return
        if used < DOSE:
            first = missing & -missing
            visit(used + 1, mask | first)
            visit(used + 1, mask | (missing ^ first))

    visit(0, 0)
    return masks


def subset_masks(left, right, masks):
    # Independent reference enumerates permitted deletion masks against every conflict.
    edge_bits = []
    for i, (a, b) in enumerate(zip(left, right)):
        for j, (c, d) in enumerate(zip(left[:i], right[:i])):
            if (a == c) != (b == d):
                edge_bits.append((1 << i) + (1 << j))
    return {mask for mask in masks if all(mask & edge for edge in edge_bits)}


def permitted_masks(width):
    return [sum(1 << i for i in pair) for n in range(DOSE + 1)
            for pair in combinations(range(width), n)]


def cardinality(mask):
    return bin(mask).count("1")


def kept_rows(panel, width, start, mask, side):
    rank = tuple((panel[t+1].glyph, letter, t, side) for t, letter in enumerate(RANK, width))
    maxim = tuple((panel[start+i+1].glyph, letter, start+i, side) for i, letter in enumerate(MAXIM)
                  if not mask & (1 << i))
    return rank + maxim


def validate_toys(rng):
    for k in range(256):
        n = rng.randrange(3, 10)
        left = tuple(rng.choices(range(5), k=n))
        if k % 2:
            mapping = rng.sample(range(7), k=5)
            right = [mapping[g] for g in left]
            for i in rng.sample(range(n), k=k % 3):
                right[i] = rng.randrange(7)
        else:
            right = rng.choices(range(7), k=n)
        right = tuple(right)
        exact = next(
            d for d in range(n + 1)
            if any(pattern(tuple(left[i] for i in kept)) == pattern(tuple(right[i] for i in kept))
                   for kept in combinations(range(n), n-d))
        )
        assert matching_distance(left, right) == exact
        assert branch_masks(conflicts(left, right), n) == subset_masks(left, right, permitted_masks(n))


def controlled(panels, coordinates, shapes):
    rng = Random(SEED)
    validate_toys(rng)
    spare_counts = Counter(MAXIM)
    change_letters = [c for c, _ in spare_counts.most_common(2)]
    masks = permitted_masks(len(MAXIM))
    controls = []
    for k in range(48):
        dose, arm = k % 3, ARMS[(k // 3) % 2]
        a, b = k % len(panels), (k + 4) % len(panels)
        alphabet = sorted(set(RANK + MAXIM))
        chart = dict(zip(alphabet, rng.sample(GLYPHS, len(alphabet))))
        spares = [g for g in GLYPHS if g not in chart.values()]
        required = 0
        packets, ranges = [], []
        for side, panel_index in enumerate((a, b)):
            width = WIDTHS[(k + side) % len(WIDTHS)]
            panel = panels[panel_index]
            row = next(item for item in placements((panel,)) if item.arm == arm and item.rank_start == width)
            start = row.maxim_start
            glyphs = [panel[0].glyph, 66, 5] + rng.choices(GLYPHS, k=len(panel)-3)
            for at, text in ((width, RANK), (start, MAXIM)):
                for t, letter in enumerate(text, at):
                    glyphs[t+1] = chart[letter]
            if side:
                for spare, name in zip(spares, change_letters[:dose]):
                    i = MAXIM.rindex(name)
                    glyphs[start+i+1] = spare
                    required |= 1 << i
            packet = tuple(revalue(cell, g) for cell, g in zip(panel, glyphs))
            packets.append(reconstitute(packet, coordinates[panel_index], shapes[panel_index]))
            ranges.append((width, start))
        observations = [tuple(cell.glyph for cell in p[start+1:start+1+len(MAXIM)])
                        for p, (_, start) in zip(packets, ranges)]
        minimum = matching_distance(*observations)
        assert minimum == dose
        deletion_masks = branch_masks(conflicts(*observations), len(MAXIM))
        expected = {mask for mask in masks if mask & required == required}
        assert deletion_masks == subset_masks(*observations, masks) == expected
        rows = tuple(row for side, (panel, (width, start)) in enumerate(zip(packets, ranges))
                     for row in kept_rows(panel, width, start, required, side))
        domains = residue_domains(rows, len(GLYPHS), True)
        assert domains == direct_pair_replay(rows, len(GLYPHS))
        assert all((1, 0) in state for state in domains.values())
        assert all(chart[letter] == glyph for glyph, letter, _, _ in rows)
        controls.append({"dose": dose, "arm": arm, "widths_and_starts": ranges,
                         "exact_mask_count_through_two": len(deletion_masks)})
    return controls


def early_census(panels, physical, coordinates):
    masks = permitted_masks(len(MAXIM))
    _, branches = branch_labels(panels)
    assert branches == branch_labels(physical)[1]
    windows = window_catalog(panels)
    values = {(i, t): tuple(cell.glyph for cell in panels[i][t+1:t+1+len(MAXIM)]) for i, t in windows}
    assert all(part == tuple(row.glyph for row in physical[i][start+1:start+1+len(part)])
               for (i, start), part in values.items())
    registered = {
        arm: {(row.panel, row.maxim_start) for row in placements(panels) if row.arm == arm}
        for arm in ARMS
    }
    hist, stage, receipts = defaultdict(Counter), Counter(), []
    minima = {}
    proof_cache = {}
    for (i, a), (j, b) in combinations(windows, 2):
        if branches[i] == branches[j]:
            continue
        left, right = values[(i, a)], values[(j, b)]
        distance = matching_distance(left, right)
        eligible = {"early"} | {
            arm for arm in ARMS if {(i, a), (j, b)} <= registered[arm]
        }
        for menu in eligible:
            hist[menu][distance] += 1
            if menu not in minima or distance < minima[menu][0]:
                minima[menu] = (distance, (i, a), (j, b))
        direct = branch_masks(conflicts(left, right), len(MAXIM))
        assert direct == subset_masks(left, right, masks)
        assert ((distance <= DOSE) == bool(direct))
        if not direct:
            continue
        assert min(map(cardinality, direct)) == distance
        for mask in sorted(direct):
            kept = tuple(k for k in range(len(MAXIM)) if not mask & (1 << k))
            assert same_shape(tuple(left[k] for k in kept), tuple(right[k] for k in kept))
            stage["maxim_window_masks"] += 1
            for x, rank_a in rank_options(panels[i], a).items():
                for y, rank_b in rank_options(panels[j], b).items():
                    if not same_shape(rank_a, rank_b):
                        continue
                    stage["rank_shape"] += 1
                    groups = [(i, x, a, mask), (j, y, b, mask)]
                    locals_ = []
                    for key in groups:
                        if key not in proof_cache:
                            panel, width, start, skip = key
                            rows = kept_rows(physical[panel], width, start, skip, 0)
                            proof_cache[key] = all(local_domains(rows, len(GLYPHS)).values())
                        locals_.append(proof_cache[key])
                    report = {"left": [PANEL_NAMES[i], x, a], "right": [PANEL_NAMES[j], y, b],
                              "erased_maxim_offsets": [k for k in range(len(MAXIM)) if mask & (1 << k)],
                              "local_domains": locals_}
                    receipts.append(report)
                    if not all(locals_):
                        continue
                    stage["both_local"] += 1
                    rows = kept_rows(physical[i], x, a, mask, 0) + kept_rows(physical[j], y, b, mask, 1)
                    domains = residue_domains(rows, len(GLYPHS), True)
                    assert domains == direct_pair_replay(rows, len(GLYPHS))
                    report["empty_components"] = [glyphs for glyphs, states in domains.items() if not states]
                    free = all(domains.values())
                    shared = all(any(q == 0 for _, q in states) for states in domains.values())
                    stage["free_phase"] += free
                    stage["common_reset"] += shared
    witnesses = {}
    for label, (distance, (i, a), (j, b)) in minima.items():
        left, right = values[(i, a)], values[(j, b)]
        edges = conflicts(left, right)

        def find_cover(mask, residual):
            uncovered = next((edge for edge in edges if not edge & mask), 0)
            if not uncovered:
                return mask
            if not residual:
                return None
            first = uncovered & -uncovered
            attempt = find_cover(mask | first, residual - 1)
            if attempt is not None:
                return attempt
            return find_cover(mask | (uncovered ^ first), residual - 1)

        assert find_cover(0, distance - 1) is None
        mask = find_cover(0, distance)
        assert mask is not None and cardinality(mask) == distance
        keep = tuple(k for k in range(len(MAXIM)) if not mask & (1 << k))
        assert same_shape(tuple(left[k] for k in keep), tuple(right[k] for k in keep))
        witnesses[label] = {
            "minimum": distance, "left": (PANEL_NAMES[i], a), "right": (PANEL_NAMES[j], b),
            "erased_columns": [
                {"maxim_offset": k, "left_body": a+k, "right_body": b+k,
                 "left_glyph": left[k], "right_glyph": right[k],
                 "left_eyes": coordinates[i][a+k+1], "right_eyes": coordinates[j][b+k+1]}
                for k in range(len(MAXIM)) if mask & (1 << k)
            ],
        }
    return hist, stage, receipts, witnesses


def main():
    before = perf_counter()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True, help="UTC from date -u")
    args = parser.parse_args()
    indexed = load_csv()
    physical, coordinates, shapes = load_physical()
    assert indexed == physical
    controls = controlled(physical, coordinates, shapes)
    hist, counts, candidates, witnesses = early_census(indexed, physical, coordinates)
    receipt = {"started_utc": args.started_utc, "seconds": perf_counter() - before,
               "freeze_sha256": freeze_digest("erasures_freeze.md"), "control_seed": SEED,
               "controls": controls, "tiny_exhaustive": 256, "shape_distances": hist,
               "masked_pairs": counts, "rank_shape_candidates": candidates, "minimum_witnesses": witnesses}
    (RESULTS / "erasures.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print("seconds", receipt["seconds"], "controls", len(controls))
    for label, h in hist.items():
        print(label, "pairs", sum(h.values()), "distance", sorted(h.items()))
    print("masked pairs", dict(counts))


if __name__ == "__main__":
    main()
