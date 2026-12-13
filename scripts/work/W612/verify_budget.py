"""Recount residual complements by Python bitsets with a different pivot order."""
from check import *
from audit import residues
from catalog import bulk
import numpy as np
from bisect import bisect_right

def exclude(rows,d,budget,lower):
    # Reversed sign order ties. Refuse even a relaxed target with the given
    # slack. No lower-bound cuts inside search, apart from trivial size bounds.
    rows=sorted(rows)
    gaps=[z[0] for z in rows]
    incident=[0]*83
    doubles=0
    for j,(gap,t,r) in enumerate(rows):
        if t:doubles|=1<<j
        for x in r:incident[x]|=1<<j
    nodes=0
    def dfs(signs,k,need,left,avail):
        nonlocal nodes
        nodes+=1
        if not signs:return k==0 and need==0 and left>=0
        if len(signs)<k or len(signs)>5*k or need<0 or need>k:return False
        avail&=(1<<bisect_right(gaps,left))-1
        if need==0:avail&=~doubles
        elif k==need:avail&=doubles
        x=min(signs,key=lambda x:((avail&incident[x]).bit_count(),-x))
        choices=avail&incident[x]
        while choices:
            j=choices.bit_length()-1
            choices^=1<<j
            gap,t,r=rows[j]
            more=avail
            for z in r:more&=~incident[z]
            if dfs(signs.difference(r),k-1,need-t,left-gap,more):return True
        return False
    assert not dfs(set(range(83)),27,d,budget,(1<<len(rows))-1)
    return nodes

def main():
    b,c,_=load()
    prices=json.loads((OUT/'budgets.json').read_text())
    proposals=json.loads((OUT/'proposals.json').read_text())
    raw=np.fromfile(bulk/'pools.bin',dtype='<u8')
    w=np.zeros((84,84),dtype=np.int64)
    for x,y in chain(*c):
        if x!=y:w[1+x,1+y]+=1;w[1+y,1+x]+=1
    rec={}
    for q in range(4,15):
        p=proposals[str(q)]
        cov=p['cover']
        assert sorted(chain(*cov))==list(range(83)) and len(cov)==27
        assert all(1<=len(r)<=5 for r in cov)
        assert len(p['double'])<=q
        for i,r in enumerate(cov):
            t=1+(i in p['double'])
            for panel,cut in zip(b,p['cuts'][i]):
                assert cut in residues(panel,r,t)
                assert pads(panel,r,True,t)[0]==cut
        actual=sum(any(x in row and y in row for row in cov) for x,y in chain(*c))
        assert actual==p['score']
        cert=prices[str(q)]
        budget=cert['price']-actual*1000000
        nodes=0;rows=[]
        if budget>=0:
            v=np.array(cert['v'],dtype=np.int64)
            for i in range(0,len(raw),80000):
                buf=raw[i:i+80000]
                t=(np.arange(i,i+len(buf))>35291).astype(int)
                cols=[(buf>>(7*j))&127 for j in range(5)]
                g=sum(v[x] for x in cols)+v[84]+t*v[85]-1000000*sum(w[x,y] for x,y in combinations(cols,2))
                for j in np.flatnonzero((buf>0)&(g<=budget)):
                    rows.append((int(g[j]),int(t[j]),tuple(sorted(int(x[j])-1 for x in cols if x[j]))))
            nodes=exclude(rows,q,budget,actual)
        print(q,actual,len(rows),nodes,flush=True)
        rec[q]=dict(score=actual,rows=len(rows),nodes=nodes)
    save('budget_check',rec)
if __name__=='__main__':
    t=time.monotonic()
    main()
    print(time.monotonic()-t)
