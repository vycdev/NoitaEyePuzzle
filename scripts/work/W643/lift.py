from run import *
from math import prod,isqrt

def irreducible(p):
    return next(z for z in range(p) if all((t*t-z*t-1)%p for t in range(p)))

def direct(s,p):
    z=irreducible(p)
    # Fp[T]/(T²-zT-1). The integer code is x + p*y, infinity p².
    inv=[p*p]
    for h in range(1,p*p):
        x,y=h%p,h//p
        d=pow(x*x+x*y*z-y*y,-1,p)
        inv.append(((x+y*z)*d)%p+p*((-y*d)%p))
    inv.append(0)
    assert all(inv[inv[i]]==i for i in range(len(inv)))
    table=[[p*p if j==p*p else (j%p+t)%p+p*(j//p) for j in inv] for t in range(p)]
    hits=set()
    for a in range(1,p):
        for b in range(p):
            for h in range(p*p+1):
                for i,w in enumerate(s):
                    u=h
                    for x in w:u=table[(a*x+b)%p][u]
                    if not i:y=u
                    elif y!=u:break
                else:hits.add((a,b,h))
    return hits

def main():
    start=time.monotonic()
    primes=[p for p in range(2,258) if all(p%d for d in range(2,isqrt(p)+1))]
    s=frame(common.data(),2)
    jobs=[(p,s) for p in primes]
    for p in (2,3,5,7,11):
        jobs.append((p,[[0]*j for j in range(1,10)]))
        r=rng('lift',p)
        for i in range(4):jobs.append((p,[[r.randrange(p) for _ in range(4+j%3)] for j in range(9)]))
    buf=''.join(str(p)+'\n'+common.wire(w) for p,w in jobs)
    lines=subprocess.check_output([TMP/'lift'],input=buf,text=True).splitlines()
    assert len(lines)==len(jobs)
    result={}
    for i,((p,w),l) in enumerate(zip(jobs,lines)):
        z=list(map(int,l.split()))
        assert z[0]==p and len(z)%2==1
        hits=set(zip(z[1::2],z[2::2]))
        if p<=11:
            oracle=direct(w,p)
            assert hits=={(a,b) for a,b,h in oracle}
            if i>=len(primes) and (i-len(primes))%5==0:
                roots=[h for a,b,h in oracle if a==1 and b==irreducible(p)]
                assert len(roots)==2 and all(p<=h<p*p for h in roots)
        if i<len(primes):result[p]=sorted(hits)
    good=[p for p in primes if not result[p]]
    out=dict(checked=sum(p*(p-1) for p in primes),hits=result,product=prod(good),
             tiny=25,seconds=time.monotonic()-start)
    print(out)
    (OUT/'lift.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
