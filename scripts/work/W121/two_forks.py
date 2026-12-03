"""Audit legal two-fork oracles and count a subgroup countermodel exactly."""

from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, product
import json
from math import gcd, lcm
from pathlib import Path
from time import perf_counter

from inventory import allowed, as_fisher_yates, shape_by_powers
from replay import receive
from screen import (
    BOOKS, EARLIER, FINAL, ORDER, OUT, VERTICES, WINDOW, compose, decompose,
    edge_permutation, emit, packet, read_runes, relative, save, transposition,
)


def partition(permutation):
    _, cycles = decompose(dict(enumerate(permutation)))
    return tuple(sorted(map(len, cycles)))


def representative(sizes):
    output = []
    for length in sizes:
        start = len(output)
        output.extend(range(start + 1, start + length))
        output.append(start)
    return tuple(output)


@lru_cache(maxsize=None)
def next_classes(sizes):
    current = representative(sizes)
    return Counter(
        partition(compose(current, transposition(len(current), move)))
        for move in combinations(range(len(current)), 2)
    )


def class_step(distribution):
    next_distribution = Counter()
    for sizes, multiplicity in distribution.items():
        for new_sizes, new_multiplicity in next_classes(sizes).items():
            next_distribution[new_sizes] += multiplicity * new_multiplicity
    return next_distribution


def two_nonidentity_pairs(vertices):
    identity = (1,) * vertices
    swaps = vertices * (vertices - 1) // 2
    two = class_step(class_step(Counter({identity: 1})))
    assert two.pop(identity) == swaps
    four = class_step(class_step(two))
    for sizes, multiplicity in two.items():
        four[sizes] -= swaps * multiplicity
        assert four[sizes] >= 0
    return two, +four


def cycle_powers(images):
    """Recover the vertex partition from fixed points of powers, without graph traversal."""
    size = len(images)
    prior = list(range(size))
    counts = {}
    for order in range(1, size + 1):
        prior = [images[i] for i in prior]
        fixed = sum(i == j for i, j in enumerate(prior))
        proper = sum(length * count for length, count in counts.items() if order % length == 0)
        cycles, remainder = divmod(fixed - proper, order)
        assert remainder == 0 and cycles >= 0
        counts[order] = cycles
        if sum(length * count for length, count in counts.items()) == size:
            break
    return tuple(length for length, count in counts.items() for _ in range(count))


def two_product_replay(first_shapes, vertices):
    moves = list(combinations(range(vertices), 2))
    totals = Counter()
    for sizes, multiplicity in first_shapes.items():
        base = representative(sizes)
        for a, b in product(moves, repeat=2):
            if a == b:
                continue
            moved = list(base)
            for i, j in (a, b):
                moved[i], moved[j] = moved[j], moved[i]
            totals[cycle_powers(moved)] += multiplicity
    return totals


def exhaustive_toy(vertices):
    moves = list(combinations(range(vertices), 2))
    counts = Counter()
    for a, b, c, d in product(moves, repeat=4):
        if a == b or c == d:
            continue
        images = list(range(vertices))
        for i, j in (a, b, c, d):
            images[i], images[j] = images[j], images[i]
        counts[cycle_powers(images)] += 1
    return counts


