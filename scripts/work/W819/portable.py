"""Standalone verification of W819's four-setting result, no compiled modules.

Reads the physical triples and the primary compact rows. It redoes the Eye
search. Practice and comparison counts are summarized from the rows, with
an exact check of the upper tails at zero.
"""
import csv
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path
import random
from time import perf_counter


def receipt(name):
    return json.loads((Path('results/work/W819') / (name+'.json')).read_bytes())


def read_panels():
    panels = {side+str(i): [] for i in range(1,6) for side in ('east','west')
              if i < 5 or side == 'east'}
    with open('data/derived/trigrams.csv', newline='') as f:
        for record in csv.DictReader(f):
            row = panels[record['message']]
            assert len(row) == int(record['index'])
            value = int(record['digits_base5'], 5)
            assert value == int(record['value'])
            row.append(value)
    return [row[1:] for row in panels.values()]


def orders(extra, n):
    def generate():
        s = 234899046
        while True:
            s = (s*16807) % 2147483647
            yield Fraction(s, 2147483647)
    stream = generate()

    def draw(size):
        row = list(range(size))
        for t in reversed(range(1, size)):
            j = round(t*next(stream))
            row[t], row[j] = row[j], row[t]
        return row

    deck = draw(83)
    if extra:
        next(stream)
    return deck, [draw(82) for _ in range(n)]


def relocate(rows, deck, maps, forward):
    result = []
    for row in rows:
        other = []
        prev = last = deck[0]
        for c, mapping in zip(row, maps):
            a, b = deck.copy(), deck.copy()
            a.remove(prev)
            b.remove(last)
            z = a.index(c)
            k = mapping[z] if forward else mapping.index(z)
            prev, last = c, b[k]
            other.append(last)
        assert len(row) == len(other)
        result.append(other)
    return result


def predecessor(row):
    seen = {}
    back = []
    for i, card in enumerate(row):
        back.append(seen.get(card, -1))
        seen[card] = i
    return back


def score(rows):
    # At every aligned pair of starts the first mismatch between the
    # predecessor positions within the windows ends the bijection.
    prev = list(map(predecessor, rows))
    hits = []
    diagonals = 0
    for p, q in combinations(range(9), 2):
        x, y = rows[p], rows[q]
        for off in range(25-len(x), len(y)-24):
            if off == 0:
                continue
            right = min(len(x), len(y)-off)
            last_end = -1
            any_hit = False
            for a in range(max(0, -off), right-24):
                b = a+off
                end, repeats, diff = a, 0, False
                while end < right:
                    u = max(-1, prev[p][end]-a)
                    v = max(-1, prev[q][end+off]-b)
                    if u != v:
                        break
                    repeats += u >= 0
                    diff |= x[end] != y[end+off]
                    end += 1
                # A position is extendible to the left iff the previous
                # start's right-maximal interval reached the same endpoint.
                assert end >= last_end
                if end > last_end and end-a >= 25 and repeats >= 3 and diff:
                    hits.append([p, a+1, q, b+1, end-a, repeats])
                    any_hit = True
                last_end = end
            diagonals += any_hit
    return [diagonals, sorted(hits)]


def verify():
    panels = read_panels()
    main = receipt('main')
    eye = main['eye']
    printed = score(panels)
    assert printed == eye['printed']
    settings = []
    for extra in (False, True):
        deck, masks = orders(extra, max(map(len, panels)))
        assert deck == receipt('inputs')['D']
        for inverse in (False, True):
            cards = relocate(panels, deck, masks, inverse)
            assert relocate(cards, deck, masks, not inverse) == panels
            settings.append(score(cards))
    assert settings == eye['settings']
    m = max(v for v, _ in settings)
    assert m == eye['maximum'] == 0

    # Later no-double checks are identical under all orders. Removal of
    # the previous internal card can never block an allowed printed rank.
    assert all(x != y for r in panels for x,y in zip(r, r[1:]))
    allowed = {c for c in deck if all(r[0] != c for r in panels)}
    exact = [Fraction(len(allowed.intersection(deck[:74])), 74), int(deck[0] in allowed)]
    sampled = []
    for tag in ('head', 'stream'):
        samples = receipt(tag)
        assert len(samples) == 1999
        good = 0
        for i, row in enumerate(samples):
            first = deck[0]
            if tag == 'head':
                first = random.Random('W819:null:head:'+str(i)).sample(deck[:74],74)[0]
            assert all((v >= 0) == (first in allowed) for v in row)
            good += first in allowed
        assert good+1 == eye['null'][tag]['tail']
        sampled.append(Fraction(good+1,2000))

    powers = {}
    for lang in ('EN','FI'):
        for law in ('NC50','NC100'):
            label = lang+'-'+law
            rows = receipt(label)
            assert len(rows) == 500
            success = sum(sorted(o)[1] >= 20 for t,r,o,s,a,b in rows)
            false = [sum(max(row[k]) >= 3 for row in rows) for k in (4,5)]
            powers[label] = success >= 400 and max(false) <= 10
    assert all(powers.values())
    result = 'SIGNAL' if m >= 3 and max(sampled) <= Fraction(1,100) else 'NOTHING'
    assert result == main['verdict']
    print(printed[0], [k for k,h in settings], 'exact', list(map(str,exact)),
          'sampled', list(map(float,sampled)), result)


if __name__ == '__main__':
    start = perf_counter()
    verify()
    print('seconds', perf_counter()-start)
