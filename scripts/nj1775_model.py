"""Unconditioned practice decks with fixed, arbitrary or non-adjacent readers."""

from collections import Counter
from itertools import combinations, product
from math import comb, factorial, log2
from random import Random

from el1774_model import IDENTITY, LANGUAGES, LAWS, N, SITES, measure, proposal

LAYOUTS = ('floor', 'random', 'no-adjacent')
CELLS = tuple(product(LAWS, LAYOUTS, LANGUAGES))
FEATURES = ('doubles', 'flatness', 'empty_domains')


def separated(sites, n):
    site_set = set(sites)
    return len(site_set) == len(sites) and all((site + 1) % n not in site_set for site in sites)


def marked_bank(n, start, separators):
    sites = [start]
    previous = -1
    for bar in separators:
        sites.append((sites[-1] + bar - previous + 1) % n)
        previous = bar
    return sites


def bank(layout, seed, n=N, k=len(SITES)):
    if layout == 'floor':
        return SITES
    rng = Random(seed)
    if layout == 'random':
        return tuple(rng.sample(range(n), k))
    assert layout == 'no-adjacent' and 0 < 2 * k <= n
    # Mark a reader and split n-2k spare sites among the k cyclic gaps.
    # Each legal subset has exactly k equally probable marked descriptions.
    start = rng.randrange(n)
    bars = sorted(rng.sample(range(n - k - 1), k - 1))
    sites = marked_bank(n, start, bars)
    assert separated(sites, n)
    rng.shuffle(sites)
    return tuple(sites)


def bank_count(n, k):
    marked = n * comb(n - k - 1, k - 1)
    count, remainder = divmod(marked, k)
    assert remainder == 0
    # Independent count according to whether vertex 0 belongs to the subset.
    assert count == comb(n - k, k) + comb(n - k - 1, k - 1)
    return count


def verify_small_banks():
    checked = 0
    for n in range(3, 11):
        for k in range(1, n // 2 + 1):
            exhaustive = {sites for sites in combinations(range(n), k) if separated(sites, n)}
            descriptions = Counter(
                tuple(sorted(marked_bank(n, start, bars)))
                for start in range(n)
                for bars in combinations(range(n - k - 1), k - 1)
            )
            assert descriptions == dict.fromkeys(exhaustive, k)
            assert len(exhaustive) == bank_count(n, k)
            checked += 1
    return checked


def layout_sizes():
    k = len(SITES)
    counts = {'floor': 1, 'random': comb(N, k), 'no-adjacent': bank_count(N, k)}
    order = factorial(k)
    return {
        layout: dict(
            subsets=count, subset_bits=log2(count),
            ordered_keys=count * (1 if layout == 'floor' else order),
            ordered_bits=log2(count * (1 if layout == 'floor' else order)),
            bits_saved_from_random=log2(counts['random']) - log2(count),
        )
        for layout, count in counts.items()
    }


def practice_draw(practice, text, law, readers, key_seed, audit=False):
    rng = Random(key_seed)
    reset = rng.sample(range(N), N)
    moves = [IDENTITY] * len(SITES) if law == 'identity' else [
        proposal(law, letter, rng) for letter in range(len(SITES))
    ]
    cipher = practice.replay(text, reset, moves, readers)
    stats, nodes = measure(cipher, check_domains=audit)
    assert nodes == 69
    # Movement uses pull coordinates. This checks adjacency against the
    # physical ciphertext without imposing a restriction on the move rows.
    predicted = sum(
        (moves[a][readers[b]] + 1) % N == readers[a]
        for body in text for a, b in zip(body, body[1:])
    )
    assert stats['doubles'] == predicted
    if audit and law != 'identity':
        from collections import deque

        for body, emitted in zip(text, cipher, strict=True):
            deck = deque(reset)
            for letter, glyph in zip(body, emitted, strict=True):
                assert deck[readers[letter]] == glyph
                deck.rotate(-1)
                deck = deque(deck[site] for site in moves[letter])
    return stats, cipher
