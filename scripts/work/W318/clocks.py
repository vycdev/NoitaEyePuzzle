"""Exhaust all contiguous placements under fixed, phased, and affine body clocks."""
from collections import Counter, defaultdict
from itertools import combinations
import random
from time import perf_counter

from scripts.work.W134.framing import ORDER, eye_bodies, passages
from scripts.work.W318 import replay, screen

LAWS = ("raw", "minus_index", "raw_phase", "index_phase", "independent_affine")
INDEX_KINDS = ("raw", "minus_index", "phase", "phase", "affine")
PLANT_SEED = 3184911
NULL_SEED = 318419399
DRAWS = 399


def differences(sequence):
    return tuple((right - left) % 83 for left, right in zip(sequence, sequence[1:]))


def catalog(bodies):
    return {
        (panel, start): tuple(body[start:start + 16])
        for panel, body in bodies.items() for start in range(len(body) - 15)
    }


def indexed_candidates(windows):
    index = {name: defaultdict(list) for name in set(INDEX_KINDS)}
    for location, window in windows.items():
        linear = differences(window[2:])
        signatures = (window[2:], tuple((x - location[1] - j) % 83 for j, x in enumerate(window[2:], 2)),
                      linear, differences(linear))
        for kind, signature in zip(("raw", "minus_index", "phase", "affine"), signatures):
            index[kind][signature].append(location)
    return {
        kind: {(left, right) for group in groups.values() for left, right in combinations(group, 2)
               if left[0] != right[0]}
        for kind, groups in index.items()
    }


def direct_candidates(windows):
    """Independently compare modular differences across each pair of excerpts."""
    result = {kind: set() for kind in set(INDEX_KINDS)}
    by_panel = defaultdict(list)
    for position, window in windows.items():
        by_panel[position[0]].append((position, window))
    for group_a, group_b in combinations(by_panel.values(), 2):
        for left, a in group_a:
            for right, b in group_b:
                d2 = (b[2] - a[2]) % 83
                d3 = (b[3] - a[3]) % 83
                step = (d3 - d2) % 83
                if any((b[k] - a[k] - d2 - (k - 2) * step) % 83 for k in range(4, 16)):
                    continue
                pair = left, right
                result["affine"].add(pair)
                if step:
                    continue
                result["phase"].add(pair)
                if not d2:
                    result["raw"].add(pair)
                if d2 == (right[1] - left[1]) % 83:
                    result["minus_index"].add(pair)
    return result


def phases(pair, left, right, order, law):
    shift = (right[2] - left[2]) % 83
    if law == "raw":
        return (0, 0), (0, 0)
    if law == "minus_index":
        return (pair[0][1], 1), (pair[1][1], 1)
    if law == "raw_phase":
        return (0, 0), (shift, 0)
    if law == "index_phase":
        return (0, 1), (shift, 1)
    step = (right[3] - left[3] - shift) % 83
    intercept = (shift - 2 * step) % 83
    common = ((right[1] - left[0] - intercept - step) if order == 0
              else (left[1] - right[0] + intercept)) % 83
    return (0, common), (intercept, (common + step) % 83)


def normalize(window, affine):
    intercept, slope = affine
    return tuple((rank - intercept - slope * offset) % 83 for offset, rank in enumerate(window))


def parameters_and_grade(pair, windows, assignment, law):
    left, right = (windows[location] for location in pair)
    params = phases(pair, left, right, assignment, law)
    normalized = {position: normalize(window, clock)
                  for position, window, clock in zip(pair, (left, right), params)}
    setting = screen.Setting("expanded", pair, 0, assignment, "raw")
    return params, screen.grade(setting, normalized)


