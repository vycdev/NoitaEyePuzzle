"""Verify the panel-phase result directly from aligned pupils and cut neighborhoods."""

import random
from bisect import bisect_left
from collections import defaultdict
from fractions import Fraction
from itertools import combinations, product
from time import perf_counter

import replay
import screen


def collect_edges(catalogue, body):
    seen_by_edge = defaultdict(dict)
    window_edge_lists = {}
    rank = {key: i for i, key in enumerate(body)}
    for pid, (legs, _) in catalogue.items():
        legs = sorted(legs, key=lambda leg: rank[leg[0]])
        (a, lo, hi), (b, start, end) = legs
        x_word, y_word = body[a][lo:hi], body[b][start:end]
        x_seen, y_seen = set(), set()
        window_edge_lists[pid] = []
        for i, (x, y) in enumerate(zip(x_word, y_word)):
            edge = (a, lo + i, b, start + i)
            x_repeat, y_repeat = x in x_seen, y in y_seen
            assert x_repeat == y_repeat
            seen_by_edge[edge][pid] = x_repeat
            x_seen.add(x)
            y_seen.add(y)
            window_edge_lists[pid].append(edge)
    repeated = {edge for edge, marks in seen_by_edge.items() if all(marks.values())}
    first = {edge for edge, marks in seen_by_edge.items() if not any(marks.values())}
    disputed = seen_by_edge.keys() - (repeated | first)
    retained = {}
    for i, j in combinations(body, 2):
        pair = sorted((x, y, (a, x, b, y) in repeated)
                      for (a, x, b, y) in repeated | first if (a, b) == (i, j))
        if pair:
            retained[i, j] = pair
    details = [[list(edge), [[pid, status] for pid, status in seen_by_edge[edge].items()]]
               for edge in sorted(disputed)]
    return retained, details, repeated, window_edge_lists


def exposure_sweep(strata, starts):
    grid = []
    for phase in range(26):
        cuts = range(phase - 53, phase + 182, 26)
        grid.append([{index for cut in cuts for index in range(cut - r, cut + r + 1)}
                     for r in range(1, 9)])
    reference = {}
    checks = 0
    for (a, b), edges in strata.items():
        vectors = []
        for phase, masks in enumerate(grid):
            row = []
            for r, near in enumerate(masks, start=1):
                if phase == 0:
                    for x, y, _ in edges:
                        for panel, pos in [(a, x), (b, y)]:
                            native = {i for cut in starts[panel] for i in range(cut - r, cut + r + 1)}
                            assert (pos in near) == (pos in native)
                            checks += 1
                row.append({i for i, (x, y, _) in enumerate(edges) if x in near and y in near})
            vectors.append(row)
        reference[a, b] = vectors
    return reference, checks, grid[0]


def build_scores(strata, marked, reference, groups, scale):
    components_ = []
    for group in groups:
        pairs = [pair for pair in reference if pair[0] in group]
        assert all(pair[1] in group for pair in pairs)
        results = []
        for phase in range(26):
            scores = []
            for i in range(8):
                combined = Fraction(0)
                for pair in pairs:
                    exposed = reference[pair][phase][i]
                    expected = Fraction(len(exposed) * len(marked[pair]), len(strata[pair]))
                    actual = len(exposed & marked[pair])
                    combined += actual - expected
                scaled = combined * scale
                assert scaled.denominator == 1
                scores.append(int(scaled))
            results.append(scores)
        components_.append(results)
    return components_


def assemble(partials, coupled):
    scores = []
    phases = [(i, i) for i in range(26)] if coupled else list(product(range(26), repeat=2))
    for a, b in phases:
        scores.append([x + y for x, y in zip(partials[0][a], partials[1][b])])
    return scores


def rank_direct(scores):
    radii = list(zip(*scores))
    ranks = [[sum(item >= x for item in values) for x, values in zip(row, radii)]
             for row in scores]
    minimums = [min(row) for row in ranks]
    corrected = [sum(k <= x for k in minimums) for x in minimums]
    return ranks, corrected


def rank_by_sort(scores):
    radii = [sorted(values) for values in zip(*scores)]
    ranks = [[len(scores) - bisect_left(values, value) for value, values in zip(row, radii)]
             for row in scores]
    adjustment = sorted(-min(row) for row in ranks)
    corrected = [len(scores) - bisect_left(adjustment, -min(row)) for row in ranks]
    return ranks, corrected


def verify_support(repeated, windows, near, catalogue, receipt):
    cells_by_window = {pid: replay.occupied(legs) for pid, (legs, _) in catalogue.items()}
    for summary, neighborhood in zip(receipt, near):
        hits = {}
        for pid, edges in windows.items():
            hits[pid] = [i for i, edge in enumerate(edges)
                         if edge in repeated and edge[1] in neighborhood and edge[3] in neighborhood]
        assert hits == summary["local_hits"]
        useful = [pid for pid, positions in hits.items() if positions]
        for size in range(len(useful), -1, -1):
            candidates = [list(group) for group in combinations(useful, size)
                          if all(not (cells_by_window[a] & cells_by_window[b])
                                 for a, b in combinations(group, 2))]
            if candidates:
                assert size == summary["max_disjoint"]
                assert min(candidates) == summary["first_disjoint_witness"]
                break


