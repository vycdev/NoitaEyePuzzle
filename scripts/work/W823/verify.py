"""Stand-alone proof of the W823 64-character conclusion.

Run python3 -B scripts/work/W823/verify.py from the repository root.
Uses only the standard library, the two public books, CSV/JSON, the public
deal receipt and the small list of forbidden equalities in cover.json.
"""
import csv
import json
from pathlib import Path
import random
import re
import time
import unicodedata

P = 2147483647
M = 16807
START = 234899046


def draw(s, i):
    s = s*M % P
    return s, (2*i*s+P)//(2*P)


def deals():
    rec = json.loads(Path('results/work/W671/deck.json').read_text())
    b = list(range(83))
    s = START
    for i in range(82, -1, -1):
        s, j = draw(s, i)
        b[i], b[j] = b[j], b[i]
        if i:
            assert s == rec['raw_draws'][82-i] and j == rec['j'][82-i]
        if i in (74, 1, 0):
            assert b[74:] == rec['c0_by_id']
            if i < 2:
                assert b == rec['deck']
            yield {74: 'D9', 1: 'D', 0: 'D1'}[i], (b[:], s)


def wires():
    names = 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
    raw = json.loads(Path('data/derived/messages.json').read_text())['messages']
    glyphs = {name: [] for name in names}
    with open('data/derived/trigrams.csv', newline='') as f:
        for record in csv.DictReader(f):
            v = glyphs[record['message']]
            assert int(record['index']) == len(v)
            a, b, c = map(int, record['digits_base5'])
            v.append(25*a+5*b+c)
            assert v[-1] == int(record['value'])
    assert all(v == raw[k]['values'] and v[1:3] == [66, 5] for k, v in glyphs.items())
    rows = list(glyphs.values())
    for i, n in [(0, 24), (6, 20)]:
        assert len({tuple(v[1:n+1]) for v in rows[i:i+3]}) == 1
        assert len({v[n+1] for v in rows[i:i+3]}) == 3
    return rows


def surfaces(b, stop, row, start, orientation):
    prev = b[0] if start == 1 else row[2]
    result = []
    for t, glyph in enumerate(row[start:start+64]):
        line = []
        y = [v for v in b if v != prev].index(glyph)
        prev = glyph
        for n in range(t+1):
            s = stop * pow(M, 81*t+n, P) % P
            q = list(range(82))
            for i in range(81, 0, -1):
                s, j = draw(s, i)
                q[i], q[j] = q[j], q[i]
            line.append(q.index(y) if orientation == 'W' else q[y])
        result.append(line)
    return result


def impossible(x, positions):
    # A proposed sequence of equal letters must read one fixed column
    # at counts with increases between zero and the gaps in the clocks.
    i, *others = positions
    counts = set(range(i+1))
    for j in others:
        assert i < j
        counts = {a for a in range(j+1) if any(b <= a <= b+j-i and x[i][b] == x[j][a]
                                               for b in counts)}
        i = j
    return not counts


def bad_pairs(x):
    bad = []
    for j in range(1, len(x)):
        for i in range(j):
            if all(value not in x[j][a:a+j-i+1] for a, value in enumerate(x[i])):
                bad.append((i, j))
    return bad


def test_logic():
    rng = random.Random('W823/cover')
    for _ in range(128):
        x = [[rng.randrange(6) for _ in range(t+1)] for t in range(8)]
        pairs = set(bad_pairs(x))
        feasible = set()
        for flags in range(128):
            v = [x[t][bin(flags & ((1 << t)-1)).count('1')] for t in range(8)]
            feasible.update((i, j) for j in range(8) for i in range(j) if v[i] == v[j])
            # Treat the printed column as the supplied symbol.
            assert all(v[i] != v[j] for i, j in pairs)
        assert not pairs & feasible and len(pairs | feasible) == 28
        for j in range(8):
            for i in range(j):
                assert impossible(x, (i, j)) == ((i, j) in pairs)


def source(language, include_text=False):
    name, alphabet = [('english_pg5186', 'A-Z'), ('finnish_pg7000', 'A-ZÅÄÖ')][language]
    raw = Path('data/reference_texts/kalevala_'+name+'.txt').read_text(encoding='utf8')
    text = ' '.join(re.findall('['+alphabet+']+', unicodedata.normalize('NFC', raw).upper()))
    # One bit per physical position. Shift before intersecting to compare
    # the letters at two specified distances from each eligible start.
    masks = {c: bytearray((len(text)+7)//8) for c in set(text)}
    for t, c in enumerate(text):
        masks[c][t//8] |= 1 << (t % 8)
    masks = {c: int.from_bytes(value, 'little') for c, value in masks.items()}
    starts = ((masks[' '] << 1) | 1) & ((1 << (len(text)-63))-1)
    eq = {}
    for j in range(1, 64):
        same = 0
        for mask in masks.values():
            same |= mask & (mask >> j)
        for i in range(64-j):
            eq[i, i+j] = starts & (same >> i)
    return (starts, eq, text) if include_text else (starts, eq)


def main():
    assert __debug__
    start = time.process_time()
    test_logic()
    evidence = json.loads(Path('results/work/W823/cover.json').read_text())
    rows = wires()
    books = [source(lang) for lang in (0, 1)]
    assert [bin(v).count('1') for v, _ in books] == evidence['counts']
    used = 0
    for name, (deck, stop) in deals():
        assert deck[74:] == [v[0] for v in rows]
        for frame in (1, 3):
            for direction in 'WI':
                for p in (0, 1):
                    tag = f'eye.{name}.{frame}.{direction}.{p}'
                    entry = evidence['rows'][tag]
                    x = surfaces(deck, stop, rows[6*p], frame, direction)
                    all_bad = bad_pairs(x)
                    assert len(all_bad) == entry['bad']
                    assert all(impossible(x, v) for v in entry['pairs']+entry['longer'])
                    misses = 0
                    for lang, (starts, eq) in enumerate(books):
                        uncovered = starts
                        for i, j in all_bad:
                            uncovered &= ~eq[i, j]
                            if not uncovered:
                                break
                        assert entry['closed'][lang] == (None if uncovered else j+1)
                        live = starts
                        for i, j in entry['pairs']:
                            live &= ~eq[i, j]
                        misses += bin(live).count('1')
                        for i, *later in entry['longer']:
                            matched = starts
                            for j in later:
                                matched &= eq[i, j]
                            live &= ~matched
                        assert live == 0, (tag, lang, bin(live).count('1'))
                    assert misses == entry['pair_misses']
                    used += 1
    print(used, 'surfaces, both books covered. CPU seconds', round(time.process_time()-start, 3))


if __name__ == '__main__':
    main()