def independent_witness(pair, windows, assignment, law, params, grade, physical=None):
    """Repeat the phase search from the three head constraints and re-emit."""
    left, right = (windows[position] for position in pair)
    if law == "independent_affine":
        step = ((right[3] - right[2]) - (left[3] - left[2])) % 83
        intercept = (right[2] - left[2] - step - step) % 83
        crossed = [(0, a, intercept, (a + step) % 83) for a in range(83)
                   if (left[assignment] - assignment * a) % 83
                   == (right[1 - assignment] - intercept - (1 - assignment) * (a + step)) % 83]
        assert len(crossed) == 1
        assert tuple(zip(crossed[0][::2], crossed[0][1::2])) == params
    coords = {}
    for location, (intercept, slope) in zip(pair, params):
        coords[location] = tuple((raw + 83 - (intercept + i * slope) % 83) % 83
                                 for i, raw in enumerate(windows[location]))
    setting = screen.Setting("expanded", pair, 0, assignment, "raw")
    assert replay.grade(setting, coords) == grade
    if grade[0] != "exact":
        return

    chart_records = [(token, coord)
                     for pos, k in zip(pair, (assignment, 1 - assignment))
                     for token, coord in zip(replay.SOURCES[k], coords[pos])]
    for leg, ((panel, start), (intercept, slope)) in enumerate(zip(pair, params)):
        for i, token in enumerate(replay.SOURCES[assignment ^ leg]):
            coord = next(value for unit, value in chart_records if unit == token)
            raw = (coord + intercept + slope * i) % 83
            assert raw == windows[panel, start][i]
            if physical is not None:
                _, digits, value = physical[panel][start + i]
                assert raw == value == int(digits, 5)


def evaluate(windows, physical=None, verify=False):
    candidates = indexed_candidates(windows)
    if verify:
        assert direct_candidates(windows) == candidates
    survivors = []
    pair_hits = []
    for law, kind in zip(LAWS, INDEX_KINDS):
        for pair in sorted(candidates[kind]):
            for choice in (0, 1):
                params, grade = parameters_and_grade(pair, windows, choice, law)
                if verify:
                    independent_witness(pair, windows, choice, law, params, grade, physical)
                survivors.append((law, pair, choice, params, grade))
                if grade[0] == "exact":
                    pair_hits.append(tuple(position[0] for position in pair))
    score = screen.matched_pairs(set(pair_hits))
    assert replay.matching(set(pair_hits)) == score
    return {kind: len(group) for kind, group in candidates.items()}, survivors, score


def plant(rng, trial, negative=None):
    law = LAWS[trial % len(LAWS)]
    order = trial % 2
    selected = sorted(rng.sample(ORDER, 2), key=ORDER.index)
    pair = tuple((panel, rng.randrange(1, 14)) for panel in selected)
    if law == "raw":
        clocks = ((0, 0), (0, 0))
    elif law == "minus_index":
        clocks = tuple((start, 1) for _, start in pair)
    elif law == "independent_affine":
        first, second = rng.sample(range(83), 2)
        clocks = ((0, first), (rng.randrange(83), second))
    else:
        slope = int(law == "index_phase")
        clocks = ((0, slope), (rng.randrange(1, 83), slope))
    tokens = replay.SOURCES[order], replay.SOURCES[1 - order]
    while True:
        chart = dict(zip(screen.TOKENS, rng.sample(range(83), 17)))
        emitted = [list((chart[token] + a + b * j) % 83 for j, token in enumerate(source))
                   for (a, b), source in zip(clocks, tokens)]
        if all(all(a != b for a, b in zip(body, body[1:])) for body in emitted):
            break

    if negative:
        a, b = clocks[1]
        edit = 1 - order if negative == "cross" else 12 + trial % 4
        available = ([chart[token] for token in tokens[1][2:8]] if negative == "cross"
                     else sorted(set(range(83)) - set(chart.values())))
        forbidden = set(emitted[1][max(0, edit - 1):edit + 2])
        emitted[1][edit] = rng.choice([(value + a + b * edit) % 83 for value in available
                                      if (value + a + b * edit) % 83 not in forbidden])
    bodies = {panel: [None] * 30 for panel in ORDER}
    for (panel, start), glyphs in zip(pair, emitted):
        bodies[panel][start:start + 16] = glyphs
    for body in bodies.values():
        for i, glyph in enumerate(body):
            if glyph is None:
                forbidden = {body[i - 1] if i else None, body[i + 1] if i < 29 else None}
                body[i] = rng.choice([rank for rank in range(83) if rank not in forbidden])
        assert all(a != b for a, b in zip(body, body[1:]))
    return catalog(bodies), law, pair, order


