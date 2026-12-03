"""Certify exact edit counts and composition feasibility for the fixed subjects."""

import random
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from time import perf_counter

from scripts.work.W143 import plants, replay, screen


SEED = 202612031431
TINY_CASES = 160
OUTPUT = screen.RESULTS / "conflict_bounds.json"


def sites(bodies, width):
    return tuple(tuple(bodies[p][screen.SUBJECT + i] for i in range(width)) for p in screen.TRAIN)


def weighted_clauses(rows, subject, merge_copies):
    cells = [(index, glyph) for row in rows for index, glyph in enumerate(row)]
    if merge_copies:
        cells = sorted(set(cells))
    return Counter((glyph, subject[index]) for index, glyph in cells)


def maximum_retained(weights, cap):
    by_glyph = defaultdict(list)
    names = {letter: i for i, letter in enumerate(sorted({letter for _, letter in weights}))}
    for (glyph, letter), weight in weights.items():
        by_glyph[glyph].append((names[letter], weight))
    if cap is None:
        return sum(max(weight for _, weight in options) for options in by_glyph.values())

    states = {(0,) * len(names): 0}
    for options in by_glyph.values():
        updated = states.copy()
        for used, score in states.items():
            for index, weight in options:
                if used[index] < cap:
                    changed = used[:index] + (used[index] + 1,) + used[index + 1:]
                    updated[changed] = max(score + weight, updated.get(changed, 0))
        states = updated
    return max(states.values())


def witness_branch_minimum(weights, cap):
    edges = sorted(weights)

    @lru_cache(maxsize=None)
    def search(active):
        labels, aliases = defaultdict(list), defaultdict(list)
        for index in active:
            glyph, letter = edges[index]
            labels[glyph].append(index)
            aliases[letter].append(index)
        witness = next((options[:2] for options in labels.values() if len(options) >= 2), None)
        if witness is None and cap is not None:
            witness = next((options[:cap + 1] for options in aliases.values() if len(options) > cap), None)
        if witness is None:
            return 0
        return min(weights[edges[omit]] + search(tuple(index for index in active if index != omit))
                   for omit in witness)

    return search(tuple(range(len(edges))))


def related_positions(rows):
    width = len(rows[0])
    columns = [set(row[i] for row in rows) for i in range(width)]
    groups = []
    for index, labels in enumerate(columns):
        current = ([index], labels.copy())
        remainder = []
        for positions, other in groups:
            if labels & other:
                current[0].extend(positions)
                current[1].update(other)
            else:
                remainder.append((positions, other))
        remainder.append(current)
        groups = remainder
    return sorted(((tuple(sorted(positions)), sorted(labels)) for positions, labels in groups),
                  key=lambda cell: (-len(cell[0]), -len(cell[1]), cell[0]))


def arrangement_count(groups, subject, cap):
    weights = [(len(positions), len(glyphs)) for positions, glyphs in groups]
    letters = Counter(subject)
    positions_left = tuple(letters[letter] for letter in sorted(letters))
    cap = cap if cap is not None else sum(group[1] for group in weights)

    @lru_cache(maxsize=None)
    def count(index, to_place, aliases_left):
        if index == len(weights):
            return int(not any(to_place))
        width, weight = weights[index]
        total = 0
        for slot, remaining in enumerate(to_place):
            if width <= remaining and weight <= aliases_left[slot]:
                next_positions = to_place[:slot] + (remaining - width,) + to_place[slot + 1:]
                next_alias = aliases_left[:slot] + (aliases_left[slot] - weight,) + aliases_left[slot + 1:]
                total += count(index + 1, next_positions, next_alias)
        return total

    return count(0, positions_left, (cap,) * len(positions_left))


def unique_words(counts, prefix, width):
    if len(prefix) == width:
        yield prefix
        return
    for letter in counts:
        if counts[letter]:
            counts[letter] -= 1
            yield from unique_words(counts, prefix + letter, width)
            counts[letter] += 1


def literal_arrangement_count(rows, subject):
    offsets = defaultdict(set)
    for row in rows:
        for index, glyph in enumerate(row):
            offsets[glyph].add(index)
    position_pairs = sorted({pair for indices in offsets.values() for pair in combinations(sorted(indices), 2)})
    total, capped, uncapped = 0, 0, 0
    by_glyph = [min(indices) for indices in offsets.values()]
    for word in unique_words(Counter(subject), "", len(subject)):
        total += 1
        if any(word[left] != word[right] for left, right in position_pairs):
            continue
        uncapped += 1
        if max(Counter(word[index] for index in by_glyph).values()) <= 3:
            capped += 1
    return total, capped, uncapped


