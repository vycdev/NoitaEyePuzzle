"""Finite paired-crib test with head-resolved affine rank scaling and clocks."""
from collections import Counter, defaultdict
from itertools import combinations
import random
from time import perf_counter

from scripts.work.W134.framing import ORDER, eye_bodies, passages
from scripts.work.W318 import clocks, replay, screen

SEED = 3188305
NULL_SEED = 318830199
AMBIGUITY_SEED = 3188317
DRAWS = 199
INVERSE = (0,) + tuple(pow(value, -1, 83) for value in range(1, 83))


def curvature(data):
    return tuple((left - 2 * middle + right) % 83
                 for left, middle, right in zip(data, data[1:], data[2:]))


def scale_key(curve):
    anchor = next((value for value in curve if value), 0)
    return tuple(value * INVERSE[anchor] % 83 for value in curve)


def indexed_candidates(windows):
    groups = defaultdict(list)
    for position, window in windows.items():
        key = scale_key(curvature(window[2:]))
        groups[key].append(position)
    return {
        (a, b) for group in groups.values() for a, b in combinations(group, 2) if a[0] != b[0]
    }


def direct_candidates(windows):
    """Check difference vectors directly, using a cross-product to avoid division."""
    vectors = defaultdict(list)
    for position, window in windows.items():
        curve = curvature(window[2:])
        anchor = next((j for j, value in enumerate(curve) if value), None)
        vectors[position[0]].append((position, curve, anchor))
    output = set()
    for left, right in combinations(vectors.values(), 2):
        for a, x, pivot in left:
            for b, y, other_pivot in right:
                if pivot != other_pivot:
                    continue
                if pivot is None:
                    output.add((a, b))
                    continue
                c, d = x[pivot], y[pivot]
                if all((d * u - c * v) % 83 == 0 for u, v in zip(x, y)):
                    output.add((a, b))
    return output


def from_heads(left, right, order, verify=False):
    first, second = curvature(left[2:8]), curvature(right[2:8])
    pivot = next((j for j, value in enumerate(first) if value), None)
    if pivot is None:
        return None
    scale = second[pivot] * INVERSE[first[pivot]] % 83
    assert scale != 0
    d2, d3 = ((right[j] - scale * left[j]) % 83 for j in (2, 3))
    drift = (d3 - d2) % 83
    phase = (d2 - 2 * drift) % 83
    relative = tuple(((raw - phase - drift * j) * INVERSE[scale]) % 83
                     for j, raw in enumerate(right))
    left_drift = (relative[1] - left[0] if order == 0 else left[1] - relative[0]) % 83
    right_drift = (scale * left_drift + drift) % 83
    if verify:
        viable = []
        for gain in range(1, 83):
            gaps = [(right[j] - gain * left[j]) % 83 for j in range(2, 8)]
            step = (gaps[1] - gaps[0]) % 83
            if all((y - x) % 83 == step for x, y in zip(gaps, gaps[1:])):
                viable.append(gain)
        assert viable == [scale]
        crossed = next(s for s in range(83)
                       if (left[order] - s * order) % 83
                       == (relative[1 - order] - s * (1 - order)) % 83)
        assert crossed == left_drift
    params = (1, 0, left_drift), (scale, phase, right_drift)
    return params


