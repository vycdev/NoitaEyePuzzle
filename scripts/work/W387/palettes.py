"""Necessary palette bounds from phase counts and anonymous rank images."""

import json
from collections import Counter
from functools import lru_cache
from itertools import combinations, permutations
from random import Random
from time import perf_counter

import clocks
import replay
import trial


P30 = frozenset(trial.ALPHABET[:30])
P52 = P30.union("0123456789.,!?;:-'\"()/")
P67 = P52.union("abcdefghijklmno")
PALETTES = (P30, P52, P67)
RANK_PALETTES = tuple(tuple(i for i, char in enumerate(trial.ALPHABET) if char in table)
                      for table in PALETTES)
SEED = 20261205388


def histogram(bodies, rowids, reset, period, alphabet_size=83):
    counts = [[0] * period for _ in range(alphabet_size)]
    for body, rows in zip(bodies, rowids):
        phases = clocks.clock(rows, reset, period, 0)
        assert len(phases) == len(body)
        for glyph, phase in zip(body, phases):
            counts[glyph][phase] += 1
    return counts


def frequency_floor(counts, capacity):
    tally = 0
    independent = 0
    for phase in zip(*counts):
        tally += sum(sorted(phase, reverse=True)[capacity:])
        independent += sum(max(0, sum(n >= level for n in phase) - capacity)
                           for level in range(1, max(phase) + 1))
    assert tally == independent
    return tally


@lru_cache(maxsize=None)
def subset_positions(period):
    return [tuple(i for i in range(period) if mask & (1 << i)) for mask in range(1 << period)]


@lru_cache(maxsize=None)
def set_partitions(period):
    partitions = [()]
    for phase in range(period):
        bit = 1 << phase
        partitions = [partition + (bit,) for partition in partitions] + [
            p[:index] + (mask | bit,) + p[index + 1:]
            for p in partitions for index, mask in enumerate(p)]
    return partitions


def sites_by_subset(counts):
    return [tuple(sorted(weight for row in counts if (weight := min(row[p] for p in phases))))
            if phases else () for phases in subset_positions(len(counts[0]))]


def signature_sets(images, size):
    marks = [0] * size
    for p, ranks in enumerate(images):
        for r in ranks:
            marks[r] |= 1 << p
    return marks


def intersect_partition_floor(weights, images, signature):
    period = len(images)
    upper = 1 << period
    shortage = [0] * upper
    histogram = Counter(signature)
    for mask, phases in enumerate(subset_positions(period)[1:], 1):
        available = sum(n for mark, n in histogram.items() if mark & mask == mask)
        loss_count = max(0, len(weights[mask]) - available)
        shortage[mask] = sum(weights[mask][:loss_count])
        allowed = len(set.intersection(*(set(images[p]) for p in phases)))
        assert available == allowed
        assert shortage[mask] == sum(max(0, sum(n >= level for n in weights[mask]) - allowed)
                                      for level in range(1, max(weights[mask], default=0) + 1))

    best = [0] * upper
    for mask in range(1, upper):
        anchored = mask & -mask
        subset = mask
        while subset:
            if subset & anchored:
                best[mask] = max(best[mask], shortage[subset] + best[mask ^ subset])
            subset = (subset - 1) & mask
    assert best[-1] == max(sum(shortage[mask] for mask in partition)
                           for partition in set_partitions(period))
    return best[-1]


