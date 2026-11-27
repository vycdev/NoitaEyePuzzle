"""Synthetic plaintext panels and independent card-path checks for Noita."""

from hashlib import sha256
from itertools import product
from random import Random

from cz1759_model import prefix_lengths
from fm1577_common import encrypt
from ft1578_runtime import read
from pe1952_detector import TRIM, partial_map
from pg1955_links import Geometry, charts, detect
from pg1955_runtime import OUT, WORK, tick
import pw1953_practice as old

LAWS = old.LAWS
CARDS = 83
SIZE = 112
OPENING = 18
ATTEMPT_CAP = 2048


def seed(label):
    return int.from_bytes(sha256(f"pg1955-v1/{label}".encode()).digest()[:8], "big")


def target():
    stage = read(OUT / "STAGE0.json")
    assert stage["status"] == "PASS"
    return [Geometry(tuple(row["pair"]), tuple(row["before"]), tuple(row["after"]))
            for row in stage["links"]]


class Sources:
    def __init__(self):
        self.books = old.prior.old_books()[old.prior.RECIPE]
        self.tokens = [old.prior.old.Sources.middle(old.prior.old.verified_book(book))
                       for book in self.books]

    def draw(self, rng, book):
        corpus = self.tokens[book]
        start = rng.randrange(len(corpus) - SIZE + 1)
        return list(corpus[start:start + SIZE])

    def panel(self, rng, book):
        bodies = [self.draw(rng, book) for _ in range(9)]
        opening = bodies[0][:OPENING]
        forks = rng.sample(range(27), len(bodies))
        for body, letter in zip(bodies, forks, strict=True):
            body[:OPENING] = opening
            body[OPENING] = letter
        return bodies


def regular(sources, rng, book):
    text = sources.panel(rng, book)
    for i, j in ((0, 1), (2, 3), (4, 5), (6, 7)):
        left, right = text[i], text[j]
        a = rng.randint(26, 36)
        offset = rng.randint(-5, 5)
        b = a + offset
        before, after = (rng.randint(30, 34) for _ in range(2))
        choices = [(p, q) for p, q in product(range(9), repeat=2)
                   if p != q and abs(offset + q - p) <= 6]
        p, q = rng.choice(choices)
        right[b:b + before] = left[a:a + before]
        c, d = a + before + p, b + before + q
        right[d:d + after] = left[c:c + after]
    return text


class Advance:
    def __init__(self, key):
        self.reset, rows, self.readers = key
        self.pulls = [tuple((slot + 1) % CARDS for slot in row) for row in rows]

    def step(self, deck, letter):
        return [deck[slot] for slot in self.pulls[letter]]

    def trace(self, word, deck):
        output = []
        for letter in word:
            output.append(deck[self.readers[letter]])
            deck = self.step(deck, letter)
        return output, deck

    def options(self, deck):
        return {deck[slot]: letter for letter, slot in enumerate(self.readers)}


def untrimmed(segment):
    a, b, c, d = segment
    return a - TRIM, b + TRIM, c - TRIM, d + TRIM


