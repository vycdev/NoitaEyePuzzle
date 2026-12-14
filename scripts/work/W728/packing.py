"""Fixed W728 mechanics and inputs. Run scripts from the repository root with -B."""
import hashlib
import itertools
import json
from pathlib import Path
import random
import sys

import independent as check

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / folder) for folder in ('W709', 'W721')]
import w709lib as words
import w721lib as w

OUT = Path("results/work/W728")
TEMP = Path("generated/work_W728")
ALPHA = (words.ALPHA[0], ''.join(c for c in words.ALPHA[1] if c not in 'QXZ'))
KEYS = words.KEYWORDS
STOPS = dict(D9=1465118639, D=278659395, D1=1914101305)
CELLS = list(itertools.product(STOPS, [1,3], [False,True]))
LABELS = w.SHORT
SEED = 728


def save(name, value):
    (OUT/name).write_text(json.dumps(value, ensure_ascii=False, separators=(',',':'))+'\n')


def manifest(paths):
    return {str(p): dict(sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest(),
                         bytes=Path(p).stat().st_size) for p in paths}


def alphabet(lang, word):
    a = ALPHA[lang]
    return ''.join(dict.fromkeys(c for c in word+a if c in a))


def bits(word):
    return tuple(ord(x) & 1 for x in word)


def books():
    return [words.normalize_text(Path(path).read_text(encoding="utf-8"), a)
            for path, a in zip((w.KAL_EN,w.KAL_FI), ALPHA)]


def inverse(a):
    b = [None]*len(a)
    for i, x in enumerate(a):
        b[x] = i
    assert None not in b
    return b


def q_at(s):
    q = list(range(82))
    for i in range(81, 0, -1):
        s, j = words.draw_round(s, i+1)
        q[i], q[j] = q[j], q[i]
    return q, s


def inputs():
    wires = w.load_messages()
    assert wires == w.load_trigrams() == words.load_wires()
    for i, j in itertools.combinations(range(9), 2):
        prefix = next(t for t, (a,b) in enumerate(zip(wires[i][1:],wires[j][1:])) if a != b)
        if j < 3 or i >= 6:
            assert prefix == (24 if j < 3 else 20)
        assert wires[i][1:3] == wires[j][1:3] == [66,5]
    decks = w.decks()
    decks['D1'] = decks['D']
    ref = json.loads(Path('results/work/W671/deck.json').read_text())
    assert (ref['p'],ref['initial_state'],ref['multiplier']) == (w.P,w.S0,16807)
    for steps, name in [(9,'D9'),(82,'D')]:
        d, hist = check.shuffle(83, w.S0, steps)
        assert decks[name] == d and hist == list(zip(ref['raw_draws'],ref['j']))[:steps]
        assert hist[-1][0] == STOPS[name]
        assert d[74:] == [m[0] for m in wires] == ref['c0_by_id']
    assert decks['D'] == ref['deck'] and STOPS['D'] == ref['state_after_shuffle']
    assert words.draw_round(STOPS['D'],1) == (STOPS['D1'],0)
    maps = {}
    for name, s in STOPS.items():
        q, end = q_at(s)
        a, history = check.shuffle(82, s, 81)
        assert q == a and end == history[-1][0]
        maps[name] = (q, inverse(q))
        assert maps[name][1] == [a.index(i) for i in range(82)]
    assert len({tuple(q) for pair in maps.values() for q in pair}) == 6
    for word in KEYS:
        for lang in range(2):
            assert alphabet(lang, word) == check.key(lang, word)
            assert len(alphabet(lang, word)) == 27
    return wires, decks, maps


def head_null(decks, size=199):
    rng = random.Random(SEED)
    for _ in range(size):
        order = list(range(74))
        rng.shuffle(order)
        sample = {}
        for k, d in decks.items():
            src = iter(d[i] for i in order if d[i] not in (66,5))
            sample[k] = [c if c in (66,5) else next(src) for c in d[:74]] + d[74:]
            assert sorted(sample[k]) == list(range(83))
            assert all(sample[k].index(c) == d.index(c) for c in (66,5))
        assert sample['D'] == sample['D1']
        yield sample


def trits(v, n, low):
    a = [(v // 3**j) % 3 for j in range(n)]
    return a if low else a[::-1]


def value(a, low):
    return sum(d * 3**j for j, d in enumerate(a if low else reversed(a)))


def pack(ranks, low, cycle, dup=0):
    if len(ranks) % 4 == 3:
        raise ValueError("not a canonical letter count")
    stream = [d for x in ranks for d in trits(x, 3, low)]
    stream.extend([0] * (-len(stream) % 4))
    out = []
    for i in range(0, len(stream), 4):
        v = value(stream[i:i+4], low)
        out.append(81 if v == dup and cycle[i//4 % len(cycle)] else v)
    return out


def unpack(codes, low, dup=0):
    stream = [d for c in codes for d in trits(dup if c == 81 else c, 4, low)]
    end = len(stream) // 3 * 3
    if any(stream[end:]):
        return None
    return [value(stream[i:i+3], low) for i in range(0, end, 3)]


def bit_fail(codes, cycle):
    return next((t for t, c in enumerate(codes)
                 if c in (0,81) and (c == 81) != cycle[t % len(cycle)]), None)


def ranks(deck, start, wires):
    rows = []
    for m in wires:
        y, fail = w.y_sd(deck, m, start)
        assert fail is None and y == check.read_slots(deck,start,m)
        assert w.enc_sd(deck,y,start,m[:start]) == m == check.write_slots(deck,m[:start],y)
        rows.append(y)
    return rows


def decision(rows, low, periods=32):
    # For each residue containing 81, mark all ordinary codes sharing that residue.
    possible = []
    for p in range(1, periods+1):
        forced = {t%p for r in rows for t,c in enumerate(r) if c == 81}
        clash = {c for r in rows for t,c in enumerate(r) if t%p in forced}
        possible.append(set(range(81)) - clash)
    for v in range(81):
        ok = True
        for r in rows:
            if len(r)%3:
                digits = trits(v if r[-1] == 81 else r[-1], 4, low)
                ok &= not any(digits[4-len(r)%3:])
        yield ok, tuple(v in good for good in possible)


def apply(row, table):
    return [table[y] for y in row]


def encoding(text, word, lang, low, mapping, deck, head):
    a = alphabet(lang, word)
    x = [a.index(c) for c in text]
    codes = pack(x, low, bits(word))
    return w.enc_sd(deck, apply(codes,mapping), len(head), head)
