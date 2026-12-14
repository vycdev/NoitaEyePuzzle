"""Restrict the p-adic obstruction to subsets with both first-sign classes."""
from itertools import combinations
import certificate as cert
import local
import audit
from run import *

def masks_of_panels():
    return [tuple(range(3))+I for k in range(3,7) for I in combinations(range(3,9),k)]

def integral(rows,sets):
    missing={}
    for a in range(257):
        for b in range(257):
            if cert.integral(rows[:3],a,b):continue
            for I in sets:
                if I in missing:continue
                if not cert.integral([rows[i] for i in I],a,b):
                    missing[I]=(a,b)
    return missing

def large(s,sets):
    groups=local.subsets(s)
    missing={}
    for r in range(257):
        for v in range(-1,257 if r<83 else 0):
            active=[I for I in sets if I not in missing]
            for n,J in groups:
                if not active:break
                rel={j:local.pair(local.reduced(s[j][n:],r,v)) for j in J}
                active=[I for I in active
                        if not local.contradiction([rel[j] for j in I if rel.get(j)])]
            for I in active:missing[I]=(r,v)
    return missing

def independent(s,sets):
    # For integral cases obtain every relative matrix independently from
    # right products. Test all subsets left by the first pair.
    for a in range(257):
        for b in range(257):
            q=257 if a else 257**2
            def rev(j):
                m,n,h,k=1,0,0,1
                for x in s[j][::-1]:
                    y=(a or 257)*x+b
                    m,n,h,k=(y*m+n)%q,m,(y*h+k)%q,h
                return m,n,h,k
            l,r,u,v=rev(0)
            def rel(j):
                f,g,w,z=rev(j)
                return ((v*f-r*w)%q,(v*g-r*z)%q,(l*w-u*f)%q,(l*z-u*g)%q)
            def blocks(i,j):
                A,B,C,D=R[i]
                e,f,g,k=R[j]
                def mul(A,B,C,D,e,f,g,k):
                    return (A*e+B*g,A*f+B*k,C*e+D*g,C*f+D*k)
                x=mul(A,B,C,D,e,f,g,k)
                y=mul(e,f,g,k,A,B,C,D)
                divisor=1 if a else 257
                assert all((m-n)%divisor==0 for m,n in zip(x,y))
                t,z,h,w=((m-n)//divisor for m,n in zip(x,y))
                return (t*w-h*z)%257
            R={1:rel(1),2:rel(2)}
            if blocks(1,2):continue
            R.update({j:rel(j) for j in range(3,9)})
            for I in sets:assert any(blocks(i,j) for i,j in combinations(I[1:],2))
    groups=local.subsets(s)
    for r in range(257):
        for v in range(-1,257 if r<83 else 0):
            active=sets[:]
            for n,J in groups:
                if not active:break
                rel={j:audit.representative(s[j][n:],r,v) for j in J}
                active=[I for I in active if not audit.obstruct([rel[j] for j in I if rel.get(j)])]
            assert not active

def main():
    t=time.monotonic()
    s=cert.payloads()
    assert s==frame(common.data(),2)
    sets=masks_of_panels()
    assert len(sets)==42
    m=integral(s,sets)
    n=large(s,sets)
    passed=[I for I in sets if I not in m and I not in n]
    print('fail',len(m),len(n),'passed',Counter(map(len,passed)),flush=True)
    independent(s,passed)
    out=dict(certified=passed,integral_missing=list(m.items()),slope_missing=list(n.items()),
             seconds=time.monotonic()-t)
    print(out['seconds'])
    (OUT/'core.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
