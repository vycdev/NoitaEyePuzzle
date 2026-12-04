"""Exact edit-radius certificates for the literal Manala syllable partitions."""
from collections import Counter, defaultdict
from itertools import permutations
import random
from time import perf_counter

from scripts.work.W134.framing import eye_bodies, passages
from scripts.work.W306 import distance
from scripts.work.W318 import gaps, replay, screen

SEED = 31807024
UNIVERSE = frozenset(range(83))


def graph(ids, ranks, blocked):
    return Counter((row, rank) for row, rank in zip(ids, ranks) if rank not in blocked)


def lower_bound(width, rows, counts):
    columns = [0] * 83
    row_max = [0] * rows
    for (row, label), count in counts.items():
        row_max[row] = max(row_max[row], count)
        columns[label] = max(columns[label], count)
    return width - min(sum(row_max), sum(columns))


def solve(ids, ranks, blocked=frozenset()):
    rows = len(set(ids))
    counts = graph(ids, ranks, blocked)
    kept, optimum = distance.match(rows, counts)
    assert kept == distance.independent_match(counts, rows)
    # The assignment routine may use padded zero edges. Rematch those rows to unused allowed labels.
    used = {col for row, col in optimum.items() if counts[row, col] > 0}
    invisible = iter(sorted(UNIVERSE - set(blocked) - {rank for _, rank in counts}))
    mapped = {row: col if col in used else next(invisible) for row, col in optimum.items()}
    assert len(set(mapped.values())) == rows and set(mapped.values()).isdisjoint(blocked)
    altered = tuple(mapped[row] for row in ids)
    assert sum(a == b for a, b in zip(altered, ranks)) == kept
    assert len(set(zip(ids, altered))) == rows
    return len(ids) - kept


def rank_ids(labels):
    names = {label: row for row, label in enumerate(dict.fromkeys(labels))}
    return tuple(names[label] for label in labels)


def fixed_radius(setting, windows, physical=None):
    observed = screen.observations(setting, windows)
    head = observed[0][:8] + observed[1][:8]
    joint = observed[0] + observed[1]
    result = []
    for cells in (head, joint):
        ids = rank_ids(tuple(cell[2] for cell in cells))
        ranks = tuple(cell[4] for cell in cells)
        result.append(solve(ids, ranks))
        if physical is not None:
            for leg, j, _, raw, code_rank in cells:
                panel, start = setting.legs[leg]
                _, digits, value = physical[panel][start + j]
                assert raw == value == int(digits, 5)
                restored = (code_rank + start + j) % 83 if setting.law == "minus_index" else code_rank
                assert raw == restored
    grade = screen.grade(setting, windows)
    assert (result[0] == 0) == (grade[0] != "head")
    assert (result[1] == 0) == (grade[0] == "exact")
    return result


def gap_radius(bodies, pair, assignment, params, blocked, physical=None):
    coords = tuple(gaps.normalized(bodies[panel], start, param)
                   for (panel, start), param in zip(pair, params))
    windows = [
        [(j, seq[j:j + 8]) for j in range(start + 8, len(seq) - 7)]
        for (_, start), seq in zip(pair, coords)
    ]
    costs = defaultdict(list)
    ids = tuple(range(8)) * 2
    for a, x in windows[0]:
        for b, y in windows[1]:
            candidate = x + y
            counts = graph(ids, candidate, blocked)
            bound = lower_bound(16, 8, counts)
            costs[bound].append((a, b, candidate))
    evaluated = 0
    best, locations = 16, []
    for bound in sorted(costs):
        if bound > best:
            break
        for a, b, candidate in costs[bound]:
            value = solve(ids, candidate, blocked)
            evaluated += 1
            assert value >= bound
            if value < best:
                best = value
                locations.clear()
            if value == best:
                locations.append((a, b))
    assert evaluated == sum(len(cases) for bound, cases in costs.items() if bound <= best)
    assert len(windows[0]) * len(windows[1]) == sum(map(len, costs.values()))
    exact, _, _ = gaps.match_tails(bodies, pair, assignment, params, blocked, True, physical)
    assert (best == 0) == bool(exact)
    if physical is not None:
        for location in locations:
            for (panel, head_start), tail_start, (gain, phase, slope), corrected in zip(
                    pair, location, params, coords):
                for i in range(tail_start, tail_start + 8):
                    _, digits, raw = physical[panel][i]
                    assert raw == int(digits, 5) == (gain * corrected[i] + phase + slope * (i - head_start)) % 83
    return {"minimum": best, "minima": locations, "included_pairs": len(windows[0]) * len(windows[1]),
            "solved_pairs": evaluated, "lower_bounds": {k: len(v) for k, v in sorted(costs.items())}}


