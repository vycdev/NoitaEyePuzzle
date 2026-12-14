"""W761: glyph feedback applied AFTER each clock shuffle.

Rule: y_t = (P[t][X(x_t)] + H(g_t) + k[t]) mod 82, glyph = (B minus g_t)[y_t]  (SD, g_t = previous glyph).
Decode: column = P[t]^-1[(y - H(g) - k[t]) mod 82] must lie in X's image (any set S of <= A columns).
Decision: exists one shift h_g per predecessor with |union_g U_g(h_g)| <= A,
          U_g(h) = {P[t]^-1[(y - k[t] - h) mod 82] : events (t, y) with predecessor g}.
"""
import os
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / 'W746'), str(HERE.parent / 'W716')]
import traces as TR  # noqa: E402  (W746: inputs, decks, perms, configs, material)
import w716lib as U  # noqa: E402  (W716: search_B, brute_min_union, popcount)

L = TR.L          # w720lib
W = TR.W          # w735lib
M = 82
WORDS = TR.WORDS
ALPHA = L.ALPHA
CAP = 2_000_000


def kstream(word, n):
    if word is None:
        return [0] * n
    key = [ord(c) % M for c in word.upper()]
    return [key[t % len(key)] for t in range(n)]


def hkey(word, B):
    key = [ord(c) % M for c in word.upper()]
    return {g: key[i % len(key)] for i, g in enumerate(B)}


# ------------------------------------------------------------------ events
def events(conf, wires, B=None, nrows=None):
    """Return (material, ev) with ev[p] = list of (g, t, y): predecessor, payload clock, SD index (route 1)."""
    name, start, inv = conf
    n = nrows or (max(map(len, wires)) - start)
    B0, fp, F, Fi, J = TR.material(conf, n)
    if B is None:
        B = B0
    else:
        B = list(B)
        fp = W.first_prev(B, start)
    ev = []
    for w in wires:
        ys = W.sd_trace(B, w[start:], fp)
        prev = [fp] + list(w[start:-1])
        ev.append([(g, t, y) for t, (g, y) in enumerate(zip(prev, ys))])
    return dict(B=B, fp=fp, F=F, Fi=Fi, J=J, start=start), ev


def events_physical(mat, wires):
    """Route 2: SD index by physical list removal, predecessor from the wire."""
    B, start = mat['B'], mat['start']
    out = []
    for w in wires:
        seq = []
        for c in range(start, len(w)):
            g = w[c - 1] if (c > start or start == 3) else B[0]
            row = list(B)
            row.remove(g)
            seq.append((g, c - start, row.index(w[c])))
        out.append(seq)
    return out


def families(ev):
    fam = {}
    for seq in ev:
        for g, t, y in seq:
            fam.setdefault(g, set()).add((t, y))
    return {g: sorted(v) for g, v in sorted(fam.items())}


def masks_inverse(fam, Fi, k):
    """Route 1: masks[g][h] as Python int, via inverse rows."""
    hs = np.arange(M)
    out = {}
    for g, evs in fam.items():
        acc = [0] * M
        for t, y in evs:
            cols = Fi[t][(y - k[t] - hs) % M]
            for h in range(M):
                acc[h] |= 1 << int(cols[h])
        out[g] = acc
    return out


def masks_forward(fam, J, k):
    """Route 2: for each h find the column c with (J[t][c] + h + k[t]) mod 82 == y by forward lookup."""
    hs = np.arange(M)
    out = {}
    for g, evs in fam.items():
        acc = [0] * M
        for t, y in evs:
            row = np.asarray(J[t])
            hit = ((row[None, :] + hs[:, None] + k[t]) % M) == y   # (h, c)
            assert (hit.sum(axis=1) == 1).all()
            cs = hit.argmax(axis=1)
            for h in range(M):
                acc[h] |= 1 << int(cs[h])
        out[g] = acc
    return out


def order_families(masks):
    """Families sorted by descending smallest option size (ties by glyph)."""
    return sorted(masks, key=lambda g: (-min(U.popcount(v) for v in masks[g]), g))