def verify_controls(result, catalogue, reference, groups, raw, scale):
    counts = []
    membership = {panel: j for j, group in enumerate(groups) for panel in group}
    for arm in result["arms"]:
        calls = 0
        for packet in arm["packets"]:
            rng = random.Random(packet["seed"])
            assert packet["phase"] == [rng.randrange(26) for _ in groups]
            marked = {(a, b): set(indices) for a, b, indices in packet["marks"]}
            assert {pair: len(chosen) for pair, chosen in marked.items()} == {
                pair: len(chosen) for pair, chosen in raw.items()
            }
            for pair, chosen in marked.items():
                domain = set(range(len(catalogue[pair])))
                if arm["positive"]:
                    phase = packet["phase"][membership[pair[0]]]
                    exposed = reference[pair][phase][1]
                    take = min(len(chosen), len(exposed))
                    near = rng.sample(sorted(exposed), take)
                    far = rng.sample(sorted(domain - exposed), len(chosen) - take)
                    assert chosen == set(near + far)
                else:
                    assert chosen == set(rng.sample(sorted(domain), len(chosen)))
            partials = build_scores(catalogue, marked, reference, groups, scale)
            scores = assemble(partials, coupled=False)
            ranks, corrected = rank_by_sort(scores)
            phase_index = 26 * packet["phase"][0] + packet["phase"][1]
            assert ranks[phase_index] == packet["tails"]
            assert corrected[phase_index] == packet["corrected"]
            assert packet["calls"] == (100 * corrected[phase_index] <= 676)
            calls += packet["calls"]
        assert calls == arm["calls"]
        counts.append(calls)
    assert result["qualified"] == (counts[0] >= 12 and counts[1] <= 1)
    return counts


def run():
    started = perf_counter()
    geometry = screen.load("geometry.json")
    receipt = screen.load("phase.json")
    body, starts = replay.rebuild_panels(geometry["geometry"])
    atlas = replay.printed_atlas()
    strata, disputed, repeated, windows = collect_edges(atlas, body)
    assert disputed == receipt["ambiguous_edges"]
    strata_list = [[*pair, [list(record) for record in entries]] for pair, entries in strata.items()]
    assert strata_list == receipt["strata"]
    assert sum(map(len, strata.values())) == receipt["retained_edge_count"]
    assert sum(map(len, windows.values())) == receipt["raw_edge_count"]
    assert receipt["unique_edge_count"] == receipt["retained_edge_count"] + len(disputed)
    reference, exposure_checks, near_natively = exposure_sweep(strata, starts)
    assert exposure_checks == receipt["finite_exposure_checks"]
    marked = {pair: {i for i, (_, _, repeat) in enumerate(rows) if repeat}
              for pair, rows in strata.items()}
    groups = receipt["groups"]
    closure = {panel: {panel} for pair in strata for panel in pair}
    for a, b in strata:
        joint = closure[a] | closure[b]
        for panel in joint:
            closure[panel] = joint
    assert {frozenset(group) for group in groups} == {
        frozenset(group) for group in closure.values()
    }
    for info in receipt["native"]:
        pair = tuple(info["pair"])
        assert info["edges"] == len(strata[pair]) and info["repeat_edges"] == len(marked[pair])
        assert info["exposed"] == list(map(len, reference[pair][0]))
        assert info["hits"] == [len(marked[pair] & columns) for columns in reference[pair][0]]
    partials = build_scores(strata, marked, reference, groups, receipt["scale"])
    assert partials == receipt["component_scores"]
    for shared, name in [(True, "global_reference"), (False, "component_reference")]:
        scores = assemble(partials, coupled=shared)
        ranks, corrected = rank_direct(scores)
        assert scores == receipt[name]["phase_scores"]
        assert ranks == receipt[name]["phase_tails"]
        assert corrected == receipt[name]["phase_corrected"]
        assert min(corrected) == receipt[name]["min_attainable_tail"]
        assert sum(100 * k <= len(scores) for k in corrected) == receipt[name]["exact_null_calls"]
    verify_support(repeated, windows, near_natively, atlas, receipt["support"])
    control_counts = verify_controls(receipt["controls"], strata, reference, groups, marked,
                                     receipt["scale"])
    screen.dump("phase_replay.json", dict(
        finite_geometry_checks=exposure_checks,
        edge_disagreements=len(disputed), retained_edges=sum(map(len, strata.values())),
        score_comparisons=8 * (676 ** 2 + 26 ** 2),
        correction_comparisons=676 ** 2 + 26 ** 2,
        controlled_packets=32, control_calls=control_counts,
    ), started)


if __name__ == "__main__":
    run()
