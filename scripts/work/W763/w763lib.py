"""W763: can real word substitutions keep the vowel/consonant pattern at both forks (W755's VC d=12 survivor)?

Model: row h_t = classes (C/V/S/#) of the preceding 12 payload letters; z_t = T_h(x_t), T_h an arbitrary injection;
y_t = M_t(z_t) with one of W735's 13 masks common to all panels at clock t; glyph = SD rank y_t (stable deletion).
Class-preserving edits leave every row unchanged, so the partner text equals the base exactly at equal-rank clocks
and differs (same class) exactly at unequal-rank clocks.

Stage 1: every touched book token must have a same-length vocabulary replacement differing exactly at its masked
positions, class for class (other positions, including any part beyond the cutoff, preserved).
Stage 2: base entries (h, x, z) at all clocks plus partner entries at the mask clocks form a partial injection per row.
Stage 3: E1 pair and E4 pair joined under one table.
"""
import os
import random
import sys
from itertools import product
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
for p in (HERE.parent / "W744", HERE.parent / "W735", HERE.parent / "W720"):
    if p.exists():
        sys.path.insert(0, str(p))
import w744lib as X  # noqa: E402
W = X.W
L = W.L

D = 12
VOWELS = {"EN27": "AEIOU", "FI30": "AEIOUYÅÄÖ"}
E1, W1, E2, W2, E3, W3, E4, W4, E5 = range(9)
FRAMES = [("D9", 1), ("D9", 3), ("D", 1), ("D", 3)]
# side name -> (base panel, partner panel, cutoff wire position)
SIDES = {"E1": (E1, W1, 49), "E4": (E4, E5, 31), "E4x": (E4, E5, 40)}
CAP = 2_000_000


# ------------------------------------------------------------------ books
class Book:
    def __init__(self, lang, text=None):
        self.lang = lang
        self.alpha = L.ALPHA[lang]
        self.A = len(self.alpha)
        self.text = L.book(lang) if text is None else text
        self.vow = set(VOWELS[lang])
        t = self.text
        n = len(t)
        self.code = np.array([self.alpha.index(c) for c in t], np.int64)
        # class codes 0 C, 1 V, 2 S
        self.cls = np.array([2 if c == " " else (1 if c in self.vow else 0) for c in t], np.int8)
        ts = np.full(n, -1, np.int64)
        te = np.full(n, -1, np.int64)
        i = 0
        toks = []
        while i < n:
            if t[i] == " ":
                i += 1
                continue
            j = i
            while j < n and t[j] != " ":
                j += 1
            ts[i:j] = i
            te[i:j] = j
            toks.append(t[i:j])
            i = j
        self.ts, self.te = ts, te
        self.vocab = sorted(set(toks))
        self.bylen = {}
        for v in self.vocab:
            self.bylen.setdefault(len(v), []).append(v)
        self.starts = np.array([o for o in range(n) if t[o] != " " and (o == 0 or t[o - 1] == " ")], np.int64)
        self._idx = {}
        self._rep = {}

    def ccls(self, ch):
        return "1" if ch in self.vow else "0"

    def key(self, w, S):
        s = list(w)
        for i in S:
            s[i] = self.ccls(w[i])
        return "".join(s)

    def replacements(self, w, S):
        """Vocabulary tokens v, |v| = |w|, differing from w exactly at S, class for class."""
        ck = (w, S)
        r = self._rep.get(ck)
        if r is None:
            ik = (len(w), S)
            idx = self._idx.get(ik)
            if idx is None:
                idx = {}
                for v in self.bylen.get(len(w), ()):
                    idx.setdefault(self.key(v, S), []).append(v)
                self._idx[ik] = idx
            r = tuple(v for v in idx.get(self.key(w, S), ()) if all(v[i] != w[i] for i in S))
            self._rep[ck] = r
        return r

    def replacements_direct(self, w, S):
        """Independent: scan the whole vocabulary list."""
        out = []
        Ss = set(S)
        for v in self.vocab:
            if len(v) != len(w):
                continue
            ok = True
            for i, (a, b) in enumerate(zip(v, w)):
                if i in Ss:
                    if a == b or (a in self.vow) != (b in self.vow):
                        ok = False
                        break
                elif a != b:
                    ok = False
                    break
            if ok:
                out.append(v)
        return tuple(out)

    def eligible(self, Lmax):
        return self.starts[self.starts + Lmax <= len(self.text)]


