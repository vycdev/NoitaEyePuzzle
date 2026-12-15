"""Counts after selecting all 19 changed letters, before drawing any bits."""
from functools import lru_cache
import itertools
import json
import sys
from time import perf_counter
import numpy as np
from shared import B, F, book, OUT, rng
from practice import Source
from words import Lexicon, Paths
from interiors import scale
from joint import EP, EQ, EC

G = B.selected('W778/bitspace.py',('make_clauses','reduce_graph','masks','solve','hits_for'),
               dict(lru_cache=lru_cache,P=B.X.OP,Q=B.X.OQ,C=B.X.OC))
solver = B.selected('W794/partition.py',('contract','independent','count','tiny'),
                    dict(F=G,rng=rng,product=itertools.product))

limits = {0:49,1:49,2:24,6:42,7:20,8:42}
outside = np.array([not any(15<=c<=limits.get(j,-1) for j in (p,q)) for p,q,c in B.X.OTHER])
assert len(outside)==3514


def conditioned(lang,mode):
    cnt,right,alpha = book(lang)
    lex = Lexicon(cnt,alpha)
    windows = []
    for p,end,edits in F['SPLICE'].values():
        path = Paths(lex,17,end,[(d,1) for c,k in edits for d in range(c,c+k)])
        if mode=='freq':
            for i in range(end,16,-1):
                weights = [path.suffix[j]*tab.mass*scale(mode,lex,i,j) for j,tab in path.edges[i]]
                path.cum[i] = list(itertools.accumulate(weights))
                path.suffix[i] = sum(weights)
        windows.append(path)
    masses = json.loads((OUT/f'interior_{lang}.json').read_text())['laws']
    z = windows[0].suffix[17]*windows[1].suffix[17]
    selected = {}
    for key in (('word','inside') if mode=='word' else ('freq',)):
        assert z==masses[key]['weights'][0]
        selected[key]=z/sum(masses[key]['weights'])
    return Source(lang,mode,lex,windows),selected


def summarize(v,n):
    valid = v[:,1]>=0
    low = np.maximum(0,v[:,:3])/2**n
    high = np.where(valid[:,None],low,low[:,0,None])
    return dict(n=len(v),complete=int(valid.sum()),max_active=int(v[:,3].max()),
        positive=(low>0).sum(0),numerators=np.maximum(v[:,:3],0).sum(0),
        mean=low.mean(0),upper=high.mean(0),se=low.std(0,ddof=1)/np.sqrt(len(v)),
        effective=low.sum(0)**2/np.maximum((low**2).sum(0),1e-100))


def run(lang,n,pilot):
    times = {}
    tiny = solver['tiny']()
    for mode in ('word','freq'):
        start = perf_counter()
        s,selected = conditioned(lang,mode)
        g = rng('forced','pilot' if pilot else 'study',lang,mode)
        size = len(s.alpha)
        a = np.empty((n,2,4),np.int64)
        for k in range(0,n,250):
            x = s.draws(g,min(250,n-k))
            assert (x[:,EP,EC]!=x[:,EQ,EC]).all()
            e = B.C['equal'](x)
            adj = e[:,B.NEXT]&e[:,B.NEXT+1]
            for i,row in enumerate(x.tolist(),k):
                edges = [(row[p][c],row[q][c]) for p,q,c in zip(EP,EQ,EC)]
                which = B.NEXT[adj[i-k]]
                for j,indices in enumerate((which,which[outside[which]])):
                    clauses = G['make_clauses'](row,indices,1,4)
                    a[i,j] = solver['count'](size,edges,clauses,i<100)
                assert a[i,0,0]==a[i,1,0]
                if (a[i,:,1]>=0).all():
                    assert (a[i,0,1:3]<=a[i,1,1:3]).all()
        times[mode] = perf_counter()-start
        print(lang,mode,n,round(times[mode],2),flush=True)
        if not pilot:
            B.dump('forced_'+mode+'_'+lang,dict(n=n,tiny=tiny,seconds=times[mode],retained=int(outside[B.NEXT].sum()),
                  retries=s.stats,normalizers=selected,full=summarize(a[:,0],size),removed=summarize(a[:,1],size)))
    if pilot:
        B.dump('pilot_forced_'+lang,dict(n=n,timing=times,tiny=tiny))


if __name__=='__main__':
    pilot = sys.argv[2]=='pilot'
    run(sys.argv[1],500 if pilot else int(sys.argv[2]),pilot)
