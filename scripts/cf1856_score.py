"""The counting-field menu and its single maximum score for the Noita texts."""
from collections import Counter
from itertools import product
from os.path import commonprefix
from random import Random

import numpy as np

from cf1856_setup import PAIRS, prefix_lengths

ORDERS = {
    "interleaved": (tuple(range(9)),),
    "east-first": ((0, 2, 4, 6, 8, 1, 3, 5, 7),),
    "separate": ((0, 2, 4, 6, 8), (1, 3, 5, 7)),
}
WORDS = {
    "en-cardinal": "zero one two three four five six seven eight nine".split(),
    "en-ordinal": "zeroth first second third fourth fifth sixth seventh eighth ninth".split(),
    "fi-cardinal": "nolla yksi kaksi kolme neljä viisi kuusi seitsemän kahdeksan yhdeksän".split(),
    "fi-ordinal": (
        "nollas ensimmäinen toinen kolmas neljäs viides kuudes seitsemäs kahdeksas yhdeksäs"
    ).split(),
}
CEILING = 36
MAX_MODELS = ("A", "B", "C", "D")


def assigned(order, values):
    result = [None] * 9
    for group in ORDERS[order]:
        for i, value in zip(group, values):
            result[i] = value
    return result


def digits(n, base, width, letters):
    blocks = []
    for _ in range(width):
        n, remainder = divmod(n, base)
        blocks.append(chr(ord("a") + remainder) * letters)
    assert n == 0
    return "".join(reversed(blocks))


def menu():
    rules = [dict(id=f"A/{order}", order=order) for order in ORDERS]
    rules += [dict(id=f"B/{predictor}", predictor=predictor) for predictor in ("fork", "frame")]
    joint_orders = ("interleaved", "east-first")
    for order, base, first, letters in product(joint_orders, range(2, 11), (0, 1), (1, 2, 3)):
        width = 1
        while base**width <= first + 8:
            width += 1
        tokens = assigned(order, [digits(n, base, width, letters) for n in range(first, first + 9)])
        rules.append(dict(id=f"C/digits/{order}/{base}/{first}/{letters}", words=tokens,
                          pair_lcp=prefix_lengths(tokens), base=base, first=first,
                          digit_width=width, letters_per_digit=letters))
    for order, name, first in product(joint_orders, WORDS, (0, 1)):
        tokens = assigned(order, WORDS[name][first:first + 9])
        rules.append(dict(id=f"C/{name}/{order}/{first}", words=tokens, pair_lcp=prefix_lengths(tokens)))
    for m in range(2, 14):
        for order, first in product(ORDERS, (0, 1)):
            target = assigned(order, [(i + first) % m for i in range(9)])
            rules.append(dict(id=f"D/index/{m}/{order}/{first}", modulus=m, residues=target))
        rules.append(dict(id=f"D/frame/{m}", modulus=m))
    return rules


def unique_rules(rules):
    """Preserve literal aliases but count equivalent score cells only once."""
    groups = {}
    for rule in rules:
        label = rule["id"]
        if label.startswith("C/"):
            key = ("C", tuple(rule["pair_lcp"]))
        elif label.startswith("D/index/"):
            key = ("D", rule["modulus"], tuple(rule["residues"]))
        else:
            key = (label,)
        if key not in groups:
            groups[key] = {**rule, "aliases": []}
        else:
            groups[key]["aliases"].append(label)
    return list(groups.values())


def leaf_depths(lengths):
    depths = [0] * 9
    for (i, j), depth in zip(PAIRS, lengths, strict=True):
        depths[i] = max(depths[i], depth)
        depths[j] = max(depths[j], depth)
    return np.array(depths, dtype=np.int16)


def span(values):
    return values.max(axis=1) - values.min(axis=1)


def min_line(values):
    """Minimize the residual range over integer slopes using discrete convexity."""
    columns = np.arange(values.shape[1], dtype=np.int16)
    high = span(values)
    low = -high
    while np.any(low < high):
        middle = (low + high) // 2
        left = span(values - middle[:, None] * columns)
        right = span(values - (middle[:, None] + 1) * columns)
        move_right = (low < high) & (left > right)
        low = np.where(move_right, middle + 1, low)
        high = np.where(move_right, high, middle)
    adjusted = values - low[:, None] * columns
    intercept = (adjusted.min(axis=1) + adjusted.max(axis=1)) // 2
    residual = (span(adjusted) + 1) // 2
    return residual, intercept, low


def c_result(rule, tree):
    shifts = Counter(observed - expected for observed, expected in zip(tree, rule["pair_lcp"], strict=True)
                     if observed >= expected)
    if not shifts:
        return 0, 0
    shift = max(shifts, key=lambda key: (shifts[key], -key))
    return shifts[shift], shift


def mod_prediction(rule, frames):
    m = rule["modulus"]
    return np.asarray(rule["residues"], dtype=np.int16) if "residues" in rule else frames % m


def details(rule, lengths, frames, tree):
    """Return the integer score and one deterministic witness."""
    letter = rule["id"][0]
    if letter == "A":
        groups = []
        for group in ORDERS[rule["order"]]:
            residual, intercept, step = min_line(lengths[None, list(group)])
            groups.append(dict(group=list(group), residual=int(residual[0]),
                               intercept=int(intercept[0]), step=int(step[0])))
        residual = max(group["residual"] for group in groups)
        return CEILING // max(1, residual), dict(residual=residual, fits=groups)
    if letter == "B":
        count = leaf_depths(tree) if rule["predictor"] == "fork" else frames
        adjusted = lengths - count
        low, high = int(adjusted.min()), int(adjusted.max())
        residual = (high - low + 1) // 2
        return CEILING // (1 + residual), dict(intercept=(high + low) // 2, residual=residual,
                                               counts=count.tolist())
    if letter == "C":
        hits, shift = c_result(rule, tree)
        return hits, dict(shared_prefix=shift, pair_matches=hits)
    matches = lengths % rule["modulus"] == mod_prediction(rule, frames)
    return 4 * int(matches.sum()), dict(modulus=rule["modulus"], matches=np.flatnonzero(matches).tolist())