def exhaustive_small(rng):
    for _ in range(96):
        n = rng.randrange(2, 7)
        allowed = rng.sample(range(83), n)
        ids = tuple(range(rng.randrange(1, n + 1)))
        trials = [(i, g) for i in ids for g in allowed if rng.randrange(3)]
        counts = Counter({(i, g): rng.randrange(1, 5) for i, g in trials})
        got, _ = distance.match(len(ids), counts)
        expected = max(sum(counts[row, col] for row, col in zip(ids, columns))
                       for columns in permutations(allowed, len(ids)))
        assert got == expected == distance.independent_match(counts, len(ids))


def remap_second(bodies, panel, positions, gain, phase, slope, origin, removed, rng):
    altered = list(bodies[panel])
    for offset in positions:
        replacements = [(gain * label + phase + (offset - origin) * slope) % 83
                        for label in sorted(UNIVERSE - removed)]
        actual = rng.choice([rank for rank in replacements if rank not in altered[offset - 1:offset + 2]])
        altered[offset] = actual
        new_label = gaps.normalized(altered, origin, (gain, phase, slope))[offset]
        removed.add(new_label)
    return dict(bodies, **{panel: tuple(altered)})


def controls(settings):
    rng = random.Random(SEED)
    exhaustive_small(rng)
    audit = []
    for i in range(24):
        setting = settings[(i % 18) * 8 + i % 8]
        bodies, charts = screen.synthetic(rng, setting, "positive", None)
        panel, start = setting.legs[1]
        slope = int(setting.law == "minus_index")
        fixed = []
        for n in (0, 1, 2):
            altered = remap_second(bodies, panel, (start + 8, start + 13)[:n],
                                   1, start * slope, slope, start, set(charts[0].values()), rng)
            exact = fixed_radius(setting, screen.extract(altered, (setting,)))
            assert exact == [0, n]
            fixed.append(exact)

        packets, nominated, _ = gaps.plant(rng, i)
        base = packets[0]
        law, pair, assignment, tail_a, tail_b = nominated
        params, stage, blocked = gaps.resolve_heads(pair, gaps.heads_for(base), assignment, law, True)
        assert stage == "legal"
        values = {rank for leg, (panel, origin) in enumerate(pair)
                  for rank in gaps.normalized(base[panel], origin, params[leg])[
                      (tail_a, tail_b)[leg]:(tail_a, tail_b)[leg] + 8]}
        panel, origin = pair[1]
        detached = []
        for n in (0, 1, 2):
            edited = remap_second(base, panel, (tail_b + 8 - 1, tail_b + 3)[:n],
                                  *params[1], origin, set(blocked) | values, rng)
            dst = [gaps.normalized(edited[p], start, parm)[t:t + 8]
                   for (p, start), parm, t in zip(pair, params, (tail_a, tail_b))]
            found = solve(tuple(range(8)) * 2, dst[0] + dst[1], blocked)
            assert found == n
            detached.append(found)
        audit.append([setting.passage, setting.displacement, setting.assignment, setting.law, fixed,
                      nominated, detached])
    return audit


def main():
    start, begin = screen.utc(), perf_counter()
    hashes = {}
    atlas = passages(hashes)
    settings = screen.menu(atlas)
    audit = controls(settings)
    bodies = eye_bodies(hashes)
    physical = replay.physical_bodies()
    assert bodies == {panel: tuple(cell[-1] for cell in group) for panel, group in physical.items()}
    windows = screen.extract(bodies, settings)
    fixed = [[setting.passage, setting.legs, setting.law, setting.assignment,
              *fixed_radius(setting, windows, physical)] for setting in settings]
    _, head_records, _, _ = gaps.scan(bodies, verify=True, physical=physical)
    detached = []
    for law, pair, assignment, params, _, _, _ in head_records:
        check, stage, blocked = gaps.resolve_heads(pair, gaps.heads_for(bodies), assignment, law, True)
        assert params == check and stage == "legal"
        detached.append([law, pair, assignment, gap_radius(bodies, pair, assignment, params, blocked, physical)])
    histograms = {law: {
        "head": dict(Counter(row[4] for row in fixed if row[2] == law)),
        "joint": dict(Counter(row[5] for row in fixed if row[2] == law)),
    } for law in screen.LAWS}
    screen.write_receipt("radius.json", {
        "start": start, "end": screen.utc(), "seconds": perf_counter() - begin, "inputs": hashes,
        "seed": SEED, "small_exhaustive_checks": 96, "controls": audit,
        "registered_histograms": histograms, "registered": fixed, "detached": detached,
    })
    print("seconds", perf_counter() - begin, "histograms", histograms,
          "gap", [(x[1], x[2], x[3]["minimum"]) for x in detached])


if __name__ == "__main__":
    main()
