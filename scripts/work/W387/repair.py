"""Lower bounds on missed registered equalities from disjoint contradictions."""

import json
import sys
from collections import Counter
from collections import defaultdict
from functools import lru_cache
from itertools import permutations
from random import Random
from time import perf_counter

import clocks
import copies
import palettes
import replay
import trial


SEED = 20261205391
CAP = 900


def singleton_conflict(edge, table):
    x, y, a, b = edge
    perm = table[a][b]
    if x == y:
        return all(i != r for i, r in enumerate(perm))
    return all(i == r for i, r in enumerate(perm))


def pack_conflicts(edges, table, order, size):
    """Use each index at most once. Failure is monotone under adding edges."""
    packed = [(i,) for i in order if singleton_conflict(edges[i], table)]
    used = {i for (i,) in packed}
    remaining = [i for i in order if i not in used]

    def impossible(indices):
        return not copies.images([edges[i] for i in indices], table, size)[0]

    while remaining and impossible(remaining):
        low, high = 1, len(remaining)
        while low < high:
            mid = (low + high) // 2
            if impossible(remaining[:mid]):
                high = mid
            else:
                low = mid + 1
        core = set(remaining[:low])
        for i in sorted(core):
            cut = core - {i}
            if impossible(sorted(cut)):
                core = cut
        packed.append(tuple(sorted(core)))
        remaining = [i for i in remaining if i not in core]
    return packed


@lru_cache(maxsize=32_768)
def pair_impossible(motif, first, first_back, second, second_back):
    n = len(first)
    u, v, w, z = motif
    actions = {(0, 1): first, (1, 0): first_back, (2, 3): second, (3, 2): second_back}
    table = [[actions.get((a, b), bytes(range(n))) for b in range(4)] for a in range(4)]
    return not copies.images([(u, v, 0, 1), (w, z, 2, 3)], table, n)[0]


def two_edges(edges, table, order, _size):
    packed = [(i,) for i in order if singleton_conflict(edges[i], table)]
    used = {i for (i,) in packed}
    remaining = [i for i in order if i not in used]
    position = {i: k for k, i in enumerate(remaining)}
    by_glyph = defaultdict(set)
    for i in remaining:
        for g in edges[i][:2]:
            by_glyph[g].add(i)
    for i in remaining:
        if i in used:
            continue
        x, y, a, b = edges[i]
        promising = (by_glyph[x] | by_glyph[y]) - used
        for j in sorted(promising, key=position.__getitem__):
            if position[j] <= position[i]:
                continue
            w, z, c, d = edges[j]
            letters = {glyph: k for k, glyph in enumerate(dict.fromkeys((x, y, w, z)))}
            motif = tuple(letters[g] for g in (x, y, w, z))
            if pair_impossible(motif, table[a][b], table[b][a], table[c][d], table[d][c]):
                packed.append(tuple(sorted((i, j))))
                used.update((i, j))
                break
    return packed


def site_mask(core, coords):
    return {(p, i) for index in core for p, i in (coords[index][:2], coords[index][2:])}


def check_packing(packed, ref, table, coords, size):
    observed_edges = set()
    observed_cells = set()
    cell_witnesses = 0
    for core in packed:
        assert core and len(set(core)) == len(core) and observed_edges.isdisjoint(core)
        assert not copies.independent_images([ref[i] for i in core], table, size)[0]
        observed_edges.update(core)
        cells = site_mask(core, coords)
        if observed_cells.isdisjoint(cells):
            observed_cells.update(cells)
            cell_witnesses += 1
    return len(packed), cell_witnesses


def compact_ranges(indices):
    if not indices:
        return ""
    groups = []
    start = end = indices[0]
    for i in indices[1:]:
        if i == end + 1:
            end = i
        else:
            groups.append(str(start) if start == end else f"{start}-{end}")
            start = end = i
    groups.append(str(start) if start == end else f"{start}-{end}")
    return ",".join(groups)


def unpack_ranges(encoded):
    result = []
    for chunk in encoded.split(",") if encoded else ():
        ends = list(map(int, chunk.split("-")))
        result.extend(range(ends[0], ends[-1] + 1))
    return result


def pack_receipt(cores):
    singleton = sorted(i for (i,) in (g for g in cores if len(g) == 1))
    s = compact_ranges(singleton)
    assert unpack_ranges(s) == singleton
    return [s, [list(g) for g in cores if len(g) > 1]]


def calculate(edges, ref, table, oracle, coords, packing, size=83):
    assert edges == ref and table == oracle
    orders = (range(len(edges)), range(len(edges) - 1, -1, -1))
    choices = []
    for order in orders:
        packed = packing(edges, table, order, size)
        pairs, sites = check_packing(packed, ref, oracle, coords, size)
        choices.append([pairs, sites, pack_receipt(packed)])
    return choices


def exact_minimum(edges, table, size):
    return min(sum(table[a][b][chart[x]] != chart[y] for x, y, a, b in edges)
               for chart in permutations(range(size)))


