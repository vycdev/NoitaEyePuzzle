"""Order-free edit-distance certificates for the literal W402 seam and photo head."""

import json
import random
import sys
from collections import Counter
from functools import lru_cache
from itertools import permutations
from time import perf_counter

from aligned import certified_matching
from screen import (DIAL, FIRST, OUT, PANELS, PHOTO, SECOND, all_sites, draw_chart, emit, equality_pairs,
                    physical_sites, read_inputs, teach)

BUDGET = 4
MAX_GAP = 3


def frequency_levels(counts):
    return tuple(sum(value >= level for value in counts) for level in range(1, max(counts, default=0) + 1))


def separate_matches(source, observed):
    sources, glyphs = list(source.values()), list(observed.values())
    paired = sum(min(a, b) for a, b in zip(sorted(sources, reverse=True), sorted(glyphs, reverse=True)))
    layered = sum(min(a, b) for a, b in zip(frequency_levels(sources), frequency_levels(glyphs)))
    assert paired == layered
    return paired


def joint_matches(sources, observed):
    tokens = sorted(set(sources[0]) | set(sources[1]))
    values = sorted(set(observed[0]) | set(observed[1]))
    weights = [[sum(min(source[letter], counts[glyph]) for source, counts in zip(sources, observed))
                for glyph in values] for letter in tokens]
    return certified_matching(weights)


def tiny_maximum(sources, observed):
    """Exhaustive enumeration independent of rank pairing or assignment augmentation."""
    tokens = sorted({key for side in sources for key in side})
    labels = sorted({key for side in observed for key in side})
    labels.extend(range(100, 100 + max(0, len(tokens) - len(labels))))
    optimum = 0
    for assigned in permutations(labels, len(tokens)):
        weights = []
        for source, counts in zip(sources, observed):
            quota = counts.copy()
            count = 0
            for token, label in zip(tokens, assigned):
                for _ in range(source[token]):
                    if quota[label]:
                        count += 1
                        quota[label] -= 1
            weights.append(count)
        optimum = max(optimum, sum(weights))
    return optimum


def width_combinations():
    return [(len(FIRST) + change1, len(SECOND) + change2)
            for change1 in range(-BUDGET, BUDGET + 1) for change2 in range(-BUDGET, BUDGET + 1)
            if abs(change1) + abs(change2) <= BUDGET]


def shift_counts(values, shift):
    return Counter((value - shift) % 83 for value in values)


def levenshtein(first, second):
    previous = list(range(len(second) + 1))
    for i, a in enumerate(first, 1):
        row = [i]
        for j, b in enumerate(second, 1):
            row.append(min(row[-1] + 1, previous[j] + 1, previous[j - 1] + (a != b)))
        previous = row
    return previous[-1]


def edit(text, operation, index, label):
    if operation == "insert":
        return text[:index] + (label,) + text[index:]
    if operation == "delete":
        return text[:index] + text[index + 1:]
    return text[:index] + (label,) + text[index + 1:]


def bound_pair(first, second, observed_first, observed_second, shift):
    budget_total = max(len(first), len(observed_first)) + max(len(second), len(observed_second))
    sources = (Counter(first), Counter(second))
    observed = (Counter(observed_first), shift_counts(observed_second, shift))
    separate = budget_total - sum(separate_matches(source, glyphs) for source, glyphs in zip(sources, observed))
    shared = budget_total - joint_matches(sources, observed)
    assert separate <= shared
    return separate, shared


