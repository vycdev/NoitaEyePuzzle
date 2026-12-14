"""W768 fork length on planted text (batch 47 header edit model, W758F's make_edit/xq semantics).
Clock-only key: y_t = a*x_t + k[t] (mod m), random unit a, uniform k shared by both passages; readers on D."""
import json
import random
import statistics
import time
from math import gcd

import w768lib as L

W = L.W
BURN, WIN = 20, 40
t0 = time.time()
dks = L.decks()
B = dks['D']
rng = random.Random(768005)
READERS = [('slot', 'D', 'c1'), ('SD', 'D', 'c1'), ('M', 'D', 'F3U0'), ('M', 'D', 'F3U1')]


def make_edit(text, k):
    n = len(text)
    st0 = rng.randrange(n - BURN - WIN - 1)
    a = text[st0:st0 + BURN + WIN]
    e = BURN
    while True:
        r = rng.randrange(n - k)
        rep = text[r:r + k]
        if rep[0] != a[e] and rep[-1] != a[e + k - 1]:
            break
    return a, a[:e] + rep + a[e + k:]


def xq(mask, Q):
    for r in range(1, WIN - Q + 1):
        if not (mask >> r) & ((1 << Q) - 1):
            return r
    return None


def enc(cell, ys):
    kind, _, fr = cell
    head = [50]
    if kind == 'slot':
        return head + [B[y] for y in ys]
    if kind == 'SD':
        return L.own_enc_sd(B, ys, 1, head)
    return W.enc_machine(B, ys, fr, head)


out = {}
roundtrip = 0
for cell in READERS:
    m = L.modulus(cell[0])
    for lang, A in (('EN', 27), ('FI', 30)):
        text = L.book(lang)
        for k in (1, 2, 3, 4):
            xs4, xs3, xs13, dbl = [], [], [], 0
            xs4_nd = []
            for tr in range(2000):
                a_txt, b_txt = make_edit(text, k)
                u = rng.choice([v for v in range(1, m) if gcd(v, m) == 1])
                key = [rng.randrange(m) for _ in range(BURN + WIN)]
                ya = [(u * x + key[t]) % m for t, x in enumerate(a_txt)]
                yb = [(u * x + key[t]) % m for t, x in enumerate(b_txt)]
                ga, gb = enc(cell, ya), enc(cell, yb)
                if tr < 20:  # round trip through the reader
                    for g, y in ((ga, ya), (gb, yb)):
                        r, f = L.ranks(cell, [g], {'D': B})
                        assert r[0] == y and f[0] is None
                        roundtrip += 1
                assert ga[:1 + BURN] == gb[:1 + BURN]
                mask = 0
                for i in range(WIN):
                    if ga[1 + BURN + i] != gb[1 + BURN + i]:
                        mask |= 1 << i
                d = any(x == y for g in (ga, gb) for x, y in zip(g[1:], g[2:]))
                dbl += d
                x4 = xq(mask, 4)
                xs4.append(x4)
                xs3.append(xq(mask, 3))
                xs13.append(xq(mask, 13))
                if not d:
                    xs4_nd.append(x4)

            def summ(v):
                fin = [x for x in v if x is not None]
                inf = len(v) - len(fin)
                srt = sorted(fin) + [10 ** 9] * inf
                med = srt[len(srt) // 2] if len(srt) % 2 else (srt[len(srt) // 2 - 1] + srt[len(srt) // 2]) / 2
                return {'median': med if med < 10 ** 9 else 'censored', 'le4': sum(1 for x in fin if x <= 4) / len(v),
                        'eq_k': sum(1 for x in fin if x == k) / len(v), 'censored': inf / len(v)}
            out['/'.join(cell) + ':%s:k%d' % (lang, k)] = {
                'X4': summ(xs4), 'X3': summ(xs3), 'X13': summ(xs13), 'doubles': dbl / 2000,
                'X4_no_double': summ(xs4_nd), 'n_no_double': len(xs4_nd)}
        print(cell, lang, round(time.time() - t0, 1), flush=True)
out['_roundtrips'] = roundtrip
out['_seconds'] = time.time() - t0
json.dump(out, open(L.OUT / 'fork.json', 'w'), indent=1)
for key, v in out.items():
    if key.startswith('_'):
        continue
    print(key, 'X4 med', v['X4']['median'], 'le4 %.3f' % v['X4']['le4'], '=k %.3f' % v['X4']['eq_k'],
          'cens %.3f' % v['X4']['censored'], 'dbl %.3f' % v['doubles'])
