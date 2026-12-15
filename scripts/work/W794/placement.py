"""Follow-up 1. Necessary conditions on rank masks. No letters, keys or fitted tables."""
import time
from functools import lru_cache
from collections import Counter
import numpy as np
from base import (rng, gen, packet, LANG, C, A, TMP, ranks, count, dump, X,
                  E, DK, L, SPEC, READ, model, nc_key, EDITS, texts, CELLS)
from controls import inspect
from decide import get

PAIRS = ((0,1,25,50),(6,8,21,43))
INF = 99


def masks(y):
    return np.stack([((y[:,p,l:r] != y[:,q,l:r]).astype(np.int64)
                      << np.arange(r-l)).sum(1) for p,q,l,r in PAIRS],axis=-1)


@lru_cache(None)
def rule(j,m):
    p,q,l,r = PAIRS[j]
    edit = [c-l+t for a,b,c,k in EDITS if (a,b)==(p,q) for t in range(k)]
    ends = [c-l+t for a,b,c,k in EDITS if (a,b)==(p,q) for t in {0,k-1}]
    return r-l,edit,ends


@lru_cache(None)
def dp(j,m,mask):
    """State is age since last different bit, saturated at m."""
    n,edit,ends = rule(j,m)
    costs = {m:0}
    for t in range(n):
        change = (mask>>t)&1
        new = {}
        for age,cost in costs.items():
            for letters in ([0] if t not in edit else [1] if t in ends else [0,1]):
                if age==m and letters!=change:
                    continue
                loss = cost+int(age<m and not change)
                for bit_diff in range(letters+1):
                    a = 0 if bit_diff else min(m,age+1)
                    new[a] = min(new.get(a,INF),loss)
        if not new:
            return INF,t+PAIRS[j][2]
        costs = new
    return min(costs.values()),-1


@lru_cache(None)
def histories(j,m):
    # Independent route using literal edit positions and all possible subsets.
    p,q,l,r = PAIRS[j]
    edit = sorted(set(range(l,r)) - {t for a,b,i,k in (
        (0,1,29,32),(0,1,37,49),(6,8,25,27),(6,8,29,31),(6,8,35,35),
        (6,8,38,40),(6,8,42,42)) if a==p for t in range(i,k+1)})
    endpoints = [25,28,33,36] if j==0 else [21,24,28,32,34,36,37,41]
    copied = sum(1<<(c-l) for c in range(l,r) if c not in edit)
    fixed = sum(1<<(c-l) for c in endpoints)
    vals = []
    for subset in range(1<<len(edit)):
        active = {c for i,c in enumerate(edit) if subset>>i&1}
        diff = sum(1<<(c-l) for c in active)
        hist = sum(1<<(c-l) for c in range(l,r) if any(c-m<=v<c for v in active))
        vals.append((hist,copied&~hist,(fixed|diff)&~hist))
    return vals


@lru_cache(None)
def exhaustive(j,m,mask):
    best,fail = INF,0
    for hist,no,yes in histories(j,m):
        bad = (no&mask)|(yes&~mask)
        if bad:
            fail = max(fail,(bad&-bad).bit_length()-1)
        else:
            best = min(best,(hist&~mask).bit_count())
    ans = (best,fail+PAIRS[j][2] if best==INF else -1)
    assert ans == dp(j,m,mask)
    return ans


def cost(a,m,verify=True):
    f = exhaustive if verify else dp
    return np.array([[f(j,m,int(z)) for j,z in enumerate(row)] if row[0]>=0 else
                     [(-1,-1)]*2 for row in a.reshape(-1,2)]).reshape(a.shape+(2,))


def observe(packs,decks):
    v = C['grid'](packs)
    out = []
    for spec in SPEC.values():
        y,ok = C['reader'](v,spec,decks)
        a = masks(y)
        a[~ok] = -1
        out.append(a)
    return np.stack(out,axis=1)


