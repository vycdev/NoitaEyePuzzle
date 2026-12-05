"""Common-width certificate and bounded per-unit glyph replacement test."""
import itertools
import json
import time
from collections import Counter
from fractions import Fraction

from clipped import phase_grid
from distance import exact_dp, parts_at
from screen import RESULTS, load_eye, no_doubles, utc, write_json
from verify import read_physical_bodies


def fraction_cell(value):
    return [value.numerator, value.denominator]


def phase_minima(edits):
    result = {}
    for w, _, _, _, cost, _ in edits:
        result[w] = min(result.get(w, cost), cost)
    return result


def shared_widths(bodies, physical, distance, groups):
    catalog = {name: phase_minima(distance[f"{name}:body"]["profile"]) for name in bodies}
    output = []
    for group in groups:
        panels = group["panels"]
        menu = sorted(set.intersection(*(set(catalog[panel]) for panel in panels)))
        assert menu == list(range(1, min(len(bodies[panel]) for panel in panels) // 2 + 1))
        totals = {}
        worst = {}
        for width in menu:
            cells = [catalog[panel][width] for panel in panels]
            totals[width] = sum(cells)
            worst[width] = max(Fraction(cost, len(bodies[panel])) for panel, cost in zip(panels, cells))
        best_total, best_worst = min(totals.values()), min(worst.values())
        total_widths = [width for width in menu if totals[width] == best_total]
        worst_widths = [width for width in menu if worst[width] == best_worst]

        fractions = {panel: {w: Fraction(cost, len(bodies[panel])) for w, cost in catalog[panel].items()}
                     for panel in panels}
        cutoffs = sorted({value for costs in fractions.values() for value in costs.values()})
        for cutoff in cutoffs:
            support = [set(w for w, value in fractions[panel].items() if value <= cutoff) for panel in panels]
            joint = sorted(set.intersection(*support))
            if joint:
                assert cutoff == best_worst and joint == worst_widths
                break
        for width in set(total_widths + worst_widths):
            for panel in panels:
                word = physical[panel]
                values = [len(word) - exact_dp(parts_at(word, *phase), width)
                          for phase in phase_grid(len(word)) if phase[0] == width]
                assert catalog[panel][width] == min(values)
        output.append({
            "panels": panels, "best_total": best_total, "total_widths": total_widths,
            "best_worst": fraction_cell(best_worst), "worst_widths": worst_widths,
            "independent_total": sum(min(catalog[panel].values()) for panel in panels),
            "independent_worst": fraction_cell(max(min(catalog[panel].values()) / Fraction(len(bodies[panel]))
                                                    for panel in panels)),
            "full_profile": [[w, totals[w], *fraction_cell(worst[w])] for w in menu],
        })
    return output


def prospective_bags(anchor, universe, radius):
    yield anchor
    labels = sorted(anchor)
    for count in range(1, radius + 1):
        for removed in itertools.combinations_with_replacement(labels, count):
            subtract = Counter(removed)
            if subtract - anchor:
                continue
            remaining = anchor - subtract
            possible = [glyph for glyph in universe if glyph not in removed]
            for added in itertools.combinations_with_replacement(possible, count):
                yield remaining + Counter(added)


def precise_candidate(word, phase, radius):
    width, head, k, _ = phase
    full = [Counter(word[head + i * width:head + (i + 1) * width]) for i in range(k)]
    edges = [Counter(word[:head]), Counter(word[head + k * width:])]
    # A previously unseen glyph has zero contribution to every observed piece.
    universe = sorted(set(word)) + [max(word) + 1]
    attempts = 0
    for target in prospective_bags(full[0], universe, radius):
        attempts += 1
        if any(edge - target for edge in edges):
            continue
        if all(sum((piece - target).values()) <= radius for piece in full):
            return sorted(target.items()), attempts
    return None, attempts


def sorted_difference(first, second):
    matched = 0
    i, j = 0, 0
    while i < len(first) and j < len(second):
        a, b = first[i], second[j]
        matched += a == b
        i += a <= b
        j += b <= a
    return len(first) - matched


def pair_bound(word, phase, radius):
    width, head, k, _ = phase
    blocks = [word[head + i * width:head + (i + 1) * width] for i in range(k)]
    vectors = list(map(Counter, blocks))
    sorted_blocks = list(map(sorted, blocks))
    for i, j in itertools.combinations(range(k), 2):
        gap = sum((vectors[i] - vectors[j]).values())
        assert gap == sorted_difference(sorted_blocks[i], sorted_blocks[j])
        if gap > 2 * radius:
            return [i, j, gap]
    return None


def brute(word, phase, radius):
    w, h, k, _ = phase
    parts = [list(word[h + j * w:h + (j + 1) * w]) for j in range(k)]
    edges = [word[:h], word[h + k * w:]]
    alphabet = sorted(set(word) | {max(word) + 1})
    for target in itertools.combinations_with_replacement(alphabet, w):
        if any(sorted_difference(sorted(edge), target) for edge in edges):
            continue
        if all(sorted_difference(sorted(part), target) <= radius for part in parts):
            return True
    return False


def verify_bag(word, phase, radius, bag):
    w, h, k, t = phase
    target = sorted(glyph for glyph, count in bag for _ in range(count))
    assert len(target) == w
    assert all(sorted_difference(sorted(word[h + i * w:h + (i + 1) * w]), target) <= radius
               for i in range(k))
    assert sorted_difference(sorted(word[:h]), target) == 0
    assert sorted_difference(sorted(word[len(word) - t:]), target) == 0


def word_controls():
    tests = Counter()
    for alphabet, limit in ((2, 10), (3, 7)):
        for n in range(limit + 1):
            for word in itertools.product(range(alphabet), repeat=n):
                for phase in phase_grid(n):
                    for radius in (1, 2):
                        if phase[0] < 2 * radius + 1:
                            continue
                        tests[alphabet, radius] += 1
                        target, _ = precise_candidate(word, phase, radius)
                        assert bool(target) == brute(word, phase, radius)
                        if target:
                            assert not pair_bound(word, phase, radius)
                            verify_bag(word, phase, radius, target)
    return [[*key, count] for key, count in sorted(tests.items())]


def plants():
    base = json.loads((RESULTS / "plants.json").read_text())
    clipped = json.loads((RESULTS / "clipped.json").read_text())["plants"]
    nchecked = 0
    for original, row in zip(base, clipped):
        p, h, k, t, _ = row["target"]
        word = original["positive"]
        fresh = sorted(set(range(83)) - set(word))
        assert len(fresh) >= max(2 * p, 2 * k)
        target = sorted(Counter(word[:p]).items())
        positive = word[-h:] + word + word[:t]
        negative = positive[:h] + fresh[:2 * p] + positive[h + 2 * p:]
        for radius in (1, 2):
            altered = positive.copy()
            for block in range(k):
                for cell in range(1, radius + 1):
                    altered[h + block * p + cell] = fresh[block * radius + cell - 1]
            assert no_doubles(altered) and no_doubles(negative)
            phase = (p, h, k, t)
            verify_bag(altered, phase, radius, target)
            computed, _ = precise_candidate(altered, phase, radius)
            assert computed and not pair_bound(altered, phase, radius)
            verify_bag(altered, phase, radius, computed)
            assert pair_bound(negative, phase, radius) == [0, 1, p]
            nchecked += 2
    return nchecked


def eye_arm(bodies, physical, spans, distance):
    result = {}
    for name, (panel, lo, hi) in spans.items():
        word = bodies[panel][lo:hi]
        native = physical[panel][lo:hi]
        assert word == native
        arms = {}
        for radius in (1, 2):
            stats = Counter()
            passed = []
            for p, h, k, t, edits, _ in distance[name]["profile"]:
                if p < 2 * radius + 1:
                    continue
                phase = (p, h, k, t)
                stats["placements"] += 1
                pair = pair_bound(native, phase, radius)
                if pair:
                    stats["pair_failure"] += 1
                if edits > k * radius:
                    stats["sum_failure"] += 1
                if pair or edits > k * radius:
                    continue
                # Independently check the exact total and the candidate transfers.
                assert len(word) - exact_dp(parts_at(native, *phase), p) == edits
                target, attempts = precise_candidate(word, phase, radius)
                stats["enumerated_placements"] += 1
                stats["enumerated_bags"] += attempts
                if target:
                    verify_bag(native, phase, radius, target)
                    passed.append({"phase": phase, "target": target})
            arms[str(radius)] = {"counts": dict(stats), "survivors": passed}
        result[name] = arms
    return result


def main():
    start = utc()
    t0 = time.perf_counter()
    tiny = word_controls()
    planted = plants()
    t1 = time.perf_counter()
    bodies, spans = load_eye()
    physical, _ = read_physical_bodies()
    assert bodies == physical
    distance = json.loads((RESULTS / "distance.json").read_text())["eye"]
    groups = json.loads((RESULTS / "eye.json").read_text())["body_intersections"]
    common = shared_widths(bodies, physical, distance, groups)
    eye = eye_arm(bodies, physical, spans, distance)
    t2 = time.perf_counter()
    write_json("shared_budget.json", {"utc_start": start, "utc_end": utc(), "common": common, "eye": eye,
                                     "tiny": tiny, "plants": planted, "controls_seconds": t1 - t0,
                                     "eye_seconds": t2 - t1})
    print("shared totals and minimax", [(row["panels"], row["best_total"], row["best_worst"]) for row in common])
    for radius in ("1", "2"):
        totals = Counter()
        for row in eye.values():
            totals.update(row[radius]["counts"])
            totals["survivors"] += len(row[radius]["survivors"])
        print(radius, dict(totals))


if __name__ == "__main__":
    main()
