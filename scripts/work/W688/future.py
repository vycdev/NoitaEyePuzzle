"""First reachable precision differences, with no additional Eye positions."""
from math import gcd,prod
import time
from replay import A,P,S,STOP,pick,ii,save
from census import cut,other_cut

L=P-1
# Two coprime factors for projected log tables.
F=(2*9*7*11*31,151*331)
assert prod(F)==L and gcd(*F)==1
assert all(pow(A,L//q,P)!=1 for q in (2,3,7,11,31,151,331))
assert pow(A,L,P)==1


def table(f):
    v=1
    step=pow(A,L//f,P)
    d={}
    for i in range(f):
        d[v]=i
        v=v*step%P
    assert len(d)==f and v==1
    return d


T1,T2=map(table,F)
a,b=F
ca=b*pow(b,-1,a)
cb=a*pow(a,-1,b)
inv=pow(S,-1,P)


def index(x):
    y=x*inv%P
    n=(ca*T1[pow(y,b,P)]+cb*T2[pow(y,a,P)])%L
    # Certifies a unique exponent in 0..L-1 under the verified order.
    assert S*pow(A,n,P)%P==x
    return n


def delay(e,stop,i,period):
    # d=e-stop mod L, d=83-i mod period, d>0.
    z=(e-stop-1)%L+1
    if not period:
        return z
    diff=83-i-z
    g=gcd(period,L)
    if diff%g:
        return None
    h=period//g
    return z+L*((diff//g*pow(L//g,-1,h))%h)


def direct(e,stop,i,period):
    # Independent check: cycle the exceptional draw through every possible phase.
    z=e-stop
    if z<=0:
        z+=L
    if not period:
        return z
    start=(z-1)%period
    phase=start
    while 82-phase!=i:
        phase=(phase+L)%period
        z+=L
        if phase==start:
            return None
    return z


def controls():
    tested=0
    for m in (82,83):
        for stop in STOP:
            for i in range(1,83):
                for e in (stop,0,L-1,stop+83-i,(stop+83-i-L)%L):
                    d=delay(e,stop,i,m)
                    assert d==direct(e,stop,i,m)
                    if e==stop+83-i:
                        assert d==83-i
                    if d:
                        assert (stop+d)%L==e and 82-(d-1)%m==i
                    tested+=1
    return tested


def earliest(rule,ref):
    wins={(stop,m):None for stop in STOP for m in (0,82,83)}
    edges=0
    unique={}
    checks=0
    for i in range(1,83):
        for j in range(1,i+1):
            t=cut(i,j,rule)
            u=other_cut(i,j,ref)
            assert t==other_cut(i,j,rule) and u==cut(i,j,ref)
            for x in range(min(t,u),max(t,u)):
                if x not in unique:
                    unique[x]=index(x)
                e=unique[x]
                edges+=1
                for key in wins:
                    stop,m=key
                    d=delay(e,stop,i,m)
                    assert d==direct(e,stop,i,m)
                    checks+=1
                    if d is not None:
                        record=(d,i,x)
                        if wins[key] is None or record<wins[key]:
                            wins[key]=record
    results=[]
    for (stop,m),(d,i,x) in wins.items():
        pre=pow(A,stop+d-1,P)*S%P
        assert ii.advance(pre)==x
        if m:
            assert 82-(d-1)%m==i
        a1=pick(x,i,rule)
        b1=pick(x,i,ref)
        assert a1!=b1 and a1==ii.pick(x,i,rule) and b1==ii.pick(x,i,ref)
        # One-step planted disagreement on the width in the certificate.
        assert delay(index(x),index(pre),i,0)==1
        results.append(dict(stop=stop,period=m,after=d,width=i+1,pre=pre,post=x,
                            adapter=a1,reference=b1))
    return dict(adapter=rule,ref=ref,bins=edges,post_states=len(unique),phase_checks=checks,
                earliest=results)


if __name__=='__main__':
    a0=time.monotonic()
    report=dict(controls=controls(),runs=[])
    for rule,ref in [('R','exact'),('T','floor'),('F','exact')]:
        v=earliest(rule,ref)
        report['runs'].append(v)
        print(rule,v['post_states'],[(d['stop'],d['period'],d['after'],d['width']) for d in v['earliest']],flush=True)
    report['elapsed_s']=time.monotonic()-a0
    save('future.json',report)