def generate(role,lang,n):
    g = rng(role,lang,'text')
    keys = rng(role,lang,'keys')
    stats = [0,0]
    packs,zero = [],[]
    while len(packs)<n:
        tx = packet(g,lang,stats)
        key = nc_key(A[lang],keys,.5)
        if key['slots'][tx[0][0]]==0:
            continue
        pack = model['encode'](tx,key,DK['D'])
        packs.append(pack)
        zero.append([[-1]+row for row in tx])
    b = {d:DK['D'] for d in DK}
    nc = observe(packs,b)
    y0 = C['grid'](zero)
    return nc, np.repeat(masks(y0)[:,None,:],6,1), inspect(packs,b,extra=0)[0], count(y0)


def descriptive():
    out = {}
    for family,n in [('N3',99),('N772',99),('labels',8),('decks',8)]:
        g = rng(family)
        batches = []
        if family in ('N3','N772'):
            maker = L.n3_packet if family=='N3' else X.n3_packet
            packs = [maker(g) for _ in range(n)]
            arr = observe(packs,DK)
        else:
            for i in range(n):
                pack = X.relabelled(g,E) if family=='labels' else E
                decks = DK if family=='labels' else {k:X.random_deck(g,b) for k,b in DK.items()}
                batches.append(observe([pack],decks))
            arr = np.concatenate(batches)
        out[family] = arr
    return out


def replay_own(lang,m):
    n = 500
    g = rng('own',lang,m,'text')
    bg = gen('own',lang,m,'bits')
    tg = gen('own',lang,m,'tables')
    rows = []
    for i in (0,250):
        x = texts(g,lang,250,[0,0])
        b = bg.integers(2,size=(250,A[lang]),dtype=np.int16)
        h = C['hist'](x,'Hb'+str(m),1,b,A[lang])
        y = ranks(tg,x,h)
        assert np.array_equal(count(y),get('own',lang+str(m))[i:i+250,:3])
        a = masks(y)
        z = cost(a,m)
        for j,(p,q,l,r) in enumerate(PAIRS):
            actual = ((h[:,p,l:r] != h[:,q,l:r]) & (y[:,p,l:r] == y[:,q,l:r])).sum(1)
            assert (z[:,j,0] <= actual).all() and (z[:,j,1]<0).all()
        wrong = a.copy()
        wrong[:,0] |= 1<<(37+m-25)
        assert (cost(wrong,m)[:,0,1]==37+m).all()
        rows.append(a)
    return np.concatenate(rows)


def describe(a,m):
    result = cost(a,m)
    z = result[...,0].sum(-1)
    return dict(valid=(z>=0).sum(0), impossible=(z>=INF).sum(0),
                charged=((z>0)&(z<INF)).sum(0), by_pair=(result[...,0]>=INF).sum(0),
                first=[dict(Counter(str(v) for v in row if v>=0))
                       for row in result[...,1].reshape(len(a),-1).T])


if __name__ == '__main__':
    t = time.perf_counter()
    alt = np.load(TMP/'other.npz')
    arr = descriptive()
    for lang in LANG:
        a,b,u,v = generate('NC50',lang,500)
        assert np.array_equal(u,alt['NC50'+lang])
        assert np.array_equal(v,alt['zero'+lang][:,0])
        arr['NC50'+lang],arr['zero'+lang] = a,b
    data = {}
    for lang,m in CELLS:
        own = replay_own(lang,m)
        key = lang+str(m)
        data[key] = {name:describe(a,m) for name,a in arr.items()
                     if name.endswith(lang) or name in ('N3','N772','labels','decks')}
        data[key]['own'] = describe(own,m)
        print(key,data[key]['NC50'+lang]['impossible'],data[key]['NC50'+lang]['charged'],flush=True)
    a = observe([E],DK)[0]
    ey = {}
    for m in (2,3,4):
        z = cost(a,m)
        forced = []
        for j in (0,1):
            n,e,_ = rule(j,m)
            for i,mask in enumerate(a[:,j]):
                for c in range(n):
                    if mask>>c&1 and not any(c-m<=t<=c for t in e):
                        forced.append((READ[i],j,PAIRS[j][2]+c))
        ey[m] = dict(cost_first=z,forced=forced)
        print(m,z.tolist(),forced)
    dump('placement',dict(controls=data,eye=ey,masks=a,
        distinct_checked=exhaustive.cache_info().currsize,seconds=time.perf_counter()-t))