def qualify_tiny(rng, packing):
    counts = Counter()
    for j in range(96):
        size = 3 + j % 4
        phases = 2 + (j // 4) % 4
        charts = [rng.sample(range(size), size) for _ in range(phases)]
        table = [[bytes(y[x.index(r)] for r in range(size)) for y in charts] for x in charts]
        edges = [tuple(rng.randrange(n) for n in (size, size, phases, phases)) for _ in range(2 + j % 11)]
        coords = [(0, i, 1, i) for i in range(len(edges))]
        exact = exact_minimum(edges, table, size)
        proposals = calculate(edges, edges, table, table, coords, packing, size)
        best = max(choice[0] for choice in proposals)
        assert all(0 <= sites <= pairs <= exact for pairs, sites, _ in proposals)
        counts["exact_lower_bound"] += best == exact
        counts["detected_inconsistency"] += best > 0
        if packing is pack_conflicts:
            assert (best == 0) == copies.images(edges, table, size)[0]
    return dict(counts)


def qualify_plants(rng, windows, phase_register, direct, oracle, packing):
    witnesses = []
    settings = trial.menu()[:6]
    for j in range(24):
        name, direction, remap = settings[j % 6]
        reset = ("body", "row")[(j // 6) % 2]
        period = len(trial.TUNES[name])
        beat = (j // 6 + j) % period
        schedule = palettes.remapped_schedule(name, direction, remap, beat)
        table = copies.pair_tables(schedule, direct)
        ref_table = copies.pair_tables(schedule, oracle)
        chart = rng.sample(range(83), 83)
        if j < 12:
            coords = [(0, t, 1, t) for t in range(2, 21)]
        else:
            coords = list(windows.values())[j % 18]
        rows = [[rng.randrange(83) for _ in range(size)] for size in trial.LENGTHS]
        for a, t, b, u in coords:
            rows[b][u] = rows[a][t]
        phases, other_phases = phase_register[reset, period]
        encoded = [[chart[oracle[schedule[p]][1][rank][0]] for p, rank in zip(vector, body)]
                   for vector, body in zip(other_phases, rows)]
        k = j % 5
        for _, _, b, u in coords[len(coords) // 3:len(coords) // 3 + k]:
            encoded[b][u] = (encoded[b][u] + 1) % 83
        assert sum(direct[schedule[phases[a][t]]][-1][chart.index(encoded[a][t])][0]
                   != direct[schedule[phases[b][u]]][-1][chart.index(encoded[b][u])][0]
                   for a, t, b, u in coords) == k
        scal = copies.labelled_edges(coords, encoded, phases, copies.origins_for(), period)
        ref = copies.labelled_edges(coords, encoded, other_phases, copies.origins_for(), period)
        cert = calculate(scal, ref, table, ref_table, coords, packing)
        got = max(choice[0] for choice in cert)
        assert got <= k
        if j < 12:
            assert got == k
        witnesses.append([j, k, got])
    return witnesses


def write_compact(path, result):
    data = json.dumps(result, ensure_ascii=False, separators=(",", ":")).encode() + b"\n"
    assert len(data) < 1024**2
    path.write_bytes(data)


def main():
    start = perf_counter()
    args = sys.argv[1:]
    assert args in ([], ["--two-edge"])
    packing, cap = (two_edges, 300) if args else (pack_conflicts, CAP)
    rng = Random(SEED)
    tiny = qualify_tiny(rng, packing)
    oracle = replay.cycle_tables()
    direct, _ = trial.walk_tables(oracle)
    windows = copies.windows()
    bodies, _, _, physical, pins = trial.read_eye()
    ref_bodies = [raw[3][1:] for raw in physical]
    tags = clocks.csv_body_rows()
    phase_register = {(reset, size): copies.phase_rows(reset, size, tags, physical)
                      for reset in ("body", "row") for size in (4, 5)}
    plants = qualify_plants(rng, windows, phase_register, direct, oracle, packing)
    groups = dict(windows, EARLY=copies.union(list(windows.values())[:5]),
                  LATE=copies.union(list(windows.values())[5:]), ALL=copies.union(windows.values()))
    base = {"method": packing.__name__, "seed": SEED, "sha256": pins, "tiny": tiny, "planted": plants}
    shared = []
    loose = []
    for setting in clocks.settings():
        reset, name, direction, beat = setting
        schedule = palettes.remapped_schedule(name, direction, trial.IDENTITY, beat)
        period = len(schedule)
        phase, other_phase = phase_register[reset, period]
        table = copies.pair_tables(schedule, direct)
        ref_table = copies.pair_tables(schedule, oracle)

        def verify(coords, origins):
            assert perf_counter() - start < cap, "capped before all bounds completed"
            edges = copies.labelled_edges(coords, bodies, phase, origins, period)
            ref = copies.labelled_edges(coords, ref_bodies, other_phase, origins, period)
            return calculate(edges, ref, table, ref_table, coords, packing)

        shared.append([setting, {key: verify(coords, copies.origins_for()) for key, coords in groups.items()}])
        if beat == 0:
            results = {}
            for key, coords in windows.items():
                left, _, right, _ = coords[0]
                results[key] = [verify(coords, copies.origins_for(a, b, left, right))
                                for a in range(period) for b in range(period)]
            loose.append([setting, results])

    write_compact(clocks.OUT / "repair_shared.json", dict(base, data=shared, wall_seconds=perf_counter() - start))
    write_compact(clocks.OUT / "repair_loose.json", dict(base, data=loose, wall_seconds=perf_counter() - start))


if __name__ == "__main__":
    main()
