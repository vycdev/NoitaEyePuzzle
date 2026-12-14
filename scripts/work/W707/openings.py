"""Paired histories when the panels need not start the split in one state."""
from collections import Counter
import itertools
from math import prod
from random import Random
from common import P,G,DM,FB,decks,wires,zpair,run,job,save
from difference import bound
from masks import bands,parse,plus


def windows(data,bank):
    # For every earlier start compute all later endpoints in c2..24 at once.
    # An empty prefix stays empty. Final length-one windows cannot force equality.
    streams={'additive':[G]*22}
    for code in ('label','D9','D'):
        B=None if code=='label' else bank[code][0]
        a,b=zpair(data,B,code,2,24)
        assert a==b
        streams[code]=[G*z for z in a]
    indices={}
    for (name,slopes),dm,t in itertools.product(streams.items(),DM,range(2,24)):
        indices[name,dm,t]=tuple([P,bound(P,dm),25-t]+slopes[t-2:])
    tests=list(dict.fromkeys(indices.values()))
    values,sec=run('difference',tests)
    lookup=dict(zip(tests,values))
    out={}
    for name,dm in itertools.product(streams,DM):
        by_t=[lookup[indices[name,dm,t]] for t in range(2,24)]+[[2*bound(P,dm)]]
        forced=[next((j+1 for j,c in enumerate(row) if not c),None) for row in by_t]
        lengths={}
        for fs in (1,3):
            start=max(2,fs)
            # If the bands are still nonempty for the full remaining suffix,
            # this suffix length must be strictly exceeded.
            longest=max((x-1 if x else 25-t) for t,x in enumerate(forced,2) if t>=start)
            lengths['c'+str(fs)]=longest+1 if longest<25-start else None
        out[name+'/'+dm]=dict(length=lengths,first_forcing_length_by_start=forced,
                              counts_by_start=by_t)
    return dict(unique_tests=len(tests),seconds=sec,results=out)


def relation(a,b,p,g,f):
    # a,b start at c30. u38 = A*u30 + B. Force equality by adjusting W's u30.
    if f==2:
        r=prod(a[:8])*pow(prod(b[:8]),-1,p)%p
    else:
        r=sum((x-y)*pow(g,f-i,p) for i,(x,y) in enumerate(zip(a[:8],b[:8])))%p
    x=y=1
    for i in reversed(range(8)):
        x=x*pow(g,-1,p)%p
        y=y*pow(g,-1,p)%p
        if f==2:
            x=x*pow(a[i],-1,p)%p
            y=y*pow(b[i],-1,p)%p
        else:
            x=(x-a[i]*pow(g,f,p))%p
            y=(y-b[i]*pow(g,f,p))%p
    assert (y*pow(x,-1,p)%p if f==2 else (y-x)%p)==r
    return r


def pair_count(p,g,f,e,w):
    # Literal all-pairs small-prime oracle: join on equal u38 and three bins.
    def history(z,s):
        u=[]
        for a in z:
            v=s*g%p
            u.append(v)
            s=(v+a,v+g*a,v*a)[f]%p
            if s==0: return None
        return u
    tab=[[history(z,s) for s in range(1,p)] for z in (e,w)]
    cnt=[0,0]
    for x,y in itertools.product(*tab):
        if not x or not y or x[13]!=y[13]: continue
        cnt[0]+=all(round(81*x[j]/p)==round(81*y[j]/p) for j in (5,6,7))
        cnt[1]+=all((x[j]-y[j])%82==0 for j in (5,6,7))
    return cnt


def add_count(p,g,f,e,w):
    # Return zeros immediately if any pair of unity-slope bins is disjoint.
    # Small controls may continue through exact legality on the surviving bins.
    r=relation(e[5:],w[5:],p,g,f)
    out={}
    for k,d in enumerate(DM):
        delta=[r*pow(g,j,p)%p for j in range(3)]
        clips=[list(bands(p,u,k)) for u in delta]
        banned=[t for t,q in enumerate(clips,30) if not q]
        if p==P:
            independent=[t for t,v in enumerate(delta,30) if
                         (min(v,p-v)>bound(p,d) if not k else v%82!=0 and (p-v)%82!=0)]
            assert set(independent)<=set(banned)
            if independent:
                out[d]=dict(count=0,impossible=independent)
                continue
        if banned:
            out[d]=dict(count=0,impossible=banned)
            continue
        assert p<=8191,'need full additive path intersection'
        count=0
        for lo,hi in clips[0]:
            for u in range(lo,hi):
                if not u or (u+r)%p==0: continue
                ok=True
                for z,v in ((e,u),(w,(u+r)%p)):
                    s=v*pow(g,-1,p)%p
                    for a in reversed(z[:5]):
                        s=(s-a*g**f)*pow(g,-1,p)%p
                        if not s: ok=False
                    for j,a in enumerate(z[5:]):
                        if z is e and j<3 and not any(l<=v<h for l,h in clips[j]): ok=False
                        v=g*(v+a*g**f)%p
                        if not v: ok=False
                count+=ok
        out[d]=dict(count=count)
    return out


def mul_counts(cases):
    # Absorb ratio into a fake common-start step before the three sites.
    # No zeros occur with mul and the parameterization is bijective.
    left=[]; right=[]; ratios=[]
    for p,g,e,w in cases:
        r=relation(e[5:],w[5:],p,g,2)
        ratios.append(r)
        left.append(plus(job([[1]+e[5:8],[r]+w[5:8]],'mul',1,p,g),[1,2,3]))
        right.append([p,g]+e[5:13]+w[5:13])
    a,dt=run('sparse',left)
    b,rt=run('short',right)
    out=[]
    for r,v,y in zip(ratios,a,b):
        cnt=parse(v,3)
        assert [r,cnt[7],cnt[15]]==y
        out.append(dict(ratio=r,R=cnt[7],mod=cnt[15]))
    return out,[dt,rt]


def tiny():
    rng=Random(707)
    cases=[]
    for p in (89,127,167,251):
        for j in range(12):
            g=rng.randrange(1,p)
            a,b=[[rng.randint(1,83) for _ in range(25)] for _ in range(2)]
            b[4:8]=a[4:8]
            b[12:]=a[12:]
            if not j: b=a[:]
            cases.append((p,g,a,b))
    mult,_=mul_counts(cases)
    checks=0
    for i,(p,g,a,b) in enumerate(cases):
        for f in (0,1,2):
            cert=mult[i] if f==2 else add_count(p,g,f,a,b)
            actual=[cert[d] if f==2 else cert[d]['count'] for d in DM]
            assert actual==pair_count(p,g,f,a,b)
            checks+=(p-1)**2
    return dict(tests=3*len(cases),pairs=checks)


def main():
    ctrl=tiny()
    bank=decks()
    data,_=wires()
    short={}
    cases=[]
    codes=('label','D9','D')
    for code in codes:
        B=None if code=='label' else bank[code][0]
        a,b=zpair(data,B,code)
        cases.append((P,G,a,b))
        for f in (0,1):
            short[code+'/'+FB[f]]=add_count(P,G,f,a,b)
    mult,t=mul_counts(cases)
    for code,v in zip(codes,mult): short[code+'/mul']=v
    print(ctrl,short,t,flush=True)
    opening=windows(data,bank)
    print(opening['unique_tests'],opening['seconds'],{k:v['length'] for k,v in opening['results'].items()})
    save('openings',dict(controls=ctrl,opening=opening,short=short,short_seconds=t))


if __name__=='__main__': main()
