"""Tiny cases where each tail alone is possible but both together are not; engines must report empty."""
import itertools as it, json, random
import both
from both import Cell, Reference, job, native
from automata import equivalent
from decision import brute
import sys
G = int(sys.argv[1]); L = int(sys.argv[2])
rng = random.Random(7481 + G)
def wire(n, base=None):
    w = [0]
    while len(w) < n:
        k = len(w)
        if base is not None and k < len(base) and (k < 4 or k in (5, 6, 8)):
            g = base[k]
        else:
            g = rng.choice([x for x in range(G) if x != w[-1]])
        if g == w[-1]:
            return None
        w.append(g)
    return bytes(w)
found = []; jm = []; ja = []; tried = 0; feas = []; fm = []; fa = []; dm = []; da = []
perms = list(it.permutations(range(G - 1)))
for p, q in [tuple(rng.sample(perms, 2)) for _ in range(12)] if G > 4 else it.product(perms, repeat=2):
    for m in (1, 2, 3):
        c = Cell('tiny', 'g', 1, m, bytes(range(G)), (bytes(p), bytes(q)))
        ref = Reference(c, True)
        got = 0
        for _ in range(150):
            e = wire(L); wv = wire(L + 1, e) if e else None
            if not e or not wv: continue
            ws = [e, wv]
            for n in range(2, G):
                tried += 1
                if brute(ref, ws, n, (5, 6, 8))[0]:
                    if len(feas) < 400 and rng.random() < .2:
                        kw = dict(split=4, gap=1, length=2, end=9)
                        a = both.pack_both(c, ws, **kw); b = both.alternate_both(c, ws, toy=True, **kw)
                        assert equivalent(a, b)
                        feas.append(1); fm.append(job(a, n, 1, 1)); fa.append(job(b, n, 1, 1)); fm.append(job(a, n, n, 8)); fa.append(job(b, n, n, 8))
                    continue
                if not (brute(ref, [e, wv[:9]], n, (5, 6, 8))[0] and brute(ref, [e[:9], wv], n, (5, 6, 8))[0]): continue
                kw = dict(split=4, gap=1, length=2, end=9)
                a = both.pack_both(c, ws, **kw); b = both.alternate_both(c, ws, toy=True, **kw)
                assert equivalent(a, b)
                found.append((c.name, p, q, m, n)); jm.append(job(a, n, 1, 1)); ja.append(job(b, n, 1, 1)); dm.append(job(a, n, n, 8)); da.append(job(b, n, n, 8)); got += 1
                break
            if got >= 2: break
rm = native(jm, False) if jm else []; ra = native(ja, True) if ja else []
rdm = native(dm, False) if dm else []; rda = native(da, True) if da else []
rfm = native(fm, False); rfa = native(fa, True)
out = dict(trials=tried, incompatible=len(found), main_empty=sum(v[0] == 0 for v in rm), audit_empty=sum(v[0] == 0 for v in ra),
           main_empty_full_depth=sum(v[0] == 0 for v in rdm), audit_empty_full_depth=sum(v[0] == 0 for v in rda),
           feasible_checked=len(feas), false_empty_main=sum(v[0] == 0 for v in rfm), false_empty_audit=sum(v[0] == 0 for v in rfa))
assert out['false_empty_main'] == 0 and out['false_empty_audit'] == 0
print(json.dumps(out))
open(both.GEN / f'both_incompat_{G}.json', 'w').write(json.dumps(out) + '\n')
