"""Allow the same hidden PM calls on both panels, with a varying clock."""
from collections import Counter
import itertools
from math import prod
from random import Random
from common import P,G,DM,decks,wires,zpair,run,save


def merge(q,p,g,m):
    left=Counter({0:1})
    right=Counter({-q[-1]%p:1})
    powers=[pow(g,k,p) for k in range(1,m+1)]
    reciprocal=[pow(u,-1,p) for u in powers]
    for i in range(5):
        d=Counter()
        for x,v in left.items():
            for a in powers: d[(x+q[i])*a%p]+=v
        left=d
    for i in reversed(range(5,11)):
        d=Counter()
        for x,v in right.items():
            for a in reciprocal: d[(x*a-q[i])%p]+=v
        right=d
    assert sum(left.values())==m**5 and sum(right.values())==m**6
    value=sum(v*right[x] for x,v in left.items())
    # Independent factorization of c25..28 and c33..36 joined over
    # the summed length of 5 gaps through c29..32, where q vanishes.
    assert q[4:8]==[0]*4
    low=Counter()
    high=Counter()
    for a,b,c in itertools.product(range(1,m+1),repeat=3):
        low[(q[0]*pow(g,a+b+c,p)+q[1]*pow(g,b+c,p)+q[2]*pow(g,c,p)+q[3])%p]+=1
        high[(-q[8]-q[9]*pow(g,-a,p)-q[10]*pow(g,-a-b,p)-q[11]*pow(g,-a-b-c,p))%p]+=1
    mid=Counter(map(sum,itertools.product(range(1,m+1),repeat=5)))
    alt=sum(v*w*high[x*pow(g,h,p)%p] for x,v in low.items() for h,w in mid.items())
    assert value==alt
    return value


def controls():
    rng=Random(707)
    jobs=[]
    ref=[]
    nmerge=0
    for p in (89,167,251,409,1009):
        for i in range(8):
            g=rng.randint(1,p-1)
            q=[rng.randint(-80,80) for _ in range(12)]
            q[4:8]=[0]*4
            if i==0: q=[0]*12
            brute=0
            for gaps in itertools.product((1,2),repeat=11):
                x=0
                for a,d in zip(q,gaps): x=(x+a)*g**d%p
                brute+=(x+q[-1])%p==0
            assert merge(q,p,g,2)==brute
            nmerge+=2**11
            n,m=3,3
            f=[rng.randint(1,p-1) for _ in range(n)] if i else [pow(g,-1,p)]*n
            ratio=rng.randrange(2,p)
            for scale in (1,82):
                jobs.append([p,g,ratio,scale,n,m]+f)
                row=[]
                for k in range(1,m+1):
                    raw=hits=0
                    for sched in itertools.product(range(1,k+1),repeat=n):
                        coeff=[1]
                        for z,d in zip(f,sched): coeff.append(coeff[-1]*z*g**d%p)
                        for x in range(1,p):
                            trace=[x*a%p for a in coeff]
                            diffs=[v*(ratio-1)*pow(scale,-1,p)%p for v in trace]
                            bound=(p-1)//81 if scale==1 else (p-2)//82
                            raw+=all(min(v,p-v)<=bound for v in diffs)
                            quant=lambda u: round(81*u/p) if scale==1 else u%82
                            hits+=all(quant(v)==quant(v*ratio%p) for v in trace)
                    row.extend([raw,hits])
                ref.append(row)
    got,_=run('stride',jobs)
    assert got==ref
    return dict(premerge_schedules=nmerge,difference_cases=len(jobs))


def main():
    ctrl=controls()
    data,_=wires()
    bank=decks()
    paths={'additive':([1]*11,0)}
    first={}
    for code in ('label','D9','D'):
        B=None if code=='label' else bank[code][0]
        a,b=zpair(data,B,code,25,37)
        q=[y-x for x,y in zip(a,b)]
        ratio=prod(b)*pow(prod(a),-1,P)%P
        assert ratio!=1
        x,y=1,1
        for u,v in zip(a,b):
            x=x*G*u%P
            y=y*G*v%P
        assert ratio==y*pow(x,-1,P)%P
        first[code]=dict(ratio=ratio,additive={m:merge(q,P,G,m) for m in (2,4,8)})
        common,other=zpair(data,B,code,38,49)
        assert common==other
        paths[code]=common,ratio
    print(ctrl,first,flush=True)
    jobs={}
    for k,(f,r) in paths.items():
        for d,scale in zip(DM,(1,82)):
            jobs[k+'/'+d]=[P,G,r,scale,11,8]+f
    got,t=run('stride',jobs.values())
    result={}
    for k,row in zip(jobs,got):
        result[k]=dict(bounds=row[::2],ratio_pass=None if k.startswith('additive') else row[1::2])
    print(t,result)
    save('stride',dict(controls=ctrl,mergers=first,counts_by_max_stride_1_to_8=result,seconds=t))


if __name__=='__main__': main()
