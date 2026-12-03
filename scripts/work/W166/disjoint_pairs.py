"""Compute the source-only prediction ceiling for disjoint-pair phases."""

import json
import time
from bisect import bisect_right
from collections import Counter
from itertools import accumulate, product

from screen import LINES, RESULT_DIR, letters

POLICIES = tuple(product(("plain", "leading_sentinel", "skip_initial"), (False, True)))


def paired(lines, policy):
    start, pad = policy
    tagged = [(letter, number) for number, line in enumerate(lines) for letter in line]
    if start == "leading_sentinel":
        tagged.insert(0, ("^", 0))
    elif start == "skip_initial":
        tagged.pop(0)
    if pad and len(tagged) % 2:
        tagged.append(("$", len(lines) - 1))
    result = [set() for _ in lines]
    for (a, _), (b, owner) in zip(tagged[::2], tagged[1::2]):
        result[owner].add(a + b)
    return result


def absolute_index_pairs(lines, policy):
    start, pad = policy
    whole = "".join(lines)
    initial = {"plain": 0, "leading_sentinel": -1, "skip_initial": 1}[start]
    boundaries = tuple(accumulate(map(len, lines)))
    result = [set() for _ in lines]
    for i in range(initial, len(whole), 2):
        if i + 1 == len(whole) and not pad:
            break
        a = "^" if i < 0 else whole[i]
        b = "$" if i + 1 == len(whole) else whole[i + 1]
        line = bisect_right(boundaries, min(i + 1, len(whole) - 1))
        result[line].add(a + b)
    return result


def coverage(a, b, separate_music):
    training = set.union(*a[:3], *b[:3])
    return len(training & a[3] & b[3]), len(training & a[4] & separate_music)


def census(lines, pairer):
    continuous = []
    for policy in POLICIES:
        a = pairer(lines, policy)
        b = pairer(lines[:4], policy)
        c, = pairer(lines[-1:], policy)
        continuous.append(coverage(a, b, c))
    options = [[pairer((line,), policy)[0] for policy in POLICIES] for line in lines]
    separate = [coverage(list(selected), list(selected[:4]), selected[4])
                for selected in product(*options)]
    return continuous, separate


def summarize(counts):
    return {
        "settings": len(counts),
        "covered_types_histogram": [{"fourth": fourth, "music": music, "settings": n}
                                    for (fourth, music), n in sorted(Counter(counts).items())],
        "max_fourth": max(fourth for fourth, _ in counts),
        "max_music": max(music for _, music in counts),
        "meets_both_floors": sum(fourth >= 4 and music >= 2 for fourth, music in counts),
    }


def run():
    started = time.perf_counter()
    lines = tuple(map(letters, LINES))
    continuous, separate = census(lines, paired)
    assert (continuous, separate) == census(lines, absolute_index_pairs)
    result = {"policies": POLICIES, "continuous": summarize(continuous),
              "by_line": summarize(separate), "wall_seconds": time.perf_counter() - started}
    (RESULT_DIR / "disjoint_pairs.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key != "policies"}, indent=2))


if __name__ == "__main__":
    run()