def edge_shape(vertex_lengths, padding):
    result = Counter({1: padding})
    for a in vertex_lengths:
        result[a] += (a - 1) // 2
        if a % 2 == 0:
            result[a // 2] += 1
    for a, b in combinations(vertex_lengths, 2):
        result[lcm(a, b)] += gcd(a, b)
    return +result


def group_law():
    first, four = two_nonidentity_pairs(VERTICES)
    assert two_product_replay(first, VERTICES) == four
    _, toy = two_nonidentity_pairs(5)
    assert exhaustive_toy(5) == toy
    assert sum(four.values()) == (78 * 77)**2
    inventory = allowed(VERTICES, 5)
    full_legal = Counter()
    order_only = 0
    result = []
    for sizes, count in sorted(four.items()):
        rel = edge_permutation(VERTICES, representative(sizes), 5)
        predicted = edge_shape(sizes, 5)
        assert predicted == Counter(partition(rel))
        allowed_shapes = shape_by_powers(rel, inventory)
        accepts_order = lcm(*predicted) in (1, 2, 3)
        if accepts_order:
            order_only += count
        for name in allowed_shapes:
            full_legal[name] += count
        result.append({
            "vertex_cycle_lengths": sizes, "card_cycle_inventory": predicted,
            "tuples": count, "allowed": allowed_shapes, "order_at_most_three": accepts_order,
        })
    return {
        "nonidentity_first_pairs": sum(first.values()), "tuple_count": sum(four.values()),
        "toy_tuple_count": sum(toy.values()), "full_legal": full_legal,
        "order_only": order_only, "shapes": result,
    }


def audit_case(case):
    left = case["left"]
    double = case["arms"]["double"]
    right = double["source"]
    swaps = case["key"]["vertex_swaps"]
    active = [swaps[left[i]] != swaps[right[i]] for i in (EARLIER, FINAL)]
    allowed_shapes = shape_by_powers(double["oracle_map"], allowed(VERTICES, 5))
    assert all(left[i] != right[i] for i in (EARLIER, FINAL))
    return active, allowed_shapes


def audit_cohorts(original, fresh):
    rows = []
    activity = {}
    for cohort, cases in (("original", original), ("fresh", fresh)):
        tallies = Counter()
        books = {lang: read_runes(lang)[0] for lang in BOOKS}
        for row in cases:
            case = row
            if cohort == "fresh":
                language, rune, quarter = row["language"], row["rune"], row["quarter"]
                verse = books[language][rune]
                low = quarter * len(verse) // 4
                high = (quarter + 1) * len(verse) // 4
                case = json.loads(json.dumps(packet(
                    language, rune, verse[low:high], row["width"], f"inventory/{quarter}"
                )))
                assert case["offset"] + low == row["offset"]
                assert case["left_outputs"][WINDOW:] == row["disclosed_left"]
                for arm, saved in row["answers"].items():
                    if arm in case["arms"]:
                        assert case["arms"][arm]["oracle_map"] == saved["oracle_map"]
                        assert case["arms"][arm]["outputs"][WINDOW:] == saved["observed_targets"]
            active, shapes = audit_case(case)
            tallies[f"{sum(active)}_active"] += 1
            if not shapes:
                continue
            row_id = {k: row[k] for k in ("language", "rune", "offset", "width")}
            if cohort == "fresh":
                assert shapes == row["answers"]["double"]["oracle"]["admissible"]
                row_id["quarter"] = row["quarter"]
            rows.append({
                "cohort": cohort, **row_id, "active": active, "admissible": shapes,
                "vertex_swaps": [
                    [case["key"]["vertex_swaps"][text[i]] for i in (EARLIER, FINAL)]
                    for text in (case["left"], case["arms"]["double"]["source"])
                ],
            })
        activity[cohort] = tallies
    return {"activity": activity, "legal_oracle_rows": rows}


def exhibit_impostor(cases):
    """Construct two active forks and a one-fork explanation with identical suffix decks."""
    seed = next(
        row for row in cases
        if row["left"][EARLIER] != row["left"][FINAL]
        and not set(row["left"][EARLIER + 1:FINAL]) & {row["left"][EARLIER], row["left"][FINAL]}
    )
    left = seed["left"]
    double = seed["arms"]["double"]["source"]
    early_a, late_a = left[EARLIER], left[FINAL]
    early_b, late_b = double[EARLIER], double[FINAL]
    donor = next(letter for letter in BOOKS[seed["language"]][1] if letter not in left + double)
    single = left[:FINAL] + donor + left[FINAL + 1:]
    vertex_swaps = {letter: (3, 4) for letter in seed["key"]["readers"]}
    vertex_swaps.update({
        early_a: (0, 1), early_b: (1, 2), late_a: (1, 2), late_b: (0, 1), donor: (0, 2),
    })
    vertex_shuffle = (0, 1, 2, *range(4, VERTICES), 3)
    shared = edge_permutation(VERTICES, vertex_shuffle, 5)
    key = {
        "vertex_swaps": vertex_swaps,
        "deck": seed["key"]["deck"],
        "readers": seed["key"]["readers"],
        "shared_swap_tape": as_fisher_yates(shared),
    }
    actions = {
        letter: compose(shared, edge_permutation(VERTICES, transposition(VERTICES, swap), 5))
        for letter, swap in vertex_swaps.items()
    }
    trace = {}
    frames = {}
    for name, source in (("reference", left), ("double", double), ("single", single)):
        outputs, decks = emit(source, key, actions)
        decoded, physically_replayed = receive(outputs, key)
        assert source == decoded and physically_replayed == [list(frame) for frame in decks]
        trace[name] = {"source": source, "outputs": outputs}
        frames[name] = decks
    assert frames["reference"][EARLIER + 1] != frames["double"][EARLIER + 1]
    assert vertex_swaps[late_a] != vertex_swaps[late_b]
    assert frames["single"][WINDOW:] == frames["double"][WINDOW:]
    assert trace["single"]["outputs"][WINDOW:] == trace["double"]["outputs"][WINDOW:]
    assert trace["single"]["outputs"] != trace["double"]["outputs"]
    residual = relative(frames["reference"][WINDOW], frames["double"][WINDOW])
    assert shape_by_powers(residual, allowed(VERTICES, 5)) == ["three"]
    return {
        "seed": {key: seed[key] for key in ("language", "rune", "offset", "width")},
        "vertex_shuffle": vertex_shuffle, "key": key, "trace": trace, "oracle_map": residual,
    }


def main():
    started = perf_counter()
    main_raw = (OUT / "main.json").read_bytes()
    fresh_raw = (OUT / "inventory.json").read_bytes()
    original = json.loads(main_raw)["cases"]
    fresh = json.loads(fresh_raw)["fresh_cases"]
    result = {
        "main_sha256": sha256(main_raw).hexdigest(),
        "fresh_sha256": sha256(fresh_raw).hexdigest(),
        "script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "cohorts": audit_cohorts(original, fresh),
        "subgroup": group_law(),
        "constructed_pair": exhibit_impostor(original),
        "seconds_before_write": perf_counter() - started,
    }
    save("two_forks.json", result)
    print(json.dumps({
        **{k: v for k, v in result.items() if k not in ("subgroup", "constructed_pair")},
        "subgroup": {k: v for k, v in result["subgroup"].items() if k != "shapes"},
        "constructed_seed": result["constructed_pair"]["seed"],
    }, indent=2))


if __name__ == "__main__":
    main()