def controls():
    rng = random.Random(PLANT_SEED)
    grades = []
    for kind, count in (("positive", 24), ("cross", 24), ("tail", 16)):
        for i in range(count):
            windows, law, pair, order = plant(rng, i, None if kind == "positive" else kind)
            params, result = parameters_and_grade(pair, windows, order, law)
            independent_witness(pair, windows, order, law, params, result)
            _, survivors, score = evaluate(windows, verify=True)
            grades.append({
                "kind": kind, "law": law, "nominated_pair": pair, "assignment": order,
                "nominated_grade": result, "any_pass": bool(score),
                "passing": [candidate for candidate in survivors if candidate[-1][0] == "exact"],
            })
    positives = sum(g["nominated_grade"][0] == "exact" for g in grades if g["kind"] == "positive")
    false = sum(g["any_pass"] for g in grades if g["kind"] == "cross")
    tail_controls = [g for g in grades if g["kind"] == "tail"]
    late = sum(g["nominated_grade"][0] == "destination"
               and len(g["nominated_grade"][2]) == 4
               and all(x[-2] == x[-1] for x in g["nominated_grade"][2]) for g in tail_controls)
    return positives >= 22 and false <= 2 and late == 16, positives, false, late, grades


def relabel(rng, bodies):
    surrogate = {}
    for panel, body in bodies.items():
        fixed = set(body[:24])
        ranks = sorted(set(range(83)) - fixed)
        drawn = ranks.copy()
        rng.shuffle(drawn)
        names = {**{x: x for x in fixed}, **dict(zip(ranks, drawn))}
        assert set(names) == set(names.values()) == set(range(83))
        rewritten = tuple(names[rank] for rank in body)
        assert rewritten[:24] == body[:24] and len(set(zip(body, rewritten))) == len(set(body))
        assert not any(a == b for a, b in zip(rewritten, rewritten[1:]))
        surrogate[panel] = rewritten
    return surrogate


def main():
    start, begin = screen.utc(), perf_counter()
    eligible, positives, false, late, plant_grades = controls()
    hashes = {}
    bodies = eye_bodies(hashes)
    physical = replay.physical_bodies()
    assert bodies == {key: tuple(cell[-1] for cell in group) for key, group in physical.items()}
    windows = catalog(bodies)
    candidates, survivors, eye_score = evaluate(windows, physical, verify=True)
    lengths = [len(body) - 15 for body in bodies.values()]
    pairs = sum(a * b for a, b in combinations(lengths, 2))
    late_pairs = sum((a - 24) * (b - 24) for a, b in combinations(lengths, 2))
    atlas = passages(hashes)
    for row in atlas:
        left, right = (bodies[panel][start:start + row.width] for panel, start in row.legs)
        assert len(left) == len(right) == row.width
        assert len(set(left)) == len(set(right)) == len(set(zip(left, right)))
    rng = random.Random(NULL_SEED)
    nulls = []
    for _ in range(DRAWS):
        surrogate = relabel(rng, bodies)
        counts, _, score = evaluate(catalog(surrogate))
        nulls.append((counts, score))
    inclusive = 1 + sum(score >= eye_score for _, score in nulls)
    report = {
        "start": start, "end": screen.utc(), "seconds": perf_counter() - begin, "input_hashes": hashes,
        "laws": LAWS, "per_law_unordered_cross_body_pairs": pairs, "late_pairs_per_law": late_pairs,
        "placement_assignment_law_settings": pairs * len(LAWS) * 2,
        "windows": len(windows), "atlas_windows": len(screen.extract(bodies, screen.menu(atlas))),
        "plant_seed": PLANT_SEED, "positive_nominated": positives, "false_cross_packet": false,
        "nominal_late_mutations_detected": late, "qualified": eligible, "plant_grades": plant_grades,
        "eye_candidate_pairs": candidates, "eye_grades": survivors, "eye_matching_size": eye_score,
        "null_seed": NULL_SEED, "nulls": nulls, "inclusive_tail": [inclusive, DRAWS + 1],
        "lead": eligible and eye_score >= 2 and inclusive / (DRAWS + 1) <= .05,
    }
    screen.write_receipt("clocks.json", report)
    print({key: report[key] for key in ("seconds", "per_law_unordered_cross_body_pairs",
           "positive_nominated", "false_cross_packet", "nominal_late_mutations_detected",
           "eye_candidate_pairs", "eye_matching_size", "inclusive_tail")})


if __name__ == "__main__":
    main()
