"""W768 library: do the nine panels fit one alphabet width at every clock?

Family: rank y = a*L(x) + k[t] (mod m) with k[t] any digit shared by all panels at payload clock t.
Then at every clock the distinct values a^-1 * y lie in one translate of the palette L(alphabet).
Test: per reader, unit u (up to sign) and palette width A, count clocks whose distinct u*y need a covering
arc longer than A (covering length = m + 1 - largest cyclic gap). Spread palettes reduce exactly to arcs
(gcd(A,m)=1: unit image of 0..A-1; A=30 mod 82: arc of 15 mod 41).

Run from the work folder (inputs next to this file) or from scripts/work/W768 in the repository.
"""
import json
import os
import random
import sys
import unicodedata
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
_REPO = HERE.parents[2] if len(HERE.parents) > 2 else HERE
if HERE.name == 'W768' and HERE.parent.name == 'work' and (_REPO / 'data/derived/messages.json').exists():
    IN = {'msg': _REPO / 'data/derived/messages.json', 'tri': _REPO / 'data/derived/trigrams.csv',
          'EN': _REPO / 'data/reference_texts/kalevala_english_pg5186.txt',
          'FI': _REPO / 'data/reference_texts/kalevala_finnish_pg7000.txt',
          'w721': _REPO / 'scripts/work/W721'}
    OUT = _REPO / 'results/work/W768'
else:
    IN = {'msg': HERE / 'messages.json', 'tri': HERE / 'trigrams.csv', 'EN': HERE / 'kal_en.txt',
          'FI': HERE / 'kal_fi.txt', 'w721': HERE / 'ref'}
    OUT = HERE / 'results'
OUT.mkdir(parents=True, exist_ok=True)
os.environ.setdefault('W721_ROOT', str(_REPO))
sys.path.insert(0, str(IN['w721']))
import w721lib as W  # noqa: E402

P = 2147483647
S0 = 234899046
N = 83
SHORT = ['E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5']
NAMES = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5']
AS = (27, 30, 37)
EN27 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ '
FI30 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '


# ---------------------------------------------------------------- data
def load_eyes():
    d = json.loads(Path(IN['msg']).read_bytes())['messages']
    msgs = [list(d[n]['values']) for n in NAMES]
    tri = W.load_trigrams(str(IN['tri']))
    assert tri == msgs, 'trigram reconstruction differs'
    # independent base-5 reconstruction
    import csv
    rec = {n: {} for n in NAMES}
    with open(IN['tri'], newline='') as f:
        for row in csv.DictReader(f):
            s = row['digits_base5']
            v = 0
            for ch in s:
                v = 5 * v + int(ch)
            rec[row['message']][int(row['index'])] = v
    rec = [[rec[n][i] for i in range(len(rec[n]))] for n in NAMES]
    assert rec == msgs
    return msgs


def own_shuffle(nswaps):
    deck = list(range(N))
    s = S0
    i = 82
    for _ in range(nswaps):
        s = (16807 * s) % P
        j = (i * s + (P >> 1)) // P
        deck[i], deck[j] = deck[j], deck[i]
        i -= 1
    return deck, s


def decks():
    dd = W.decks()
    d9, s9 = own_shuffle(9)
    d, s = own_shuffle(82)
    assert (s9, s) == (1465118639, 278659395)
    assert dd['D9'] == d9 and dd['D'] == d
    first = [50, 80, 36, 76, 63, 34, 27, 77, 33]
    assert d[74:] == first and d9[74:] == first
    return {'D': d, 'D9': d9}


# ---------------------------------------------------------------- readers
# cell = (kind, deck, frame); kind in SD, slot, M, raw. Frames: c1/c3 for SD, slot, raw; F3U0,F3U1,F2U0,F2U1 for M.
def reader_cells():
    cells = []
    for dk in ('D', 'D9'):
        for fr in ('c1', 'c3'):
            cells.append(('SD', dk, fr))
    for dk in ('D', 'D9'):
        for fr in ('c1', 'c3'):
            cells.append(('slot', dk, fr))
    for dk in ('D', 'D9'):
        for fr in ('F3U0', 'F3U1', 'F2U0', 'F2U1'):
            cells.append(('M', dk, fr))
    return cells


