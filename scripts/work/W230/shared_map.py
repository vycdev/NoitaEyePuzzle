"""Screen track registration modulo one shared bijection of glyph ranks."""

from collections import Counter, defaultdict
from itertools import combinations
from random import Random
from time import perf_counter

from literal import capacity
from screen import (
    DRAWS, LENGTHS, OPENING, ORDER, atlas_lags, atlas_rows, draw_body, eye_bodies, no_doubles,
    permute, splice, synthetic_row, upper_tail, write_receipt,
)

TRACKS = len(ORDER)
WIDTHS = range(16, 26)
STARTS = range(OPENING, min(LENGTHS) - 25 + 1)


def pattern(row):
    seen = {}
    return tuple(seen.setdefault(rank, col) for col, rank in enumerate(row))


def row_graphs(bodies, width):
    nodes = defaultdict(list)
    for s in STARTS:
        for i, body in enumerate(bodies):
            nodes[pattern(body[s:s + width])].append((s, i))
    for_pair = defaultdict(list)
    for cohort in nodes.values():
        for (s, i), (t, j) in combinations(cohort, 2):
            if s != t:
                for_pair[s, t].append((i, j))
    return for_pair


def solve(bodies, s, t, width, edges):
    choices = [[] for _ in ORDER]
    for i, j in edges:
        left, right = bodies[i][s:s + width], bodies[j][t:t + width]
        choices[i].append((j, tuple(dict(zip(left, right)).items())))
    sources = sorted((i for i in range(TRACKS) if choices[i]), key=lambda i: (len(choices[i]), i))
    forward, inverse = {}, {}
    path = []
    best = (0, 0)
    witness = []

    def search(depth, occupied, moved):
        nonlocal best, witness
        score = len(path), moved
        if score > best:
            best, witness = score, sorted(path)
        remaining = len(sources) - depth
        if (score[0] + remaining, moved + remaining) <= best:
            return
        i = sources[depth]
        for j, arrows in choices[i]:
            if occupied & (1 << j):
                continue
            if any(forward.get(a, b) != b or inverse.get(b, a) != a for a, b in arrows):
                continue
            added = [(a, b) for a, b in arrows if a not in forward]
            for a, b in added:
                forward[a], inverse[b] = b, a
            path.append((i, j))
            search(depth + 1, occupied | (1 << j), moved + (i != j))
            path.pop()
            for a, b in added:
                del forward[a], inverse[b]
        search(depth + 1, occupied, moved)

    search(0, 0, 0)
    return (*best, witness)


def width_report(bodies, width, lags):
    graphs = row_graphs(bodies, width)
    dist = {arm: Counter() for arm in ("atlas", "absent")}
    records = {arm: [] for arm in dist}
    for s, t in combinations(STARTS, 2):
        edges = graphs.get((s, t), ())
        local = capacity(edges)
        global_count, moved, mapping = solve(bodies, s, t, width, edges)
        arm = "atlas" if t - s in lags else "absent"
        distinct = len({body[s:s + width] for body in bodies})
        strict = global_count == 9 and moved >= 3 and distinct >= 7
        dist[arm][local, global_count, moved, strict] += 1
        if width == 25 and local:
            records[arm].append([s, t, local, global_count, moved, strict, mapping])
    return (
        {arm: [[*state, count] for state, count in sorted(hist.items())] for arm, hist in dist.items()},
        records,
    )


