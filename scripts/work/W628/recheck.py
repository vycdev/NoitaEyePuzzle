from sat import *
from subsets import subsets
from frontier import trade

def check_weight(g,weight):
    scale,w=weight
    a={int(v):z for v,z in w.items() if z}
    assert set(a)<=set(g) and all(z>0 and isinstance(z,int) for z in a.values())
    def check(vs,budget):
        assert budget>=0
        for i,v in enumerate(vs):
            check([u for u in vs[i+1:] if not g[u]>>v&1],budget-a[v])
    check(list(a),scale)
    return (sum(a.values())+scale-1)//scale

def check_frame(frame,x):
    start=time.perf_counter()
    saved=json.loads((OUT/(frame+'_exact.json')).read_text())
    costs={}
    for m,xs in subsets(x):
        d=saved['costs'][str(m)]
        g,p=events(xs)
        q,c=d['clique'],d['groups']
        verify(xs,q,c)
        k=costs[m]=len(c)
        assert k==d['lo'] and len(q)<=k
        if 'weights' in d:assert check_weight(g,d['weights'])==k
        elif k>len(q):rup(cnf(g,q,k-1),d['rup'])
    assert {str(i):row for i,row in trade(costs).items()}==saved['front']
    print(frame,time.perf_counter()-start,flush=True)

if __name__=='__main__':
    check_frame('body',inputs())
    check_frame('payload',[s[1:] for s in inputs()])