RAW = ('raw', '-', 'c1')


def modulus(kind):
    return 82 if kind in ('SD', 'M') else 83


def start_of(kind, frame):
    if kind == 'M':
        return 3 if frame.startswith('F2') else 1
    return 3 if frame == 'c3' else 1


def ranks_sd(B, msgs, start):
    inv = [0] * N
    for i, c in enumerate(B):
        inv[c] = i
    out = []
    for m in msgs:
        ys = []
        for c in range(start, len(m)):
            g = (B[0] if start == 1 else m[2]) if c == start else m[c - 1]
            p = inv[m[c]]
            ys.append(p - (1 if inv[g] < p else 0))
        out.append(ys)
    return out, [None] * len(msgs)


def ranks_slot(B, msgs, start):
    inv = [0] * N
    for i, c in enumerate(B):
        inv[c] = i
    return [[inv[v] for v in m[start:]] for m in msgs], [None] * len(msgs)


def ranks_raw(msgs, start):
    return [list(m[start:]) for m in msgs], [None] * len(msgs)


def ranks_m(B, msgs, frame):
    """Moving deck with an offset-based tail (independent of w721lib's list rotation)."""
    start = start_of('M', frame)
    rot = frame.endswith('U1')
    out, fails = [], []
    for m in msgs:
        top = B[0]
        T = list(B[1:])  # tail slot i (1..82) = T[(i-1+o) % 82]
        o = 0
        pos = {c: i for i, c in enumerate(T)}  # physical index in T
        if start == 3:
            g = m[2]
            if g != top:
                pi = pos[g]
                T[pi] = top
                pos[top] = pi
                del pos[g]
                top = g
        ys = []
        fail = None
        for t, c in enumerate(m[start:]):
            if c == top:
                fail = t
                break
            pi = pos[c]
            r = ((pi - o) % 82) + 1
            ys.append(r - 1)
            T[pi] = top
            pos[top] = pi
            del pos[c]
            top = c
            if rot:
                o = (o + r) % 82
        out.append(ys)
        fails.append(fail)
    return out, fails


def ranks(cell, msgs, dks):
    kind, dk, fr = cell
    if kind == 'raw':
        return ranks_raw(msgs, 1)
    B = dks[dk]
    if kind == 'SD':
        return ranks_sd(B, msgs, start_of(kind, fr))
    if kind == 'slot':
        return ranks_slot(B, msgs, start_of(kind, fr))
    return ranks_m(B, msgs, fr)


def ranks_ref(cell, msgs, dks):
    """Reference route through w721lib (SD, M) or explicit list lookups (slot, raw)."""
    kind, dk, fr = cell
    if kind == 'raw':
        return [list(m[1:]) for m in msgs], [None] * 9
    B = dks[dk]
    st = start_of(kind, fr)
    if kind == 'slot':
        return [[B.index(v) for v in m[st:]] for m in msgs], [None] * 9
    if kind == 'SD':
        return W.y_streams(B, msgs, ('SD', fr))
    return W.y_streams(B, msgs, ('M', fr.replace('F3', 'F3').replace('F2', 'F2')))


# ---------------------------------------------------------------- clock matrix
def clock_matrix(ys, fails, start, cmax, lengths=None):
    """Y[p, c] = rank of panel p at raw c (start..cmax-1), -1 if absent. dead[c] = number of panels that are
    present at c but cannot be read because the reader failed (top read) at or before c; such clocks are
    exceptional (fixed 19:25 UTC after a control exposed that a reader dying at c1 counted only one clock)."""
    Y = -np.ones((len(ys), cmax), dtype=np.int64)
    dead = np.zeros(cmax, dtype=np.int64)
    for p, (row, f) in enumerate(zip(ys, fails)):
        if row:
            Y[p, start:start + len(row)] = row
        if f is not None:
            end = lengths[p] if lengths is not None else cmax
            dead[start + f:end] += 1
    return Y, dead