def seed_case(case):
    rng = Random(f"W230|shared-map|{case}")
    gap = (25, 40)[case % 2]
    start = rng.randrange(OPENING, min(LENGTHS) - 25 - gap + 1)
    stop = start + gap
    track_map = rng.sample(range(TRACKS), TRACKS)
    while sum(i != j for i, j in enumerate(track_map)) < 3:
        track_map = rng.sample(range(TRACKS), TRACKS)
    for attempt in range(1, 10_001):
        bg = tuple(synthetic_row(rng, length) for length in LENGTHS)
        rows = tuple(synthetic_row(rng, 25) for _ in ORDER)
        common = rng.sample(range(83), 83)
        in_row = [rng.sample(range(83), 83) for _ in ORDER]
        common_rows = tuple(tuple(common[glyph] for glyph in row) for row in rows)
        unique_rows = tuple(tuple(local[glyph] for glyph in row) for row, local in zip(rows, in_row))
        shared = splice(bg, rows, permute(common_rows, track_map), start, stop)
        independent = splice(bg, rows, permute(unique_rows, track_map), start, stop)
        if all(map(no_doubles, shared)) and all(map(no_doubles, independent)):
            return (start, stop), track_map, common, attempt, (shared, independent)
    raise RuntimeError("Shared-label control reached its cap")


def qualify():
    cases = []
    for case in range(24):
        (s, t), planted, chart, attempt, packets = seed_case(case)
        results = []
        for index, bodies in enumerate(packets):
            edges = row_graphs(bodies, 25)[s, t]
            local = capacity(edges)
            compatible, moved, witness = solve(bodies, s, t, 25, edges)
            assert local == 9
            if index == 0:
                assert compatible == 9 and moved >= 3
                assert witness == list(enumerate(planted))
                assert all(chart[a] == b for i, j in witness
                           for a, b in zip(bodies[i][s:s + 25], bodies[j][t:t + 25]))
            else:
                assert compatible < 8
            results.append([local, compatible, moved, witness])
        cases.append({"starts": [s, t], "track_map": planted, "attempts": attempt, "results": results})
    return cases


def retained_cells(catalogue):
    keep = {name: set(range(OPENING)) for name in ORDER}
    for _, first, s, u, second, t, v, _ in catalogue:
        keep[first].update(range(s, u))
        keep[second].update(range(t, v))
    return tuple(keep[name] for name in ORDER)


def masked_shuffle(bodies, keep, case):
    rng = Random(f"W230|atlas-masked|{case}")
    drawings, attempts = [], []
    for body, mask in zip(bodies, keep):
        free = [position for position in range(len(body)) if position not in mask]
        new, try_count = draw_body(body, free, [body[pos] for pos in free], rng)
        assert all(new[pos] == body[pos] for pos in mask)
        assert Counter(new) == Counter(body) and no_doubles(new)
        drawings.append(tuple(new))
        attempts.append(try_count)
    return tuple(drawings), attempts


def max_on_atlas(bodies, lags):
    graphs = row_graphs(bodies, 25)
    best = 0
    for (s, t), edges in graphs.items():
        if t - s not in lags or len(edges) <= best:
            continue
        matched, _, _ = solve(bodies, s, t, 25, edges)
        best = max(best, matched)
    return best


def main():
    began = perf_counter()
    controls = qualify()
    catalogue = atlas_rows()
    lags = set(atlas_lags(catalogue))
    bodies = eye_bodies()
    eye = {}
    width_25 = {}
    for width in WIDTHS:
        eye[width], records = width_report(bodies, width, lags)
        if width == 25:
            width_25 = records
    observed = max_on_atlas(bodies, lags)
    keep = retained_cells(catalogue)
    null = []
    for case in range(DRAWS):
        shuffled, attempts = masked_shuffle(bodies, keep, case)
        null.append([max_on_atlas(shuffled, lags), attempts])
    tail = upper_tail(observed, [score for score, _ in null])
    write_receipt("shared_map.json", {
        "widths": list(WIDTHS), "start_range_inclusive": [STARTS.start, STARTS.stop - 1],
        "qualification": controls, "eye": eye, "width_25_nonempty_pair_records": width_25,
        "atlas_retained_per_track": list(map(len, keep)),
        "mask_null": null, "observed_max_atlas": observed, "tail": tail,
        "exploratory_bar_met": any(row[5] for row in width_25["atlas"]) and tail["p"] <= .05,
        "elapsed_seconds": perf_counter() - began,
    })


if __name__ == "__main__":
    main()
