"""Exhaust normalized complete triples of the order-83 quadratic Parker law."""

from collections import Counter
from hashlib import sha256
from itertools import product
import json
from random import Random
from time import perf_counter

from qualify import ORDER, OUT, multiplier_pool


SEED = 20261203276


def direct_columns(q, n, squares, letters, rows, shift=0):
    p = ORDER
    theta = tuple((shift + (q if d in squares else n) * d) % p for d in range(p))
    return [tuple((x + theta[(b - x) % p]) % p for x in rows) for b in letters]


def failed_rows(base, first, second):
    inverse = {y: x for x, y in enumerate(base)}
    return {r for r, (u, v) in enumerate(zip(first, second))
            if second[inverse[u]] != first[inverse[v]]}


def direct_counts(parameters, squares):
    p = ORDER
    for q, n in parameters:
        base, first, *targets = direct_columns(q, n, squares, range(p), range(p))
        inverse = tuple(sorted(range(p), key=base.__getitem__))
        first_via = tuple(inverse[y] for y in first)
        first_after_inverse = tuple(first[r] for r in inverse)
        for t, second in enumerate(targets, 2):
            errors = sum(second[r] != first_after_inverse[y] for r, y in zip(first_via, second))
            yield q, n, t, errors


def algebraic_base_inverse(q, n, classes):
    # M_0(x) = (a - 1)(-x). Both choices of a - 1 have the same square class.
    p = ORDER
    iq, inn = pow(1 - q, -1, p), pow(1 - n, -1, p)
    class_q = classes[q - 1]
    return tuple((iq if classes[y] == class_q else inn) * y % p for y in range(p))


def algebraic_ratio(q, n, base_inverse, target, classes):
    p = ORDER
    diffs = [(target - r) % p for r in base_inverse]
    return tuple((target + ((q if classes[d] == 1 else n) - 1) * d) % p for d in diffs)


def algebraic_counts(parameters, classes):
    for q, n in parameters:
        inverse = algebraic_base_inverse(q, n, classes)
        first = algebraic_ratio(q, n, inverse, 1, classes)
        for t in range(2, ORDER):
            second = algebraic_ratio(q, n, inverse, t, classes)
            errors = sum(second[u] != first[v] for u, v in zip(first, second))
            yield q, n, t, errors


def summarize(results):
    hist = Counter()
    digest = sha256()
    min_examples, max_examples = [], []
    low, high = ORDER + 1, -1
    for q, n, t, errors in results:
        digest.update(bytes((q, n, t, errors)))
        hist[errors] += 1
        if errors < low:
            low, min_examples = errors, []
        if errors > high:
            high, max_examples = errors, []
        if errors == low and len(min_examples) < 8:
            min_examples.append((q, n, t))
        if errors == high and len(max_examples) < 8:
            max_examples.append((q, n, t))
    return {"configurations": sum(hist.values()), "failures_by_configuration_count": dict(sorted(hist.items())),
            "minimum": low, "maximum": high, "minimum_examples": min_examples,
            "maximum_examples": max_examples, "digest": digest.hexdigest()}


def verify_chart_normalization(parameters, squares, classes):
    p = ORDER
    labels = range(p)
    rng = Random(SEED)
    swapped = attempted = 0
    for _ in range(512):
        q, n = rng.choice(parameters)
        shift = rng.randrange(p)
        field_letters = rng.sample(labels, 3)
        row_chart, letter_chart, symbol_chart = [rng.sample(labels, p) for _ in range(3)]
        external_letters = [letter_chart.index(b) for b in field_letters]
        base_letter, first_letter, second_letter = [letter_chart[b] for b in external_letters]
        field_columns = direct_columns(q, n, squares, field_letters, row_chart, shift)
        axis_columns = [tuple(symbol_chart[y] for y in move) for move in field_columns]
        failed = failed_rows(*axis_columns)
        scale = pow(first_letter - base_letter, -1, p)
        t = scale * (second_letter - base_letter) % p
        moved = {scale * (row_chart[r] - base_letter) % p for r in failed}
        slopes = (q, n) if classes[scale] == 1 else (n, q)
        swapped += slopes != (q, n)
        inv_norm = algebraic_base_inverse(*slopes, classes)
        left, right = [algebraic_ratio(*slopes, inv_norm, b, classes) for b in (1, t)]
        expected = {inv_norm[y] for y, (u, v) in enumerate(zip(left, right)) if right[u] != left[v]}
        assert moved == expected
        attempted += p
    return {"charts": 512, "relabelled_start_rows": attempted, "slope_swaps": swapped}


def main():
    start = perf_counter()
    squares, legal, _ = multiplier_pool()
    p = ORDER
    controls = [(q, q) for q in range(2, p)]
    primary = {key: summarize(direct_counts(parameters, squares))
               for key, parameters in (("nonlinear", legal), ("affine", controls))}
    direct_seconds = perf_counter() - start
    classes = [pow(r, (p - 1) // 2, p) for r in range(p)]
    independent_legal = [(q, n) for q, n in product(range(2, p), repeat=2)
                         if q != n and classes[q] == classes[n] and classes[q - 1] == classes[n - 1]]
    assert independent_legal == legal and len(legal) == 1560
    replay = {key: summarize(algebraic_counts(parameters, classes))
              for key, parameters in (("nonlinear", independent_legal), ("affine", controls))}
    assert primary == replay
    chart_checks = verify_chart_normalization(legal, squares, classes)
    result = {
        "order": p, "normalized_comparisons_replayed": (len(legal) + len(controls)) * (p - 2) * p,
        "census": primary, "chart_seed": SEED, "chart_checks": chart_checks,
        "all_nonlinear_triples_certified": primary["nonlinear"]["minimum"] > 0 and primary["affine"]["maximum"] == 0,
        "seconds": {"direct": direct_seconds, "replay_and_chart_checks": perf_counter() - start - direct_seconds},
    }
    data = json.dumps(result, indent=2) + "\n"
    (OUT / "exhaustive.json").write_text(data, encoding="utf-8")
    print(data, end="")


if __name__ == "__main__":
    main()