def tally(rules, lengths, frames, tree):
    lengths, frames = (np.array(row, dtype=np.int16) for row in (lengths, frames))
    out = []
    for rule in rules:
        value, witness = details(rule, lengths, frames, tree)
        out.append(dict(id=rule["id"], score=value, aliases=rule["aliases"], witness=witness))
    return sorted(out, key=lambda row: -row["score"])


def near_line(values):
    """Exact fast evaluation of the A ceiling using the two end cells."""
    width = values.shape[1] - 1
    delta = values[:, -1] - values[:, 0]
    low = -((2 - delta) // width)
    high = (delta + 2) // width
    columns = np.arange(width + 1, dtype=np.int16)
    good_low = span(values - low[:, None] * columns) <= 2
    good_high = span(values - high[:, None] * columns) <= 2
    return (low <= high) & (good_low | good_high)


def max_scores(rules, lengths, frames, tree, ceiling_only=False):
    """Evaluate permutations on one fixed tree, using its invariant C maximum."""
    counter = max((c_result(rule, tree)[0] for rule in rules if rule["id"].startswith("C/")), default=0)
    if ceiling_only:
        results = np.full(len(lengths), counter == CEILING)
    else:
        results = np.full(len(lengths), counter, dtype=np.int16)
    if counter == CEILING:
        return results
    depths = leaf_depths(tree)
    for rule in rules:
        kind = rule["id"][0]
        if kind == "C":
            continue
        if kind == "A":
            groups = (lengths[:, list(group)] for group in ORDERS[rule["order"]])
            if ceiling_only:
                value = np.logical_and.reduce([near_line(values) for values in groups])
            else:
                worst = np.maximum.reduce([min_line(values)[0] for values in groups])
                value = CEILING // np.maximum(1, worst)
        elif kind == "B":
            observed = span(lengths - (depths if rule["predictor"] == "fork" else frames))
            value = observed == 0 if ceiling_only else CEILING // (1 + (observed + 1) // 2)
        else:
            matches = lengths % rule["modulus"] == mod_prediction(rule, frames)
            value = matches.all(axis=1) if ceiling_only else 4 * matches.sum(axis=1)
        np.maximum(results, value, out=results)
    return results


def oracles(rules):
    """Independent finite line search, literal number words and batch/scalar agreement."""
    toy = ([100 + 3 * i for i in range(9)], list(range(20, 29)), [0] * 36)
    table = tally(rules, *toy)
    assert table[0]["id"] == "A/interleaved" and table[0]["witness"]["fits"][0]["step"] == 3
    assert table[0]["witness"]["residual"] == 0 and table[0]["score"] == 36
    for language, words in (
        ("en", "prefix/one prefix/two prefix/three prefix/four prefix/five "
               "prefix/six prefix/seven prefix/eight prefix/nine"),
        ("fi", "alku/yksi alku/kaksi alku/kolme alku/neljä alku/viisi "
               "alku/kuusi alku/seitsemän alku/kahdeksan alku/yhdeksän"),
    ):
        strings = [word + "/tail" for word in words.split()]
        tree = tuple(len(commonprefix([strings[i], strings[j]])) for i, j in PAIRS)
        test = next(row for row in tally(rules, toy[0], toy[1], tree)
                    if f"C/{language}-cardinal/interleaved/1" in (row["id"], *row["aliases"]))
        assert test["score"] == 36 and test["witness"]["shared_prefix"] == len(strings[0].split("/")[0]) + 1
    random = Random(1856)
    line_checks, batch_checks = 0, 0
    for width in (4, 5, 9):
        batch = np.array([[random.randrange(10, 34) for _ in range(width)] for _ in range(256)],
                         dtype=np.int16)
        batch[:10] = [[12 + i * slope + random.randrange(-1, 2) for i in range(width)]
                      for slope in range(-4, 6)]
        r, a, b = min_line(batch)
        np.testing.assert_array_equal(r, np.max(np.abs(batch - a[:, None] - b[:, None] * np.arange(width)), axis=1))
        for row, actual in zip(batch.tolist(), r, strict=True):
            best = 500
            # The toy spans are at most 42. A slope beyond 50 cannot improve on slope zero.
            for slope in range(-50, 51):
                adjusted = [x - slope * i for i, x in enumerate(row)]
                best = min(best, (max(adjusted) - min(adjusted) + 1) // 2)
            assert best == actual
            line_checks += 1
        np.testing.assert_array_equal(near_line(batch), r <= 1)
    for _ in range(5):
        bodies = [random.choice("abc") + random.choice("abc") + chr(97 + i) for i in range(9)]
        tree = prefix_lengths(bodies)
        lengths = np.array([[random.randrange(85, 151) for _ in range(9)] for _ in range(24)], dtype=np.int16)
        frames = np.array([random.sample(range(83), 9) for _ in lengths], dtype=np.int16)
        expected = [tally(rules, ll, ff, tree)[0]["score"] for ll, ff in zip(lengths, frames, strict=True)]
        np.testing.assert_array_equal(max_scores(rules, lengths, frames, tree), expected)
        np.testing.assert_array_equal(max_scores(rules, lengths, frames, tree, ceiling_only=True),
                                      np.array(expected) == CEILING)
        batch_checks += len(lengths)
    return dict(manual_progression=1, manual_number_word_trees=2,
                independently_exhausted_integer_lines=line_checks, scalar_batch_checks=batch_checks)
