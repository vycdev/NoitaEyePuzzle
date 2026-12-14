"""Common inputs, fixed W765 mask and independent reader implementation for W778."""
import ast
import json
import os
import random
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / 'results/work/W778'
TMP = ROOT / 'generated/work_W778'
for d in [OUT, TMP]:
    d.mkdir(parents=True, exist_ok=True)
for name, path in {
    'messages.json': 'data/derived/messages.json', 'trigrams.csv': 'data/derived/trigrams.csv',
    'deck.json': 'results/work/W671/deck.json',
    'kal_en.txt': 'data/reference_texts/kalevala_english_pg5186.txt',
    'kal_fi.txt': 'data/reference_texts/kalevala_finnish_pg7000.txt'
}.items():
    link = TMP / name
    if not link.is_symlink():
        try:
            link.symlink_to(ROOT / path)
        except FileExistsError:
            pass
    assert link.is_symlink() and link.resolve() == ROOT / path
os.environ['W765_DATA'] = str(TMP)
for wid in (721, 765, 771, 772):
    sys.path.insert(0, str(HERE.parent / f'W{wid}'))
import w772lib as X
import w771lib as N
sys.path.insert(0, str(HERE))
L, W, DK, E, LANG = X.L, X.W, X.DK, X.EYES, X.LANGS
HIST = ['H1', 'Hb2', 'Hb3', 'Hb4']
SPEC = {'RF': (None, 'RF', 3)}
for dn in DK:
    for kind, frame in W.YRULES:
        SPEC[f'{dn}.{frame}'] = (dn, frame, W.start_of(kind, frame))
READ = list(SPEC)
F = np.array([s - 1 for d, f, s in SPEC.values()]) // 2  # 0=c1, 1=c3
LEN = np.array(X.LENS)
NCLK = X.CMAX
P, Q, C = X.OP, X.OQ, X.OC
I = P * NCLK + C
J = Q * NCLK + C
NEXT = np.flatnonzero((np.diff(I) == 1) & (np.diff(J) == 1))
MASK = np.zeros((9, 9, NCLK), bool)
MASK[P, Q, C] = True
assert len(I) == 3514 and len(NEXT) == (MASK[:, :, :-1] & MASK[:, :, 1:]).sum()
assert (C >= 3).all()


def selected(path, names, env):
    """Reuse exact functions from scripts that otherwise run earlier work at import."""
    path = HERE.parent / path
    tree = ast.parse(path.read_text())
    tree.body = [f for f in tree.body if isinstance(f, ast.FunctionDef) and f.name in names]
    assert len(tree.body) == len(names)
    exec(compile(tree, str(path), 'exec'), env)
    return env


OSET = set(X.OTHER)
posthoc = selected('W772/posthoc.py', ['stats', 'arr'],
                   dict(np=np, X=X, NEXT=[(p, q, c+1) in OSET for p, q, c in X.OTHER]))
SPRE = {(p, q): X.FD[p][q] - 1 for p in range(9) for q in range(p+1, 9)}
n773 = selected('W773/w773lib.py', ['n3_packet'],
                dict(EYES=E, LENS=X.LENS, SPRE=SPRE, defaultdict=defaultdict))['n3_packet']


def checks():
    assert E == N.load_eyes() == W.load_trigrams(str(TMP / 'trigrams.csv'))
    ref = json.loads((TMP / 'deck.json').read_text())
    B, s = list(range(83)), 234899046
    for t in range(1, 84):
        i = 83 - t
        s = 16807 * s % 2147483647
        j = round(i * s / 2147483647)
        B[i], B[j] = B[j], B[i]
        if t <= 82:
            assert ref['raw_draws'][t-1] == s
        if t in (9, 82, 83):
            assert s == {9: 1465118639, 82: 278659395, 83: 1914101305}[t]
            assert B == DK['D9' if t == 9 else 'D']
    assert [r[0] for r in E] == B[74:]
    assert all(r[1:3] == [66, 5] for r in E)
    assert all(v >= 2 for v in SPRE.values())
    assert all(SPRE[p, q] == n for a, n in [(0, 24), (6, 20)]
               for q in range(a+1, a+3) for p in range(a, q))
    # Rebuild eligibility without W765's cells, first_diff or windows.
    cells = []
    for p, a in enumerate(E):
        for q in range(p+1, 9):
            b = E[q]
            for c in range(1, min(len(a), len(b))):
                if a[1:c+1] == b[1:c+1]:
                    continue
                if ((p, q) == (0, 1) and 25 <= c <= 55) or (p >= 6 and 21 <= c <= 42):
                    continue
                cells.append((p, q, c))
    assert cells == X.OTHER


checks()


def rng(*parts):
    return random.Random('/'.join(map(str, (778,) + parts)))


def output(name, obj):
    (OUT / (name + '.json')).write_text(json.dumps(obj, separators=(',', ':'), allow_nan=False) + '\n')


def grid(rows):
    a = np.full((len(rows), 9, NCLK), -1, np.int16)
    for i, pack in enumerate(rows):
        for p, row in enumerate(pack):
            assert len(row) == LEN[p]
            a[i, p, :len(row)] = row
    return a


