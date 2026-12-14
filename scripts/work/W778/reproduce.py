"""Fresh reference-law replay of the limited Hb2 random-table conclusion."""
import bisect
import json
import sys
import time

import numpy as np
from common import X, L, LANG, READ, SPEC, F, TMP, OUT, equal, count, loops, score, grid, reader, output, rng
from own_plants import physically_encode

FRAMES = [2 if j==0 else int(F[j]) for j in range(len(READ))]
NTRAIN, NCAL = 10000, 20000


def ranks(x,h,g,nr,st):
    # Scalar deferred decisions. One independent injection for each visited clock/history row.
    y = [[-1]*X.CMAX for _ in range(9)]
    row = {}
    seen = {}
    for p in range(9):
        for c in range(st,X.LENS[p]):
            a = x[p][c]
            k = (c,h[p][c])
            table = row.get(k)
            if table is None:
                table = row[k] = {}
                seen[k] = set()
            if a not in table:
                t = g.randrange(nr)
                used = seen[k]
                while t in used:
                    t = g.randrange(nr)
                table[a] = t
                used.add(t)
            y[p][c] = table[a]
    return y


def generate(t0):
    draw = np.empty((2,3,30000,2),np.int16)
    own = np.empty((2,13,500,13,2),np.int16)
    for li,lang in enumerate(LANG):
        A = len(L.ALPHA[lang])
        for fi,st in enumerate((1,3)):
            cod = {0:82} if st==1 else {1:82,2:83}
            g = rng('reproduce',lang,st,'source')
            gh = rng('reproduce',lang,st,'history')
            tables = {k:rng('reproduce',lang,st,nr) for k,nr in cod.items()}
            for offset in range(0,30500,100):
                if time.perf_counter()-t0 > 2100:
                    output('reproduce_cap',dict(lang=lang,start=st,completed=offset))
                    raise TimeoutError('35 minute cap')
                ys = {k:[] for k in cod}
                for i in range(100):
                    x = X.letters(g,lang,st)
                    h,b = X.hist_letters(x,st,('Hb',2),gh,A)
                    xs,hs = x.tolist(),h.tolist()
                    for k,nr in cod.items():
                        y = ranks(xs,hs,tables[k],nr,st)
                        ys[k].append(y)
                for k,rows in ys.items():
                    y = np.asarray(rows,np.int16)
                    kr = count(equal(y))
                    assert loops(rows[0])==kr[0].tolist()
                    if offset<30000:
                        draw[li,k,offset:offset+100] = kr
                    else:
                        for j,name in enumerate(READ):
                            if FRAMES[j]!=k:
                                continue
                            v = grid(physically_encode(name,y))
                            if k!=2:
                                z,valid = reader(v,SPEC[name])
                                assert np.array_equal(z,y) and valid.all()
                            s = score(v)
                            assert np.array_equal(s[:,j],kr)
                            own[li,j,offset-30000:offset-29900] = s
                if (offset+100)%5000==0:
                    print(lang,st,offset+100,round(time.perf_counter()-t0,1),flush=True)
            np.save(TMP/f'repro_{li}_{fi}.npy',draw[li,list(cod)])
    g = rng('reproduce','N3')
    n3 = score(grid([X.n3_packet(g) for _ in range(500)]),audit=2)
    np.savez_compressed(TMP/'reproduce.npz',draw=draw,own=own,n3=n3)
    return draw,own,n3


def scalar_table(band):
    # Sweep R, keeping K values ordered. Right insertion implements all ties.
    train = sorted((r,k) for k,r in band[:NTRAIN].tolist())
    rows = []
    sofar = []
    j = 0
    for r in range(train[-1][0]+1):
        while j<len(train) and train[j][0]<=r:
            bisect.insort_right(sofar,train[j][1])
            j += 1
        rows.append(sofar.copy())
    def dominance(k,r):
        return bisect.bisect_right(rows[min(r,len(rows)-1)],k)
    cal = band[NTRAIN:].tolist()
    d = sorted(dominance(k,r) for k,r in cal)
    return lambda k,r:1+bisect.bisect_right(d,dominance(k,r))


def build(draw,stat):
    result = np.zeros((3,512,256),np.int32)
    for f in range(3):
        for l in range(2):
            v = draw[l,f]
            if stat=='KR':
                get = scalar_table(v)
                z = np.array([[get(k,r) for r in range(256)] for k in range(512)])
            elif stat=='K':
                z = np.searchsorted(np.sort(v[NTRAIN:,0]),np.arange(512),side='right')[:,None]+1
            else:
                z = np.searchsorted(np.sort(v[NTRAIN:,1]),np.arange(256),side='right')[None,:]+1
            result[f] = np.maximum(result[f],z)
    return result


def pvalue(rows,t):
    v = np.moveaxis(rows,-1,0)
    assert v[0].max()<512 and v[1].max()<256
    return np.where(v[0]<0,0,t[FRAMES,v[0],v[1]])


def evaluate(draw,own,n3):
    meta = json.loads((OUT/'target.json').read_text())
    target = np.array([meta['eyes'][n]['counts'] for n in READ])
    exact = np.load(TMP/'exact.npy')
    res = {}
    for stat in ['KR','K','R']:
        t = build(draw,stat)
        def flags(rows):
            return pvalue(rows,t).max(-1)*160<=20001
        eye = pvalue(target,t)
        false = flags(own).sum(-1)
        n = int(flags(n3).sum())
        res[stat] = dict(eye=eye.tolist(),raw=int(eye.max()),own=false.tolist(),n3=n,
                         matched=int(flags(exact).sum()),
                         qualifies=bool(n>=400 and false.max()<=25 and flags(target)))
    return res


if __name__ == '__main__':
    t0 = time.perf_counter()
    if 'reuse' in sys.argv:
        saved = np.load(TMP/'reproduce.npz')
        draw,own,n3 = (saved[k] for k in ('draw','own','n3'))
    else:
        draw,own,n3 = generate(t0)
    result = evaluate(draw,own,n3)
    output('reproduce',dict(results=result,seconds=time.perf_counter()-t0))
    print(result,round(time.perf_counter()-t0,1))
