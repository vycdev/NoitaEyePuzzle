"""Bound the number of static books needed when panel groups may differ."""

from collections import Counter
from functools import lru_cache
from itertools import product
import json
from math import lcm, prod
import random
import time

from closure import analyze
from replay import absolute_clusters
from screen import NAMES, SCHEDULE, SEED, read_input, save, utc

WIDTHS = (3, 4, 5)
ALPHABET = 30
CAP_SECONDS = 600


def collision_rank(a, b):
    groups = {}
    rank = 0
    for left, right in zip(a, b):
        if left == right:
            continue
        x = groups.get(left, left)
        y = groups.get(right, right)
        if x != y:
            for previous, name in list(groups.items()):
                if name == y:
                    groups[previous] = x
            groups[left] = groups[right] = x
            rank += 1
    return rank


@lru_cache(maxsize=None)
def integer_chances(alphabet):
    denominator = (alphabet ** 4) * lcm(*range(1, alphabet + 1))
    weight = {(q, r): denominator // (q * alphabet ** r)
              for q in range(1, alphabet + 1) for r in range(1, 5)}
    assert all(value * q * alphabet ** r == denominator for (q, r), value in weight.items())
    return denominator, weight


def boundary_status(signatures, alphabet):
    counts = Counter(signatures)
    if max(counts.values()) > alphabet:
        return "excluded"
    if len({component for word in counts for component in word}) <= alphabet:
        return "proved"
    sole_barrier = sorted(counts, key=lambda word: (-counts[word], word))
    limit, weights = integer_chances(alphabet)
    total = 0
    for index, leader in enumerate(sole_barrier):
        need = alphabet + 1 - counts[leader]
        for candidate in sole_barrier[index + 1:]:
            rank = collision_rank(leader, candidate)
            total += counts[candidate] * weights[need, rank]
            if total >= limit:
                return "undecided"
    return "proved"


def literal_feasibility(signatures, alphabet):
    number_of_classes = 1 + max(x for word in signatures for x in word)
    for colors in product(range(alphabet), repeat=number_of_classes):
        groups = Counter(tuple(colors[x] for x in word) for word in signatures)
        if max(groups.values()) <= alphabet:
            return True
    return False


def controls():
    rng = random.Random(SEED + 3)
    counts = Counter()
    pair_checks = 0
    for _ in range(512):
        alphabet = rng.choice((2, 3))
        n = rng.randrange(2, 8)
        classes = rng.randrange(1, 7)
        signatures = [tuple(rng.randrange(classes) for _ in range(4)) for _ in range(n)]
        exact = literal_feasibility(signatures, alphabet)
        status = boundary_status(signatures, alphabet)
        if status != "undecided":
            assert (status == "proved") == exact
        counts[status, exact] += 1
        for i, a in enumerate(signatures):
            for b in signatures[:i]:
                literal_collisions = sum(tuple(color[x] for x in a) == tuple(color[y] for y in b)
                                         for color in product(range(alphabet), repeat=classes))
                rank = collision_rank(a, b)
                assert literal_collisions == alphabet ** (classes - rank)
                pair_checks += 1
    assert boundary_status([(0, 0, 0, 0)] * 30 + [(1, 0, 0, 0)], ALPHABET) == "proved"
    assert boundary_status([(0, 0, 0, 0)] * 31, ALPHABET) == "excluded"
    return {"seed": SEED + 3, "tiny_settings": {f"{s}_literal_{exact}": n for (s, exact), n in counts.items()},
            "literal_pair_collision_counts": pair_checks, "alphabet_cliffs": 2}


def all_partitions(n):
    def append_next(blocks, bit):
        if bit == 1 << n:
            yield blocks
            return
        for position in range(len(blocks)):
            yield from append_next(blocks[:position] + (blocks[position] | bit,) + blocks[position + 1:], bit << 1)
        yield from append_next(blocks + (bit,), bit << 1)

    yield from append_next((), 1)