def grade_candidate(pair, windows, assignment, verify=False, physical=None):
    left, right = (windows[pos] for pos in pair)
    params = from_heads(left, right, assignment, verify=verify)
    if params is None:
        return None, ("degenerate", None, ())
    norm = {
        pos: tuple(((raw - p - j * slope) * INVERSE[k]) % 83 for j, raw in enumerate(windows[pos]))
        for pos, (k, p, slope) in zip(pair, params)
    }
    setting = screen.Setting("scaling", pair, 0, assignment, "raw")
    grade = screen.grade(setting, norm)
    if verify:
        assert replay.grade(setting, norm) == grade
        for _, j, token, predicted, seen in grade[2]:
            assert token == replay.SOURCES[1 - assignment][j]
            k, p, slope = params[1]
            raw_prediction = (k * predicted + p + j * slope) % 83
            assert (raw_prediction == right[j]) == (predicted == seen)
            if physical is not None:
                panel, start = pair[1]
                _, digits, value = physical[panel][start + j]
                assert value == int(digits, 5) == right[j]
        if grade[0] == "exact":
            entries = tuple((token, norm[pos][j])
                            for leg, pos in enumerate(pair)
                            for j, token in enumerate(replay.SOURCES[assignment ^ leg]))
            for leg, ((panel, start), (k, p, slope)) in enumerate(zip(pair, params)):
                for j, token in enumerate(replay.SOURCES[assignment ^ leg]):
                    value = next(calibrated for unit, calibrated in entries if unit == token)
                    raw = (k * value + p + slope * j) % 83
                    assert raw == windows[panel, start][j]
                    if physical is not None:
                        _, digits, glyph = physical[panel][start + j]
                        assert raw == glyph == int(digits, 5)
    return params, grade


def scan(windows, verify=False, physical=None):
    candidates = indexed_candidates(windows)
    if verify:
        assert candidates == direct_candidates(windows)
    grades, edges = [], set()
    for pair in sorted(candidates):
        for assignment in (0, 1):
            params, result = grade_candidate(pair, windows, assignment, verify=verify, physical=physical)
            grades.append((pair, assignment, params, result))
            if result[0] == "exact":
                edges.add(tuple(sorted(position[0] for position in pair)))
    score = screen.matched_pairs(edges)
    assert score == replay.matching(edges)
    return candidates, grades, score


def plant(rng, trial):
    assignment = trial % 2
    selected = sorted(rng.sample(ORDER, 2), key=ORDER.index)
    pair = tuple((panel, rng.randrange(1, 10)) for panel in selected)
    gain, phase = rng.randrange(2, 83), rng.randrange(83)
    slopes = rng.sample(range(83), 2)
    parameters = ((1, 0, slopes[0]), (gain, phase, slopes[1]))
    for _ in range(4096):
        chart = dict(zip(screen.TOKENS, rng.sample(range(83), 17)))
        emitted = tuple(tuple((k * chart[token] + p + j * b) % 83
                              for j, token in enumerate(replay.SOURCES[assignment ^ leg]))
                        for leg, (k, p, b) in enumerate(parameters))
        if (any(curvature(emitted[0][2:8]))
            and all(all(x != y for x, y in zip(seq, seq[1:])) for seq in emitted)):
            break
    else:
        raise RuntimeError("Could not build a head-identifiable affine plant")

    bodies = {panel: [None] * 26 for panel in ORDER}
    for (panel, start), glyphs in zip(pair, emitted):
        bodies[panel][start:start + 16] = glyphs
    for body in bodies.values():
        for j, rank in enumerate(body):
            if rank is None:
                excluded = body[max(0, j - 1):j + 2]
                body[j] = rng.choice([rank for rank in range(83) if rank not in excluded])
    positive = clocks.catalog(bodies)
    panel, start = pair[1]
    k, p, b = parameters[1]
    offset = 12 + trial % 4
    at = start + offset
    allowed = [(k * rank + p + offset * b) % 83 for rank in sorted(set(range(83)) - set(chart.values()))]
    bodies[panel][at] = rng.choice([rank for rank in allowed if rank not in bodies[panel][at - 1:at + 2]])
    return pair, assignment, parameters, positive, clocks.catalog(bodies), offset


def controls():
    rng = random.Random(SEED)
    summary = []
    for trial in range(24):
        pair, assignment, parameters, pos, neg, offset = plant(rng, trial)
        _, grades, pos_score = scan(pos, verify=True)
        inferred, yes = grade_candidate(pair, pos, assignment, verify=True)
        alternate, no = grade_candidate(pair, neg, assignment)
        _, _, neg_score = scan(neg, verify=True)
        assert inferred == parameters == alternate and yes[0] == "exact" and pos_score == 1
        assert any(p == pair and order == assignment and g[0] == "exact" for p, order, _, g in grades)
        assert no[0] == "destination" and no[1][2] == (0, offset)
        assert all(expected == seen for _, _, _, expected, seen in no[2])
        summary.append({"pair": pair, "assignment": assignment, "correct_scale": parameters[1][0],
                        "altered_tail_offset": offset - 8, "negative_matching": neg_score,
                        "positive_passing_settings": sum(g[0] == "exact" for _, _, _, g in grades)})
    return summary


