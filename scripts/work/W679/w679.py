"""W679: which ways of feeding the dealt first card into a deck cipher survive the identical openings.

Standard library only. Usage: python -I w679.py <messages.json> <outdir>
"""
import json, sys, math, os
from collections import Counter

P31 = 2**31 - 1
S0 = 234899046
NAMES = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5']
LAB = ['E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5']


def pm(s):
    return 16807 * s % P31


def shuffle(seed, deck=None, rule='round', record=False):
    """Posted loop: descending i, step state, j = round(i*s/p); returns deck, final state (and snapshots)."""
    deck = list(range(83)) if deck is None else list(deck)
    s = seed
    snaps = {}
    for i in range(82, 0, -1):
        s = pm(s)
        j = (i * s + P31 // 2) // P31 if rule == 'round' else ((i + 1) * s) // P31
        deck[i], deck[j] = deck[j], deck[i]
        if record:
            snaps[i] = (list(deck), s)
    return (deck, s, snaps) if record else (deck, s)


def inv(p):
    q = [0] * len(p)
    for i, v in enumerate(p):
        q[v] = i
    return q


def stream(s, n, rng=82):
    out = []
    for _ in range(n):
        s = pm(s)
        out.append((rng * s + P31 // 2) // P31)
    return out, s


# ---------- key material ----------
D, SD, SNAP = shuffle(S0, record=True)
assert D[74:] == [50, 80, 36, 76, 63, 34, 27, 77, 33], D[74:]
assert SD == 278659395, SD
Pd = inv(D)
I = list(range(83))
N, SN = shuffle(SD)          # next full shuffle of identity continuing the stream
Ninv = inv(N)
T, _ = shuffle(S0, rule='trunc')
BASES = {'D': D, 'P': Pd, 'I': I, 'N': N, 'Ninv': Ninv, 'T': T}
STREAM, _ = stream(SD, 20000)   # J(82) draws after the shuffle, for U12
# XGAK rows: 83 further shuffles of the identity continuing after N (row r = r-th shuffle), as gathers
ROWS = []
_s = SN
for _r in range(83):
    _row, _s = shuffle(_s)
    ROWS.append(_row)


# ---------- updates (array S: position -> card), r = read position ----------
def upd(u, S, r, ctx):
    n = len(S)
    if u == 'U0':
        return S
    if u == 'U1':
        S = S[:]; S[0], S[r] = S[r], S[0]; return S
    if u == 'U2':
        return [S[r]] + S[:r] + S[r + 1:]
    if u == 'U3':
        return S[:r] + S[r + 1:] + [S[r]]
    if u == 'U4':
        return S[r:] + S[:r]
    if u == 'U5':
        return S[r + 1:] + S[:r + 1]
    if u == 'U6':
        S = S[:]; k = (r + 1) % n; S[r], S[k] = S[k], S[r]; return S
    if u == 'U7':
        S = S[:]; S[r], S[n - 1] = S[n - 1], S[r]; return S
    if u == 'U8':
        return S[-1:] + S[:-1]
    if u == 'U9':
        return [S[D[i]] for i in range(n)] if n == 83 else None
    if u == 'U10':
        S = S[:]; S[0], S[r] = S[r], S[0]
        return [S[D[i]] for i in range(n)] if n == 83 else None
    if u == 'U11':
        S = S[:]; S[0], S[r] = S[r], S[0]
        return [S[N[i]] for i in range(n)] if n == 83 else None
    if u == 'U12':
        j = ctx['stream'][ctx['cur']] % n; ctx['cur'] += 1
        S = S[:]; S[r], S[j] = S[j], S[r]; return S
    if u == 'U13':
        return [S[N[i]] for i in range(n)] if n == 83 else None
    if u == 'U14':   # position XGAK: gather by the read position's row
        return [S[ROWS[r][i]] for i in range(n)] if n == 83 else None
    if u == 'U15':   # swap 0,r then gather by row r
        S = S[:]; S[0], S[r] = S[r], S[0]
        return [S[ROWS[r][i]] for i in range(n)] if n == 83 else None
    if u == 'U16':   # key-material swap partner: swap r with D[r]
        S = S[:]; k = D[r] % n; S[r], S[k] = S[k], S[r]; return S
    if u == 'U17':   # ring advance then site swap r <-> D[r] (near-class ring with D-defined swaps)
        S = S[-1:] + S[:-1]; k = D[r] % n; S[r], S[k] = S[k], S[r]; return S
    raise ValueError(u)


UPDATES = ['U%d' % k for k in range(18)]


def dec_step(read, S, c):
    """returns (token, read position) or (None, None) if c is impossible."""
    if read == 'Rpos':
        if c >= len(S):
            return None, None
        return S[c], c
    else:
        try:
            r = S.index(c)
        except ValueError:
            return None, None
        return r, r


def enc_step(read, S, x):
    """independent forward encoder: returns (cipher, read position)."""
    if read == 'Rpos':
        r = S.index(x)
        return r, r
    else:
        return S[x], x


def run_dec(read, u, S, ctx, cipher):
    toks = []
    for c in cipher:
        x, r = dec_step(read, S, c)
        if x is None:
            toks.append(None)
            return toks, S, False
        toks.append(x)
        S = upd(u, S, r, ctx)
        if S is None:
            return toks, S, False
    return toks, S, True


def run_enc(read, u, S, ctx, toks):
    out = []
    for x in toks:
        c, r = enc_step(read, S, x)
        out.append(c)
        S = upd(u, S, r, ctx)
    return out


# ---------- entry rules ----------
def entry(E, base, m, c0, read, u, stream_cur_global=None):
    """Return (state S before c1, ctx, prefix tokens) for message index m. ctx carries the stream cursor."""
    ctx = {'stream': STREAM, 'cur': 0}
    S = list(base) if base is not None else None
    pre = []
    if E == 'E0':
        pass
    elif E == 'E1':
        x, r = dec_step(read, S, c0)
        pre = [x]
        S = upd(u, S, r, ctx)
    elif E == 'E2':
        k = S.index(c0); S[0], S[k] = S[k], S[0]
    elif E == 'E3':
        k = S.index(c0); S = [S[k]] + S[:k] + S[k + 1:]
    elif E == 'E4':
        k = S.index(c0); S = S[:k] + S[k + 1:] + [S[k]]
    elif E == 'E5':
        k = S.index(c0); S = S[k:] + S[:k]
    elif E == 'E6':
        k = S.index(c0); S[82], S[k] = S[k], S[82]
    elif E == 'E7':
        S = [v for v in S if v != c0]
    elif E == 'E8':
        S = S[m:] + S[:m]
    else:
        raise ValueError(E)
    return S, ctx, pre


def seeded_states(rule, m, c0):
    if rule == 'S+m':
        sd = (S0 + m) % P31
    elif rule == 'S+m+1':
        sd = (S0 + m + 1) % P31
    elif rule == 'S+c0':
        sd = (S0 + c0) % P31
    elif rule == 'S-c0':
        sd = (S0 - c0) % P31
    elif rule == 'Sxc0':
        sd = S0 ^ c0
    elif rule == 'Sstep':
        sd = S0
        for _ in range(m + 1):
            sd = pm(sd)
    deck, s = shuffle(sd)
    return deck, s


def main():
    msgs = json.load(open(sys.argv[1]))['messages']
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    M = [msgs[n]['values'] for n in NAMES]
    C0 = [m[0] for m in M]
    assert C0 == D[74:]
    BODY = [m[1:] for m in M]

    def lcp(a, b):
        k = 0
        while k < min(len(a), len(b)) and a[k] == b[k]:
            k += 1
        return k
    L = [[lcp(BODY[i], BODY[j]) for j in range(9)] for i in range(9)]
    pairs = [(i, j) for i in range(9) for j in range(i + 1, 9)]
    shared_cells = sum(L[i][j] for i, j in pairs)

    settings = []   # (name, read, u, per-message (S, ctx, pre))
    for read in ['Rpos', 'Rcard']:
        for u in UPDATES:
            for bname, base in BASES.items():
                for E in ['E0', 'E1', 'E2', 'E3', 'E4', 'E5', 'E6', 'E7', 'E8']:
                    if E == 'E7' and u in ('U9', 'U10', 'U11', 'U13', 'U14', 'U15'):
                        continue
                    st = [entry(E, base, m, C0[m], read, u) for m in range(9)]
                    settings.append(dict(entry=E, base=bname, read=read, upd=u, st=st))
            # E9: per-message fresh shuffles
            for rule in ['S+m', 'S+m+1', 'S+c0', 'S-c0', 'Sxc0', 'Sstep']:
                for orient in ['deck', 'inverse']:
                    st = []
                    for m in range(9):
                        deck, s = seeded_states(rule, m, C0[m])
                        deck = deck if orient == 'deck' else inv(deck)
                        ctx = {'stream': stream(s, 3000)[0], 'cur': 0}
                        st.append((deck, ctx, []))
                    settings.append(dict(entry='E9:' + rule, base=orient, read=read, upd=u, st=st))
            # E10: deck as it stood when message m's card was dealt (after swap at i=74+m), stream from there
            for orient in ['deck', 'inverse']:
                st = []
                for m in range(9):
                    deck, s = SNAP[74 + m]
                    deck = deck if orient == 'deck' else inv(deck)
                    ctx = {'stream': stream(s, 3000)[0], 'cur': 0}
                    st.append((deck, ctx, []))
                settings.append(dict(entry='E10', base=orient, read=read, upd=u, st=st))
        # E11: stream continuing across messages (only meaningful for U12)
        for bname, base in BASES.items():
            st = 'continuing'
            settings.append(dict(entry='E11', base=bname, read=read, upd='U12', st=st))

    rows = []
    survivors = []
    for s in settings:
        read, u = s['read'], s['upd']
        toks_all = []
        if s['st'] == 'continuing':
            base = BASES[s['base']]
            cur = 0
            for m in range(9):
                ctx = {'stream': STREAM, 'cur': cur}
                toks, S, ok = run_dec(read, u, list(base), ctx, BODY[m])
                cur = ctx['cur'] if ok else cur + len(BODY[m])
                toks_all.append((toks, ok, [] , None))
            init = None
        else:
            for m in range(9):
                S, ctx, pre = s['st'][m]
                ctx = dict(ctx)
                if S is None or (pre and pre[0] is None):
                    toks_all.append(([None], False, pre, None))
                    continue
                toks, Sf, ok = run_dec(read, u, list(S), ctx, BODY[m])
                toks_all.append((toks, ok, pre, None))
        # opening test
        bad = 0
        first_bad = None
        for i, j in pairs:
            for t in range(L[i][j]):
                a = toks_all[i][0][t] if t < len(toks_all[i][0]) else None
                b = toks_all[j][0][t] if t < len(toks_all[j][0]) else None
                if a is None or b is None or a != b:
                    bad += 1
                    if first_bad is None or t < first_bad[0]:
                        first_bad = (t + 1, LAB[i], LAB[j])
        valid = all(x[1] for x in toks_all)
        row = dict(entry=s['entry'], base=s['base'], read=read, upd=u,
                   opening_pass=(bad == 0), disagree_cells=bad, shared_cells=shared_cells,
                   first_disagree=first_bad, all_bodies_decodable=valid)
        rows.append(row)
        if bad == 0:
            survivors.append((s, toks_all, row))

    json.dump(dict(lcp=L, shared_cells=shared_cells, settings=len(rows), rows=rows), open(os.path.join(out, 'opening_test.json'), 'w'))
    print('settings', len(rows), 'survivors', len(survivors))
    by = Counter((r['entry'].split(':')[0], r['opening_pass']) for r in rows)
    for k in sorted(by):
        print(k, by[k])
    import pickle
    pickle.dump([(s['entry'], s['base'], s['read'], s['upd'], [t[0] for t in ta], [t[2] for t in ta]) for s, ta, r in survivors],
                open(os.path.join(out, 'survivors.pkl'), 'wb'))


if __name__ == '__main__':
    main()