def units(m):
    from math import gcd
    us = [u for u in range(1, m) if gcd(u, m) == 1]
    out = []
    for u in us:
        if (m - u) % m not in out:
            out.append(u)
    return out


UNITS = {82: units(82), 83: units(83), 41: units(41)}
assert [len(UNITS[m]) for m in (82, 83, 41)] == [20, 41, 20]


def cover_lengths(Y, m, us):
    """Covering length per (unit, clock); 0 for clocks with no panel. Y in [-1, m) (values taken mod m)."""
    present = Y >= 0
    anyp = present.any(axis=0)
    fill = np.where(present, Y, np.where(anyp, Y.max(axis=0), 0)[None, :].repeat(Y.shape[0], 0))
    U = np.asarray(us, dtype=np.int64)[:, None, None]
    S = np.sort((U * (fill[None] % m)) % m, axis=1)
    gaps = np.diff(S, axis=1)
    wrap = S[:, 0, :] + m - S[:, -1, :]
    mg = np.maximum(gaps.max(axis=1) if gaps.shape[1] else 0, wrap)
    cov = m + 1 - mg
    cov[:, ~anyp] = 0
    return cov


def tests_for(kind):
    """List of (label, modulus, arc length A, reduce-mod-41)."""
    m = modulus(kind)
    t = [('P%d' % A, m, A, False) for A in AS]
    if m == 82:
        t.append(('S30', 41, 15, True))
    return t


def evaluate(Y, topread, kind, detail=False):
    """Per test: E per unit, min E, argmin unit, longest fitted prefix, W* (min over units of max cover)."""
    res = {}
    clocks = np.flatnonzero((Y >= 0).any(axis=0) | (topread > 0))
    for lab, m, A, red in tests_for(kind):
        Ym = np.where(Y >= 0, Y % m, -1) if red else Y
        us = UNITS[m]
        cov = cover_lengths(Ym, m, us)
        bad = (cov > A) | (topread[None, :] > 0)
        E = bad.sum(axis=1)
        # fitted prefix: clocks (in order) before the first exceptional clock
        badc = bad[:, clocks]
        first = np.where(badc.any(axis=1), badc.argmax(axis=1), badc.shape[1])
        wstar = int(cov.max(axis=1).min())
        r = {'E': E, 'minE': int(E.min()), 'u': int(us[int(E.argmin())]), 'prefix': int(first.max()),
             'wstar': wstar, 'nclocks': int(len(clocks))}
        if detail:
            r['cov'] = cov
            r['bad'] = bad
        res[lab] = r
    return res


