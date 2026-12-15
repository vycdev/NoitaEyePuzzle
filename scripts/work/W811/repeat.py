"""Last-letter collision and comparison with independently preserved bit differences."""
from collections import Counter, defaultdict
from time import perf_counter
import json
import math
import sys
import numpy as np
from shared import B, OUT, rng
from interiors import modified, INTERIOR, RULES, scale
from compare import SIZES, L


def independent(weights,m):
    suffix = {(p,c+w-i) for p,q,c,w in B.EDITS for i in range(1,min(w,m)+1)}
    include = sum(1<<d for d,cell in enumerate(INTERIOR) if cell in suffix)
    n = len(suffix)
    return sum(v*(1<<((i&include).bit_count())) for i,v in enumerate(weights))/(sum(weights)*(1<<n))


def law(s):
    path = s.windows[1]
    lex = s.lex
    n = len(s.alpha)
    spots = (28,41)
    counts = defaultdict(Counter)
    counts[17][()]=1
    marginal = [Counter(),Counter()]
    def flip(k):
        return k%n*n+k//n
    for i,edges in sorted(path.edges.items()):
        cur = counts[i]
        if not cur:
            continue
        for j,t in edges:
            if s.arm=="inside" and any(c<=j-1<c+w for c,w in path.edits):
                continue
            if not path.suffix[j]:
                continue
            mult = scale(s.arm,lex,i,j)
            mark = [c for c in spots if i<=c<j]
            opts = Counter()
            if not mark:
                opts[()]=mult*t.mass
            else:
                for a,b,w in zip(t.a,t.b,np.diff(t.cum,prepend=0)):
                    k = tuple(lex.words[a][c-i]*n+lex.words[b][c-i] for c in mark)
                    assert all(x!=flip(x) for x in k)
                    opts[k]+=mult*int(w)
                    for c,x in zip(mark,k):
                        marginal[spots.index(c)][x]+=cur.total()*int(w)*mult*path.suffix[j]
            for k,v in cur.items():
                for q,r in opts.items():
                    counts[j][k+q]+=v*r
    joint = counts[path.end+1]
    z = joint.total()
    assert z==path.suffix[17]
    margins = []
    for h in range(2):
        c = Counter()
        for a,w in joint.items():
            c[a[h]]+=w
        assert c==marginal[h] and all(c[flip(k)]==v for k,v in c.items())
        margins.append(dict(ordered=len(c),effective=z**2/sum(v*v for v in c.values()),
                        common=[[s.alpha[k//n]+s.alpha[k%n],v/z] for k,v in c.most_common(5)]))
    same = sum(v for (u,w),v in joint.items() if u in (w,flip(w)))
    oriented = sum(v for (u,w),v in joint.items() if u==w)
    return dict(letters=margins,distinct=len(joint),repeated=same/z,oriented=oriented/z,both_keep=(z+same)/(4*z))


def replay(s):
    g = rng(L,s.arm,s.lang,2,'train','text')
    hits = 0
    n = SIZES['train']
    for i in range(0,n,500):
        x = s.draws(g,500)
        pair = np.sort(x[:,[6,8]][:,:,[28,41]],axis=1)
        hits+=int((pair[:,:,0]==pair[:,:,1]).all(1).sum())
    return n,hits


def run(lang):
    t = perf_counter()
    out = {}
    dist = json.loads((OUT/('interior_'+lang+'.json')).read_text())['laws']
    for arm in RULES:
        s = modified(lang,arm)
        d = law(s)
        n,k = replay(s)
        p = d['repeated']
        d.update(n=n,draws=k,check=(k-p*n)/math.sqrt(n*p*(1-p)),depths={})
        for m in B.DEPTH:
            ref = json.loads((OUT/f'source_{arm}_{lang}{m}.json').read_text())['roles']
            measure = sum(v['n']*v['bit']['prob'][1] for v in ref.values())/sum(v['n'] for v in ref.values())
            eq = independent(dist[arm]['weights'],m)
            d['depths'][m]=dict(independent=eq,shared=measure,ratio=measure/eq)
        print(lang,arm,d['repeated'],d['check'],d['depths'][4],flush=True)
        out[arm]=d
    B.dump('repeat_'+lang,dict(rows=out,seconds=perf_counter()-t))


if __name__=='__main__':
    run(sys.argv[1])