class Match:
    """Plant an insertion, plus edge conflicts that expose correlated window views.

    Select boundary emissions using reader availability and window geometry.
    The selection never queries a survivor count or compares the two charts.
    """
    def __init__(self, links):
        self.links = links
        self.i, self.j = links[0].pair
        assert all(row.pair == (self.i, self.j) and row.before == links[0].before for row in links)
        self.a, self.b, self.c, self.d = untrimmed(links[0].before)
        flanks = [untrimmed(row.after) for row in links]
        self.left_starts, self.left_ends, self.right_starts, self.right_ends = zip(*flanks)
        self.s, self.e, self.t, self.f = flanks[0]
        assert len(flanks) == 3 and self.s == self.b + 1 and self.t == self.d
        assert self.left_ends == (self.e, self.e + 1, self.e + 2)
        assert self.right_ends == (self.f, self.f + 1, self.f + 2)

    def draw(self, sources, rng, book, key, mover):
        for attempt in range(1, ATTEMPT_CAP + 1):
            if attempt % 32 == 0:
                tick()
            text = sources.panel(rng, book)
            left, right = text[self.i], text[self.j]
            right[self.c:self.d] = left[self.a:self.b]
            right[self.t:self.f] = left[self.s:self.e]
            lc, dl = mover.trace(left[:self.b], mover.reset)
            rc, dr = mover.trace(right[:self.d], mover.reset)
            before = partial_map(lc[self.a:self.b], rc[self.c:self.d])
            assert before is not None
            first = dr[mover.readers[right[self.t]]]
            possible = [x for x in mover.options(dl)
                        if before.get(x, first) != first or
                        (x not in before and first in before.values())]
            if not possible:
                continue
            left[self.b] = mover.options(dl)[rng.choice(possible)]
            tail, dl = mover.trace(left[self.b:self.e], dl)
            lc.extend(tail)
            tail, dr = mover.trace(right[self.d:self.f], dr)
            rc.extend(tail)
            if partial_map(lc[self.s - 1:self.e], rc[self.t - 1:self.f]) is not None:
                continue
            if not self.end_conflicts(rng, mover, left, right, lc, rc, dl, dr):
                continue
            pair = encrypt([left, right], *key)
            _, rows = detect(pair)
            geometries = [Geometry((self.i, self.j), row.before, row.after)
                          for row, _, _ in rows]
            if geometries != self.links:
                continue
            cipher = encrypt(text, *key)
            windows, rows = detect(cipher)
            if [row for row, _, _ in rows] == self.links:
                return text, cipher, windows, rows, attempt
        return None

    def end_conflicts(self, rng, mover, left, right, lc, rc, dl, dr):
        for k in range(2):
            target = lc[self.left_starts[k + 1] - 1]
            options = mover.options(dl)
            if target not in options or target in lc[self.left_starts[k + 1]:]:
                return False
            other = {g: letter for g, letter in mover.options(dr).items()
                     if g not in rc[self.t:]}
            if not other:
                return False
            right_glyph = rng.choice(list(other))
            a, b = options[target], other[right_glyph]
            left[self.e + k], right[self.f + k] = a, b
            dl, dr = mover.step(dl, a), mover.step(dr, b)
            lc.append(target)
            rc.append(right_glyph)
        third = partial_map(lc[self.left_starts[-1]:], rc[self.right_starts[-1]:])
        assert third is not None
        for glyph, letter in mover.options(dl).items():
            if glyph in third:
                options = [a for symbol, a in mover.options(dr).items() if symbol != third[glyph]]
                if options:
                    left[self.e + 2], right[self.f + 2] = letter, rng.choice(options)
                    return True
        return False


def audit(text, cipher, key, links):
    states, pushes = old.prior.deck_trace(text, key, cipher)
    reset, rows, _ = key
    for row, push in zip(rows, pushes, strict=True):
        inverse = {old_slot: new for new, old_slot in enumerate(row)}
        assert push == [inverse[(slot - 1) % len(reset)] for slot in range(len(reset))]
    counts = dict(links=len(links), survivor_sets=0, charts=0, literal_flanks=0, shared_links=0,
                  advance_only_zero=0)
    for link, shared, survivors in links:
        i, j = link.pair
        a, b, c, d = link.before
        e, f, g, h = link.after
        chart1, chart2 = charts(cipher, link)
        first = dict(zip(states[i][b], states[j][d], strict=True))
        second = dict(zip(states[i][e], states[j][g], strict=True))
        p = old.prior.gap_product(text[i][b:e], pushes)
        q = old.prior.gap_product(text[j][d:g], pushes)
        fixed = {glyph for glyph, x, y in zip(states[i][b], p, q, strict=True) if x == y}
        assert fixed == {glyph for glyph, image in first.items() if second[glyph] == image}
        # If no extra move affects either trajectory, unequal clock advance
        # alone prevents this slot from surviving the shift.
        assert (g - d) - (e - b) == link.offsets[1] - link.offsets[0]
        assert all((slot - (e - b)) % CARDS != (slot - (g - d)) % CARDS
                   for slot in range(CARDS))
        counts["advance_only_zero"] += 1
        counts["survivor_sets"] += set(survivors) == fixed.intersection(shared)
        counts["charts"] += (all(first[x] == y for x, y in chart1.items())
                             and all(second[x] == y for x, y in chart2.items()))
        counts["literal_flanks"] += (text[i][a:b] == text[j][c:d]
                                     and text[i][e:f] == text[j][g:h])
        counts["shared_links"] += bool(shared)
    return counts


def replacements(sources, text, cipher, key, rng, book):
    openings = prefix_lengths(text)
    counts = dict(panels=0, links=0, panels_with_links=0)
    for j in range(1, len(text)):
        panel = cipher.copy()
        replacement = text[j][:OPENING + 1] + sources.draw(rng, book)[OPENING + 1:]
        panel[j] = encrypt([replacement], *key)[0]
        assert prefix_lengths(panel) == openings
        _, rows = detect(panel)
        found = sum(link.pair[1] == j for link, _, _ in rows)
        counts["panels"] += 1
        counts["links"] += found
        counts["panels_with_links"] += bool(found)
    return counts


def with_local_sources():
    from unittest.mock import patch
    return patch.object(old.prior.old, "WORK", WORK)