def stage1(book, o, K, direct=False):
    """o book offset of the excerpt start; K sorted payload mask clocks. Returns ('space'|'noword', None) or
    ('ok', [(token_start, token, S, R), ...])."""
    t = book.text
    groups = {}
    for k in K:
        p = o + k
        if t[p] == " ":
            return "space", None
        groups.setdefault(int(book.ts[p]), []).append(p)
    out = []
    for s0, ps in sorted(groups.items()):
        w = t[s0:int(book.te[s0])]
        S = tuple(p - s0 for p in ps)
        R = book.replacements_direct(w, S) if direct else book.replacements(w, S)
        if not R:
            return "noword", None
        out.append((s0, w, S, R))
    return "ok", out


# ------------------------------------------------------------------ eye / deck quantities
def ranks(B, wires, start):
    fp = W.first_prev(B, start)
    return [np.array(W.sd_trace(B, w[start:], fp), np.int64) for w in wires]


def fork_mask(ys, side, start):
    p, q, cut = SIDES[side]
    return tuple(c - start for c in range(start, cut + 1) if ys[p][c - start] != ys[q][c - start])


def opening_ok(ys, start):
    """Openings must be all-equal (E1/W1/E2 to c24, E4/W4/E5 to c20) for the copy model."""
    for a, parts, n in ((E1, (W1, E2), 24), (E4, (W4, E5), 20)):
        for c in range(start, n + 1):
            if any(ys[a][c - start] != ys[q][c - start] for q in parts):
                return False
    return True


def zs_for(ys, Finv, panels):
    out = {}
    for p in panels:
        y = ys[p]
        out[p] = Finv[np.arange(len(y)), y]
    return out


def row_codes(cls_seq):
    """cls_seq: classes (0 C, 1 V, 2 S) of the excerpt. h_t = base-4 code of the 12 preceding classes, 3 = sentinel."""
    pad = [3] * D + list(cls_seq)
    h = []
    for t in range(len(cls_seq)):
        v = 0
        for c in pad[t:t + D]:
            v = v * 4 + c
        h.append(v)
    return h


# ------------------------------------------------------------------ one excerpt prepared for stage 2/3
class Excerpt:
    """Deck/map-independent structure of one base offset that passed stage 1."""

    def __init__(self, book, side, start, o, tok):
        self.o = o
        p, q, cut = SIDES[side]
        self.L = cut - start + 1
        seg = book.text[o:o + self.L]
        self.x = [book.alpha.index(c) for c in seg]
        self.h = row_codes([int(c) for c in book.cls[o:o + self.L]])
        self.tok = tok  # list of (s0, w, S, R)
        # per token: mask clocks and candidate letter tuples
        self.tclk = []
        self.tcand = []
        for s0, w, S, R in tok:
            clk = [s0 + i - o for i in S]
            self.tclk.append(clk)
            self.tcand.append([tuple(book.alpha.index(v[i]) for i in S) for v in R])
        self.mclk = [k for c in self.tclk for k in c]
        # same-row groups among base clocks
        rows = {}
        for t, hh in enumerate(self.h):
            rows.setdefault(hh, []).append(t)
        self.rowmates = {t: [u for u in rows[self.h[t]] if u != t] for t in range(self.L)}
        self.base_pairs = [(t, u, self.x[t] == self.x[u]) for hh, ts in rows.items() if len(ts) > 1
                           for i, t in enumerate(ts) for u in ts[i + 1:]]
        # mask-clock pairs with equal rows (partner entries that must be checked jointly)
        mc = self.mclk
        self.mpairs = [(a, b) for i, a in enumerate(mc) for b in mc[i + 1:] if self.h[a] == self.h[b]]

    def nvariants(self):
        n = 1
        for c in self.tcand:
            n *= len(c)
        return n


