"""Practice-deck laws and the three published Noita puzzle statistics."""
from collections import Counter
from itertools import chain
from math import comb
from random import Random
import random
from unittest.mock import patch

from cr1413_common import definitions
import cz1759_packets
from cz1760_packets import practice_recipe
from cz1759_model import physical_windows, prefix_lengths
from fm1577_common import decrypt, encrypt
from ft1578_runtime import ROOT
from rn1770_audit import domain_oracle, trie_hits
from rn1770_measure import candidate_sites
from rr1769_measure import N, SITES, rotation

LAWS = ('L1249', 'W4', 'W8', 'C0nd')
LAYOUTS = ('floor', 'random')
LANGUAGES = ('en', 'fi')
FEATURES = ('doubles', 'flatness', 'empty_domains')
IDENTITY = list(range(N))
DEPTH = 18
GRID, ADVANCE = rotation()
assert ADVANCE == 1
THREE_CYCLES = 2 * comb(N, 3)
TWO_SWAPS = 3 * comb(N, 4)


class Practice:
    def __init__(self, frame, bodies):
        self.pairs = [tuple(pair) for pair in frame['opening_pairs']]
        self.windows = frame['planted_windows']
        self.lengths = frame['lengths']
        tree = [(depth, groups) for depth, groups in frame['opening_tree']]
        assert [depth for depth, _ in tree] == [2, 5, 9, 20, 24]
        assert len(self.windows) == 18 and len(self.pairs) == 36 and sum(self.lengths) == 1027
        self.recipe = practice_recipe(self.pairs, tree)
        self.bodies = bodies

    def source(self, book, source_seed):
        with patch.multiple(cz1759_packets, seed=lambda _: source_seed, recipe=lambda: self.recipe,
                            read_body=lambda spec: self.bodies[spec['id']]):
            return cz1759_packets.source(N, 'EL1774', book, self.windows)

    def replay(self, text, reset, moves, readers):
        assert sorted(reset) == IDENTITY and len(set(readers)) == len(SITES)
        assert all(sorted(row) == IDENTITY for row in moves)
        cipher = encrypt(text, reset, moves, readers)
        assert decrypt(cipher, reset, moves, readers) == text
        assert list(map(len, cipher)) == self.lengths and prefix_lengths(cipher) == self.pairs
        key = dict(q=reset, T=moves, plaintext=text)
        assert not physical_windows(dict(n=N, ciphertext=cipher), key, self.windows)
        return cipher


def banks(layout, random_seed, tick):
    if layout == 'floor':
        return SITES, SITES, 0
    rng = Random(random_seed)
    raw = tuple(rng.sample(range(N), len(SITES)))
    conditioned = raw
    rejects = 0
    # 1771 required the first reader's predecessor to be outside the bank.
    while (conditioned[0] - 1) % N in conditioned:
        tick()
        rejects += 1
        conditioned = tuple(rng.sample(range(N), len(SITES)))
    return raw, conditioned, rejects


def proposal(law, letter, rng):
    """Draw the original move prior before applying its no-double predicate."""
    row = IDENTITY.copy()
    if law == 'C0nd':
        rng.shuffle(row)
        return row
    if letter == 0:
        return row
    if law == 'L1249':
        # Even endpoint transposition defect 0 or 2. Random ordered distinct
        # sites are uniform within each cycle shape, with constant multiplicity.
        kind = rng.randrange(1 + THREE_CYCLES + TWO_SWAPS)
        if kind == 0:
            return row
        if kind <= THREE_CYCLES:
            a, b, c = rng.sample(range(N), 3)
            row[a], row[b], row[c] = b, c, a
        else:
            a, b, c, d = rng.sample(range(N), 4)
            row[a], row[b], row[c], row[d] = b, a, d, c
    else:
        support = sorted(rng.sample(range(N), int(law[1:])))
        images = support.copy()
        # An exact-width move uses a uniform derangement. This is part of
        # the move law and is unrelated to adjacent-double conditioning.
        while True:
            rng.shuffle(images)
            if all(x != y for x, y in zip(support, images, strict=True)):
                break
        for site, image in zip(support, images, strict=True):
            row[site] = image
    return row


def universal_no_double(row, letter, readers):
    return all((row[dst] + 1) % N != readers[letter] for dst in readers)


def paired_moves(law, readers, conditioned_readers, key_seed, tick):
    rng = Random(key_seed)
    reset = rng.sample(range(N), N)
    raw = [proposal(law, letter, rng) for letter in range(len(SITES))]
    conditioned = []
    row_rejects = 0
    raw_bad_rows = 0
    for letter, row in enumerate(raw):
        raw_bad_rows += not universal_no_double(row, letter, readers)
        while not universal_no_double(row, letter, conditioned_readers):
            assert letter or law == 'C0nd'
            tick()
            row_rejects += 1
            row = proposal(law, letter, rng)
        conditioned.append(row)
    return reset, raw, conditioned, raw_bad_rows, row_rejects


def verify_archive_predicates(law, reset, moves, readers):
    if law in ('L1249', 'C0nd'):
        scope = dict(random=random, readers=lambda n, a: readers)
        definitions(ROOT / 'scripts/tq1283_common.py', {'defect', 'legal'}, scope)
        assert scope['legal'](dict(q=reset, T=moves), N, law=law)
    else:
        scope = dict(banks=lambda n, a: readers)
        definitions(ROOT / 'scripts/wd1259_model.py', {'wide_local', 'wide_legal'}, scope)
        assert scope['wide_legal'](moves, N, len(SITES), int(law[1:]))


def measure(cipher, check_domains=False):
    counts = Counter(chain.from_iterable(cipher))
    total = counts.total()
    assert total == 1027 and counts.keys() <= set(IDENTITY)
    flatness = (1 - sum(count * count for count in counts.values()) / total**2) / (1 - 1 / N)
    doubles = sum(a == b for body in cipher for a, b in zip(body, body[1:]))
    hits = trie_hits(cipher, DEPTH)
    domains, _, observations = candidate_sites(hits, DEPTH, 'strict', GRID)
    if check_domains:
        assert domains == list(map(frozenset, domain_oracle(hits, DEPTH, 'strict')))
    stats = dict(doubles=doubles, flatness=flatness, empty_domains=sum(not d for d in domains))
    return stats, sum(observations)
