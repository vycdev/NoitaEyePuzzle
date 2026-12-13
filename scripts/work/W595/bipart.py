from groups import *
from verify import native_cuts

def classify_both():
    t0=time.monotonic()
    out={str(d['groups'][0]):d for d in load('group_two')}
    adj={}
    for s in range(1,512):adj[s]=[0]*83
    for a,b in combinations(range(83),2):
        bits=direct((a,b),2)
        while bits:
            i=bits&-bits
            g=adj[i.bit_length()-1]
            g[a]|=1<<b
            g[b]|=1<<a
            bits^=i
    rng=Random(595)
    for sz,p,n in load('stock_pairs')['records']:
        if str(p[0]) in out:continue
        g=[a&b for a,b in zip(adj[p[0]],adj[p[1]])]
        assert sum(t.bit_count() for t in g)==2*n
        best=[]
        for i in range(40):
            order=sorted(range(83),key=lambda j:g[j].bit_count()+rng.random()*(i%6))
            independent=0
            for x in order:
                if not g[x]&independent:independent|=1<<x
            if independent.bit_count()>len(best):
                best=[a for a in range(83) if independent>>a&1]
            if len(best)>27:break
        if len(best)>27:
            item=dict(status='CLIQUE',groups=p,clique=best)
        else:
            item=rec(p)
        out[str(p[0])]=item
        save('bipart',dict(records=out,seconds=time.monotonic()-t0))
    print(Counter(r['status'] for r in out.values()))
if __name__=='__main__':classify_both()
