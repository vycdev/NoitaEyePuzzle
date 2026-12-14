"""Finite combinatorial upper bound on eligibility under M."""
from trial663 import Counter, Fraction, math, old, save, time, OUT, json
import fragments663 as fr
import marked663 as mk


def main():
    start=time.monotonic()
    checks=dict(fragment=fr.audit(),marked=mk.audit())
    print(checks,flush=True)
    x,h,r=old.load()
    summary=[]
    empty=Fraction(1)
    for p,m in enumerate(x):
        counts=Counter(v for i,v in enumerate(m) if i not in h[p])
        runs=[(b-a,m[a-1],m[b] if b<len(m) else None) for j,a,b in r if j==p]
        row=dict(panel=old.names[p],runs=runs,counts=Counter(counts.values()))
        if len(runs)==1:
            n,L,R=runs[0]
            assert R is None
            den=fr.denominator(counts,runs)
            moments=[mk.moment(counts,L,j) for j in (1,2,3)]
            num=moments[0]-moments[1]+moments[2]
            row.update(moments=moments)
            # Monte Carlo check uses the complete panel when it has just one span.
            local=json.loads((OUT/'incidence.json').read_text())['incidence']['local']
            freq=1-dict(local[next(i for i,t in enumerate(r) if t[0]==p)])[0]/19999
            row.update(empirical=freq,lower=(moments[0]-moments[1])/den)
        else:
            num,den=fr.multispan(counts,runs)
        assert den>0 and num>=0
        q=min(Fraction(1),Fraction(num,den))
        row.update(numerator=num,denominator=den,upper=float(q))
        empty*=1-q
        summary.append(row)
        print(row['panel'],float(q),time.monotonic()-start,flush=True)
    q=1-empty
    tail=sum(math.comb(24,j)*q**j*empty**(24-j) for j in range(18,25))
    result=dict(checks=checks,panels=summary,upper=str(q),rate=float(q),tail=float(tail),
                seconds=time.monotonic()-start)
    save('proof',result)
    print(float(q),float(tail))


if __name__=='__main__': main()
