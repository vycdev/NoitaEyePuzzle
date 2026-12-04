"""Bound the number of edits for each supplied clause over all body intervals."""

import json
import random
from bisect import bisect_left
from collections import Counter, defaultdict
from itertools import permutations
from time import perf_counter

from scripts.work.W249.clipped import with_boundary_collapse
from scripts.work.W249.edit_extent import counts
from scripts.work.W249.replay import physical_corpus
from scripts.work.W249.screen import OUT, PANELS, csv_corpus, source_templates


def sorted_overlap(left, right):
    return sum(min(a, b) for a, b in zip(left, right))


def layers(frequencies):
    return tuple(sum(count >= level for count in frequencies) for level in range(1, max(frequencies, default=0) + 1))


def replay_overlap(left_levels, right_frequencies):
    return sum(min(size, sum(count >= level for count in right_frequencies))
               for level, size in enumerate(left_levels, 1))


def practice(clauses):
    rng = random.Random(202612049249)
    for _ in range(256):
        plain = Counter(rng.randrange(4) for _ in range(rng.randrange(1, 9)))
        cipher = Counter(rng.randrange(5) for _ in range(rng.randrange(1, 9)))
        inventory = tuple(cipher) + tuple(range(20, 20 + len(plain)))
        brute = max(sum(min(n, cipher[glyph]) for n, glyph in zip(plain.values(), order))
                    for order in permutations(inventory, len(plain)))
        left, right = sorted(plain.values(), reverse=True), sorted(cipher.values(), reverse=True)
        assert sorted_overlap(left, right) == brute == replay_overlap(layers(left), right)

    cases = []
    for form, arm, source in clauses:
        for _ in range(4):
            palette = rng.sample(range(83), 83)
            symbols = sorted(set(source))
            chart = dict(zip(symbols, palette))
            encoded = tuple(chart[c] for c in source)
            inverse = {v: c for c, v in chart.items()}
            assert tuple(inverse[v] for v in encoded) == tuple(source)
            replacement, insertion = palette[len(symbols):len(symbols) + 2]
            at = rng.randrange(1, len(encoded) - 1)
            shuffled = list(encoded)
            rng.shuffle(shuffled)
            trials = {
                "unchanged": (encoded, 0),
                "one_substitution": (encoded[:at] + (replacement,) + encoded[at + 1:], 1),
                "one_deletion": (encoded[:at] + encoded[at + 1:], 1),
                "two_insertions": (encoded[:at] + (replacement, insertion) + encoded[at:], 2),
                "fixed_counts_permutation": (shuffled, 0),
            }
            grades = {}
            source_counts = counts(source)
            for name, (target, upper) in trials.items():
                target_counts = counts(target)
                matched = sorted_overlap(source_counts, target_counts)
                assert matched == replay_overlap(layers(source_counts), target_counts)
                bound = max(len(source), len(target)) - matched
                assert 0 <= bound <= upper
                grades[name] = bound
            cases.append({"spacing": form, "arm": arm, "bounds": grades})
    return cases


def all_intervals(clauses, bodies, physical):
    source_counts = [counts(source) for _, _, source in clauses]
    repeated = [(sorted_hist, layers(sorted_hist), len(source))
                for (_, _, source), sorted_hist in zip(clauses, source_counts)]
    lower = [float("inf")] * len(clauses)
    minima = [[] for _ in clauses]
    verified = 0
    for panel, (body, rebuilt) in enumerate(zip(bodies, physical)):
        assert len(body) == len(rebuilt)
        positions = defaultdict(list)
        for clock, glyph in enumerate(rebuilt):
            positions[glyph].append(clock)
        for start in range(len(body)):
            frequencies = Counter()
            observations = tuple((cells, bisect_left(cells, start)) for cells in positions.values())
            for end in range(start + 1, len(body) + 1):
                frequencies[body[end - 1]] += 1
                sorted_target = sorted(frequencies.values(), reverse=True)
                direct_target = [bisect_left(cells, end) - first for cells, first in observations]
                width = end - start
                assert sorted_target == sorted((n for n in direct_target if n), reverse=True)
                for i, (sorted_source, source_levels, length) in enumerate(repeated):
                    overlap = sorted_overlap(sorted_source, sorted_target)
                    assert overlap == replay_overlap(source_levels, direct_target)
                    bound = max(width, length) - overlap
                    if bound <= lower[i]:
                        if bound < lower[i]:
                            minima[i].clear()
                            lower[i] = bound
                        minima[i].append((panel, start, end))
                verified += 1
    return lower, minima, verified


def main():
    begin = perf_counter()
    variants = with_boundary_collapse(source_templates()[0])
    clauses = [(v.spacing, i, v.prefix + arm) for v in variants for i, arm in enumerate(v.arms)]
    controls = practice(clauses)
    records = csv_corpus()
    bodies = tuple(tuple(int(r["value"]) for r in panel[1:]) for panel in records)
    triangles = physical_corpus(records)
    physical = tuple(tuple(cell["value"] for cell in row[1:]) for row in triangles)
    lower, minima, verified = all_intervals(clauses, bodies, physical)
    assert verified == sum(len(body) * (len(body) + 1) // 2 for body in bodies)
    grades = []
    for (form, arm, text), bound, examples in zip(clauses, lower, minima):
        for panel, a, b in examples:
            assert bound == max(len(text), b - a) - sorted_overlap(counts(text), counts(physical[panel][a:b]))
            assert triangles[panel][a + 1]["index"] == a + 1 and triangles[panel][b]["index"] == b
        grades.append({"spacing": form, "arm": arm, "source_width": len(text), "minimum_edit_lower_bound": bound,
                       "minimizing_intervals": len(examples),
                       "widths": dict(sorted(Counter(b - a for _, a, b in examples).items())),
                       "examples": [{"panel": PANELS[p], "start": a, "stop": b} for p, a, b in examples[:16]]})
    record = {"verified_intervals_per_clause": verified, "toy_controls": 256, "practice": controls,
              "bounds": grades, "elapsed_seconds": perf_counter() - begin}
    OUT.with_name("multiset_bound.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"windows": verified, "limits": lower, "tied_positions": list(map(len, minima)),
                      "seconds": record["elapsed_seconds"]}))


if __name__ == "__main__":
    main()
