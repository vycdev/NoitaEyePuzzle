"""Exact reorder nulls and independent transition-only compatibility."""

import json
import random
import time
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from math import comb, factorial, prod

from prescript import (
    CSV_PATH, JSON_PATH, MENU, NAMES, OUTPUT, RESTARTS, SALUTATION, STARTS,
    TRANSITION, csv_bodies, make_plants, score_groups, utc_now,
)
from replay import physical_bodies


REORDER_OUTPUT = OUTPUT.with_name("reorders.json")
HEAD_COUNTS = Counter(SALUTATION)
NEEDED_COUNTS = sorted(HEAD_COUNTS.values())
TAIL_ORDERS = tuple(permutations(TRANSITION))


def no_double(tokens):
    return all(a != b for a, b in zip(tokens, tokens[1:]))


def first_occurrences(tokens):
    return tuple(tokens.index(c) for c in tokens)


def count_head_orders():
    total = factorial(len(SALUTATION)) // prod(map(factorial, HEAD_COUNTS.values()))
    # Apply inclusion–exclusion to the bonds between consecutive identical tokens.
    counts = tuple(HEAD_COUNTS.values())
    valid = 0
    for glued in product(*(range(n) for n in counts)):
        bonds = sum(glued)
        numerator = (-1) ** bonds * prod(comb(n - 1, k) for n, k in zip(counts, glued))
        valid += numerator * factorial(len(SALUTATION) - bonds) // prod(
            factorial(n - k) for n, k in zip(counts, glued)
        )
    return total, valid


def head_orders():
    """Enumerate distinct written head orders without labelling repeat tokens."""
    inventory = Counter(SALUTATION)
    prefix = []

    def visit():
        if len(prefix) == len(SALUTATION):
            yield tuple(prefix)
            return
        for letter in inventory:
            if inventory[letter]:
                inventory[letter] -= 1
                prefix.append(letter)
                yield from visit()
                prefix.pop()
                inventory[letter] += 1

    yield from visit()


def orders_for_head(head):
    counts = Counter(head)
    if sorted(counts.values()) != NEEDED_COUNTS:
        return
    sizes = sorted(set(NEEDED_COUNTS))
    letter_groups = [[c for c in HEAD_COUNTS if HEAD_COUNTS[c] == n] for n in sizes]
    glyph_groups = [[g for g in counts if counts[g] == n] for n in sizes]
    for orders in product(*(permutations(group) for group in letter_groups)):
        inverse = {
            glyph: letter
            for glyphs, letters in zip(glyph_groups, orders)
            for glyph, letter in zip(glyphs, letters)
        }
        yield tuple(inverse[glyph] for glyph in head), inverse


def orders_for_transition(tail, inverse):
    if len(set(tail)) != len(TRANSITION):
        return
    assigned = {index: inverse[glyph] for index, glyph in enumerate(tail) if glyph in inverse}
    if set(assigned.values()) != set(SALUTATION) & set(TRANSITION):
        return
    for unassigned in permutations(sorted(set(TRANSITION) - set(SALUTATION))):
        unused = iter(unassigned)
        yield tuple(assigned[index] if index in assigned else next(unused) for index in range(len(tail)))


def exact_reorders(bodies):
    support = defaultdict(lambda: defaultdict(list))
    for b, body in enumerate(bodies):
        for s in STARTS:
            head = body[s:s + len(SALUTATION)]
            for head_order, inverse in orders_for_head(head):
                for t in RESTARTS:
                    tail = body[t:t + len(TRANSITION)]
                    for tail_order in orders_for_transition(tail, inverse):
                        support[(head_order, tail_order)][head + tail].append((b, s, t))
    return support


def independent_reorders(physical):
    """Try all 720 transitions per relevant head order using equality signatures."""
    head_shapes = set()
    sites_by_shape = defaultdict(list)
    for b, body in enumerate(physical):
        for s, t in MENU:
            head = tuple(body[s + i] for i in range(len(SALUTATION)))
            tail = tuple(body[t + i] for i in range(len(TRANSITION)))
            head_shapes.add(first_occurrences(head))
            sites_by_shape[first_occurrences(head + tail)].append((head + tail, (b, s, t)))
    support = defaultdict(lambda: defaultdict(list))
    total = 0
    valid = 0
    head_candidates = 0
    for head in head_orders():
        total += 1
        valid += no_double(head)
        if first_occurrences(head) not in head_shapes:
            continue
        head_candidates += 1
        for tail in TAIL_ORDERS:
            for coordinates, site in sites_by_shape.get(first_occurrences(head + tail), ()):
                support[(head, tail)][coordinates].append(site)
    assert (total, valid) == count_head_orders()
    return support, head_candidates


