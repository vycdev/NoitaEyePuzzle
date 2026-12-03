"""Count the relative permutations and partial disclosures of two random matchings."""

from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
import json
from math import comb, factorial
from pathlib import Path
from time import perf_counter

from inventory import allowed, complete, shape_by_powers
from replay import classify
from screen import decompose, relative, save


CARD_COUNT = 83
PAIR_COUNT = 11
DISCLOSURES = (20, 25, 30)
BUDGET_SECONDS = 900


def matching_count(n, pairs):
    return comb(n, 2 * pairs) * factorial(2 * pairs) // (2**pairs * factorial(pairs))


def component_types(max_vertices):
    for k in range(2, max_vertices + 1):
        if k % 2:
            yield k, (k - 1) // 2, (k - 1) // 2, (k,), factorial(k)
        else:
            for red, blue in ((k // 2, k // 2 - 1), (k // 2 - 1, k // 2)):
                yield k, red, blue, (k,), factorial(k) // 2
            yield k, k // 2, k // 2, (k // 2, k // 2), factorial(k - 1)


def count_shapes(n, first, second, deadline):
    types = tuple(component_types(min(n, first + second + 1)))

    @lru_cache(maxsize=None)
    def active(v, a, b):
        if perf_counter() >= deadline:
            raise TimeoutError("active-component census")
        if not (2 * max(a, b) <= v <= 2 * (a + b)):
            return Counter()
        if not v:
            return Counter({(): 1})
        counts = Counter()
        for size, red, blue, pieces, graphs in types:
            if size > v or red > a or blue > b:
                continue
            assign = comb(v - 1, size - 1) * graphs
            for suffix, number in active(v - size, a - red, b - blue).items():
                counts[tuple(sorted(pieces + suffix))] += assign * number
        return counts

    labelled_pairs = Counter()
    for alive in range(2 * max(first, second), min(n, 2 * (first + second)) + 1):
        for shape, count in active(alive, first, second).items():
            full_shape = (1,) * (n - alive) + shape
            labelled_pairs[full_shape] += comb(n, alive) * count
    red_count = matching_count(n, first)
    assert all(count % red_count == 0 for count in labelled_pairs.values())
    fixed_red = Counter({shape: count // red_count for shape, count in labelled_pairs.items()})
    assert sum(fixed_red.values()) == matching_count(n, second)
    return fixed_red


def all_matchings(labels, pairs):
    if not pairs:
        yield ()
        return
    first, *rest = labels
    if len(rest) >= 2 * pairs:
        yield from all_matchings(rest, pairs)
    for i, second in enumerate(rest):
        for tail in all_matchings(rest[:i] + rest[i + 1:], pairs - 1):
            yield ((first, second), *tail)


def literal_permutation(n, tape):
    deck = list(range(n))
    for a, b in tape:
        deck[a], deck[b] = deck[b], deck[a]
    return deck


def shape(images):
    paths, cycles = decompose(dict(enumerate(images)))
    assert not paths
    return tuple(sorted(map(len, cycles)))


def representative(sizes):
    deck = []
    for size in sizes:
        start = len(deck)
        deck.extend(range(start + 1, start + size))
        deck.append(start)
    return tuple(deck)


def cyclic_runs(size, chosen, runs, maximum_run):
    """Masks with the given positive number of nonempty runs and gaps."""
    if not (runs <= chosen <= runs * maximum_run and runs <= size - chosen):
        return 0
    run_splits = comb(runs, chosen - runs) if maximum_run == 2 else 1
    gap_splits = comb(size - chosen - 1, runs - 1)
    count, remainder = divmod(size * run_splits * gap_splits, runs)
    assert not remainder
    return count


@lru_cache(maxsize=None)
def cycle_terms(size, maximum_run, closure, disclosed):
    terms = [(0, 0, 1)]
    for chosen in range(1, min(size - 1, disclosed) + 1):
        for runs in range(1, chosen + 1):
            count = cyclic_runs(size, chosen, runs, maximum_run)
            if count:
                terms.append((chosen, runs, count))
    if size == closure and size <= disclosed:
        terms.append((size, 1, 1))
    return terms


def capacity_terms(cycles, maximum_run, closure, limit, disclosed):
    totals = {(0, 0): 1}
    for size in cycles:
        new_totals = Counter()
        terms = cycle_terms(size, maximum_run, closure, disclosed)
        for (used, blocks), count in totals.items():
            for chosen, runs, ways in terms:
                if used + chosen <= disclosed and blocks + runs <= limit:
                    new_totals[used + chosen, blocks + runs] += count * ways
        totals = new_totals
    return totals


def order_terms(cycles, disclosed):
    totals = {(0, 0): 1}
    for size in cycles:
        new_totals = Counter()
        if size in (2, 3):
            terms = [(i, (size - 1) if i == size else 0, comb(size, i))
                     for i in range(size + 1)]
        else:
            terms = [(0, 0, 1)]
            for chosen in range(1, min(size - 1, disclosed) + 1):
                count = sum(cyclic_runs(size, chosen, runs, 2) for runs in range(1, chosen + 1))
                if count:
                    terms.append((chosen, 0, count))
        for (used, closed), count in totals.items():
            for chosen, flag, ways in terms:
                if used + chosen <= disclosed and (closed | flag) != 3:
                    new_totals[used + chosen, closed | flag] += count * ways
        totals = new_totals
    return totals


def insert_loops(totals, width, fixed, fixed_limit):
    return sum(
        count * comb(fixed, width - active)
        for (active, _), count in totals.items()
        if 0 <= width - active <= fixed_limit
    )


def mask_survivors(lengths, inventory, widths):
    fixed = lengths.count(1)
    cycles = lengths[fixed:]
    maximum = max(widths)
    _, loop_two, n_two = inventory["two"]
    _, loop_three, n_three = inventory["three"]
    primary = order_terms(cycles, maximum)
    two = capacity_terms(cycles, 1, 2, n_two, maximum)
    three = capacity_terms(cycles, 2, 3, n_three, maximum)
    overlap = capacity_terms(cycles, 1, 0, min(n_two, n_three), maximum)
    result = {}
    for width in widths:
        order_pass = insert_loops(primary, width, fixed, fixed)
        exact_pass = insert_loops(two, width, fixed, min(loop_two, fixed))
        exact_pass += insert_loops(three, width, fixed, min(loop_three, fixed))
        exact_pass -= insert_loops(overlap, width, fixed, min(loop_two, loop_three, fixed))
        if width > max(loop_two, loop_three) and width <= fixed:
            exact_pass += comb(fixed, width)
        assert 0 <= exact_pass <= order_pass <= comb(sum(lengths), width)
        result[width] = (order_pass, exact_pass)
    return result


def check_tiny(deadline):
    all_shapes = set()
    full_pairs = 0
    for a in range(4):
        red = tuple((2 * i, 2 * i + 1) for i in range(a))
        for b in range(4):
            actual = Counter(
                shape(literal_permutation(7, red + blue))
                for blue in all_matchings(list(range(7)), b)
            )
            predicted = count_shapes(7, a, b, deadline)
            assert actual == predicted
            all_shapes.update(actual)
            full_pairs += sum(actual.values())
    inventory = allowed(4, 1)
    mask_checks = 0
    for lengths in all_shapes:
        images = representative(lengths)
        predicted = mask_survivors(lengths, inventory, range(8))
        for width in range(8):
            counts = Counter()
            for mask in combinations(range(7), width):
                arrows = {i: images[i] for i in mask}
                counts["primary"] += not classify([(0, i, i, j) for i, j in arrows.items()])[3]
                counts["exact"] += bool(complete(arrows, 7, inventory)[0])
                mask_checks += 1
            assert predicted[width] == (counts["primary"], counts["exact"])
    return {"fixed_red_pairs": full_pairs, "shape_masks": mask_checks}


def count_disclosures(shapes, inventory, deadline):
    primary, exact = Counter(), Counter()
    for lengths, number in shapes.items():
        if perf_counter() >= deadline:
            raise TimeoutError("uniform disclosure census")
        for width, (order_pass, exact_pass) in mask_survivors(lengths, inventory, DISCLOSURES).items():
            primary[width] += number * order_pass
            exact[width] += number * exact_pass
    counts = {}
    for width in DISCLOSURES:
        total = sum(shapes.values()) * comb(CARD_COUNT, width)
        counts[width] = {
            "total": total, "primary_survive": primary[width], "exact_survive": exact[width],
            "primary_reject_rate": (total - primary[width]) / total,
            "exact_reject_rate": (total - exact[width]) / total,
        }
    return counts


def main():
    started = perf_counter()
    deadline = started + BUDGET_SECONDS
    result = {"script_sha256": sha256(Path(__file__).read_bytes()).hexdigest()}
    try:
        result["tiny"] = check_tiny(deadline)
        shapes = count_shapes(CARD_COUNT, PAIR_COUNT, PAIR_COUNT, deadline)
        inventory = allowed(13, 5)
        orders = sum(count for lengths, count in shapes.items() if set(lengths) <= {1, 2}
                     or set(lengths) <= {1, 3})
        exact = Counter()
        for lengths, count in shapes.items():
            for name in shape_by_powers(representative(lengths), inventory):
                exact[name] += count
        result["full"] = {
            "distinct_shapes": len(shapes), "total": sum(shapes.values()),
            "primary_survive": orders, "exact_survive_by_shape": exact,
        }
        result["uniform_masks"] = count_disclosures(shapes, inventory, deadline)
        result["status"] = "COMPLETE"
    except TimeoutError as error:
        result["status"] = "UNKNOWN"
        result["capped_stage"] = str(error)
    result["seconds_before_write"] = perf_counter() - started
    save("matching.json", result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
