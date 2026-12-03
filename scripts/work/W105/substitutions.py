"""Certify a lower bound on fixed-length digit repairs to the narrow framing."""

from collections import Counter
from functools import cache
from itertools import combinations, product
import json
from operator import add
import random

import cut_model as model
import run


CAP = 30


def counts_from_row_spans(digits, width, phase, radix=5):
    counts = [0] * radix**3
    for start in range(-phase, len(digits), 3 * width):
        begin = max(0, -start)
        end = min(width, len(digits) - start - 2 * width)
        for column in range(begin, end):
            p = start + column
            word = (digits[p] * radix + digits[p + width]) * radix + digits[p + 2 * width]
            counts[word] += 1
    return tuple(counts)


def counts_from_digit_addresses(digits, width, phase, radix=5):
    slots = {}
    for position, digit in enumerate(digits, phase):
        block, within = divmod(position, width * 3)
        row, column = divmod(within, width)
        slots.setdefault((block, column), {})[row] = digit
    complete = Counter(
        col[0] * radix**2 + col[1] * radix + col[2]
        for col in slots.values() if len(col) == 3
    )
    return tuple(complete[word] for word in range(radix**3))


def missed_sorted(counts, cap):
    return sum(sorted(counts)[:-cap])


def histogram_summary(counts, cap):
    multiplicities = Counter(c for c in counts if c)
    remaining = sum(c * n for c, n in multiplicities.items())
    for count in sorted(multiplicities, reverse=True):
        take = min(cap, multiplicities[count])
        remaining -= count * take
        cap -= take
        if not cap:
            break
    return remaining, sum(multiplicities.values())


def missed_histogram(counts, cap):
    return histogram_summary(counts, cap)[0]


def best_partition(singles, pairs):
    @cache
    def choices(remaining):
        if not remaining:
            return 0, ()
        first, *rest = remaining
        best, tail = choices(tuple(rest))
        answer = best + singles[first], ((first,),) + tail
        for offset, second in enumerate(rest):
            previous, tail = choices(tuple(rest[:offset] + rest[offset + 1:]))
            option = previous + pairs[first, second], ((first, second),) + tail
            if option[0] > answer[0]:
                answer = option
        return answer

    return choices(tuple(range(len(singles))))


def partitions(remaining):
    if not remaining:
        yield ()
        return
    first, *rest = remaining
    for tail in partitions(rest):
        yield ((first,),) + tail
    for second in rest:
        for tail in partitions([i for i in rest if i != second]):
            yield ((first, second),) + tail


def score_width(bodies, width, budget):
    tables = []
    singles = []
    for digits in bodies:
        body = []
        min_single = len(digits)
        for phase in range(3 * width):
            budget.check()
            counts = counts_from_row_spans(digits, width, phase)
            assert counts == counts_from_digit_addresses(digits, width, phase)
            missed = missed_sorted(counts, CAP)
            assert missed == missed_histogram(counts, CAP)
            min_single = min(min_single, missed)
            support = sum(1 << word for word, count in enumerate(counts) if count)
            body.append((counts, support))
        tables.append(body)
        singles.append(min_single)

    pairs = {}
    pair_supports = {}
    for first, second in combinations(range(len(bodies)), 2):
        best = len(bodies[first]) + len(bodies[second])
        smallest_union = 125
        for a, first_support in tables[first]:
            budget.check()
            for b, second_support in tables[second]:
                merged = tuple(map(add, a, b))
                missed = missed_sorted(merged, CAP)
                union_size = model.count_bits(first_support | second_support)
                assert (missed, union_size) == histogram_summary(merged, CAP)
                best = min(best, missed)
                smallest_union = min(smallest_union, union_size)
        assert best >= singles[first] + singles[second]
        pairs[first, second] = best
        pair_supports[first, second] = smallest_union

    matching_bound, groups = best_partition(singles, pairs)
    literal_bound = max(
        sum(singles[group[0]] if len(group) == 1 else pairs[group] for group in partition)
        for partition in partitions(list(range(len(bodies))))
    )
    assert matching_bound == literal_bound
    return {
        "width": width,
        "single_bounds": singles,
        "independent_body_bound": sum(singles),
        "pair_bounds": [
            {"bodies": group, "bound": bound, "minimum_forced_union": pair_supports[group]}
            for group, bound in pairs.items()
        ],
        "catalogue_pair_bound": max(pair_supports.values()),
        "pair_partition_bound": matching_bound,
        "maximizing_partition": groups,
    }


def controls(budget):
    tiny = 0
    for width in (2, 3):
        for raw in product(range(2), repeat=6):
            digits = bytes(raw)
            for phase in range(3 * width):
                counts = counts_from_row_spans(digits, width, phase, 2)
                assert counts == counts_from_digit_addresses(digits, width, phase, 2)
                for cap in (1, 2):
                    literal = min(
                        sum(counts[word] for word in range(8) if word not in catalogue)
                        for catalogue in combinations(range(8), cap)
                    )
                    assert literal == missed_sorted(counts, cap) == missed_histogram(counts, cap)
                    tiny += 1
    damaged = []
    for case, (width, edits) in enumerate(((2, 1), (7, 3), (15, 7), (21, 13), (28, 16), (32, 24))):
        budget.check()
        bodies, truth, _ = run.make_plants(70 + case, width, CAP)
        changed = [bytearray(body) for body in bodies]
        coordinates = [(body, i) for body, digits in enumerate(changed) for i in range(len(digits))]
        rng = random.Random(105970 + case)
        for body, i in rng.sample(coordinates, edits):
            changed[body][i] = (changed[body][i] + rng.randrange(1, 5)) % 5
        counts = [counts_from_row_spans(digits, width, phase)
                  for digits, phase in zip(changed, truth["phases"])]
        all_bodies = tuple(map(sum, zip(*counts)))
        bound = missed_sorted(all_bodies, CAP)
        assert bound == missed_histogram(all_bodies, CAP)
        observed_against_plant = sum(value for word, value in enumerate(all_bodies)
                                     if word not in truth["catalogue"])
        assert bound <= observed_against_plant <= edits
        run.check_witness(bodies, width, CAP, truth)
        damaged.append({"width": width, "injected": edits, "known_phase_discard_bound": bound,
                        "known_catalogue_missed": observed_against_plant})
    return {"tiny_cases": tiny, "injected_substitutions": damaged}


def main():
    previous = json.loads((run.RESULTS / "WIDER.json").read_text())
    primary = json.loads((run.RESULTS / "EYE.json").read_text())
    budget = model.Budget(1200 - previous["seconds_cpu_combined"])
    validation = controls(budget)
    bodies, hashes = run.load_eyes()
    assert primary["input_sha256"] == hashes
    rows = []
    for width in run.WIDTHS:
        try:
            row = score_width(bodies, width, budget)
        except model.Capped:
            break
        rows.append(row)
        print(width, row["independent_body_bound"], row["pair_partition_bound"], flush=True)

    result = {
        "controls": validation,
        "pair_offset_tests": 36 * sum((3 * row["width"])**2 for row in rows),
        "rows": rows,
        "unknown_widths": list(run.WIDTHS[len(rows):]),
        "seconds_cpu_followup": budget.elapsed(),
        "seconds_cpu_combined": previous["seconds_cpu_combined"] + budget.elapsed(),
    }
    run.save(run.RESULTS / "SUBSTITUTIONS.json", result)


if __name__ == "__main__":
    main()
