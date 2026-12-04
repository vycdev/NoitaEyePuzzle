"""One local extra or omitted unit per leg of the registered paired crib."""
from collections import Counter, defaultdict
from itertools import product
import random
from time import perf_counter

from scripts.work.W134.framing import ORDER, eye_bodies, passages
from scripts.work.W306 import sampling
from scripts.work.W318 import replay, screen

SEED = 31881724
NULL_SEED = 318817199
DRAWS = 199
EXTRAS = tuple(("extra", j) for j in range(1, 16))
OMISSIONS = tuple(("omitted", j) for j in (*range(2, 8), *range(12, 16)))
FRAMES = (("identity", 0), *EXTRAS, *OMISSIONS)


def offsets(frame):
    kind, location = frame
    if kind == "extra":
        return tuple(j + (j >= location) for j in range(16))
    if kind == "omitted":
        return tuple(None if j == location else j - (j > location) for j in range(16))
    return tuple(range(16))


OFFSETS = {frame: offsets(frame) for frame in FRAMES}


def leg_catalog(body, start, law):
    raw = body[start:start + 17]
    norm = tuple((x - start - j) % 83 if law == "minus_index" else x for j, x in enumerate(raw))
    result = {}
    for frame, indices in OFFSETS.items():
        result[frame] = tuple(None if i is None else (raw[i], norm[i]) for i in indices)
    return result


def signatures(left, right, check=False):
    first, second = defaultdict(list), defaultdict(list)
    for book, index in ((left, first), (right, second)):
        for frame, cells in book.items():
            index[tuple(rank for _, rank in cells[8:12])].append(frame)
    observed = {
        (a, b) for key, group in first.items() for a in group for b in second.get(key, ())
    }
    if check:
        direct = {(a, b) for a, b in product(left, right)
                  if all(left[a][j][1] == right[b][j][1] for j in range(8, 12))}
        assert observed == direct
    return observed


def inspect(first, second, assignment, check=False):
    rows = tuple(tuple((leg, j, name, cell[0], cell[1])
                       for j, (name, cell) in enumerate(zip(replay.SOURCES[assignment ^ leg], data))
                       if cell is not None)
                 for leg, data in enumerate((first, second)))
    heads = tuple(cell for group in rows for cell in group if cell[1] < 8)
    shared = {cell[1] for cell in rows[0]} & {cell[1] for cell in rows[1]} & set(range(2, 8))
    assert len(shared) >= 4
    anchors = tuple(cell for cell in rows[0] if 8 <= cell[1] < 12)
    complete = heads + anchors + tuple(cell for cell in rows[1] if cell[1] >= 8)         + tuple(cell for cell in rows[0] if cell[1] >= 12)
    forward, inverse = {}, {}
    conflict = screen.first_conflict(heads, forward, inverse)
    if conflict:
        result = "head", conflict, ()
    else:
        conflict = screen.first_conflict(anchors, forward, inverse)
        if conflict:
            result = "supply", conflict, ()
        else:
            predictions = screen.forecasts((cell for cell in rows[1] if cell[1] >= 8), forward)
            assert len(predictions) == 4
            conflict = screen.first_conflict(complete[len(heads) + len(anchors):], forward, inverse)
            result = ("destination" if conflict else "exact"), conflict, predictions
    if check:
        stage = {"head": heads, "supply": heads + anchors}.get(result[0], complete)
        assert replay.first_obstruction(tuple(cell[:3] + cell[4:] for cell in stage)) == result[1]
        if result[2]:
            expected = tuple((1, j, name, known, rank)
                             for _, j, name, _, rank in rows[1] if 8 <= j < 12
                             for _, _, named, _, known in anchors if name == named)
            assert expected == result[2]
    return result


def physical_check(setting, pair, grade, observed, physical):
    def reemit(leg, source_index, corrected):
        panel, start = setting.legs[leg]
        actual_index = start + OFFSETS[pair[leg]][source_index]
        points, digits, rank = physical[panel][actual_index]
        raw = (corrected + actual_index) % 83 if setting.law == "minus_index" else corrected
        return raw, rank, int(digits, 5), points

    for _, site, _, expected, seen in grade[2]:
        expected_raw, observed_raw, digits_rank, _ = reemit(1, site, expected)
        assert observed_raw == digits_rank
        assert (expected_raw == observed_raw) == (expected == seen)
    if grade[0] == "exact":
        by_syllable = {}
        for leg, data in enumerate(observed):
            for j, glyph in enumerate(data):
                if glyph is not None:
                    by_syllable[replay.SOURCES[setting.assignment ^ leg][j]] = glyph[1]
        for leg, data in enumerate(observed):
            for j, glyph in enumerate(data):
                if glyph is not None:
                    name = replay.SOURCES[setting.assignment ^ leg][j]
                    actual, raw, digits_rank, _ = reemit(leg, j, by_syllable[name])
                    assert actual == raw == digits_rank