def reductions(counts, images, signature):
    """Reduce anonymous additive costs, with multiplicities and no assignment."""
    glyph_types = Counter(map(tuple, counts))
    rank_types = Counter(signature)
    phases = subset_positions(len(images))
    full_mask = len(phases) - 1
    matrix = [[sum(hist[p] for p in phases[full_mask ^ mask]) for mask in rank_types]
              for hist in glyph_types]
    left = [min(row) for row in matrix]
    right = [min(col) for col in zip(*matrix)]
    sizes_left = list(glyph_types.values())
    sizes_right = list(rank_types.values())
    row_first = sum(a * n for a, n in zip(left, sizes_left)) + sum(
        n * min(value - a for value, a in zip(col, left)) for col, n in zip(zip(*matrix), sizes_right))
    col_first = sum(b * n for b, n in zip(right, sizes_right)) + sum(
        n * min(value - b for value, b in zip(row, right)) for row, n in zip(matrix, sizes_left))

    allowed = {mask: tuple(mask & (1 << i) != 0 for i in range(len(images))) for mask in rank_types}
    assert all(allowed[mark][phase] == (r in image) for phase, image in enumerate(images)
               for r, mark in enumerate(signature))
    transposed = [[sum(n for n, ok in zip(hist, allowed[mask]) if not ok) for hist in glyph_types]
                  for mask in rank_types]
    for ref, first_sizes, second_sizes, expected in (
            (transposed, sizes_right, sizes_left, col_first),
            (list(zip(*transposed)), sizes_left, sizes_right, row_first)):
        offsets = list(map(min, ref))
        reduced = [[value - offset for value in row] for row, offset in zip(ref, offsets)]
        independently = sum(a * n for a, n in zip(offsets, first_sizes)) + sum(
            min(column) * n for column, n in zip(zip(*reduced), second_sizes))
        assert expected == independently
    return row_first, col_first


def bounds(counts, images, weights=None):
    if weights is None:
        weights = sites_by_subset(counts)
    signature = signature_sets(images, len(counts))
    a = intersect_partition_floor(weights, images, signature)
    b, c = reductions(counts, images, signature)
    return (a, b, c)