def equal(v):
    flat = v.reshape(-1, 9*NCLK)
    return flat[:, I] == flat[:, J]


def count(eq):
    return np.stack((eq.sum(-1), (eq[..., NEXT] & eq[..., NEXT+1]).sum(-1)), axis=-1)


def loops(v, coords=False):
    """Nested lists, no flattening or shifting."""
    v = v.tolist() if isinstance(v, np.ndarray) else v
    k = a = 0
    pairs = []
    for p in range(9):
        for q in range(p+1, 9):
            prev = False
            for c in range(X.FD[p][q], min(X.LENS[p], X.LENS[q])):
                if ((p, q) == (0, 1) and 25 <= c <= 55) or (p >= 6 and 21 <= c <= 42):
                    prev = False
                    continue
                hit = v[p][c] == v[q][c]
                if hit:
                    k += 1
                    if prev:
                        a += 1
                        if coords:
                            pairs.append([L.SHORT[p], L.SHORT[q], c-1])
                prev = hit
    return ([k, a], pairs) if coords else [k, a]


def reader(v, spec, decks=DK):
    """Vector over packets & panels. Machine uses inverse positions and lazy rotation."""
    dn, fr, start = spec
    n = len(v)
    valid = np.ones(n, bool)
    if fr == 'RF':
        return v, valid
    B = decks[dn]
    pos = np.array(L.inv(B), np.int16)
    if start == 1:
        valid &= (v[:, :, 1] != B[0]).all(1)
    # Padding is -1. Only real consecutive payload glyphs can invalidate a trace.
    c = max(start, 2)
    valid &= ~((v[:, :, c:] == v[:, :, c-1:-1]) & (v[:, :, c:] >= 0)).any((1, 2))
    r = np.full_like(v, -1)
    if fr.startswith('c'):
        z = pos[v]
        if start == 1:
            z[:, :, 0] = 0
        r[:, :, start:] = z[:, :, start:] - (z[:, :, start-1:-1] < z[:, :, start:])
    else:
        loc = np.tile(pos, (n*9, 1))
        u = np.arange(n*9)
        m = v.reshape(-1, NCLK)
        y = r.reshape(-1, NCLK)
        top = np.full(n*9, B[0], np.int16)
        shift = np.zeros(n*9, np.int16)
        if start == 3:
            loc[u, top] = loc[u, m[:, 2]]
            top = m[:, 2]
        for c in range(start, NCLK):
            g = m[:, c]
            slot = loc[u, g]
            y[:, c] = (slot - 1 - shift) % 82
            loc[u, top] = slot
            top = g
            if fr.endswith('U1'):
                shift = (shift + y[:, c] + 1) % 82
    r[v < 0] = -1
    return r, valid


def ref_trace(pack, spec, decks=DK):
    dn, fr, st = spec
    if dn is None:
        return grid([pack])[0]
    kind = 'SD' if fr.startswith('c') else 'M'
    rows, fail = W.y_streams(decks[dn], pack, (kind, fr))
    assert fail == [None]*9
    return grid([[[-1]*st + row for row in rows]])[0]


def score(v, decks=DK, audit=0, capture=None):
    """K,R in reader order, -1 for an impossible frame. Check aliases pointwise."""
    s = np.empty((len(v), len(READ), 2), np.int16)
    aliases = {}
    for j, (name, spec) in enumerate(SPEC.items()):
        dn, fr, st = spec
        vals, ok = reader(v, spec, decks)
        eq = equal(vals)
        s[:, j] = count(eq)
        s[~ok, j] = -1
        key = 'U0' if fr.endswith('U0') else dn if fr.startswith('c') else None
        if key:
            if key in aliases:
                old, good = aliases[key]
                assert np.all((old == eq) | ~(ok & good)[:, None])
            else:
                aliases[key] = eq, ok
        if capture is not None:
            capture[name] = eq
        for b in range(min(audit, len(v))):
            if not ok[b]:
                continue
            pack = [row[:n].tolist() for row, n in zip(v[b], LEN)]
            ref = ref_trace(pack, spec, decks)
            assert np.array_equal(ref, vals[b])
            assert loops(ref) == s[b, j].tolist()
            ph = posthoc['stats'](ref)
            assert [ph['K'], ph['R2']] == s[b, j].tolist()
    return s


def hist(Xl, h, st, bits, A):
    """Marker representation as W772, batched."""
    res = np.zeros_like(Xl)
    if h == 'H1':
        res[:, :, st] = A
        res[:, :, st+1:] = Xl[:, :, st:-1]
    else:
        b = bits[np.arange(len(Xl))[:, None, None], Xl]
        res[:, :, st:] = 1
        for j in range(int(h[-1]), 0, -1):
            res[:, :, st+j:] *= 2
            res[:, :, st+j:] += b[:, :, st:-j]
    return res


def simple_input(x, bits, h, st):
    """Direct tuple of letters/bits, independent of history codes."""
    rows = []
    for row in x.tolist():
        prior = row if h == 'H1' else [int(bits[u]) for u in row]
        m = 1 if h == 'H1' else int(h[-1])
        rows.append([None]*st + [(row[c], tuple(prior[max(st, c-m):c])) for c in range(st, len(row))])
    return rows
