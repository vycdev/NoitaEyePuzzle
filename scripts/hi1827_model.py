"""Deck motion and shared openings for the first-glyph puzzle experiment."""

import csv
from itertools import combinations
from random import Random

from cz1760_packets import practice_recipe
from el1774_model import proposal
from fm1577_common import LENGTHS, decrypt, encrypt
from ft1578_runtime import ROOT
from nj1775_model import bank

N = 83
ALPHABET = "abcdefghijklmnopqrstuvwxyz "
LAWS = ("L1249", "W4", "W6", "W8", "free")
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
FIRST = (50, 80, 36, 76, 63, 34, 27, 77, 33)
BRANCHES = (
    (2, tuple(range(9))),
    (5, (3, 4, 5, 6, 7, 8)),
    (9, (4, 6, 7, 8)),
    (20, (6, 7, 8)),
    (24, (0, 1, 2)),
)
CAPS = tuple(max(depth for depth, group in BRANCHES if i in group) for i in range(9))
TRIGRAMS = ROOT / "data/derived/trigrams.csv"


def read_eye(through):
    """Read a bounded ciphertext prefix, including its first glyph."""
    lines = {name: [] for name in NAMES}
    with TRIGRAMS.open(newline="") as stream:
        for row in csv.DictReader(stream):
            index = int(row["index"])
            if index <= through:
                seq = lines[row["message"]]
                assert index == len(seq)
                value = int(row["value"])
                assert int(row["digits_base5"], 5) == value and 0 <= value < N
                seq.append(value)
    assert all(len(line) == through + 1 for line in lines.values())
    return [lines[name] for name in NAMES]


def lcp(first, second):
    return next((i for i, (x, y) in enumerate(zip(first, second)) if x != y),
                min(len(first), len(second)))


def opening_pairs(bodies):
    return [(i, j, lcp(bodies[i], bodies[j])) for i, j in combinations(range(9), 2)]


def opening_splits(bodies, pairs):
    splits = []
    for depth in sorted({depth for _, _, depth in pairs}):
        prefixes = {}
        for i, body in enumerate(bodies):
            children = prefixes.setdefault(tuple(body[:depth]), {})
            children.setdefault(body[depth], []).append(i)
        splits_here = [sorted(children.values()) for children in prefixes.values() if len(children) > 1]
        assert len(splits_here) == 1
        splits.append([depth, splits_here[0]])
    return splits


def source_builder(frame, lengths=LENGTHS):
    recipe = practice_recipe(frame["opening_pairs"], frame["opening_tree"])
    tree_source = recipe["tree_source"]
    tree_source.__globals__.update(A=len(ALPHABET), L=lengths)
    return tree_source


def key(law, bank_seed, move_seed):
    readers = bank("no-adjacent", bank_seed)
    rng = Random(move_seed)
    deck = rng.sample(range(N), N)
    generator_law = "C0nd" if law == "free" else law
    rows = [proposal(generator_law, letter, rng) for letter in range(len(readers))]
    return deck, rows, readers


def roundtrip(text, deck, rows, readers):
    cipher = encrypt(text, deck, rows, readers)
    decoded = decrypt(cipher, deck, rows, readers)
    assert decoded == text
    assert encrypt(decoded, deck, rows, readers) == cipher
    assert len({line[0] for line in cipher}) == 9
    return cipher


def prefix_cipher(text, deck, rows, readers):
    """Simulate only the header and longest requested prefix per message."""
    swaps = [tuple((dst, src) for dst, src in enumerate(row) if dst != src) for row in rows]
    result = []
    for body, cap in zip(text, CAPS, strict=True):
        assert len(body) >= cap + 1
        cards = deck[:]
        glyphs = []
        for clock, letter in enumerate(body[:cap + 1]):
            glyphs.append(cards[(readers[letter] + clock) % N])
            # Physical site i is stored at ring index i + clock.
            changes = [((dst + clock + 1) % N, cards[(src + clock + 1) % N])
                       for dst, src in swaps[letter]]
            for dst, value in changes:
                cards[dst] = value
        result.append(glyphs)
    return result


def early_free_cipher(text, deck, rows, readers):
    """At the first different body glyph, every later length on that branch is decided."""
    first_body_reads = [deck[(rows[line[0]][readers[line[1]]] + 1) % N] for line in text]
    if all(len({first_body_reads[i] for i in group}) > 1 for _, group in BRANCHES):
        return [[deck[readers[line[0]]], glyph] for line, glyph in zip(text, first_body_reads)]
    return prefix_cipher(text, deck, rows, readers)


def branch_lengths(cipher):
    return tuple(next((t - 1 for t in range(1, depth + 1)
                       if any(cipher[i][t] != cipher[group[0]][t] for i in group[1:])), depth)
                 for depth, group in BRANCHES)


def independent_lengths(cipher):
    """Count visible openings using pairwise comparisons on full ciphertext."""
    return tuple(min(depth, *(lcp(cipher[i][1:], cipher[j][1:]) for i, j in combinations(group, 2)))
                 for depth, group in BRANCHES)


def first_move_lengths(text, rows, readers):
    """Trace each shared read back to the slot queried by the first moves."""
    lengths = []
    for depth, group in BRANCHES:
        header_rows = [rows[text[i][0]] for i in group]
        shared = text[group[0]][1:depth + 1]
        assert all(text[i][1:depth + 1] == shared for i in group)
        length = 0
        for t, letter in enumerate(shared):
            site = readers[letter]
            for earlier in reversed(shared[:t]):
                site = (rows[earlier][site] + 1) % N
            if len({row[site] for row in header_rows}) != 1:
                break
            length += 1
        lengths.append(length)
    return tuple(lengths)
