"""Independent extension replay over F3, where each residue has exactly one
integer representative in {-1,0,1}. Test every kernel vector as integers."""
from itertools import product
from common import OUT,eyes
import json

def solve(rows,op,close):
    # Assign rank vectors column by column to exact frame paths.
    # A balanced second pair has both ends in the same frame.
    ranks=[x for x in range(82,-1,-1) if x not in op+close]
    paths={x:[] for x in ranks}
    for panel,r in enumerate(rows):
        frame=(panel,)
        for i,x in enumerate(r):
            if x in op:frame+=(i,)
            elif x in close:
                assert len(frame)>1
                frame=frame[:-1]
            else:paths[x].append(frame)
        assert frame==(panel,)
    pivots={}
    kernel=[]
    for i,x in enumerate(ranks):
        residual={}
        for f in paths[x]:residual[f]=(residual.get(f,0)+1)%3
        residual={k:v for k,v in residual.items() if v}
        coeff=[int(y==x) for y in ranks]
        while residual:
            f=min(residual)
            if f not in pivots:
                pivots[f]=(residual,coeff)
                break
            v,c=pivots[f]
            multiple=residual[f]*v[f]%3
            coeff=[(a-multiple*b)%3 for a,b in zip(coeff,c)]
            for k,w in v.items():
                z=(residual.get(k,0)-multiple*w)%3
                if z:residual[k]=z
                else:residual.pop(k,None)
        else:
            kernel.append(coeff)
    assert len(kernel)<=12
    verified=0
    for scalars in product(range(3),repeat=len(kernel)):
        if not any(scalars):continue
        y=[(sum(a*b for a,b in zip(col,scalars))+1)%3-1 for col in zip(*kernel)]
        assert any(y)
        totals={}
        for x,s in zip(ranks,y):
            for f in paths[x]:totals[f]=totals.get(f,0)+s
        assert all(t%3==0 for t in totals.values())
        if not any(totals.values()):verified+=1
    return dict(rank=len(pivots),dimension=len(kernel),tested=3**len(kernel)-1,nonzero=verified)

rows,_=eyes()
results=[]
for item in json.loads((OUT/'extensions.json').read_text()):
    result=solve(rows,*item['type'])
    assert result['nonzero']==item['ternary']
    results.append(result)
print(results)
(OUT/'ternary.json').write_text(json.dumps(results)+'\n')