def ambiguity():
    rng = random.Random(AMBIGUITY_SEED)
    count = 0
    signatures = tuple(replay.SOURCES[leg] for leg in (1, 0))
    expected = []
    for leg in signatures:
        expected.extend(leg)
    expected = tuple(expected)
    canonical = tuple(expected.index(token) for token in expected)
    for _ in range(4096):
        chart = dict(zip(screen.TOKENS, rng.sample(range(83), 17)))
        left, right = (tuple(chart[token] for token in source) for source in replay.SOURCES)
        delta = (chart["si"] - chart["se"]) % 83
        predicted_values = {chart["se"], chart["mi"], (chart["mi"] - delta) % 83,
                            *((left[j] - j * delta) % 83 for j in range(2, 16))}
        permitted = []
        for slope in range(83):
            if (left[1] - slope) % 83 != right[0]:
                continue
            observed_values = tuple((x - j * slope) % 83 for seq in (left, right) for j, x in enumerate(seq))
            if tuple(observed_values.index(value) for value in observed_values) == canonical:
                permitted.append(slope)
                assert [tuple((observed_values[16 * leg + j] + slope * j) % 83 for j in range(16))
                        for leg in range(2)] == [left, right]
        assert permitted == ([delta] if len(predicted_values) == 17 else [])
        count += bool(permitted)
    return count


def main():
    start, begin = screen.utc(), perf_counter()
    plants = controls()
    alternatives = ambiguity()
    hashes = {}
    bodies = eye_bodies(hashes)
    physical = replay.physical_bodies()
    assert bodies == {panel: tuple(cell[-1] for cell in group) for panel, group in physical.items()}
    atlas = passages(hashes)
    registered = {setting.legs for setting in screen.menu(atlas)}
    windows = clocks.catalog(bodies)
    hits, grades, score = scan(windows, verify=True, physical=physical)
    flat_head_counts = Counter(panel for (panel, _), v in windows.items() if not any(curvature(v[2:8])))
    candidate_pairs = sum((len(x) - 15) * (len(y) - 15)
                          for x, y in combinations(bodies.values(), 2))
    rng = random.Random(NULL_SEED)
    null = []
    for _ in range(DRAWS):
        surrogate = clocks.catalog(clocks.relabel(rng, bodies))
        matches, checks, value = scan(surrogate)
        null.append([len(matches), Counter(g[0] for _, _, _, g in checks), value])
    tail = 1 + sum(value >= score for _, _, value in null)
    negatives = sum(bool(plant["negative_matching"]) for plant in plants)
    screen.write_receipt("scaling.json", {
        "start": start, "end": screen.utc(), "seconds": perf_counter() - begin, "inputs": hashes,
        "plant_seed": SEED, "plants": plants, "plant_negative_anywhere": negatives,
        "ambiguity_seed": AMBIGUITY_SEED, "ambiguous": alternatives, "ambiguity_plants": 4096,
        "eye_menu": candidate_pairs * 2, "eye_suffix_candidates": len(hits),
        "eye_registered_suffix_candidates": sum(pair in registered for pair in hits),
        "eye_post_opening_suffix_candidates": sum(min(a[1], b[1]) >= 24 for a, b in hits),
        "flat_head_counts": flat_head_counts, "grades": grades, "eye_matching_size": score,
        "null_seed": NULL_SEED, "nulls": null, "inclusive_tail": [tail, DRAWS + 1],
        "lead": negatives <= 2 and score >= 2 and tail / (DRAWS + 1) <= .05,
    })
    print("seconds", perf_counter() - begin, "eye hits", len(hits),
          "eye stages", Counter(grade[0] for *_, grade in grades),
          "negative", negatives, "ambiguity", alternatives, "tail", tail)


if __name__ == "__main__":
    main()