def base_consistent(ex, z):
    for t, u, same in ex.base_pairs:
        if (z[t] == z[u]) != same:
            return False
    return True


def filter_cands(ex, zE, zP, extra=None):
    """Candidates per token consistent with the base entries (and with extra entries dict (h,x)->z, (h,z)->x).
    Returns list of lists of candidate tuples."""
    out = []
    for clk, cands in zip(ex.tclk, ex.tcand):
        keep = []
        for cand in cands:
            ok = True
            for k, v in zip(clk, cand):
                zk = zP[k]
                for u in ex.rowmates[k] + [k]:
                    if u == k:
                        continue
                    if (zk == zE[u]) != (v == ex.x[u]):
                        ok = False
                        break
                if not ok:
                    break
                if extra is not None:
                    hz = extra[0].get((ex.h[k], v))
                    if hz is not None and hz != zk:
                        ok = False
                        break
                    hx = extra[1].get((ex.h[k], zk))
                    if hx is not None and hx != v:
                        ok = False
                        break
            if ok:
                # internal pairs inside this token with equal rows
                for i in range(len(clk)):
                    for j in range(i + 1, len(clk)):
                        if ex.h[clk[i]] == ex.h[clk[j]] and (zP[clk[i]] == zP[clk[j]]) != (cand[i] == cand[j]):
                            ok = False
                if ok:
                    keep.append(cand)
        out.append(keep)
    return out


def tokens_of(ex, fc, zP):
    """Token list for counting: (rows, z values, candidate tuples) per touched token."""
    return [([ex.h[k] for k in clk], [int(zP[k]) for k in clk], c) for clk, c in zip(ex.tclk, fc)]


def count_tokens(tokens, cap=CAP):
    """Number of consistent combinations of token candidates. Inside-token equal-row pairs are assumed already
    checked (filter_cands); cross-token pairs with equal rows are enforced here. Returns (count, capped, first)."""
    if any(len(c) == 0 for _, _, c in tokens):
        return 0, False, None
    cross = []
    for i, (ri, zi, _) in enumerate(tokens):
        for j in range(i + 1, len(tokens)):
            rj, zj, _ = tokens[j]
            for a, (ha, za) in enumerate(zip(ri, zi)):
                for b, (hb, zb) in enumerate(zip(rj, zj)):
                    if ha == hb:
                        cross.append((i, a, j, b, za == zb))
    if not cross:
        n = 1
        for _, _, c in tokens:
            n *= len(c)
        return n, False, tuple(c[0] for _, _, c in tokens)
    by_last = {}
    for i, a, j, b, eqz in cross:
        by_last.setdefault(j, []).append((i, a, b, eqz))
    n = 0
    first = None
    combo = [None] * len(tokens)

    def rec(k):
        nonlocal n, first
        if n >= cap:
            return
        if k == len(tokens):
            n += 1
            if first is None:
                first = tuple(combo)
            return
        for cand in tokens[k][2]:
            ok = True
            for i, a, b, eqz in by_last.get(k, ()):
                if (combo[i][a] == cand[b]) != eqz:
                    ok = False
                    break
            if ok:
                combo[k] = cand
                rec(k + 1)
    rec(0)
    return n, n >= cap, first


def base_entries(ex, z):
    return {(ex.h[t], ex.x[t], int(z[t])) for t in range(ex.L)}


def partner_entries(ex, combo, zP):
    out = []
    for clk, cand in zip(ex.tclk, combo):
        for k, v in zip(clk, cand):
            out.append((ex.h[k], v, int(zP[k])))
    return out


def consistent_set(entries):
    """Primary: dictionaries. entries iterable of (h, x, z)."""
    hx, hz = {}, {}
    for h, x, z in entries:
        if hx.setdefault((h, x), z) != z or hz.setdefault((h, z), x) != x:
            return False
    return True


