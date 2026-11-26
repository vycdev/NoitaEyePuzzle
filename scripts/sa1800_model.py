"""Fixed reader-anchored moves for the Noita deck puzzle."""

from collections import Counter
from itertools import combinations
from random import Random

from el1774_model import N
from fm1577_common import decrypt, encrypt
from gl1799_profile import count_profile


def move_row(shape, reader, n):
    """Return a pull permutation on the deck after the common left advance."""
    x = (reader - 1) % n
    row = list(range(n))
    if shape == "hop2":
        dst = (x + 2) % n
        row[x], row[dst] = row[dst], row[x]
    elif shape == "insert2":
        for offset in range(3):
            row[(x + offset) % n] = (x + (offset + 1) % 3) % n
    elif shape == "reverse5":
        for offset in range(-1, 4):
            row[(x + offset) % n] = (x + 2 - offset) % n
    elif shape == "back3":
        for offset in range(-3, 1):
            previous = 0 if offset == -3 else offset - 1
            row[(x + offset) % n] = (x + previous) % n
    elif shape == "front":
        row.insert(0, row.pop(x))
    elif shape == "reflect":
        row = [(2 * reader - i) % n for i in row]
    else:
        raise ValueError(shape)
    return row


def brute_update(deck, reader, shape):
    """Manipulate cards directly, independently of the pull-row formulas."""
    n = len(deck)
    advanced = deck[1:] + deck[:1]
    x = (reader - 1) % n
    if shape == "front":
        return [advanced[x]] + advanced[:x] + advanced[x + 1:]
    if shape == "reflect":
        placed = [None] * n
        for old, card in enumerate(advanced):
            placed[(reader - (old - reader)) % n] = card
        return placed

    start, stop = {
        "hop2": (x, x + 2),
        "insert2": (x, x + 2),
        "reverse5": (x - 1, x + 3),
        "back3": (x - 3, x),
    }[shape]
    start %= n
    width = (stop - start) % n + 1
    rotated = advanced[start:] + advanced[:start]
    section = rotated[:width]
    if shape == "insert2":
        section.append(section.pop(0))
    elif shape == "back3":
        section.insert(0, section.pop())
    else:
        section.reverse()
    rotated[:width] = section
    return rotated[-start:] + rotated[:-start] if start else rotated


def full_moves(shape, readers, n=N):
    return [move_row(shape, reader, n) for reader in readers]


def emitted_destination(shape, reader, n=N):
    if shape == "front":
        return 0
    offset = -4 if shape == "back3" else 1
    return (reader + offset) % n


def check_move(shape, seed):
    for index in range(2):
        rng = Random(seed(shape, "roundtrip", index))
        readers = rng.sample(range(N), 27)
        reset = rng.sample(range(N), N)
        rows = full_moves(shape, readers)
        assert all(sorted(row) == list(range(N)) for row in rows)
        assert all((row[emitted_destination(shape, r)] + 1) % N == r
                   for r, row in zip(readers, rows, strict=True))
        text = [rng.choices(range(27), k=length) for length in (98, 136)]
        cipher = encrypt(text, reset, rows, readers)
        decoded = decrypt(cipher, reset, rows, readers)
        assert decoded == text and encrypt(decoded, reset, rows, readers) == cipher

    rng = Random(seed(shape, "physical"))
    n = 20
    readers = rng.sample(range(n), n)
    reset = rng.sample(range(n), n)
    rows = full_moves(shape, readers, n)
    text = [rng.sample(range(n), n), rng.sample(range(n), n)]
    ciphertext = encrypt(text, reset, rows, readers)
    for letters, glyphs in zip(text, ciphertext, strict=True):
        deck = brute = reset
        for token, glyph in zip(letters, glyphs, strict=True):
            reader = readers[token]
            assert deck[reader] == brute[reader] == glyph
            deck = [deck[(old + 1) % n] for old in rows[token]]
            brute = brute_update(brute, reader, shape)
            assert deck == brute
    return dict(round_trip_decks=2, round_trip_letters=468, toy_cards=n,
                toy_reader_letters=n, toy_state_updates=2 * n)


def check_signature(shapes):
    """Exhaustive short paths also check that the menu has distinct return laws."""
    n = 20
    # Sorted two-site banks cover both a non-adjacent setting and its complement.
    seen = {shape: bytearray() for shape in shapes}
    for first, other in combinations(range(n), 2):
        for a in (first, other):
            for b in (first, other):
                for c in (first, other):
                    for shape in shapes:
                        once = brute_update(list(range(n)), a, shape)
                        twice = brute_update(once, b, shape)
                        seen[shape].extend((once[b] == a, twice[c] == a))
    assert len({bytes(signature) for signature in seen.values()}) == len(shapes)
    hop_twice = brute_update(brute_update(list(range(n)), 5, "hop2"), 5, "hop2")
    insert_twice = brute_update(brute_update(list(range(n)), 5, "insert2"), 5, "insert2")
    assert hop_twice[5] == 5 and insert_twice[5] != 5
    return dict(comparisons_per_shape=len(next(iter(seen.values()))),
                return_totals={name: sum(values) for name, values in seen.items()})


def slow_profile(ciphertext, n):
    """Enumerate earlier positions once per distinct reset history and end."""
    seen = set()
    equal, possible = Counter(), Counter()
    for row in ciphertext:
        for end in range(1, len(row)):
            history = tuple(row[:end + 1])
            if history in seen:
                continue
            seen.add(history)
            for start in range(end):
                gap = end - start
                possible[gap] += 1
                equal[gap] += row[start] == row[end]
    profile = count_profile(ciphertext, n)
    for gap in range(len(profile["equal_by_gap"])):
        assert equal[gap] == profile["equal_by_gap"][gap]
        assert possible[gap] == profile["possible_by_gap"][gap]
    return sum(equal.values()), sum(possible.values())