def scan(settings, bodies, verify=False, physical=None):
    counts, records, pairs = Counter(), [], set()
    catalog = {}

    def cached_book(panel, start, law):
        key = panel, start, law
        if key not in catalog:
            catalog[key] = leg_catalog(bodies[panel], start, law)
        return catalog[key]

    for setting in settings:
        left, right = (cached_book(panel, start, setting.law) for panel, start in setting.legs)
        settings_accepted = signatures(left, right, verify)
        counts[setting.law, "forecasts_aligned"] += len(settings_accepted)
        for a, b in sorted(settings_accepted):
            result = inspect(left[a], right[b], setting.assignment, verify)
            counts[setting.law, result[0]] += 1
            if result[0] == "exact":
                assert all(expected == seen for _, _, _, expected, seen in result[2])
                pairs.add(tuple(sorted(x[0] for x in setting.legs)))
            if physical is not None:
                physical_check(setting, (a, b), result, (left[a], right[b]), physical)
            if verify:
                records.append((setting.passage, setting.displacement, setting.assignment, setting.law, a, b, result))
    score = screen.matched_pairs(pairs)
    assert score == replay.matching(pairs)
    return counts, records, score


def plant(rng, trial, setting):
    insert_a = rng.choice(EXTRAS)
    insert_b = rng.choice(EXTRAS)
    omitted_a, omitted_b = rng.sample(OMISSIONS, 2)
    identity = FRAMES[0]
    orientations = [(insert_a, identity), (identity, insert_b),
                    (omitted_a, identity), (identity, omitted_b),
                    (insert_a, omitted_a), (omitted_b, insert_b),
                    (omitted_a, omitted_b)]
    selected = orientations[trial % len(orientations)]
    for _ in range(4096):
        chart = dict(zip(screen.TOKENS, rng.sample(range(83), 17)))
        carrier = {key: [None] * 130 for key in ORDER}
        for leg, ((panel, start), frame) in enumerate(zip(setting.legs, selected)):
            for name, j in zip(replay.SOURCES[setting.assignment ^ leg], OFFSETS[frame]):
                if j is not None:
                    at = start + j
                    carrier[panel][at] = (chart[name] + at) % 83 if setting.law == "minus_index" else chart[name]
        if all(all(a is None or b is None or a != b for a, b in zip(row, row[1:]))
               for row in carrier.values()):
            break
    else:
        raise RuntimeError("Could not build a legal framing-slip plant")
    for body in carrier.values():
        for i, raw in enumerate(body):
            if raw is None:
                exclude = body[max(0, i - 1):i + 2]
                body[i] = rng.choice([rank for rank in range(83) if rank not in exclude])
    first = {p: tuple(seq) for p, seq in carrier.items()}
    protected = 8 + trial % 4
    panel, start = setting.legs[1]
    absolute = start + OFFSETS[selected[1]][protected]
    replacement = [((rank + absolute) % 83 if setting.law == "minus_index" else rank)
                   for rank in sorted(set(range(83)) - set(chart.values()))]
    altered = carrier[panel]
    altered[absolute] = rng.choice([rank for rank in replacement if rank not in altered[absolute - 1:absolute + 2]])
    second = {p: tuple(seq) for p, seq in carrier.items()}
    return selected, first, second


def controls(settings):
    rng = random.Random(SEED)
    controls = []
    for trial in range(24):
        setting = settings[(trial % 18) * 8 + trial % 8]
        frames, first, second = plant(rng, trial, setting)
        grades = []
        for packet in (first, second):
            left, right = (leg_catalog(packet[p], s, setting.law)[frame]
                           for (p, s), frame in zip(setting.legs, frames))
            grades.append(inspect(left, right, setting.assignment, True))
        assert grades[0][0] == "exact" and grades[1][0] == "destination"
        assert sum(a == b for _, _, _, a, b in grades[1][2]) == 3
        _, _, pos = scan(settings, first)
        _, _, neg = scan(settings, second)
        assert pos > 0
        controls.append([setting.passage, setting.displacement, setting.law, setting.assignment,
                         frames, grades, pos, neg])
    return controls


def compact(counts):
    return [[*key, value] for key, value in sorted(counts.items())]


def main():
    start, begin = screen.utc(), perf_counter()
    hashes = {}
    atlas = passages(hashes)
    assert min(row.width for row in atlas) >= 21
    settings = screen.menu(atlas)
    assert len(FRAMES) == 26 and len(set(OFFSETS.values())) == 26
    plants = controls(settings)
    bodies = eye_bodies(hashes)
    physical = replay.physical_bodies()
    assert bodies == {panel: tuple(cell[-1] for cell in group) for panel, group in physical.items()}
    observed, seen, score = scan(settings, bodies, verify=True, physical=physical)
    rng = random.Random(NULL_SEED)
    null = []
    for _ in range(DRAWS):
        surrogate = {panel: sampling.euler_reorder(body, rng) for panel, body in bodies.items()}
        counts, _, value = scan(settings, surrogate)
        null.append([compact(counts), value])
    tail = 1 + sum(value >= score for _, value in null)
    negatives = sum(bool(row[-1]) for row in plants)
    screen.write_receipt("slips.json", {
        "start": start, "end": screen.utc(), "seconds": perf_counter() - begin, "input_hashes": hashes,
        "plant_seed": SEED, "plants": plants, "false_passes": negatives,
        "alignments": len(settings) * len(FRAMES) ** 2, "eye": compact(observed),
        "eye_forecast_candidates": seen, "eye_score": score, "null_seed": NULL_SEED, "nulls": null,
        "inclusive_tail": [tail, DRAWS + 1],
        "lead": negatives <= 2 and score >= 2 and tail / (DRAWS + 1) <= .05,
    })
    print("seconds", perf_counter() - begin, "count", compact(observed), "negative", negatives, "tail", tail)


if __name__ == "__main__":
    main()
