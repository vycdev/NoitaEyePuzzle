"""Exact matched counterexamples for ordering repeat dose by Type-2 size."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from random import Random
from time import monotonic

from controls import bigrams, equality_kernel, no_doubles
from run import OUT, store
from trie import END, compressed_membership, literal_membership

NEW_ROLE = -2
SEED = 3462026121100
BENCHMARK_LENGTHS = (96, 112, 128)


def previous_from_first(pattern):
    last = {}
    result = []
    for i, role in enumerate(pattern):
        result.append(i - last.get(role, i))
        last[role] = i
    return tuple(result)


def extensions_type_two(word):
    """Use raw right branching and left-context-specific right branching."""
    contexts = {}
    terminated = (*word, END)
    for lo in range(len(terminated)):
        first = {}
        pattern = []
        left = word[lo - 1] if lo else None
        for hi in range(lo, len(terminated)):
            following = terminated[hi]
            right_role = END if following == END else first.get(following, NEW_ROLE)
            key = tuple(pattern)
            if key not in contexts:
                contexts[key] = (set(), defaultdict(set))
            all_right, by_left = contexts[key]
            all_right.add(right_role)
            if left is not None:
                left_role = first.get(left, NEW_ROLE)
                if left == following:
                    normalized = 0
                elif right_role >= 0:
                    normalized = right_role + 1
                else:
                    normalized = right_role
                by_left[left_role].add(normalized)
            pattern.append(first.setdefault(following, hi - lo))

    nodes = set()
    for pattern, (right, by_left) in contexts.items():
        if len(right) >= 2:
            for role, possibilities in by_left.items():
                if len(possibilities) == 1:
                    extended = (0, *(0 if first_role == role else first_role + 1 for first_role in pattern))
                    nodes.add(previous_from_first(extended))
    return nodes


def repeat_dose(word):
    groups = defaultdict(list)
    for width in (4, 5):
        for i in range(len(word) - width + 1):
            window = word[i:i + width]
            if width - len(set(window)) >= 2:
                groups[width, equality_kernel(window)].append(i)
    return sum(b - a >= width for (width, _), sites in groups.items() for a, b in combinations(sites, 2))


def normalize(word):
    ranks = {}
    return tuple(ranks.setdefault(glyph, len(ranks)) for glyph in word)


@lru_cache(maxsize=None)
def core_score(word):
    result = literal_membership(word)
    assert result == compressed_membership(word)
    assert result[1] == extensions_type_two(word)
    return repeat_dose(word), len(result[1])


def legal_words(length):
    if length == 1:
        yield from ((symbol,) for symbol in range(4))
        return
    for prefix in legal_words(length - 1):
        for symbol in range(4):
            if prefix[-1] != symbol:
                yield (*prefix, symbol)


def edge_key(word):
    return word[0], word[-1], tuple(sorted(bigrams(word).items()))


def measure_matched_menu():
    outcomes = []
    witnesses = {}
    for length in range(4, 11):
        groups = defaultdict(list)
        for word in legal_words(length):
            repeats, score = core_score(normalize(word))
            groups[edge_key(word)].append((repeats, score, word))
        counts = Counter()
        for words in groups.values():
            for low, high in combinations(sorted(words), 2):
                if high[0] > low[0]:
                    delta = high[1] - low[1]
                    sign = (delta > 0) - (delta < 0)
                    counts[sign] += 1
                    if sign not in witnesses:
                        assert Counter(low[2]) == Counter(high[2])
                        witnesses[sign] = {"low_dose": low, "high_dose": high, "length": length}
        outcomes.append({"length": length, "words": sum(map(len, groups.values())),
                         "profiles": len(groups), "score_sign_counts": counts})
    return outcomes, witnesses


def padding(length, unoccupied, rng):
    for _ in range(10_000):
        pad = unoccupied + [rng.choice(unoccupied) for _ in range(length - len(unoccupied))]
        rng.shuffle(pad)
        if no_doubles(pad):
            split = rng.randrange(1, len(pad))
            return tuple(pad[:split]), tuple(pad[split:])
    raise RuntimeError("common high-alphabet padding cap")


def lift_pairs(witnesses):
    rng = Random(SEED)
    rows = {}
    for sign, info in sorted(witnesses.items()):
        low, high = info["low_dose"][2], info["high_dose"][2]
        tail_labels = sorted(set(range(83)) - set(low))
        for length in BENCHMARK_LENGTHS:
            counts = Counter()
            first = None
            for _ in range(128):
                head, end = padding(length - len(low), tail_labels, rng)
                a, b = head + low + end, head + high + end
                assert edge_key(a) == edge_key(b) and Counter(a) == Counter(b)
                assert len(set(a)) == 83 and no_doubles(a) and no_doubles(b)
                r1, t1 = core_score(a)
                r2, t2 = core_score(b)
                outcome = (r2 - r1, t2 - t1)
                counts[outcome] += 1
                if first is None and r2 > r1 and ((t2 > t1) - (t2 < t1)) == sign:
                    first = {"prefix": head, "suffix": end, "repeat_delta": r2 - r1, "type_two_delta": t2 - t1}
            rows[f"{sign}/{length}"] = {"deltas": [(*delta, n) for delta, n in sorted(counts.items())],
                                        "surviving_witness": first}
    return rows


def main():
    then = monotonic()
    finite, witnesses = measure_matched_menu()
    finite_checks = core_score.cache_info().currsize
    core_score.cache_clear()
    print("Follow-up G finite witnesses", witnesses, "classes", finite_checks, flush=True)
    lifts = lift_pairs(witnesses)
    result = {"finite": finite, "witnesses": witnesses, "normalized_words": finite_checks,
              "high_alphabet": lifts, "seconds": monotonic() - then}
    store(OUT / "ordering.json", result, compact=True)
    print("Follow-up G high-alphabet signed pairs", {k: v["deltas"] for k, v in lifts.items()}, flush=True)


if __name__ == "__main__":
    main()
