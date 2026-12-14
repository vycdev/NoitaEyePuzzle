"""Input allowlist and two independent routes to SD and z."""
from collections import defaultdict
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / 'results/work/W746'
DATA = ROOT / 'data/derived'
DEAL = ROOT / 'results/work/W671/deck.json'
BOOKS = dict(EN27=ROOT / 'data/reference_texts/kalevala_english_pg5186.txt',
             FI30=ROOT / 'data/reference_texts/kalevala_finnish_pg7000.txt')
sys.path[:0] = [str(HERE.parent / ('W'+str(n))) for n in (709, 721, 735)]
os.environ['W721_ROOT'] = str(ROOT)
os.environ['W720_IN'] = str(DATA)
import w735lib as W
import w709lib as K
import w721lib as T
from difference import bits

L = W.L
assert L.KEYWORDS == K.KEYWORDS
WORDS = K.KEYWORDS
RUNS = sum(W.RUNS.values(), [])
assert RUNS == [(0, 1, 29, 4), (0, 1, 37, 13), (6, 8, 25, 3),
                (6, 8, 29, 3), (6, 8, 38, 3)]
STARTS = dict(zip(('s9', 's82', 'single'), L.STARTS))
ALL = (1 << 82)-1
RULES = ('id', 'spread')
CELLS = [(lang, rule) for lang in BOOKS for rule in RULES]
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)  # synthetic only


def save(name, value):
    path = OUT / (name+'.json')
    path.write_text(json.dumps(value, ensure_ascii=False, separators=(',', ':'))+'\n')
    assert path.stat().st_size < 1024**2


def book(lang):
    return L.normalize_text(BOOKS[lang].read_text(), L.ALPHA[lang])


def inputs():
    wires = L.load_wires()
    assert wires == T.load_trigrams() == T.load_messages()
    assert all(w[1:3] == [66, 5] for w in wires)
    for p, n in ((0, 24), (6, 20)):
        assert len({tuple(w[1:n+1]) for w in wires[p:p+3]}) == 1
        assert len({w[n+1] for w in wires[p:p+3]}) > 1
    for p, q, i, n in RUNS:
        assert wires[p][i:i+n] == wires[q][i:i+n]
        assert wires[p][i-1] != wires[q][i-1]
    return wires


def pins():
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in (DATA/'messages.json', DATA/'trigrams.csv', DEAL, *BOOKS.values())}


@lru_cache(None)
def decks():
    d = T.decks()
    ref = json.loads(DEAL.read_bytes())
    a = list(range(83))
    for k in range(1, 83):
        s = 234899046 * pow(16807, k, 2147483647) % 2147483647
        i = 83-k
        j = round(i*s/2147483647)
        assert s == ref['raw_draws'][k-1] and j == ref['j'][k-1]
        a[i], a[j] = a[j], a[i]
        if k in (9, 82):
            name = 'D9' if k == 9 else 'D'
            assert a == d[name] == L.deal(k)[0] and a[74:] == L.C0
            assert L.deal(k)[1] == s
    assert s*16807 % 2147483647 == L.SINGLE
    return d


@lru_cache(None)
def perms(state, n):
    f = W.shuffles(state, n)
    r = W.inv_rows(f)
    # Independent jump-ahead schedule and permutation inversion by sorting.
    j = W.shuffles_independent(state, n).tolist()
    assert f.tolist() == j
    ji = [sorted(range(82), key=row.__getitem__) for row in j]
    assert r.tolist() == ji
    return (f, r), (j, ji)


def configs():
    for name in STARTS:
        for start in (1, 3):
            for inv in (0, 1):
                yield name, start, inv


def label(conf):
    return '%s/c%d/%s' % (*conf[:2], 'I' if conf[2] else 'W')


def material(conf, n):
    name, start, inv = conf
    b, state = STARTS[name]
    B = decks()[b]
    row, check = perms(state, n)
    return B, W.first_prev(B, start), row[inv], row[1-inv], check[inv]


def trace(conf, wires):
    name, start, inv = conf
    B, fp, F, Fi, J = material(conf, max(map(len, wires))-start)
    ev, back = [], []
    for p, w in enumerate(wires):
        y = W.sd_trace(B, w[start:], fp)
        assert y == T.y_sd(B, w, start)[0]
        z = W.unmask(y, Fi).tolist()
        prev = [fp]+w[start:-1]
        ev.append(list(zip(prev, z)))
        assert w[:start]+W.sd_encode(B, [int(F[t, x]) for t, x in enumerate(z)], fp) == w
        # Independently find preimage by physical emission, in reverse clock order.
        check = []
        for c in range(len(w)-1, start-1, -1):
            g = w[c-1] if c > start or start == 3 else B[0]
            row = B.copy()
            row.remove(g)
            check.append((g, next(i for i, rank in enumerate(J[c-start]) if row[rank] == w[c])))
        back.append(check[::-1])
    assert ev == back
    return ev, back


def grouped(ev):
    groups = defaultdict(list)
    for p, seq in enumerate(ev):
        for t, (g, z) in enumerate(seq):
            groups[g, 83+t].append((p, z))
    return groups


def constraints(ev, start, C, arm):
    e = {}
    if arm != 'equations':
        for (u, v), group in grouped(ev).items():
            b = ALL
            for z in {z for p, z in group}:
                b &= bits((z-c) % 82 for c in C)
            e[u, v] = b
    if arm != 'free':
        for p, q, a, n in RUNS:
            for t in range(a-start, a+n-start):
                g, z = ev[p][t]
                h, w = ev[q][t]
                if g > h:
                    g, h, z, w = h, g, w, z
                e[g, h] = e.get((g, h), ALL) & (1 << ((z-w) % 82))
    return e


def reverse_constraints(back, start, C, arm):
    s = {}
    palette = set(C)
    if arm != 'equations':
        for t in range(max(map(len, back))-1, -1, -1):
            for seq in reversed(back):
                if t < len(seq):
                    g, z = seq[t]
                    key = (g, 83+t)
                    s.setdefault(key, set(range(82))).intersection_update(
                        h for h in range(82) if (z-h) % 82 in palette)
    if arm != 'free':
        for p, q, a, n in reversed(RUNS):
            for c in reversed(range(a, a+n)):
                (u, x), (v, y) = sorted((back[q][c-start], back[p][c-start]))
                s.setdefault((u, v), set(range(82))).intersection_update(
                    d for d in range(82) if (x-d) % 82 == y)
    return s


def replay(conf, wires, sol, C, arm):
    # Only feasibility. Check permitted physical outputs without naming any letters.
    start = conf[1]
    B, initial, _, _, J = material(conf, max(map(len, wires))-start)
    if arm != 'equations':
        for w in wires:
            out = w[:start]
            g = initial
            for t, card in enumerate(w[start:]):
                deck = B.copy()
                deck.remove(g)
                d = sol[g]-sol[83+t]
                assert card in {deck[J[t][(c+d) % 82]] for c in C}
                out.append(card)
                g = card
            assert out == w
    if arm != 'free':
        for p, q, a, n in RUNS:
            for i in range(a, a+n):
                residuals = set()
                for w in (wires[p], wires[q]):
                    g = w[i-1]
                    row = [x for x in B if x != g]
                    residuals.add((J[i-start].index(row.index(w[i]))-sol[g]) % 82)
                assert len(residuals) == 1