def qualification():
    rng = Random(SEED)
    checks = Counter()
    for j in range(96):
        size = 3 + j % 4
        period = 2 + (j // 4) % 4
        capacity = 1 + rng.randrange(size - 1)
        counts = [[rng.randrange(4) for _ in range(period)] for _ in range(size)]
        images = [set(rng.sample(range(size), capacity)) for _ in range(period)]
        floor = frequency_floor(counts, capacity)
        report = bounds(counts, images)
        exact = min(sum(n for g, rank in zip(counts, order) for n, image in zip(g, images) if rank not in image)
                    for order in permutations(range(size)))
        assert floor <= report[0] <= exact and max(report) <= exact
        checks["strict_joint_improvements"] += max(report) > floor
        checks["joint_bound_exact"] += max(report) == exact

    two = [[1, 1], [1, 1]]
    assert frequency_floor(two, 1) == 2  # Each phase has two glyphs and one available rank.
    one = [[1, 1], [0, 0]]
    assert frequency_floor(one, 1) == 0 and max(bounds(one, [{0}, {1}])) == 1
    assert max(bounds([[1], [1], [1]], [{0, 1}])) == 1
    return dict(checks), rng


def images_for(schedule, palette, direct, oracle):
    ordinary = [set(direct[shift][1][rank][0] for rank in palette) for shift in schedule]
    replayed = [{rank for rank in range(83) if oracle[shift][-1][rank][0] in palette}
                for shift in schedule]
    assert ordinary == replayed and all(len(ranks) == len(palette) for ranks in ordinary)
    return ordinary


def remapped_schedule(tune, direction, remap, beat):
    schedule = trial.direct_schedule((tune, direction, remap))
    assert list(schedule) == replay.schedule(tune, direction, remap)
    return schedule[beat:] + schedule[:beat]


def supplied_charts(rowids, direct, oracle, rng):
    results = []
    scenarios = trial.menu()[:6]
    for palette, ranks in zip(PALETTES, RANK_PALETTES):
        for j in range(12):
            name, direction, remap = scenarios[j % len(scenarios)]
            reset = ("body", "row")[(j // 6) % 2]
            beat = j % len(trial.TUNES[name])
            schedule = remapped_schedule(name, direction, remap, beat)
            chart = list(range(83))
            rng.shuffle(chart)
            bodies = []
            for i, rows in enumerate(rowids):
                text = "".join(c for c in trial.PLANTS[(i + j) % 2] if c in palette)
                start = i + j
                ranks_in = [trial.ALPHABET.index(c) for c in (text * 2)[start:start + len(rows)]]
                assert len(rows) == len(ranks_in)
                phases = clocks.clock(rows, reset, len(schedule), 0)
                raw = [chart[oracle[schedule[p]][1][rank][0]] for p, rank in zip(phases, ranks_in)]
                assert ranks_in == [direct[schedule[p]][-1][chart.index(g)][0] for p, g in zip(phases, raw)]
                bodies.append(raw)
            counts = histogram(bodies, rowids, reset, len(schedule))
            check = bounds(counts, images_for(schedule, ranks, direct, oracle))
            assert check == (0, 0, 0)
            results.append([len(ranks), reset, name, direction, beat, check])
    return results


def independent_histogram(bodies, physical, reset, period):
    counts = [Counter() for _ in range(period)]
    for body, entry in zip(bodies, physical):
        start = 0
        for length in clocks.ref_lengths(entry[1], reset):
            for p, g in enumerate(body[start:start + length]):
                counts[p % period][g] += 1
            start += length
        assert start == len(body)
    return [[phase[g] for phase in counts] for g in range(83)]


def scope_histograms(bodies, rowids, physical):
    names = [("ALL", tuple(range(9)))] + [(n, (i,)) for i, n in enumerate(trial.PANELS)]
    names.extend((f"{trial.PANELS[a]}+{trial.PANELS[b]}", (a, b)) for a, b in combinations(range(9), 2))
    windows = {}
    for name, indices in names:
        bs, rs, ps = ([all_data[i] for i in indices] for all_data in (bodies, rowids, physical))
        for reset in ("body", "row"):
            for period in (4, 5):
                counts = histogram(bs, rs, reset, period)
                assert counts == independent_histogram(bs, ps, reset, period)
                windows[name, reset, period] = counts, sites_by_subset(counts)
    return windows


def full_menu():
    for reset in ("body", "row"):
        seen = set()
        for remap in permutations(range(5)):
            for tune, sequence in trial.TUNES.items():
                for direction in ("printed", "reverse"):
                    for beat in range(len(sequence)):
                        schedule = remapped_schedule(tune, direction, remap, beat)
                        if schedule in seen:
                            continue
                        seen.add(schedule)
                        yield (reset, tune, direction, beat, remap), schedule


def main():
    start = perf_counter()
    assert list(map(len, RANK_PALETTES)) == [30, 52, 67]
    controls, rng = qualification()
    oracle = replay.cycle_tables()
    direct, _ = trial.walk_tables(oracle)
    rowids = clocks.csv_body_rows()
    plants = supplied_charts(rowids, direct, oracle, rng)
    bodies, _, chart, physical, pins = trial.read_eye()
    bodies = [[chart.index(g) for g in body] for body in bodies]
    windows = scope_histograms(bodies, rowids, physical)
    generic = []
    for (name, reset, period), (counts, _) in windows.items():
        if "+" not in name:
            generic.append([name, reset, period, [frequency_floor(counts, k) for k in range(1, 84)]])

    expanded = []
    for setting, schedule in full_menu():
        reset = setting[0]
        counts, weights = windows["ALL", reset, len(schedule)]
        profiles = []
        for palette in RANK_PALETTES:
            images = images_for(schedule, palette, direct, oracle)
            row = bounds(counts, images, weights)
            assert row[0] >= frequency_floor(counts, len(palette))
            profiles.append(row)
        expanded.append([setting, profiles])

    literal = []
    for reset, tune, direction, beat in clocks.settings():
        schedule = remapped_schedule(tune, direction, trial.IDENTITY, beat)
        profile_images = [images_for(schedule, palette, direct, oracle) for palette in RANK_PALETTES]
        scopes = {}
        for (name, r, period), (counts, weights) in windows.items():
            if r == reset and period == len(schedule):
                scopes[name] = [bounds(counts, images, weights) for images in profile_images]
        literal.append([(reset, tune, direction, beat), scopes])

    packet = {
        "sha256": pins, "seed": SEED, "palettes": ["".join(trial.ALPHABET[r] for r in p) for p in RANK_PALETTES],
        "tiny_checks": controls, "plant_checks": plants, "generic": generic, "expanded": expanded,
        "literal": literal, "wall_seconds": perf_counter() - start,
    }
    (clocks.OUT / "palettes.json").write_text(json.dumps(packet, ensure_ascii=False, separators=(",", ":")) + "\n",
                                             encoding="utf-8")


if __name__ == "__main__":
    main()
