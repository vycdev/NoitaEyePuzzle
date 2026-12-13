"""No assignment enumeration. Use frequency ceilings and independent role clashes."""
from replay import *
def verify():
    t=time.monotonic()
    w=source()
    ss=[[sum(map(len,z[:i])) for i in range(len(z))] for z in w]
    X,Y=[windows(read(),len(''.join(z))) for z in w]
    d=Counter()
    for p,i,x in X:
        if len(set(x))>25:continue
        for q,j,y in Y:
            if p==q or len(set(y))>34 or len(set(x+y))>38:continue
            start=set(x[k] for k in ss[0])|set(y[k] for k in ss[1])
            interior=set(c for r,u in zip([x,y],ss) for k,c in enumerate(r) if k not in u)
            top=sum(sorted(Counter(x+y).values())[-3:])
            assert top<sum(''.join(z).count('I') for z in w)
            assert start&interior
            d[top,len(start&interior)]+=1
    assert sum(d.values())==57
    out=dict(by_counts=[[a,b,n] for (a,b),n in sorted(d.items())],seconds=time.monotonic()-t)
    (OUT/'check_diversity.json').write_text(json.dumps(out,indent=1)+'\n')
if __name__=='__main__':verify()
