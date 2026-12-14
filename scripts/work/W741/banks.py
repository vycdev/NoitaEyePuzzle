"""Static catalog shared by all deck choices. No Eye input."""
from collections import Counter
import math
import subprocess
import time
from literal import GEN,OUT,json
from supports import enumerate_supports,orbit


def bitlist(x,n):
    return [i for i in range(n) if x>>i&1]


def canonical(T,n):
    return min(sum(1<<((x-i)%n) for x in T) for i in T)


def catalog(n=83,A=37):
    start=time.monotonic()
    options=enumerate_supports(n,A)
    reps=[s for s in options if len(s)>1 and s==min(orbit(s,n))]
    data=''.join(' '.join(map(str,(n,A,len(s))+s))+'\n' for s in reps)
    c=subprocess.run([str(GEN/'catalog')],input=data,text=True,capture_output=True,check=True)
    rows=iter(c.stdout.splitlines())
    summary=[];banks=[]
    for S in reps:
        count,gaps,pivots=map(int,next(rows).split())
        sets=[]
        for _ in range(count):
            hi,lo=map(int,next(rows).split())
            T=bitlist(hi<<64|lo,n)
            assert len(T)>=A
            assert all((t+d)%n not in T for t in T for d in S)
            assert all(t in T or any((t+d)%n in T or (t-d)%n in T for d in S) for t in range(n))
            sets.append(T)
        summary.append(dict(S=S,gaps=gaps,pivots=pivots,sizes=Counter(map(len,sets))))
        seen=set()
        for scale in range(1,n):
            ds=tuple(sorted(min(scale*x%n,-scale*x%n) for x in S))
            if ds in seen:continue
            seen.add(ds)
            for T in sets:
                mask=sum(1<<(scale*x%n) for x in T)
                banks.append((ds,mask))
    assert next(rows,None) is None
    single={j: math.comb(j,n-2*j)//j for j in range((n+2)//3,n//2+1) if j>=A}
    result=dict(n=n,A=A,elapsed=time.monotonic()-start,orbits=summary,
                single=single,total=len(banks),supports=len(options))
    return banks,result


if __name__=='__main__':
    banks,result=catalog()
    print(result)
    (OUT/'catalog.json').write_text(json.dumps(result,indent=1)+'\n')