# ------------------------------------------------------------------ implementation 1 (W716 search_B)
def decide1(masks, A, cap=CAP):
    order = order_families(masks)
    r = U.search_B([masks[g] for g in order], A, cap=cap, m=M)
    return r.verdict, r.ext


# ------------------------------------------------------------------ implementation 2 (independent DFS)
def decide2(masks, A, cap=CAP, deadline=None):
    """DFS on the current union. Returns (verdict, nodes, witness) with witness = {g: h}."""
    fams = {}
    for g, row in masks.items():
        seen = {}
        for h, v in enumerate(row):
            if U.popcount(v) <= A and v not in seen:
                seen[v] = h
        opts = sorted(seen, key=lambda v: (U.popcount(v), v))
        kept = []
        for v in opts:                      # remove supersets within the family
            if not any((q & ~v) == 0 for q in kept):
                kept.append(v)
        if not kept:
            return 'REJECT', 0, None
        fams[g] = [(v, seen[v]) for v in kept]
    failed = set()
    stats = {'nodes': 0, 'cap': False}
    names = list(fams)

    def rec(Ucur, chosen):
        stats['nodes'] += 1
        if stats['nodes'] > cap or (deadline is not None and stats['nodes'] % 1024 == 0
                                     and time.process_time() > deadline):
            stats['cap'] = True
            return None
        u = U.popcount(Ucur)
        best = None
        for g in names:
            if g in chosen:
                continue
            fit = []
            sat = None
            for v, h in fams[g]:
                if (v & ~Ucur) == 0:
                    sat = h
                    break
                grow = U.popcount(v & ~Ucur)
                if u + grow <= A:
                    fit.append((grow, v, h))
            if sat is not None:
                continue
            if not fit:
                return False
            key = (len(fit), -min(f[0] for f in fit))
            if best is None or key < best[0]:
                best = (key, g, fit)
        if best is None:
            return dict(chosen)
        _, g, fit = best
        fit.sort()
        for grow, v, h in fit:
            U2 = Ucur | v
            if U2 in failed:
                continue
            chosen[g] = h
            r = rec(U2, chosen)
            del chosen[g]
            if r is None:
                return None
            if r is not False:
                return r
            failed.add(U2)
        return False

    sys.setrecursionlimit(10000)
    r = rec(0, {})
    if r is None:
        return 'UNKNOWN', stats['nodes'], None
    if r is False:
        return 'REJECT', stats['nodes'], None
    # fill satisfied families with a fitting shift
    Ufin = 0
    for g, h in r.items():
        Ufin |= masks[g][h]
    wit = {}
    for g in masks:
        if g in r:
            wit[g] = r[g]
        else:
            wit[g] = next(h for h, v in enumerate(masks[g]) if (v & ~Ufin) == 0)
    return 'FEASIBLE', stats['nodes'], wit


def witness_union(masks, wit):
    u = 0
    for g, h in wit.items():
        u |= masks[g][h]
    return u


# ------------------------------------------------------------------ forward encoder (synthetic + replay)
def encode_panel(B, fp, J, k, H, cols, start_t=0, order='W761'):
    """cols: list of columns X(x_t). Returns glyphs. J rows used as P (list of lists or array)."""
    out, prev = [], fp
    for t, c in enumerate(cols):
        tt = t + start_t
        if order == 'W761':
            y = (int(J[tt][c]) + H[prev] + k[tt]) % M
        else:  # W746 order: shift inside the shuffle
            y = int(J[tt][(c + H[prev] + k[tt]) % M])
        row = [x for x in B if x != prev]
        g = row[y]
        out.append(g)
        prev = g
    return out


def replay_witness(mat, wires, k, H, ev):
    """Decode columns with H and re-encode every panel forward with the independent rows J."""
    B, start, Fi, J = mat['B'], mat['start'], mat['Fi'], mat['J']
    S = set()
    for p, w in enumerate(wires):
        cols = [int(Fi[t][(y - k[t] - H[g]) % M]) for g, t, y in ev[p]]
        S.update(cols)
        fp = W.first_prev(B, start)
        out = list(w[:start]) + encode_panel(B, fp, J, k, H, cols)
        assert out == list(w)
    return S


