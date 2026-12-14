"""W728 verification route, independent arithmetic and inverse deck positions."""
from itertools import product


def shuffle(n, seed, count):
    # Schrage's formula, nearest integer via double numerator.
    cards = list(range(n))
    history = []
    for i in range(n - 1, n - 1 - count, -1):
        a, b = divmod(seed, 127773)
        seed = 16807 * b - 2836 * a
        if seed <= 0:
            seed += 2147483647
        j = (2 * i * seed + 2147483647) // 4294967294
        cards[i], cards[j] = cards[j], cards[i]
        history.append((seed, j))
    return cards, history


def read_slots(deck, start, wire):
    pos = {value: i for i, value in enumerate(deck)}
    last = 0 if start == 1 else pos[5]
    slots = []
    for glyph in wire[start:]:
        here = pos[glyph]
        assert here != last
        slots.append(here - (last < here))
        last = here
    return slots


def write_slots(deck, head, slots):
    pos = {value: i for i, value in enumerate(deck)}
    omit = 0 if len(head) == 1 else pos[5]
    out = list(head)
    for slot in slots:
        omit = slot + (slot >= omit)
        out.append(deck[omit])
    return out


def key(lang, word):
    unused = list(("ABCDEFGHIJKLMNOPQRSTUVWXYZ ", "ABCDEFGHIJKLMNOPRSTUVWYÅÄÖ ")[lang])
    result = []
    for c in word:
        if c in unused:
            unused.remove(c)
            result.append(c)
    return ''.join(result + unused)


def number(digits, base, low):
    a = 0
    for d in (reversed(digits) if low else digits):
        a = a * base + d
    return a


def split(a, base, size, low):
    result = []
    for i in range(size):
        a, d = divmod(a, base)
        result.append(d)
    assert a == 0
    return result if low else result[::-1]


def tail_ok(size, last, low):
    r = size % 3
    return last < 3 ** (4 - r) if low else last % (3 ** r) == 0


def convert(codes, low, dup=0):
    """Three base-81 digits <-> four base-27 digits, with small final group."""
    letters = []
    for i in range(0, len(codes), 3):
        part = [dup if c == 81 else c for c in codes[i:i+3]]
        n = len(part)
        x = number(part, 81, low)
        if n < 3:
            good = tail_ok(n, part[-1], low)
            if low:
                assert good == (x < 27**n)
            else:
                x, pad = divmod(x, 3**n)
                assert good == (pad == 0)
            if not good:
                return None
        letters += split(x, 27, 4 if n == 3 else n, low)
    return letters


def decode(codes, low, word):
    for t, c in enumerate(codes):
        if c in (0, 81):
            odd = ord(word[t % len(word)]) % 2
            if c != 81 * odd:
                return ('bit', t), None
    plain = convert(codes, low)
    return (('pad', len(codes)-1), None) if plain is None else (None, plain)


def encrypt(text, word, lang, low, mapping, deck, head):
    alphabet = key(lang, word)
    slots = []
    for i in range(0, len(text), 4):
        ranks = [alphabet.index(c) for c in text[i:i+4]]
        n = len(ranks)
        assert n != 3
        a = number(ranks, 27, low)
        if n < 4 and not low:
            a *= 3**n
        for v in split(a, 81, min(n, 3), low):
            if v == 0 and ord(word[len(slots) % len(word)]) % 2:
                v = 81
            slots.append(mapping[v])
    return write_slots(deck, head, slots)


def decision(rows, low, periods=32):
    # Difference divisibility, including difference zero across two panels.
    clocks = [set() for _ in range(82)]
    for row in rows:
        for i, x in enumerate(row):
            clocks[x].add(i)
    for v in range(81):
        diff = {abs(t-u) for t, u in product(clocks[v], clocks[81])}
        ok = all(not r or tail_ok(len(r), v if r[-1] == 81 else r[-1], low) for r in rows)
        yield ok, tuple(not any(d % p == 0 for d in diff) for p in range(1, periods+1))
