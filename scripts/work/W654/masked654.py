"""Resolve shared signatures on the unmasked panels, including the shift."""
from collections import Counter
from common654 import data, cpu, solve, save, digest, restore
from join654 import index, panel_signatures
from residual654 import reduced
from audit654 import read
from continuations import canonical

def compare(p,r,row,rev):
    x,z,masked=row['x'],row['panel'],row['masked']
    m,n=r['offers'][x-1],r['offers'][2-x]
    q=reduced(p,z,masked)
    A=index(q,m,rev)
    B=index(q,n,rev)
    common=sorted(A.keys()&B.keys())
    left=panel_signatures({k:A[k] for k in common},m,rev)
    right=panel_signatures({k:B[k] for k in common},n,rev)
    cache={}
    out=[]
    for f,k,j,g,t in row['passes']:
        a=q['crib'][0][30:]
        a[f-30]=k
        b=restore(a[:j-30]+a[j-29:],g-30,t)
        if tuple(a) not in cache: cache[tuple(a)]=left(a)
        hits=cache[tuple(a)]&right(b)
        if hits:
            out.append([[f,k,j,g,t],len(hits),digest(sorted(canonical(v+code).hex() for code,v in hits))])
    return out

def run():
    start=cpu()
    grids=data()
    obj=[]
    times=Counter()
    for row in read('residual')['rows']:
        if not row['passes']: continue
        p,r=grids[row['pair']-1]
        a,t=solve.timed(compare,p,r,row,False,limit=30)
        b,u=solve.timed(compare,p,r,row,True,limit=30)
        assert a==b
        times[row['pair'],row['x'],0]+=t
        times[row['pair'],row['x'],1]+=u
        print(row['pair'],row['x'],row['panel'],len(a),sum(v[1] for v in a),t,u,flush=True)
        obj.append(dict(pair=row['pair'],x=row['x'],panel=row['panel'],masked=row['masked'],hits=a,cpu=[t,u]))
        save('masked.json',dict(cpu=cpu()-start,rows=obj))
    assert max(times.values())<30
if __name__=='__main__': run()