def consistent_sorted(entries):
    """Independent: sort tuples and compare neighbours in both orientations."""
    e = sorted(set(entries))
    for a, b in zip(e, e[1:]):
        if a[0] == b[0] and a[1] == b[1]:
            return False
    e2 = sorted(set((h, z, x) for h, x, z in entries))
    for a, b in zip(e2, e2[1:]):
        if a[0] == b[0] and a[1] == b[1]:
            return False
    return True


# ------------------------------------------------------------------ joins
def bitset_join(left, right):
    """left, right: lists of entry sets. Returns list of (i, j) compatible pairs, bitsets over right."""
    BX, BZ, BXZ = {}, {}, {}
    for j, ent in enumerate(right):
        bit = 1 << j
        for h, x, z in ent:
            BX[(h, x)] = BX.get((h, x), 0) | bit
            BZ[(h, z)] = BZ.get((h, z), 0) | bit
            BXZ[(h, x, z)] = BXZ.get((h, x, z), 0) | bit
    full = (1 << len(right)) - 1
    out = []
    for i, ent in enumerate(left):
        conf = 0
        for h, x, z in ent:
            conf |= (BX.get((h, x), 0) | BZ.get((h, z), 0)) & ~BXZ.get((h, x, z), 0)
        ok = full & ~conf
        while ok:
            low = ok & -ok
            out.append((i, low.bit_length() - 1))
            ok ^= low
    return out


def direct_pair_ok(a, b):
    return consistent_set(list(a) + list(b))


# ------------------------------------------------------------------ forced decode (only used if joins exist)
def cls_of(code, A, vowset):
    return 2 if code == A - 1 else (1 if code in vowset else 0)


def decode_forced(hz_map, z, prefix, A, vowset, alpha):
    """Continue a panel from its known prefix; returns the decoded continuation string (possibly empty)."""
    letters = list(prefix)
    out = []
    t = len(letters)
    while t < len(z):
        cl = [3] * max(0, D - t) + [cls_of(c, A, vowset) for c in letters[max(0, t - D):t]]
        h = 0
        for c in cl:
            h = h * 4 + c
        x = hz_map.get((h, int(z[t])))
        if x is None:
            break
        letters.append(x)
        out.append(alpha[x])
        t += 1
    return "".join(out)




# ------------------------------------------------------------------ the pipeline for one (book, frame, deck)
def dicts_of(entries):
    hx, hz = {}, {}
    for h, x, z in entries:
        hx[(h, x)] = z
        hz[(h, z)] = x
    return hx, hz


