"""Refit the fully prefix-named candidate on the whole horizon list."""
from common654 import data, cpu, allmoves, save, replace
from audit654 import read
from restore654 import all_ranks
from continuations import packet
import sys

def run():
    start=cpu()
    p,r=data()[1]
    moves,_=allmoves(2,r)
    single='single' in sys.argv
    i,x,y,fixed,_,_,_,_,hit=read('singlefresh' if single else 'anchoredpaths')['rows'][-1]
    j,g,w,v,sig=hit
    assert w[j-30]==v[g-30] and w[:j-30]+w[j-29:]==v[:g-30]+v[g-29:]
    assert set(w+v)<=set(sum([row[:30] for row in p['crib']],[]))
    assert all(t!=u for a in [w,v] for t,u in zip([p['crib'][i][29]]+a,a))
    q=replace(p,i,p['crib'][i][:30]+w)
    for ids in ([x,y],list(range(1,len(moves)+1))):
        support,times=all_ranks(q,dict(offers=[moves[k-1] for k in ids]),i,j,sig)
        fits={(ids[k-1],z,t):key for (k,z,t),key in support.items()}
        print(len(ids),sorted(fits),cpu()-start,flush=True)
        assert {k for k,z,t in fits if z==j}=={x} and (y,g,v[g-30]) in fits
    save('singleverify.json' if single else 'anchoredverify.json',dict(cpu=cpu()-start,wire=packet(q,sig)['glyphs'][i][30:],
        support=sorted(fits),times=times,source=fits[x,j,w[j-30]],other=fits[y,g,v[g-30]]))
if __name__=='__main__': run()
