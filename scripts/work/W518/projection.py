"""Coarsen W487 labelled-circuit projections to binary joint-count vectors."""
from probe import *
from project import contracted,signature

def compress(key):
    return tuple(tuple((sum(t>=5 for t in a),sum(t%5==0 for t in a),sum(t==5 for t in a)) for a in b) for b in key)

def project(w):
    M=active(w)
    cnt=count(w)
    c=Counter()
    if M:
        for key,v in contracted(w,M).items():
            c[compress(key)]+=v
    else:
        c[()]=cnt
    assert sum(c.values())==cnt and compress(signature(w,M)) in c
    if cnt<=10000:
        assert c==Counter(compress(signature(u,M)) for u in each(w))
    return M,list(c.items())

if __name__=='__main__':
    start=time.monotonic()
    P=[]
    for j,a,w in source():
        M,L=project(w)
        P.append([M,L])
        print(j,a,len(L),flush=True)
    (OUT/'projection.json').write_text(json.dumps(dict(seconds=time.monotonic()-start,P=P),separators=(',',':'))+'\n')
