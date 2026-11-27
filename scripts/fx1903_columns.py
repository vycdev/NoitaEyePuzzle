"""Paired-column practice decks and a letter-free clock clash count."""

from collections import Counter
from itertools import combinations
from math import comb, factorial, log2

from nj1775_model import bank


PERIOD = 41
CARDS = 2 * PERIOD + 1


def clashes(rows, period=PERIOD):
    """Count distinct cyclic neighbor pairs for each observed glyph."""
    masks = {}
    for row in rows:
        for clock, glyph in enumerate(row):
            masks[glyph] = masks.get(glyph, 0) | 1 << (clock % period)
    # The left shift also sets bit 'period', which cannot intersect the mask.
    return {glyph: (mask & ((mask << 1) | (mask >> (period - 1)))).bit_count()
            for glyph, mask in masks.items()}


def score(counts):
    return sum(counts.values()) - max(counts.values(), default=0)


def brute_score(rows, period):
    """Enumerate equal-cell pairs and every possible exceptional glyph."""
    cells = [(t % period, g) for row in rows for t, g in enumerate(row)]
    pairs = {(g, *sorted((t, u))) for (t, g), (u, h) in combinations(cells, 2)
             if g == h and (t - u) % period in (1, period - 1)}
    return min((sum(g != omit for g, _, _ in pairs) for _, omit in cells), default=0)


def key_bits():
    # First choose which columns are used, then the double and single readers.
    bank_shapes = 0
    for used in range(13, 21):
        column_sets = PERIOD * comb(PERIOD - used - 1, used - 1) // used
        bank_shapes += column_sets * comb(used, 26 - used) * 2 ** (2 * used - 26)
    return log2(factorial(CARDS) * (27 * factorial(26) * bank_shapes) * (PERIOD + 1) ** 27)


def key(generator, spare_letter, period=PERIOD, alphabet_size=27):
    """Sample spaced reader columns and distinct swaps, with one identity."""
    n = 2 * period + 1
    ordinary = alphabet_size - 1
    used = generator.randint((ordinary + 1) // 2, min(ordinary, period // 2))
    columns = bank("no-adjacent", generator.getrandbits(64), n=period, k=used)
    doubled = set(generator.sample(columns, ordinary - used))
    ordinary_readers = [2 * column + rail for column in columns
                        for rail in (range(2) if column in doubled else [generator.randrange(2)])]
    generator.shuffle(ordinary_readers)
    ordinary_readers.insert(spare_letter, n - 1)
    flips = [*generator.sample(range(period), ordinary), None]
    generator.shuffle(flips)
    reset = generator.sample(range(n), n)
    return reset, ordinary_readers, flips


def encode(plain, reset, readers, flips):
    period = len(reset) // 2
    cipher = []
    for body in plain:
        deck = reset[:]
        line = []
        for letter in body:
            line.append(deck[readers[letter]])
            # Pull from the next column, then perform the optional rail swap.
            deck = deck[2:-1] + deck[:2] + deck[-1:]
            if (column := flips[letter]) is not None:
                a = 2 * column
                deck[a], deck[a + 1] = deck[a + 1], deck[a]
        cipher.append(line)
    return cipher


def decode(cipher, reset, readers, flips):
    period = len(reset) // 2
    spare = 2 * period
    moves = []
    for flip in flips:
        push = []
        for site in range(spare):
            column, rail = divmod(site, 2)
            column = (column - 1) % period
            push.append(2 * column + (rail ^ (column == flip)))
        moves.append([*push, spare])
    letter_at = {site: letter for letter, site in enumerate(readers)}
    reset_positions = [reset.index(glyph) for glyph in range(len(reset))]
    result = []
    for line in cipher:
        sites = reset_positions[:]
        plain = []
        for glyph in line:
            letter = letter_at[sites[glyph]]
            plain.append(letter)
            sites = [moves[letter][site] for site in sites]
        result.append(plain)
    return result


def eligible_spares(plain):
    occurrences = Counter(letter for row in plain for letter in row)
    doubled = {a for row in plain for a, b in zip(row, row[1:]) if a == b}
    return sorted(letter for letter, count in occurrences.items()
                  if 1 <= count <= 30 and letter not in doubled)


def verify(plain, cipher, reset, readers, flips):
    period = len(reset) // 2
    used = {site // 2 for site in readers if site < 2 * period}
    assert len(set(readers)) == len(readers) == len(set(flips))
    assert all((column + 1) % period not in used for column in used)
    assert sorted(reset) == list(range(len(reset)))
    assert decode(cipher, reset, readers, flips) == plain
    assert encode(decode(cipher, reset, readers, flips), reset, readers, flips) == cipher
    counts = clashes(cipher, period)
    assert all(n == 0 for glyph, n in counts.items() if glyph != reset[-1])
    for plain_row, cipher_row in zip(plain, cipher, strict=True):
        for clock, (letter, glyph) in enumerate(zip(plain_row, cipher_row, strict=True)):
            reader = readers[letter]
            if reader < 2 * period:
                assert (reset.index(glyph) // 2 - clock) % period == reader // 2
            else:
                assert glyph == reset[-1]


def witness(rows, period=PERIOD):
    """Return two different glyphs with a conflicting pair of clock cells."""
    cells = {}
    for i, row in enumerate(rows):
        for clock, glyph in enumerate(row):
            cells.setdefault(glyph, {}).setdefault(clock % period, (i, clock))
    result = []
    for glyph, occupied in sorted(cells.items()):
        for t, left in sorted(occupied.items()):
            if (right := occupied.get((t + 1) % period)) is not None:
                result.append(dict(glyph=glyph, cells=[left, right]))
                break
        if len(result) == 2:
            break
    return result