def compare_reorders(bodies, physical):
    main = exact_reorders(bodies)
    independent, head_candidates = independent_reorders(physical)
    assert main == independent
    scores = {orders: score_groups(groups.values()) for orders, groups in main.items()}
    overall = Counter(scores.values())
    no_adjacent = Counter(score for (head, _), score in scores.items() if no_double(head))
    total, valid = (count * len(TAIL_ORDERS) for count in count_head_orders())
    overall[0] = total - sum(overall.values())
    no_adjacent[0] = valid - sum(no_adjacent.values())
    head_multiplicities = Counter(
        tuple(sorted(Counter(body[s:s + len(SALUTATION)]).values(), reverse=True))
        for body in bodies for s in STARTS
    )
    return scores, {
        "head_multiplicities": [[shape, count] for shape, count in sorted(head_multiplicities.items())],
        "head_reorders_entering_transition_enumeration": head_candidates,
        "literal_score": scores.get((SALUTATION, TRANSITION), 0),
        "all_scores": dict(sorted(overall.items())),
        "no_adjacent_scores": dict(sorted(no_adjacent.items())),
    }


def transition_pairs(bodies, physical):
    candidates = [
        ((b, t), body[t:t + len(TRANSITION)])
        for b, body in enumerate(bodies) for t in RESTARTS
    ]
    primary = {}
    independent = {}
    for (a, x), (b, y) in combinations(candidates, 2):
        if a[0] != b[0]:
            primary[(a, b)] = sum(i != j for i, j in zip(x, y)), len(set(x)) == len(set(y)) == 6
    for a, b in combinations(range(len(physical)), 2):
        for s, t in product(RESTARTS, repeat=2):
            mismatch = {i for i in range(6) if physical[a][s + i] != physical[b][t + i]}
            collisions = [(i, j) for i, j in combinations(range(6), 2)
                          if physical[a][s + i] == physical[a][s + j]
                          or physical[b][t + i] == physical[b][t + j]]
            independent[((a, s), (b, t))] = len(mismatch), not collisions
    assert primary == independent
    return {
        "histogram": dict(sorted(Counter(d for d, _ in primary.values()).items())),
        "distinct_start_histogram": dict(sorted(Counter(
            d for (a, b), (d, _) in primary.items() if a[1] != b[1]
        ).items())),
        "both_transitions_injective_histogram": dict(sorted(Counter(
            d for d, injective in primary.values() if injective
        ).items())),
        "at_most_two_differences": [[a, b, d, injective]
                                    for (a, b), (d, injective) in primary.items() if d <= 2],
    }


def met_tail(histogram, observed):
    return sum(count for score, count in histogram.items() if score >= observed), sum(histogram.values())


def main():
    started = utc_now()
    start_clock = time.monotonic()
    sites, sources, shared, split = make_plants(0)
    shared_bodies = tuple(tuple(shared[c] for c in source) for source in sources)
    split_bodies = tuple(tuple(chart[c] for c in source) for chart, source in zip(split, sources))
    controls = {}
    for name, packet in (("shared", shared_bodies), ("independent", split_bodies)):
        _, summary = compare_reorders(packet, packet)
        controls[name] = {"reorders": summary, "transitions": transition_pairs(packet, packet)}
    for b, (_, t) in enumerate(sites):
        assert shared_bodies[b][t:t + 6] == tuple(shared[c] for c in TRANSITION)
        assert split_bodies[b][t:t + 6] == tuple(split[b][c] for c in TRANSITION)
    assert controls["shared"]["reorders"]["literal_score"] == 9
    assert controls["shared"]["transitions"]["histogram"][0] >= 36
    assert controls["independent"]["reorders"]["literal_score"] == 1
    bodies = csv_bodies(CSV_PATH)
    physical = physical_bodies(JSON_PATH, NAMES)
    assert bodies == physical
    scores, eye = compare_reorders(bodies, physical)
    stored = json.loads(OUTPUT.read_text(encoding="utf-8"))["eye"]
    assert eye["literal_score"] == stored["observed"]["score_bodies"]
    for replicate, score in enumerate(stored["reorder_scores"]):
        rng = random.Random(127040000 + replicate)
        head = list(SALUTATION)
        tail = list(TRANSITION)
        rng.shuffle(head)
        rng.shuffle(tail)
        assert score == scores.get((tuple(head), tuple(tail)), 0)
    eye["exact_tail"] = met_tail(eye["all_scores"], eye["literal_score"])
    eye["no_adjacent_exact_tail"] = met_tail(eye["no_adjacent_scores"], eye["literal_score"])
    output = {
        "started_utc": started,
        "finished_utc": utc_now(),
        "seconds": time.monotonic() - start_clock,
        "head_order_totals": count_head_orders(),
        "controls": controls,
        "eye_reorders": eye,
        "eye_transitions": transition_pairs(bodies, physical),
    }
    REORDER_OUTPUT.write_text(json.dumps(output, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in output.items() if key != "controls"}))


if __name__ == "__main__":
    main()
