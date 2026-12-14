from run import *
from check import mul,adj,det
from itertools import combinations

def add(m,n,p):
    return tuple((a+b)%p for a,b in zip(m,n))

def diff(m,n,p):
    return tuple((a-b)%p for a,b in zip(m,n))

def dual(w,b,p):
    a,d,c,e=1,0,0,1
    u,v,r,s=0,0,0,0
    for x in w:
        u,v,r,s=(b*u+x*a+r)%p,(b*v+x*d+s)%p,u,v
        a,d,c,e=(b*a+c)%p,(b*d+e)%p,a,d
    return (a,d,c,e),(u,v,r,s)

def value(w,b,p):
    # Right-multiply in reverse word order, retaining the quotient modulo p.
    q=p*p
    a,d,c,e=1,0,0,1
    for x in reversed(w):
        t=p*x+b
        a,d,c,e=(t*a+d)%q,a,(t*c+e)%q,c
    return a,d,c,e

def verify(s,p,b):
    f=[dual(w,b,p) for w in s]
    g=[value(w,b,p) for w in s]
    q=p*p
    h,t=map(adj,f[0])
    R=[(mul(h,m,p),add(mul(h,u,p),mul(t,m,p),p)) for m,u in f]
    V=[mul(adj(g[0]),m,q) for m in g]
    found=[]
    for j,k in combinations(range(1,9),2):
        a,u=R[j]
        d,v=R[k]
        both=diff(add(mul(a,v,p),mul(u,d,p),p),add(mul(d,u,p),mul(v,a,p),p),p)
        z=diff(mul(V[j],V[k],q),mul(V[k],V[j],q),q)
        assert tuple(p*x for x in both)==z
        if det(both,p):found.append([j,k,det(both,p)])
    return found

def main():
    t=time.monotonic()
    s=frame(common.data(),2)
    primes=[int(k) for k,v in json.loads((OUT/'lift.json').read_text())['hits'].items() if not v]
    report={}
    for p in primes:
        rows=[verify(s,p,b) for b in range(p)]
        report[p]=dict(missing=[j for j,z in enumerate(rows) if not z],
                       minimum=min(map(len,rows)),witnesses=[z[:1] for z in rows] if p<=13 else [])
    out=dict(checked=sum(primes),coverage=report,seconds=time.monotonic()-t)
    print(out['seconds'],out['checked'],[(k,v['missing']) for k,v in report.items()])
    (OUT/'commutator.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
