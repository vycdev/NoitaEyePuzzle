"""W679 stage 2: decode survivors, screen, re-encrypt, extension test with null. python -I stage2.py messages.json out"""
import json, sys, os, random, math, pickle
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w679 as W

msgs = json.load(open(sys.argv[1]))['messages']; out = sys.argv[2]
M = [msgs[n]['values'] for n in W.NAMES]; C0 = [m[0] for m in M]; BODY = [m[1:] for m in M]
def lcp(a, b):
    k = 0
    while k < min(len(a), len(b)) and a[k] == b[k]: k += 1
    return k
L = [[lcp(BODY[i], BODY[j]) for j in range(9)] for i in range(9)]
PAIRS = [(i, j) for i in range(9) for j in range(i + 1, 9)]
GROUP_PAIRS = [(i, j) for i, j in PAIRS if L[i][j] >= 5]   # within-subgroup pairs

def states_for(E, base, read, u):
    return [W.entry(E, base, m, C0[m], read, u) for m in range(9)]

def decode_all(st, read, u):
    res = []
    for m in range(9):
        S, ctx, pre = st[m]
        if S is None or (pre and pre[0] is None):
            res.append(([], False)); continue
        toks, Sf, ok = W.run_dec(read, u, list(S), dict(ctx), BODY[m])
        res.append((toks, ok))
    return res

def opening_ok(res):
    for i, j in PAIRS:
        a, b = res[i][0], res[j][0]
        for t in range(L[i][j]):
            if t >= len(a) or t >= len(b) or a[t] is None or b[t] is None or a[t] != b[t]: return False
    return True

def extension(res):
    best = 0; detail = {}
    for i, j in GROUP_PAIRS + [(i, j) for i, j in PAIRS if L[i][j] < 5]:
        a, b = res[i][0], res[j][0]; t = L[i][j]; e = 0
        while t < len(a) and t < len(b) and a[t] is not None and a[t] == b[t]: e += 1; t += 1
        detail[W.LAB[i] + W.LAB[j]] = e; best = max(best, e)
    return best, detail

def ioc(seq):
    n = len(seq); c = Counter(seq)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1)) if n > 1 else 0

# ---- collect survivors (D-family bases and seeded entries as in stage 1) ----
rows = json.load(open(os.path.join(out, 'opening_test.json')))['rows']
surv = [r for r in rows if r['opening_pass']]
results = []; streams = {}
for r in surv:
    E, b, read, u = r['entry'], r['base'], r['read'], r['upd']
    base = W.BASES[b]
    st = states_for(E, base, read, u)
    res = decode_all(st, read, u)
    assert opening_ok(res)
    full = all(ok for _, ok in res)
    ext, det = extension(res)
    # exact re-encryption with the independent forward encoder, including c0 for E1
    reenc = None
    if full:
        reenc = True
        for m in range(9):
            S, ctx, pre = st[m]
            if E == 'E1':
                S0 = list(base); ctx0 = {'stream': W.STREAM, 'cur': 0}
                ctoks = pre + res[m][0]
                c = W.run_enc(read, u, S0, ctx0, ctoks)
                if c != M[m]: reenc = False
            else:
                c = W.run_enc(read, u, list(S), dict(ctx), res[m][0])
                if c != BODY[m]: reenc = False
    key = tuple(tuple(t) for t, _ in res)
    streams.setdefault(key, []).append('%s/%s/%s/%s' % (E, b, read, u))
    distinct = [len(set(t)) for t, _ in res]; iocs = [round(ioc(t), 4) for t, _ in res]
    results.append(dict(setting='%s/%s/%s/%s' % (E, b, read, u), full=full, reencrypt=reenc, ext=ext, ext_detail=det,
                        min_distinct=min(distinct) if full else None, max_ioc=max(iocs) if full else None,
                        distinct=distinct, ioc=iocs))
print('survivors', len(results), 'fully decodable', sum(r['full'] for r in results),
      'reencrypt ok', sum(1 for r in results if r['reencrypt']), 'distinct streams', len(streams))
fullr = [r for r in results if r['full']]
print('min distinct over all bodies', min(min(r['distinct']) for r in fullr), 'max IoC', max(max(r['ioc']) for r in fullr))
flag = [r for r in fullr if min(r['distinct']) <= 37 or max(r['ioc']) >= 0.045]
print('flagged', len(flag))
ext_hist = Counter(r['ext'] for r in results); print('extension histogram (max over pairs)', sorted(ext_hist.items()))
top = sorted(results, key=lambda r: -r['ext'])[:10]
for r in top: print(r['setting'], r['ext'], {k: v for k, v in r['ext_detail'].items() if v})

# ---- null for extension: decks keeping the dealt cards at 74..82 ----
rng = random.Random(679)
null_max = []
settings = sorted(set((r['read'], r['upd'], r['entry']) for r in rows if r['entry'] in ('E0','E1','E2','E3','E4','E5','E6','E7','E8')))
for k in range(100):
    head = W.D[:74][:]; rng.shuffle(head); Dr = head + W.D[74:]
    Pr = W.inv(Dr)
    for read, u, E in settings:
        for base in (Dr, Pr):
            if E == 'E7' and u in ('U9', 'U10', 'U11', 'U13', 'U14', 'U15'): continue
            st = states_for(E, base, read, u)
            res = decode_all(st, read, u)
            if not opening_ok(res): continue
            null_max.append(extension(res)[0])
nh = Counter(null_max)
print('null: opening survivors', len(null_max), 'extension histogram', sorted(nh.items()))
q99 = sorted(null_max)[int(0.99 * len(null_max))] if null_max else None
print('null 99th percentile of max extension', q99)
json.dump(dict(results=results, aliases={str(i): v for i, v in enumerate(streams.values())}, null_ext_hist=sorted(nh.items()),
               null_q99=q99, flagged=[r['setting'] for r in flag]), open(os.path.join(out, 'stage2.json'), 'w'))
pickle.dump(streams, open(os.path.join(out, 'streams.pkl'), 'wb'))