# ---------------------------------------------------------------- independent enumerator
def palette(lab_kind, A, m):
    """Literal palettes: ('j', A) = 0..A-1; ('s', A) = floor(m'*j/A) with m' = 82 for mod 82, 83 for mod 83."""
    if lab_kind == 'j':
        return set(range(A))
    mm = 82 if m == 82 else 83
    return {(mm * j) // A for j in range(A)}


def enum_E(Y, topread, m, u, pal):
    """Exceptional clocks by direct translate enumeration (pure python)."""
    bad = []
    C = Y.shape[1]
    for c in range(C):
        vals = {int(v) for v in Y[:, c] if v >= 0}
        if topread[c] > 0:
            bad.append(c)
            continue
        if not vals:
            continue
        sv = [(u * v) % m for v in vals]
        ok = any(all(((x - s) % m) in pal for x in sv) for s in range(m))
        if not ok:
            bad.append(c)
    return bad


def enum_min_E(Y, topread, m, A, kind='j', units_all=None):
    """min over ALL units (no sign reduction) of the enumerated E for a literal palette."""
    from math import gcd
    pal = palette(kind, A, m)
    us = units_all or [u for u in range(1, m) if gcd(u, m) == 1]
    best = None
    for u in us:
        e = len(enum_E(Y, topread, m, u, pal))
        if best is None or e < best[0]:
            best = (e, u)
    return best


# ---------------------------------------------------------------- packets
def head_permuted(B, rng):
    h = list(B[:74])
    rng.shuffle(h)
    return h + list(B[74:])


def relabelled(msgs, rng):
    perm = list(range(N))
    rng.shuffle(perm)
    return [[m[0]] + [perm[v] for v in m[1:]] for m in msgs]


# ---------------------------------------------------------------- text and plants
def clean(text, alphabet):
    lines = text.splitlines()
    a = next(i for i, l in enumerate(lines) if l.startswith('*** START'))
    b = next(i for i, l in enumerate(lines) if l.startswith('*** END'))
    t = unicodedata.normalize('NFC', '\n'.join(lines[a + 1:b])).upper()
    out, sp = [], False
    for ch in t:
        if ch in alphabet and ch != ' ':
            out.append(ch)
            sp = False
        elif not sp:
            out.append(' ')
            sp = True
    return ''.join(out).strip()


_BOOKS = {}


def book(lang):
    if lang not in _BOOKS:
        al = EN27 if lang == 'EN' else FI30
        t = clean(Path(IN[lang]).read_text(encoding='utf-8'), al)
        idx = {c: i for i, c in enumerate(al)}
        _BOOKS[lang] = [idx[c] for c in t]
    return _BOOKS[lang]


IDX = {s: i for i, s in enumerate(SHORT)}
GROUPS = [(('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5'), 1, 2),
          (('E1', 'W1', 'E2'), 3, 24), (('W2', 'E3', 'W3', 'E4', 'W4', 'E5'), 3, 5),
          (('E3', 'E4', 'W4', 'E5'), 6, 9), (('E4', 'W4', 'E5'), 10, 20),
          (('E1', 'W1'), 29, 32), (('E1', 'W1'), 37, 49),
          (('E4', 'E5'), 25, 27), (('E4', 'E5'), 29, 31), (('E4', 'E5'), 38, 40)]


def plant_texts(rng, lang, lengths):
    """Letter index per panel at raw c (index c, c0 unused = -1)."""
    bk = book(lang)
    X = []
    for L in lengths:
        st = rng.randrange(len(bk) - L - 1)
        X.append([-1] + bk[st:st + L - 1])
    for members, c0, c1 in GROUPS:
        lead = IDX[members[0]]
        for s in members[1:]:
            p = IDX[s]
            for c in range(c0, c1 + 1):
                X[p][c] = X[lead][c]
    return X


def letter_value(x, A, mp, m):
    if mp == 'j':
        return x
    mm = 82 if m == 82 else 83
    return (mm * x) // A


def encode_plant(cell, dks, X, heads, a, key, A, mp):
    """heads[p] = eye c0 (and 66,5 used at c3 frames). key indexed by raw c."""
    kind, dk, fr = cell
    m = modulus(kind)
    st = start_of(kind, fr)
    msgs = []
    for p, xs in enumerate(X):
        ys = [(a * letter_value(xs[c], A, mp, m) + key[c]) % m for c in range(st, len(xs))]
        head = [heads[p]] + ([66, 5] if st == 3 else [])
        if kind == 'raw':
            msgs.append(head + ys)
        elif kind == 'slot':
            B = dks[dk]
            msgs.append(head + [B[y] for y in ys])
        elif kind == 'SD':
            msgs.append(W.enc_sd(dks[dk], ys, st, head))
        else:
            msgs.append(W.enc_machine(dks[dk], ys, fr, head))
    return msgs


def own_enc_sd(B, ys, st, head):
    msg = list(head)
    for t, y in enumerate(ys):
        c = st + t
        g = (B[0] if st == 1 else msg[2]) if c == st else msg[c - 1]
        lst = [card for card in B if card != g]
        msg.append(lst[y])
    return msg