# ------------------------------------------------------------------ implementation 1b: vectorized layered search
def _pack(v):
    return (v & 0xFFFFFFFFFFFFFFFF, v >> 64)


def family_options(masks, A):
    """Per family: options of size <= A, deduplicated, supersets removed. Returns dict g -> list of ints."""
    out = {}
    for g, row in masks.items():
        opts = sorted({v for v in row if U.popcount(v) <= A}, key=lambda v: (U.popcount(v), v))
        kept = []
        for v in opts:
            if not any((q & ~v) == 0 for q in kept):
                kept.append(v)
        out[g] = kept
    return out


def bfs(masks, A, cap=CAP, order=None, chunk=1 << 18, trace=None):
    """Layered breadth-first intersection over families (fixed order), numpy two-word bitsets.
    nodes = partial unions kept across layers. Returns (verdict, nodes, depth, layer sizes, families used)."""
    fo = family_options(masks, A)
    if any(not v for v in fo.values()):
        return 'REJECT', 0, 0, [], []
    if order is None:
        order = sorted(fo, key=lambda g: (-U.popcount(fo[g][0]), -len(fo[g]), g))
    lo = np.zeros(1, np.uint64)
    hi = np.zeros(1, np.uint64)
    nodes = 1
    sizes = []
    used = []
    for g in order:
        used.append(g)
        O = np.array([_pack(v) for v in fo[g]], np.uint64)
        olo, ohi = O[:, 0], O[:, 1]
        keep_lo, keep_hi, new_lo, new_hi = [], [], [], []
        for s in range(0, len(lo), chunk // max(1, len(O))):
            e = s + chunk // max(1, len(O))
            rl, rh = lo[s:e, None], hi[s:e, None]
            sat = (((olo[None, :] & ~rl) == 0) & ((ohi[None, :] & ~rh) == 0)).any(axis=1)
            keep_lo.append(lo[s:e][sat])
            keep_hi.append(hi[s:e][sat])
            ul = rl[~sat] | olo[None, :]
            uh = rh[~sat] | ohi[None, :]
            ok = (np.bitwise_count(ul) + np.bitwise_count(uh)) <= A
            new_lo.append(ul[ok])
            new_hi.append(uh[ok])
        L1 = np.concatenate(keep_lo + new_lo)
        H1 = np.concatenate(keep_hi + new_hi)
        if len(L1) == 0:
            sizes.append(0)
            return 'REJECT', nodes, len(used), sizes, used
        both = np.stack([L1, H1], axis=1)
        both = np.unique(both, axis=0)
        lo, hi = both[:, 0].copy(), both[:, 1].copy()
        sizes.append(len(lo))
        nodes += len(lo)
        if nodes > cap:
            return 'UNKNOWN', nodes, len(used), sizes, used
    return 'FEASIBLE', nodes, len(used), sizes, used


# ------------------------------------------------------------------ implementation 2 wrapper (C++ DFS)
import subprocess  # noqa: E402
EXE = os.environ.get('W761_DFS', str(Path(__file__).resolve().parents[4] / 'build' / 'dfs761.exe'))


def decide_cpp(rows, k, evlist, A, m=M, cap=CAP, seconds=300.0):
    """rows: forward permutation rows P[t] (lists); evlist: iterable of (g, t, y). Returns (verdict, nodes, witness)."""
    T = len(rows)
    parts = ['%d %d %r %d' % (A, cap, float(seconds), m), str(T)]
    parts += [' '.join(map(str, map(int, r))) for r in rows]
    parts.append(' '.join(str(int(x) % m) for x in k[:T]))
    evl = list(evlist)
    parts.append(str(len(evl)))
    parts += ['%d %d %d' % e for e in evl]
    out = subprocess.run([EXE], input='\n'.join(parts) + '\n', capture_output=True, text=True, check=True).stdout.split('\n')
    head = out[0].split()
    wit = None
    if head[0] == 'FEASIBLE':
        wit = {}
        for line in out[1:]:
            if line.strip():
                g, h = map(int, line.split())
                wit[g] = h
    return head[0], int(head[1]), wit