def by_subset_dynamic(counts, n, include_unresolved):
    @lru_cache(maxsize=None)
    def recurse(mask):
        if mask == 0:
            return {0: (1, 1)}
        smallest = mask & -mask
        tail = mask ^ smallest
        others = tail
        table = Counter()
        selected = Counter()
        while True:
            group = others | smallest
            choices = counts[group]["proved"]
            if include_unresolved:
                choices += counts[group]["undecided"] + counts[group]["capped"]
            if choices:
                for used, (ways, phases) in recurse(mask ^ group).items():
                    table[used + 1] += ways
                    selected[used + 1] += phases * choices
            if others == 0:
                break
            others = (others - 1) & tail
        return {key: (value, selected[key]) for key, value in table.items()}

    return recurse((1 << n) - 1)


def classify_partitions(counts, width):
    accumulators = {}
    for include_unresolved in (False, True):
        partitions = Counter()
        phase_assignments = Counter()
        examples = {}
        for blocks in all_partitions(len(NAMES)):
            ways = prod(counts[block]["proved"] + (
                counts[block]["undecided"] + counts[block]["capped"] if include_unresolved else 0
            ) for block in blocks)
            if not ways:
                continue
            n = len(blocks)
            partitions[n] += 1
            phase_assignments[n] += ways
            examples.setdefault(n, [[name for i, name in enumerate(NAMES) if mask & (1 << i)] for mask in blocks])
        assert by_subset_dynamic(counts, len(NAMES), include_unresolved) == {
            key: (value, phase_assignments[key]) for key, value in partitions.items()
        }, (width, include_unresolved)
        label = "not_excluded" if include_unresolved else "proved"
        accumulators[label] = {"partition_count": partitions, "phase_assignment_count": phase_assignments,
                               "minimum_books": min(partitions, default=None), "example_partitions": examples}
    for block, label in ((0b01010101, "east"), (0b10101010, "west")):
        accumulators[label] = counts[block]
    return accumulators


def main():
    start = utc()
    clock = time.perf_counter()
    control_report = controls()
    assert sum(1 for _ in all_partitions(8)) == 4140
    print(json.dumps(control_report, sort_keys=True), flush=True)
    bodies, physical = read_input()
    labels = tuple(range(83))
    counts = {width: {subset: Counter() for subset in range(1, 1 << len(bodies))} for width in WIDTHS}
    nominal = 0
    verified = 0
    search_begin = time.perf_counter()
    for settings in product(range(3), repeat=len(bodies)):
        active = [index for index, state in enumerate(settings) if state]
        if not active:
            continue
        nominal += 1
        mask = sum(1 << index for index in active)
        selected = tuple(bodies[index] for index in active)
        independent = tuple(physical[index] for index in active)
        phases = tuple(settings[index] - 1 for index in active)
        expired = time.perf_counter() - search_begin >= CAP_SECONDS
        for width in WIDTHS:
            if expired:
                counts[width][mask]["capped"] += 1
                continue
            word_vector = analyze(selected, labels, width, SCHEDULE, phases).component_vector()
            other = absolute_clusters(independent, labels, width, SCHEDULE, phases)
            assert word_vector == other, (settings, width)
            signatures = [word_vector[i:i + width] for i in range(0, len(word_vector), width)]
            if width == 5:
                signatures = [word[:2] + word[3:] for word in signatures]
                status = boundary_status(signatures, ALPHABET)
            else:
                status = "proved" if len(set(signatures)) == len(labels) else "excluded"
            counts[width][mask][status] += 1
            verified += 1
    result = {"controls": control_report, "start_utc": start, "end_utc": utc(),
              "wall_seconds": time.perf_counter() - clock, "menu_seconds": time.perf_counter() - search_begin,
              "body_phase_settings": nominal, "partitions": 4140, "physical_partitions_verified": verified,
              "groups": counts, "partition_totals": {width: classify_partitions(counts[width], width) for width in WIDTHS}}
    save("book_partitions.json", result)
    print(json.dumps(result["partition_totals"], sort_keys=True))


if __name__ == "__main__":
    main()
