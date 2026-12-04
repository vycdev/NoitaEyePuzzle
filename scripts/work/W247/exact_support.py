"""Count the full fixed-head terminal permutation support without sampling."""

import argparse
import json
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache, reduce
from itertools import product
from operator import mul
from time import perf_counter

from screen import OUT, PANELS, qualifies, repeats, signature, write_json


def increment(hist, count, change):
    if count == 0:
        return hist
    slots = list(hist)
    slots[count - 1] += change
    return tuple(slots)


def histogram(counts, size):
    groups = Counter(counts)
    return tuple(groups[count] for count in range(1, size + 1))


def add(left, right):
    return tuple(a + b for a, b in zip(left, right))


@lru_cache(maxsize=250_000)
def legal(ordinary, previous, right, previous_is_right):
    """Count permutations avoiding a previous symbol and a designated right join.

    `ordinary` groups ordinary labels by their remaining multiplicities. `previous`
    is the remaining multiplicity of the preceding ordinary label, or zero. The
    right boundary label is tracked separately, even if it has no copies left.
    """
    if not right and not any(ordinary):
        return int(not previous_is_right)

    total = 0
    if right and not previous_is_right:
        total += legal(ordinary, 0, right - 1, True)
    for count, options in enumerate(ordinary, start=1):
        choices = options - int(count == previous)
        if choices <= 0:
            continue
        remaining = increment(increment(ordinary, count, -1), count - 1, 1)
        total += choices * legal(remaining, count - 1, right, False)
    return total


def denominator(block, previous):
    counts = Counter(block)
    count_at_left = counts[previous]
    return legal(histogram(counts.values(), max(counts.values())), count_at_left, 0, False)


def count_suffix(block, previous, head):
    """Count legal permutations with a suffix isomorphic to `head`."""
    counts = Counter(block)
    size = max(counts.values())
    classes = Counter(head)
    first_class = classes.pop(head[0])
    sizes = tuple(sorted(classes.values(), reverse=True))
    available = histogram((count for name, count in counts.items() if name != previous), size)
    left_count = counts[previous]

    def fill(other_available, right_count, same_joins):
        # `available` excludes both distinguished join labels. `used` keeps
        # unconsumed copies of assigned ordinary labels for the free prefix.
        @lru_cache(maxsize=None)
        def assign(index, available, used, left, left_available):
            if index == len(sizes):
                remaining = add(available, used)
                if same_joins:
                    return legal(remaining, 0, right_count, True)
                return legal(increment(remaining, left, 1), left, right_count, False)
            need = sizes[index]
            total = 0
            if left_available and left >= need:
                total += assign(index + 1, available, used, left - need, False)
            for count in range(need, len(available) + 1):
                choices = available[count - 1]
                if choices:
                    total += choices * assign(index + 1, increment(available, count, -1),
                                              increment(used, count - need, 1), left, left_available)
            return total

        return assign(0, other_available, (0,) * size, left_count, not same_joins)

    total = fill(available, left_count - first_class, True) if left_count >= first_class else 0
    for count in range(first_class, size + 1):
        number = available[count - 1]
        if number:
            total += number * fill(increment(available, count, -1), count - first_class, False)
    return total


def brute_pattern(values):
    return tuple(tuple(i for i, x in enumerate(values) if x == value) for value in dict.fromkeys(values))


