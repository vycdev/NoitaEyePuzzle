"""Exact and synthetic power of the W425 singleton and alias-set forecasts."""

import json
import random
from collections import defaultdict
from fractions import Fraction
from itertools import product
from math import prod, sqrt
from time import perf_counter

from aliases import independent_aliases, judge_aliases
from membership import independent_judge, member_judge
from replay import independent_sources
from screen import ARMS, GLYPHS, sources, write_receipt

LAWS = ((1,), (1, 1), (1, 1, 1), (1, 1, 1, 1), (1,) * 8, (3, 1), (4, 2, 1))
N = 16_384


def exact_by_subsets(weights, title_count, companion_count):
    p = tuple(Fraction(w, sum(weights)) for w in weights)
    all_singleton = sum(v ** title_count for v in p)
    good_singleton = sum(v ** (title_count + companion_count) for v in p)
    states = {0: Fraction(1)}
    for _ in range(title_count):
        merged = defaultdict(Fraction)
        for observed, probability in states.items():
            for i, v in enumerate(p):
                merged[observed | (1 << i)] += probability * v
        states = merged
    member = sum(chance * sum(v for i, v in enumerate(p) if observed & (1 << i)) ** companion_count
                 for observed, chance in states.items())
    return 1 - all_singleton, good_singleton, all_singleton - good_singleton, member


def exact_by_choices(weights, title_count, companion_count):
    length = title_count + companion_count
    total = sum(weights) ** length
    counts = [0, 0, 0, 0]
    for choices in product(range(len(weights)), repeat=length):
        seen = set(choices[:title_count])
        target = set(choices[title_count:])
        mass = prod(weights[i] for i in choices)
        member = target <= seen
        group = (1 if member else 2) if len(seen) == 1 else 0
        counts[group] += mass
        counts[3] += mass * member
    return tuple(Fraction(count, total) for count in counts)


def compound_power(weights, words):
    title, companion = words
    shared = {token[0]: (title.count(token) * 2, companion.count(token) * 2)
              for token in set(title) & set(companion)}
    per_token = {base: exact_by_subsets(weights, a, b) for base, (a, b) in shared.items()}
    assert per_token == {base: exact_by_choices(weights, a, b) for base, (a, b) in shared.items()}
    inactive, good, bad = range(3)

    def combine(am, tm, im):
        return per_token["α"][am] * per_token["τ"][tm] * per_token["ι"][im]

    totals = [combine(a, t, i) for a, t, i in product((inactive, good, bad), repeat=3)
              if a == good and bad not in (t, i) and good in (t, i)]
    exact = sum(totals)
    membership = prod(values[3] for values in per_token.values())
    direct = per_token["α"][good] * (
        per_token["τ"][good] * per_token["ι"][inactive] +
        per_token["τ"][inactive] * per_token["ι"][good] +
        per_token["τ"][good] * per_token["ι"][good])
    assert direct == exact
    return {"by_token": {token: list(map(str, group)) for token, group in sorted(per_token.items())},
            "singleton": {"exact": str(exact), "fraction": float(exact)},
            "membership": {"exact": str(membership), "fraction": float(membership)}}


def supplied_chart(rng, words, weights):
    title, companion = words
    common = set(title) & set(companion)
    all_tokens = sorted(set(title + companion))
    count = len(common) * len(weights) + len(all_tokens) - len(common)
    glyphs = iter(rng.sample(GLYPHS, count))
    encode = {token: tuple(next(glyphs) for _ in range(len(weights) if token in common else 1))
              for token in all_tokens}
    decode = {glyph: token for token, aliases in encode.items() for glyph in aliases}
    assert len(decode) == count
    return encode, decode


def wilson99(calls, total):
    z = 2.5758293035489004
    raw = calls / total
    correction = 1 + z * z / total
    center = (raw + z * z / (2 * total)) / correction
    radius = z * sqrt(raw * (1 - raw) / total + z * z / (4 * total * total)) / correction
    return [max(0.0, center - radius), min(1.0, center + radius)]


def simulate(weights, index, normalized):
    rng = random.Random(42560000 + index)
    charts = {arm: supplied_chart(rng, words, weights) for arm, words in normalized.items()}
    calls = {"singleton": 0, "membership": 0}
    for i in range(N):
        arm = ARMS[i % 2]
        words = normalized[arm]
        encode, decode = charts[arm]
        spans = []
        for word in words:
            two = []
            for _ in range(2):
                encoded = tuple(encode[token][0] if len(encode[token]) == 1 else
                                rng.choices(encode[token], weights=weights, k=1)[0] for token in word)
                assert tuple(decode[glyph] for glyph in encoded) == word
                assert all(a != b for a, b in zip(encoded, encoded[1:]))
                two.append(encoded)
            spans.append(tuple(two))
        exact = judge_aliases(words, *spans)
        membership = member_judge(words, *spans)
        assert exact == independent_aliases(words, *spans)
        assert membership == independent_judge(words, *spans)
        calls["singleton"] += exact[0] is not None
        calls["membership"] += membership[1] is not None
    return {name: {"calls": n, "fraction": n / N, "wilson99": wilson99(n, N)}
            for name, n in calls.items()}


def main():
    started = perf_counter()
    normalized = sources()
    assert normalized == independent_sources()
    measurements = []
    for i, weights in enumerate(LAWS):
        law = compound_power(weights, normalized[ARMS[0]])
        assert law == compound_power(weights, normalized[ARMS[1]])
        measured = simulate(weights, i, normalized)
        measurements.append({"weights": weights, "seed": 42560000 + i, "exact": law,
                             "simulation": measured})
    receipt = {"cases_per_law": N, "measurements": measurements,
               "elapsed_seconds": perf_counter() - started, "eye_data": False}
    write_receipt("alias_power.json", receipt)
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
