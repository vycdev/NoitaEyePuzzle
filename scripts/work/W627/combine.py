"""Combine independently checked path bounds into whole-packet lower bounds."""
import json,itertools
from trial import OUT

def pack(raw):
    # Allow unused budget. Every zero-charge run covers zero marked clocks.
    best=[0]
    for b in range(1,len(raw)):
        best.append(max([best[-1]]+[best[b-v]+raw[v] for v in range(1,b+1)]))
    # Independently apply the unbounded coin recurrence in cost-major order.
    other=[0]*len(raw)
    for cost in range(1,len(raw)):
        for v in range(cost,len(raw)):
            other[v]=max(other[v],other[v-cost]+raw[cost])
    assert best==other
    return best

def run():
    data=json.loads((OUT/'reach.json').read_text())['41']['counts']
    unsupported=data.count(0)
    parts={}
    for file in ('even','odd'):
        for line in (OUT/(file+'.txt')).read_text().splitlines():
            l,m,v=map(int,line.split())
            parts.setdefault(l,{})[m]=v
    assert sorted(parts)==[1,2,3,4,5,6,9,12]
    low={}
    for l,score in sorted(parts.items()):
        assert len(score)==84
        opts=[(score[i]+score[j]+score[k],i,j,k) for i,j,k in itertools.combinations(sorted(score),3) if i|j|k==511]
        assert len(opts)==280
        low[l]=min(opts)[0]
        print(l,min(opts))
    line=(OUT/'budget.txt').read_text().splitlines()[-1]
    b,*hi=map(int,line.split('pack')[0].split())
    assert len(hi)==b+1 and hi[0]==0
    def suffix(v,dual,free=False):
        # Each dirty column contributes at most one itself and at most
        # 16 marked clocks on a following clean stretch.
        m=17*v+(16 if free else 0)
        if dual:m=min([m]+[(bound+l*v)//3 for l,bound in low.items()])
        return m
    result={}
    for use in (False,True):
        raw=hi.copy()
        for v in range(b+1,60):
            raw.append(min(unsupported,max(min(hi[j]+suffix(v-j,use),hi[j]+1+suffix(v-b-1,use,True)) for j in range(b+1))))
        upper=pack(raw)
        least=next(i for i,v in enumerate(upper) if v>=unsupported)
        print(use,least,raw[:least+1],upper[:least+1])
        result[str(use)]=dict(cost=least,raw=raw,upper=upper)
    (OUT/'combined.json').write_text(json.dumps(result)+'\n')
if __name__=='__main__':run()