def tiny_audit():
    trial_counts = Counter()
    uniform_counts = 0
    for alphabet, maximum_length in ((3, 8), (4, 6)):
        for n in range(2, maximum_length + 1):
            pools = defaultdict(list)
            all_kernels = defaultdict(list)
            for word in product(range(alphabet), repeat=n):
                all_kernels[brute_pattern(word)].append(word)
                if all(word[i - 1] != word[i] for i in range(1, n)):
                    pools[tuple(word.count(name) for name in range(alphabet))].append(word)
            # The all-kernel tally checks the independent-window first moments.
            from screen import uniform_probability
            rich = [members for kernel, members in all_kernels.items()
                    if n - len(kernel) >= 3 and sum(len(block) > 1 for block in kernel) >= 2]
            assert uniform_probability(n, alphabet) == (
                sum(len(group) ** 2 for group in all_kernels.values()), sum(len(group) ** 2 for group in rich),
                alphabet ** (2 * n),
            )
            uniform_counts += 1

            for multiplicities, words in pools.items():
                block = tuple(name for name, count in enumerate(multiplicities) for _ in range(count))
                for left in range(alphabet + 1):
                    usable = [word for word in words if word[0] != left]
                    assert denominator(block, left) == len(usable)
                    trial_counts["denominators"] += 1
                    # Explicitly exercise the right-boundary DP, including absent labels.
                    for right in range(alphabet + 1):
                        counts = Counter(block)
                        right_count = counts.pop(right, 0)
                        previous_count = counts[left] if left != right else 0
                        hist = histogram(counts.values(), n)
                        assert legal(hist, previous_count, right_count, left == right) == sum(
                            word[-1] != right for word in usable)
                        trial_counts["two_join_counts"] += 1
                    for width in range(2, n + 1):
                        cases = Counter(brute_pattern(word[-width:]) for word in usable)
                        heads = {brute_pattern(word[:width]): word[:width] for word in words}
                        for pattern, head in heads.items():
                            got = count_suffix(block, left, head)
                            assert got == cases[pattern], (block, left, head, got, cases[pattern])
                            trial_counts["suffix_counts"] += 1
                            if got:
                                trial_counts["positive_full_width" if width == n else "positive_subwidth"] += 1
                            else:
                                trial_counts["zero_support"] += 1
    assert all(trial_counts[k] for k in ("positive_full_width", "positive_subwidth", "zero_support"))
    return {**trial_counts, "first_moment_exhaustive_cases": uniform_counts}


def product_fraction(xs):
    return reduce(mul, xs, Fraction(1))


def panel_probabilities(limits):
    no_hit = product_fraction(1 - p for p in limits)
    exactly_one = sum(p * product_fraction(1 - q for j, q in enumerate(limits) if j != i)
                      for i, p in enumerate(limits))
    return 1 - no_hit, 1 - no_hit - exactly_one


def eye_support():
    import replay

    bodies, _ = replay.physical()
    _, _, menus, mutable = replay.atlas_geometry()
    rows = {}
    lower, upper = [], []
    for panel, body, menu, spans in zip(PANELS, bodies, menus, mutable):
        if not menu:
            continue
        start, stop = spans[-1]
        assert stop == len(body)
        block = body[start:stop]
        assert max(menu) <= len(block)
        total = denominator(block, body[start - 1])
        assert total > 0
        scores, probabilities = [], []
        for width in menu:
            head = body[:width]
            count = repeats(signature(head))
            numer = count_suffix(block, body[start - 1], head) if qualifies(count) else 0
            assert 0 <= numer <= total
            probability = Fraction(numer, total)
            probabilities.append(probability)
            scores.append(dict(width=width, rich_head=qualifies(count), head_repeats=count,
                               full_shape_numerator=numer, probability=float(probability)))
        lo, hi = max(probabilities, default=Fraction(0)), min(Fraction(1), sum(probabilities))
        lower.append(lo)
        upper.append(hi)
        rows[panel] = dict(shuffled_block=[start, stop], block_histogram=sorted(Counter(block).items()),
                           predecessor=body[start - 1], exact_denominator=total, widths=scores,
                           any_width_probability_bounds=[float(lo), float(hi)])

    one_lower, two_lower = panel_probabilities(lower)
    one_upper, two_upper = panel_probabilities(upper)
    return dict(panels=rows, packet_any_positive_probability_bounds=[float(one_lower), float(one_upper)],
                packet_two_positive_probability_bounds=[float(two_lower), float(two_upper)],
                chance_any_of_399_packets_positive_bounds=[float(1 - (1 - one_lower) ** 399),
                                                            float(1 - (1 - one_upper) ** 399)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("oracle", "eyes"))
    stage = parser.parse_args().stage
    start = perf_counter()
    if stage == "oracle":
        result = tiny_audit()
    else:
        oracle = json.loads((OUT / "exact_oracle.json").read_text(encoding="utf-8"))
        assert oracle["status"] == "passed"
        result = eye_support()
    result.update(seconds=perf_counter() - start, status="passed")
    write_json(OUT / f"exact_{stage}.json", result)
    print({k: v for k, v in result.items() if k != "panels"})


if __name__ == "__main__":
    main()