class Engine:
    """Stages 1-3 for one book and frame start; masks per side; ranks ys of the deck; maps MP."""

    def __init__(self, book, start, sides=("E1", "E4", "E4x")):
        self.book, self.start, self.sides = book, start, sides
        self.s1cache = {}
        self.excache = {}

    def stage1_side(self, side, offs, K):
        ok, reasons = [], {"space": 0, "noword": 0}
        for o in offs:
            key = (side, int(o), K)
            r = self.s1cache.get(key)
            if r is None:
                r = stage1(self.book, int(o), K)
                self.s1cache[key] = r
            if r[0] == "ok":
                ex = self.excache.get(key)
                if ex is None:
                    ex = Excerpt(self.book, side, self.start, int(o), r[1])
                    self.excache[key] = ex
                ok.append(ex)
            else:
                reasons[r[0]] += 1
        return ok, reasons

    def run(self, masks, ys, MP, offs, check=True, keep=False, check_maps=None, keep_cap=100, vcap=None,
            log=None):
        """masks: side -> K; offs: side -> offsets. Returns dict of counts per map (and survivors if keep)."""
        s1 = {}
        res = {"stage1": {}, "maps": {}}
        for side in self.sides:
            exs, reasons = self.stage1_side(side, offs[side], masks[side])
            s1[side] = exs
            res["stage1"][side] = {"n_offsets": len(offs[side]), "ok": len(exs), **reasons,
                                   "variants": sum(ex.nvariants() for ex in exs)}
        nchk = {"sorted_base": 0, "enum_variants": 0, "join_orient": 0, "join_verify": 0}
        check_all = check
        for mname, (F, Fi) in MP.items():
            check = check_all and (check_maps is None or mname in check_maps)
            z = zs_for(ys, Fi, (E1, W1, E4, E5))
            mres = {}
            surv = {}
            for side in self.sides:
                p, q, cut = SIDES[side]
                Lc = cut - self.start + 1
                zE, zP = z[p][:Lc], z[q][:Lc]
                # partner z equals base z at equal-rank clocks (same clock, same mask)
                out = []
                nvar = 0
                capped = 0
                for ex in s1[side]:
                    bok = base_consistent(ex, zE)
                    if check:
                        assert bok == consistent_sorted(base_entries(ex, zE))
                        nchk["sorted_base"] += 1
                    if not bok:
                        continue
                    fc = filter_cands(ex, zE, zP)
                    n, cp, first = count_tokens(tokens_of(ex, fc, zP))
                    if check and ex.nvariants() <= 64:
                        m = 0
                        be = list(base_entries(ex, zE))
                        for combo in product(*ex.tcand):
                            if consistent_sorted(be + partner_entries(ex, combo, zP)):
                                m += 1
                        assert m == n, (side, ex.o, m, n)
                        nchk["enum_variants"] += 1
                    if n > 0:
                        out.append((ex, zE, zP, fc, n))
                        nvar += n
                        capped += cp
                surv[side] = out
                mres[side] = {"offsets": len(out), "variants": nvar, "capped": capped}
            for js in [s for s in ("E4", "E4x") if s in self.sides]:
                left = [base_entries(e[0], e[1]) for e in surv["E1"]]
                right = [base_entries(e[0], e[1]) for e in surv[js]]
                pairs = bitset_join(left, right)
                ld = [dicts_of(e) for e in left]
                rd = [dicts_of(e) for e in right]
                if check:
                    rev = bitset_join(right, left)
                    assert sorted(pairs) == sorted((i, j) for j, i in rev)
                    nchk["join_orient"] += 1
                npairs_var = 0
                jvar = 0
                jcap = 0
                kept = []
                npairs = len(pairs)
                sampled = vcap is not None and npairs > vcap
                if sampled:  # evenly spaced sample of the base-compatible pairs for the variant-level check
                    pairs = [pairs[(k * (npairs - 1)) // (vcap - 1)] for k in range(vcap)]
                for i, j in pairs:
                    ex1, zE1, zP1, fc1, _ = surv["E1"][i]
                    ex4, zE4, zP4, fc4, _ = surv[js][j]
                    f1 = filter_cands(ex1, zE1, zP1, extra=rd[j])
                    f4 = filter_cands(ex4, zE4, zP4, extra=ld[i])
                    t1, t4 = tokens_of(ex1, f1, zP1), tokens_of(ex4, f4, zP4)
                    n, cp, first = count_tokens(t1 + t4)
                    if check and first is not None:
                        c1, c4 = first[:len(t1)], first[len(t1):]
                        assert consistent_sorted(list(left[i]) + list(right[j]) + partner_entries(ex1, c1, zP1)
                                                 + partner_entries(ex4, c4, zP4))
                        nchk["join_verify"] += 1
                    if n > 0:
                        npairs_var += 1
                        jvar += n
                        jcap += cp
                        if keep and len(kept) < keep_cap:
                            kept.append((ex1.o, ex4.o, first[:len(t1)], first[len(t1):], n, cp))
                mres["join_" + js] = {"base_pairs": npairs, "pairs": npairs_var, "variant_pairs": jvar,
                                      "capped": jcap, "variant_checked_pairs": len(pairs), "sampled": sampled}
                if log:
                    log(mname, js, mres[side if False else "E1"]["offsets"], mres[js]["offsets"], npairs, npairs_var)
                if keep:
                    mres["kept_" + js] = kept
            res["maps"][mname] = mres
        res["checks"] = nchk
        return res
