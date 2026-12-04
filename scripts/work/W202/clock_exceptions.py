"""Exact minimum disagreement under shared clock-dependent relabelling."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, permutations, product
import json
from random import Random
from time import perf_counter

from screen import HEAD, LETTERS, PANELS, RESULTS, TAILS, read_eyes
from shared_clocks import close


def gain_dp(edges):
    right_ids = {b: i for i, b in enumerate(sorted({b for _, b in edges}))}
    by_left = defaultdict(list)
    for (a, b), weight in edges.items():
        by_left[a].append((1 << right_ids[b], weight))
    rows = tuple(by_left.values())

    @lru_cache(None)
    def max_gain(i, used):
        if i == len(rows):
            return 0
        scores = [max_gain(i + 1, used)]
        scores.extend(weight + max_gain(i + 1, used | bit) for bit, weight in rows[i] if not used & bit)
        return max(scores)

    return max_gain(0, 0)


def disjoint_edge_replay(edges):
    pending = set(edges)
    total = 0
    while pending:
        seed = pending.pop()
        component = {seed}
        left, right = {seed[0]}, {seed[1]}
        while True:
            more = {(a, b) for a, b in pending if a in left or b in right}
            if not more:
                break
            component.update(more)
            pending.difference_update(more)
            left.update(a for a, _ in more)
            right.update(b for _, b in more)
        admissible = [0]
        for size in range(1, min(len(left), len(right)) + 1):
            admissible.extend(sum(edges[a, b] for a, b in selection)
                              for selection in combinations(sorted(component), size)
                              if len({a for a, _ in selection}) == len({b for _, b in selection}) == size)
        total += max(admissible)
    return total


def distance(texts, bodies):
    differences = Counter()
    baseline = 0
    for (a, b), (x, y) in zip(zip(*texts), zip(*bodies)):
        equal = x == y
        baseline += equal
        differences[a, b] += 1 if equal else -1
    edges = {pair: gain for pair, gain in differences.items() if gain > 0}
    gain = gain_dp(edges)
    assert gain == disjoint_edge_replay(edges)
    exceptions = baseline - gain
    assert (exceptions == 0) == (close(texts, bodies) is not None)
    return exceptions


def toy_checks():
    counts = Counter()
    for k in range(128):
        rng = Random(20261204302 + k)
        words = [rng.choices(LETTERS[:3], k=rng.randrange(3, 10)) for _ in range(2)]
        alphabet = range(6)
        symbols = [tuple(dict.fromkeys(text)) for text in words]
        samples = [rng.choices(alphabet, k=len(text)) for text in words]
        if k % 2 == 0:
            keys = [dict(zip(names, rng.sample(alphabet, len(names)))) for names in symbols]
            rows = [rng.sample(alphabet, 6) for _ in range(max(map(len, words)))]
            samples = [[rows[i][key[letter]] for i, letter in enumerate(text)] for text, key in zip(words, keys)]
        comparisons = tuple((a, b, x == y) for (a, b), (x, y) in zip(zip(*words), zip(*samples)))
        truth = len(comparisons)
        for aa, bb in product(*(permutations(alphabet, len(names)) for names in symbols)):
            ca, cb = (dict(zip(names, slots)) for names, slots in zip(symbols, (aa, bb)))
            truth = min(truth, sum((ca[a] == cb[b]) != expected for a, b, expected in comparisons))
            if truth == 0:
                break
        assert truth == distance(words, samples)
        assert k % 2 or truth == 0
        counts[truth] += 1
    return dict(counts)


def main():
    begin = perf_counter()
    toy = toy_checks()
    eyes, _ = read_eyes()
    distributions = defaultdict(Counter)
    low_distance = defaultdict(list)
    for start in range(2):
        for p, q in combinations(range(len(eyes)), 2):
            eyes_pair = eyes[p], eyes[q]
            for label, texts in [
                ("issuer", (HEAD, HEAD)),
                *((f"issue_{a}{b}", (HEAD + TAILS[a], HEAD + TAILS[b])) for a, b in product(range(2), repeat=2)),
            ]:
                value = distance(texts, tuple(body[start:start + len(text)] for text, body in zip(texts, eyes_pair)))
                distributions[label][value] += 1
                if label != "issuer":
                    distributions["full"][value] += 1
                if value <= 2:
                    low_distance[label].append([start, PANELS[p], PANELS[q], value])
    receipt = {"toy": toy, "distances": distributions, "one_or_two_exceptions": low_distance,
               "seconds": perf_counter() - begin}
    (RESULTS / "clock_exceptions.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({key: value for key, value in receipt.items() if key != "one_or_two_exceptions"}))


if __name__ == "__main__":
    main()
