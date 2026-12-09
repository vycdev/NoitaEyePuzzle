"""Fit stable directed role pairs with a training deletion budget."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
import json
from math import comb
import time

from balance import BULK, HEADER, persist
from omission_fit import bounded_menu, heldout


COMPLETE_CAP = 100_000_000


def symbol_positions(tapes, alphabet):
    indices = range(len(alphabet))
    lookup = dict(zip(alphabet, indices))
    result = []
    for tape in tapes:
        body = [[] for _ in indices]
        for position, symbol in enumerate(tape):
            body[lookup[symbol]].append(position)
        result.append(body)
    return result


def exact_groups(tapes):
    order = list(dict.fromkeys(symbol for tape in tapes for symbol in tape))
    margins = list(map(Counter, tapes))
    # No field can carry because the counts of disjoint labels sum to body length or less.
    width = max(map(len, tapes)).bit_length()
    vectors = [sum(counts[label] << (i * width) for i, counts in enumerate(margins)) for label in order]
    groups = defaultdict(list)
    for indices in combinations(range(len(order)), 3):
        a, b, c = indices
        mask = (1 << a) | (1 << b) | (1 << c)
        groups[vectors[a] + vectors[b] + vectors[c]].append((indices, mask))
    return order, groups


def complete_fit(training):
    order, groups = exact_groups(training)
    comparisons = sum(comb(len(group), 2) for group in groups.values())
    if comparisons > COMPLETE_CAP:
        return None, {"capped": True, "comparisons": comparisons}
    positions = symbol_positions(training, order)

    @lru_cache(maxsize=16384)
    def locate(body, role):
        return sorted(p for label in role for p in positions[body][label])

    def matching(first, last):
        total = 0
        for body in range(len(training)):
            starts = locate(body, first)
            ends = locate(body, last)
            if any(not 2 <= b - a <= 4 for a, b in zip(starts, ends)):
                return None
            if any(b >= a for b, a in zip(ends, starts[1:])):
                return None
            total += len(starts)
        return total

    fit = ((), ())
    best = None
    original = 0
    admitted = 0
    for group in groups.values():
        for (one, mask1), (two, mask2) in combinations(group, 2):
            if mask1 & mask2:
                continue
            original += 2
            # The first projected token in the training tapes must belong to A.
            assert one[0] < two[0]
            count = matching(one, two)
            if count is not None:
                admitted += 1
                rank = -count, 0, one, two
                if best is None or rank < best:
                    best = rank
                    fit = tuple(order[i] for i in one), tuple(order[i] for i in two)
    meta = {"capped": False, "comparisons": comparisons, "menu": original, "admitted": admitted,
            "matches": -best[0] if best else 0, "discards": 0}
    return fit, meta


def longest_disjoint(starts, ends):
    matched = 0
    cursor = -1
    index = 0
    for last in ends:
        lo = max(last - 4, cursor + 1)
        while index < len(starts) and starts[index] < lo:
            index += 1
        if index < len(starts) and starts[index] <= last - 2:
            index += 1
            cursor = last
            matched += 1
    return matched


def partial_fit(training):
    order, triples, pairs = bounded_menu(training)
    positions = symbol_positions(training, order)

    @lru_cache(maxsize=8192)
    def locate(body, role):
        return sorted(p for label in role for p in positions[body][label])

    fit = ((), ())
    best = None
    admitted = 0
    for i, j in pairs:
        for first, last in ((triples[i], triples[j]), (triples[j], triples[i])):
            unmatched = matched = 0
            for body in range(len(training)):
                starts = locate(body, first)
                ends = locate(body, last)
                found = longest_disjoint(starts, ends)
                matched += found
                unmatched += len(starts) + len(ends) - 2 * found
                if unmatched > 2:
                    break
            else:
                admitted += 1
                rank = -matched, unmatched, first, last
                if best is None or rank < best:
                    best = rank
                    fit = tuple(order[index] for index in first), tuple(order[index] for index in last)
    meta = {"capped": False, "menu": 2 * len(pairs), "admitted": admitted,
            "matches": -best[0] if best else 0, "discards": best[1] if best else 0}
    return fit, meta


def fit_record(item):
    suffixes = [tape[HEADER:] for tape in item["tapes"]]
    fit, details = partial_fit(suffixes[:6]) if item["bounded"] else complete_fit(suffixes[:6])
    if fit is None:
        return details
    hit = heldout(suffixes[6:], (fit, details["matches"], details["menu"]))
    return {**hit, **details}


def main():
    start = time.monotonic()
    blob = (BULK / "coverage_confirm_tapes.json").read_bytes()
    observations = {ticket: fit_record(item) for ticket, item in json.loads(blob).items()}
    digest = persist("coverage_confirm", blob, observations)
    print(f"{len(observations)} geometry fits, {sum(x['capped'] for x in observations.values())} caps, "
          f"{digest}, {time.monotonic() - start:.3f} s")


if __name__ == "__main__":
    main()