def controls(rng):
    tiny = Counter()
    for i in range(96):
        sources = tuple(Counter(rng.choices("ABCD"[:1 + (i + phase) % 4], k=1 + (i + phase) % 9)) for phase in (0, 3))
        observed = tuple(Counter(rng.choices(range(1 + (i + phase) % 4), k=1 + (i + phase) % 8)) for phase in (1, 5))
        for source, glyphs in zip(sources, observed):
            assert separate_matches(source, glyphs) == tiny_maximum((source,), (glyphs,))
        assert joint_matches(sources, observed) == tiny_maximum(sources, observed)
        tiny["passed"] += 1
        tiny["different_lengths"] += any(sum(source.values()) != sum(glyphs.values())
                                         for source, glyphs in zip(sources, observed))

    records = []
    ops = ("insert", "delete", "substitute")
    for i in range(24):
        shift = i % 2
        chart = draw_chart(FIRST + SECOND, rng)
        encoded = [emit(FIRST, chart), emit(SECOND, chart, shift)]
        modified = encoded.copy()
        plan = []
        for j in range(i % 5):
            op = ops[(i // 5 + j) % len(ops)]
            leg = j % 2
            position = rng.randrange(len(modified[leg]) + (op == "insert"))
            label = rng.choice([glyph for glyph in DIAL if op != "substitute" or modified[leg][position] != glyph])
            modified[leg] = edit(modified[leg], op, position, label)
            plan.append(op)
        exact = sum(levenshtein(a, b) for a, b in zip(encoded, modified))
        separate, shared = bound_pair(FIRST, SECOND, *modified, shift)
        assert separate <= shared <= exact <= len(plan) <= BUDGET
        records.append({"control": "positive", "shift": shift, "operations": plan, "order_free_separate": separate,
                        "order_free_shared": shared, "known_chart_levenshtein": exact})

        matched_disjoint = dict(zip(dict.fromkeys(SECOND), rng.sample(sorted(set(DIAL) - set(chart.values())), len(set(SECOND)))))
        separate, shared = bound_pair(FIRST, SECOND, encoded[0], emit(SECOND, matched_disjoint, shift), shift)
        assert separate == 0 and shared > BUDGET
        records.append({"control": "disjoint-chart", "shift": shift, "order_free_separate": separate,
                        "order_free_shared": shared})

        singles = [tuple(rng.sample(DIAL, len(stencil))) for stencil in (FIRST, SECOND)]
        separate, shared = bound_pair(FIRST, SECOND, *singles, shift)
        theoretical = len(FIRST) - len(set(FIRST)) + len(SECOND) - len(set(SECOND))
        assert separate == theoretical and shared >= theoretical
        records.append({"control": "singletons", "shift": shift, "order_free_separate": separate,
                        "order_free_shared": shared})
    return tiny, records


def add_example(record, value, sample):
    if record["min_bound"] is None or value < record["min_bound"]:
        record["min_bound"] = value
        record["first_at_minimum"] = sample


def main(start_utc):
    started = perf_counter()
    rng = random.Random("W402:indel-bound:v1")
    tiny, planted = controls(rng)
    eye, reference, tags, lengths = read_inputs()
    source_counts = [Counter(stencil) for stencil in (FIRST, SECOND, PHOTO)]

    @lru_cache(maxsize=None)
    def single_bound(leg, panel, start, width):
        source = source_counts[leg]
        source_width = sum(source.values())
        labels = Counter(eye[panel][start:start + width])
        assert labels == Counter(reference[panel][start:start + width])
        return max(source_width, width) - separate_matches(source, labels)

    scopes = {name: {"seen": 0, "min_bound": None, "histogram": Counter(), "separate_survivors": 0,
                     "shared_survivors": [0, 0]} for name in ("all", "native", "registered")}
    survivors = []
    shapes = []
    for len_a, len_b in width_combinations():
        actual = all_sites(tags, len_a, len_b)
        replayed = physical_sites(lengths, len_a, len_b)
        assert actual == replayed
        native = {(s.panel, s.left_start, s.gap) for s in replayed if s.left_start >= 2}
        registered = {(s.panel, s.left_start, s.gap) for s in replayed if s.join < 2 and s.left_start >= 2}
        positions = [(panel, start, gap) for panel, body in enumerate(eye)
                     for start in range(2, len(body) - len_a - len_b + 1)
                     for gap in range(min(MAX_GAP, len(body) - len_a - len_b - start) + 1)]
        expected = sum(max(0, len(body) - len_a - len_b - gap - 1) for body in reference for gap in range(MAX_GAP + 1))
        assert expected == len(positions) and native <= set(positions)
        shapes.append({"widths": [len_a, len_b], "all": len(positions), "native": len(native), "registered": len(registered)})
        for panel, start, gap in positions:
            right_start = start + len_a + gap
            pair = (panel, start, gap)
            loose = single_bound(0, panel, start, len_a) + single_bound(1, panel, right_start, len_b)
            included = ["all"]
            if pair in native:
                included.append("native")
            if pair in registered:
                included.append("registered")
            sample = {"panel": PANELS[panel], "spans": [[start, start + len_a], [right_start, right_start + len_b]],
                      "gap": gap}
            for name in included:
                row = scopes[name]
                row["seen"] += 1
                row["histogram"][loose] += 1
                add_example(row, loose, sample)
            if loose > BUDGET:
                continue
            first = eye[panel][start:start + len_a]
            second = eye[panel][right_start:right_start + len_b]
            shared_bounds = []
            for shift in (0, 1):
                separate, shared = bound_pair(FIRST, SECOND, first, second, shift)
                assert separate == loose
                shared_bounds.append(shared)
            for name in included:
                scopes[name]["separate_survivors"] += 1
                for shift, shared in enumerate(shared_bounds):
                    scopes[name]["shared_survivors"][shift] += shared <= BUDGET
            survivors.append({**sample, "separate_bound": loose, "shared_bounds": shared_bounds})

    photo = {"seen": 0, "exact_width_seen": 0, "min_bound": None, "histogram": Counter(),
             "within_four": 0, "width_18_exact_calls": [], "small_bound_by_width": Counter()}
    for width in range(len(PHOTO) - BUDGET, len(PHOTO) + BUDGET + 1):
        for panel, body in enumerate(eye):
            for start in range(2, len(body) - width + 1):
                bound = single_bound(2, panel, start, width)
                photo["seen"] += 1
                photo["histogram"][bound] += 1
                sample = {"panel": PANELS[panel], "span": [start, start + width], "width": width}
                add_example(photo, bound, sample)
                if bound <= BUDGET:
                    photo["within_four"] += 1
                    photo["small_bound_by_width"][width] += 1
                if width == len(PHOTO):
                    photo["exact_width_seen"] += 1
                    observed = body[start:start + width]
                    forward, inverse, conflict = teach(PHOTO, observed)
                    assert (conflict is None) == (equality_pairs(PHOTO) == equality_pairs(reference[panel][start:start + width]))
                    if conflict is None:
                        decoded = "".join(inverse[glyph] for glyph in observed)
                        assert decoded == PHOTO and tuple(forward[letter] for letter in decoded) == observed
                        photo["width_18_exact_calls"].append({**sample, "read": decoded})

    payload = {"start_utc": start_utc, "runtime_seconds": perf_counter() - started, "scopes": scopes,
               "width_shapes": shapes, "photo": photo, "tiny_controls": tiny, "full_controls": planted,
               "separate_survivors": survivors, "cached_single_leg_intervals": single_bound.cache_info().currsize}
    (OUT / "indels.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: payload[key] for key in ("runtime_seconds", "scopes", "photo", "tiny_controls",
                                                 "cached_single_leg_intervals")}, indent=2))


if __name__ == "__main__":
    main(sys.argv[1])
