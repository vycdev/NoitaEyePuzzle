#!/usr/bin/env python3
"""Verify opportunity certificates with literal mate propagation and tiny brute force."""

import json
import random
import time
from collections import Counter
from itertools import permutations, product

from bounds import all_words
from opportunity import opportunity
from replay import reference_score
from screen import MODES, RESULTS, geometry, load_inputs, no_double

NODE_CAP = 30_000
TINY_CASES = 192
TINY_SEED = 1474132


def halves(word):
    n = len(word) // 2
    return word[:n], word[-n:]


def full_or_half_counts(word, mode):
    return (Counter(word),) if mode == "whole" else tuple(map(Counter, halves(word)))


def multiplicities(word):
    return tuple(word.count(a) for a in range(4))


def brute_eligible(word, mode, lookup, minimum_repeats):
    if any(sum(n >= 2 for n in values.values()) < minimum_repeats
           for values in full_or_half_counts(word, mode)):
        return None
    stop = len(word) if mode == "whole" else len(word) // 2
    if any(lookup[word[i]] != word[-i - 1] for i in range(stop)):
        return None
    return {tuple(sorted((word[i], word[-i - 1]))) for i in range(stop)
            if word[i] != word[-i - 1]}


def brute_opportunity(words, forward, mode, repeat_floor, swap_floor, split):
    possible = []
    for word in words:
        candidates = [candidate for candidate in all_words(multiplicities(word)) if no_double(candidate)]
        if split:
            candidates = [candidate for candidate in candidates if
                          full_or_half_counts(candidate, "half") == full_or_half_counts(word, "half")
                          and (len(word) % 2 == 0 or candidate[len(word) // 2] == word[len(word) // 2])]
        possible.append(candidates)
    if forward is not None:
        assert all(tuple(forward[a] for a in word) in possible[1] for word in possible[0])

    for lookup in permutations(range(4)):
        if any(lookup[lookup[a]] != a for a in range(4)):
            continue
        if forward is not None:
            for left in possible[0]:
                a = brute_eligible(left, mode, lookup, repeat_floor)
                if a is None:
                    continue
                right = tuple(forward[g] for g in left)
                b = brute_eligible(right, mode, lookup, repeat_floor)
                if b is not None and len(a | b) >= swap_floor:
                    return True
        else:
            a, b = [
                {frozenset(links) for word in lane
                 if (links := brute_eligible(word, mode, lookup, repeat_floor)) is not None}
                for lane in possible
            ]
            if any(len(x | y) >= swap_floor for x, y in product(a, b)):
                return True
    return False


def tiny_audit():
    rng = random.Random(TINY_SEED)
    outcomes = Counter()
    for trial in range(TINY_CASES):
        coupled = trial % 2 == 0
        split = trial % 4 >= 2
        mode = MODES[(trial // 4) % 2]
        repeat_floor = (trial // 8) % 3
        swap_floor = (trial // 24) % 3
        words = []
        for _ in range(2):
            seq = []
            for _ in range(rng.randint(2, 8)):
                seq.append(rng.choice([a for a in range(4) if not seq or a != seq[-1]]))
            words.append(tuple(seq))
        forward = None
        if coupled:
            forward = dict(enumerate(rng.sample(range(4), 4)))
            words[1] = tuple(forward[a] for a in words[0])
        margins = [full_or_half_counts(word, "half") for word in words] if split else None
        centers = tuple(word[len(word) // 2] if len(word) % 2 else None for word in words) if split else None
        predicted = opportunity(list(map(Counter, words)), forward, mode,
                                repeat_floor, swap_floor, margins, centers)
        actual = brute_opportunity(words, forward, mode, repeat_floor, swap_floor, split)
        assert predicted["status"] in ("unknown", "possible" if actual else "impossible"), (
            words, forward, mode, repeat_floor, swap_floor, split, predicted, actual,
        )
        outcomes[(mode, split, actual, predicted["status"])] += 1
    return [[*key, count] for key, count in sorted(outcomes.items())]


def independent_center_search(counts, centers, forward, mode, margins):
    """Branch on each glyph's permissible literal partners; propagate forward and inverse."""
    residual = [Counter(counts[leg]) for leg in range(2)]
    for leg, center in enumerate(centers):
        if center is not None:
            residual[leg][center] -= 1
    residual = [+histogram for histogram in residual]
    symbols = set().union(*residual)
    force_fixed = set(centers) if mode == "whole" else set()
    neighbors = {}
    if forward is not None:
        active = {a: forward[a] for a in residual[0]}
        neighbors = active, {b: a for a, b in active.items()}
    if margins is None:
        colors = {a: tuple(histogram[a] for histogram in residual) for a in symbols}
        target = colors
    else:
        colors = {a: tuple(histogram[a] for pair in margins for histogram in pair) for a in symbols}
        target = {a: tuple(c[i] for i in (1, 0, 3, 2)) for a, c in colors.items()}

    def candidate(a, b):
        if colors[a] != target[b]:
            return False
        if a != b:
            return a not in force_fixed and b not in force_fixed
        return all(histogram[a] % 2 == 0 for histogram in residual)

    def propagate(a, b):
        forced = {}
        todo = [(a, b)]
        while todo:
            a, b = todo.pop()
            if a in forced:
                if forced[a] != b:
                    return None
                continue
            if b in forced or not candidate(a, b):
                return None
            forced[a] = b
            forced[b] = a
            for direction in neighbors:
                aa, bb = direction.get(a), direction.get(b)
                if (aa is None) != (bb is None):
                    return None
                if aa is not None:
                    todo.append((aa, bb))
        return forced

    bundles = {a: [bundle for b in sorted(symbols) if (bundle := propagate(a, b)) is not None]
               for a in sorted(symbols)}
    repeated = {a for a in symbols if any(histogram[a] >= 2 for histogram in residual)}
    n_nodes = 0

    def search(matches):
        nonlocal n_nodes
        n_nodes += 1
        if n_nodes > NODE_CAP:
            raise TimeoutError("independent mate propagation cap")
        if mode == "half" and repeated <= matches.keys():
            for histogram in residual:
                richness = 0
                for a, count in histogram.items():
                    if count >= 2:
                        b = matches[a]
                        if a == b:
                            richness += count >= 4
                        elif a < b:
                            richness += min(2, count // 2)
                if richness < 2:
                    return False
        if len(matches) == len(symbols):
            swaps = {a for a, b in matches.items() if a != b}
            return len(swaps) >= 4 and all(
                center is not None or not swaps.isdisjoint(histogram)
                for center, histogram in zip(centers, residual)
            )
        candidates = repeated - matches.keys() if mode == "half" else set()
        if not candidates:
            candidates = symbols - matches.keys()
        alternatives = []
        for a in sorted(candidates):
            remaining = [row for row in bundles[a] if all(matches.get(b, c) == c for b, c in row.items())]
            if not remaining:
                return False
            if not alternatives or len(remaining) < len(alternatives):
                alternatives = remaining
        return any(search(matches | row) for row in alternatives)

    try:
        return search({}), n_nodes
    except TimeoutError:
        return None, n_nodes


def full_size_audit():
    atlas, bodies, _ = load_inputs()
    items, _ = geometry(atlas, bodies)
    support = {(row["comparison"], row["mode"]): row for row in
               json.loads((RESULTS / "opportunity.json").read_bytes())["rows"]}
    counts = Counter()
    for ident, _, _, windows, forward in items:
        histograms = list(map(Counter, windows))
        choices = [tuple(sorted(histogram)) if len(window) % 2 else (None,)
                   for histogram, window in zip(histograms, windows)]
        if forward is None:
            centers = list(product(*choices))
        else:
            centers = [(a, forward.get(a)) for a in choices[0]]
        margins = [full_or_half_counts(window, "half") for window in windows]
        fixed_centers = tuple(window[len(window) // 2] if len(window) % 2 else None for window in windows)
        for mode in MODES:
            recorded = support[ident, mode]
            known_modes = [
                ("primary_support", centers, None),
                ("half_margin_support", [fixed_centers], margins),
            ]
            for name, center_menu, margins_or_none in known_modes:
                estimate = recorded[name]
                found = 0
                assert len(center_menu) == estimate["centers"]
                for choice in center_menu:
                    if mode == "half" and (
                        any(sum(h.values()) - len(h) < 4 for h in histograms)
                        or (margins_or_none is not None and any(
                            sum(n >= 2 for n in h.values()) < 2 for pair in margins_or_none for h in pair
                        ))
                    ):
                        possible, nodes = False, 0
                    else:
                        possible, nodes = independent_center_search(
                            histograms, choice, forward, mode, margins_or_none
                        )
                    assert possible is not None
                    counts["center_choices"] += 1
                    counts["search_nodes"] += nodes
                    found += possible
                assert found == estimate["reasons"].get("witness", 0), (ident, mode, name, found, estimate)
                if found:
                    generated = list(map(tuple, estimate["witness"]["windows"]))
                    assert list(map(Counter, generated)) == histograms
                    assert all(no_double(word) for word in generated)
                    assert reference_score(generated, mode) == (True, True)
                    if forward is not None:
                        assert tuple(forward[a] for a in generated[0]) == generated[1]
                counts["witness_centers"] += found
                counts["rows"] += 1
    return dict(counts)


def main():
    start = time.monotonic()
    tiny = tiny_audit()
    full = full_size_audit()
    output = {"tiny_cases": TINY_CASES, "tiny_seed": TINY_SEED, "tiny_decisions": tiny,
              "full_size": full, "node_cap": NODE_CAP, "seconds": time.monotonic() - start}
    (RESULTS / "support_audit.json").write_text(json.dumps(output, indent=2) + "\n")
    print(output)


if __name__ == "__main__":
    main()