def inspect(rows, independent, subject):
    assert rows == independent
    groups = related_positions(rows)
    distinct_orders, cap_three, no_cap = literal_arrangement_count(independent, subject)
    assert arrangement_count(groups, subject, 3) == cap_three
    assert arrangement_count(groups, subject, None) == no_cap
    minima = {}
    for merge_copies in (False, True):
        weights = weighted_clauses(rows, subject, merge_copies)
        index_rows = (
            {(p, glyph) for row in independent for p, glyph in enumerate(row)} if merge_copies
            else [(p, glyph) for row in independent for p, glyph in enumerate(row)]
        )
        reference = Counter((glyph, subject[index]) for index, glyph in index_rows)
        assert weights == reference
        count = sum(weights.values())
        minima["site_deduplicated" if merge_copies else "panel_cells"] = {
            "observations": count,
            "cap_three": count - maximum_retained(weights, 3),
            "unbounded": count - maximum_retained(weights, None),
        }
        assert minima["site_deduplicated" if merge_copies else "panel_cells"]["cap_three"] == (
            witness_branch_minimum(reference, 3)
        )
        assert minima["site_deduplicated" if merge_copies else "panel_cells"]["unbounded"] == (
            witness_branch_minimum(reference, None)
        )
    return {
        "subject": subject,
        "distinct_training_windows": len(set(rows)),
        "minimum_omissions": minima,
        "position_components_relative_to_subject": groups,
        "arrangements": {"distinct_examined": distinct_orders, "cap_three": cap_three, "unbounded": no_cap},
    }


def brute_omissions(weights, cap):
    clauses = list(weights.elements())
    for kept in range(len(clauses), -1, -1):
        if any(replay.consistent(candidate, cap) for candidate in combinations(clauses, kept)):
            return len(clauses) - kept
    raise AssertionError("The empty set has no conflicts.")


def controls():
    rng = random.Random(SEED)
    for _ in range(TINY_CASES):
        width = rng.randint(3, 6)
        rows = [tuple(rng.randrange(7) for _ in range(width)) for _ in range(2)]
        subject = "".join(rng.choices("ABC", k=width))
        inspect(rows, rows, subject)
        groups = related_positions(rows)
        for cap in (1, 2):
            count = 0
            for word in unique_words(Counter(subject), "", width):
                if replay.consistent([(glyph, word[i]) for row in rows for i, glyph in enumerate(row)], cap):
                    count += 1
            assert arrangement_count(groups, subject, cap) == count
            for dedup in (False, True):
                weights = weighted_clauses(rows, subject, dedup)
                assert brute_omissions(weights, cap) == witness_branch_minimum(weights, cap)
                assert brute_omissions(weights, cap) == sum(weights.values()) - maximum_retained(weights, cap)

    plant_rng = random.Random(plants.SEED)
    for serial in range(plants.CASES):
        pair = screen.PAIRS[serial % len(screen.PAIRS)]
        chart = plants.chart_draw(plant_rng)
        bodies, text = plants.positive(pair, chart, plant_rng)
        plants.unrelated(bodies, text, chart, plant_rng)
        plants.switched(bodies, chart, plant_rng)
        reextracted = plants.audited_bodies(bodies, text, chart)
        record = inspect(sites(bodies, len(pair[0])), sites(reextracted, len(pair[0])), pair[0])
        assert record["minimum_omissions"]["panel_cells"]["cap_three"] == 0
        assert record["arrangements"]["cap_three"] > 0


def main():
    start = perf_counter()
    controls()
    control_time = perf_counter() - start
    eye = screen.eye_bodies()
    physical = replay.physical_eye()
    assert eye == physical
    reports = [
        inspect(sites(eye, len(subject)), sites(physical, len(subject)), subject)
        for subject in dict.fromkeys(pair[0] for pair in screen.PAIRS)
    ]
    report = {
        "controls": {"seed": SEED, "tiny_sheets": TINY_CASES, "positive_sheets": plants.CASES,
                     "seconds": control_time},
        "subject_offset": screen.SUBJECT,
        "subjects": reports,
        "seconds": perf_counter() - start,
    }
    screen.write_json(OUTPUT, report)
    for row in reports:
        print(row["subject"], row["minimum_omissions"], row["arrangements"])
    print(f"Conflict certificates in {report['seconds']:.3f} s")


if __name__ == "__main__":
    main()
