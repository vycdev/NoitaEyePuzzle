"""Finite conditional test of return avoidance given the lag-two count."""
import itertools
from collections import Counter, defaultdict
from fractions import Fraction
from math import gcd
import time
from transfer import eligible
from verify import read
import main as m


def units(row,mask,phase,start):
    # Consecutive mutable cells stay in a block even when a masked cell
    # inside is fixed. Two different mutable blocks are at distance >=7.
    groups = defaultdict(list)
    for i in range(start,len(row)):
        q,r = divmod(i-start-phase,12)
        if r<6 and not mask[i]:
            groups[q].append(i)
    at = {i:g for g,L in groups.items() for i in L}
    tests = defaultdict(list)
    for i in range(start,len(row)):
        for j in range(i+2,min(len(row),i+7)):
            if any(mask[i:j+1]):
                continue
            keys = {at[x] for x in range(i,j+1) if x in at}
            assert len(keys)<=1
            g = next(iter(keys),None)
            tests[g].append((i,j))
    return groups,tests


def hits(row,tests):
    twos = other = n = 0
    prod = 1
    for i,j in tests:
        if row[i]==row[j] and row[i] not in row[i+1:j]:
            if j-i==2:
                twos += 1
            else:
                n += 1
                other += 7-(j-i)
                prod *= (j-i-1)*3
    return twos,other,n,prod


def local(row,sites,tests):
    original = tuple(row[i] for i in sites)
    tallies = Counter()
    a,b = max(0,sites[0]-1),sites[-1]+2
    for t in set(itertools.permutations(original)):
        for i,x in zip(sites,t):
            row[i]=x
        if m.legal(row[a:b]):
            tallies[hits(row,tests)]+=1
    for i,x in zip(sites,original):
        row[i]=x
    degree = max(h for _,_,h,_ in tallies)
    res = defaultdict(lambda:[0,0])
    for (x,y,h,r),cnt in tallies.items():
        res[x,y][0]+=cnt
        res[x,y][1]+=cnt*r*20**(degree-h)
    return res


def direct(row,mask,start):
    last = {}
    counts = Counter()
    for j in range(start,len(row)):
        if mask[j]:
            last.clear()
            continue
        x=row[j]
        d=j-last.get(x,-10)
        if 2<=d<=6:
            counts[d]+=1
        last[x]=j
    return sum(counts.values()),counts[2],sum((7-k)*v for k,v in counts.items() if k>2),counts


def norm(v):
    den = sum(v.values())
    return {k:Fraction(x,den) for k,x in v.items()}


def law(rows,masks,phase,start):
    target = fixed = base = obs = blocks = 0
    factors = []
    for row,mask in zip(rows,masks):
        _,a,b,_ = direct(row,mask,start)
        target+=a
        obs+=b
        groups,tests=units(row,mask,phase,start)
        x,y,_,_ = hits(row,tests[None])
        fixed+=x
        base+=y
        for g,sites in groups.items():
            blocks+=1
            block = local(row,sites,tests[g])
            if len(block)==1:
                x,y = next(iter(block))
                fixed+=x
                base+=y
            else:
                factors.append(block)
    dist = {(fixed,base):(1,1)}
    for factor in factors:
        update = defaultdict(lambda:[0,0])
        for (x,y),(a,b) in factor.items():
            for (j,k),(u,v) in dist.items():
                if x+j<=target:
                    z = update[x+j,y+k]
                    z[0]+=a*u
                    z[1]+=b*v
        dist=update
    laws = [norm({y:z[i] for (x,y),z in dist.items() if x==target}) for i in [0,1]]
    assert all(obs in p for p in laws)
    return laws,dict(blocks=blocks,variable=len(factors),lag2=target,fixed2=fixed,T=obs,fixedT=base)


def brute(row,mask,phase,start):
    group = defaultdict(list)
    for i in range(start,len(row)):
        k=i-start-phase
        if not mask[i] and k%12<6:
            group[k//12].append(i)
    options = [set(itertools.permutations(row[i] for i in sites)) for sites in group.values()]
    base = direct(row,mask,start)[1]
    a,b = Counter(),Counter()
    for comb in itertools.product(*options):
        alt=row.copy()
        for sites,vals in zip(group.values(),comb):
            for i,v in zip(sites,vals):
                alt[i]=v
        if not m.legal(alt):
            continue
        _,twos,t,counts = direct(alt,mask,start)
        if twos==base:
            a[t]+=1
            w=Fraction(1)
            for d,n in counts.items():
                w*=Fraction(3*(d-1),20)**n
            b[t]+=w
    return [norm(a),norm(b)]


def tiny():
    rng=m.stream('exact',0)
    for i in range(120):
        row=[0]
        for j in range(15):
            row.append(rng.choice([x for x in range(5) if x!=row[-1]]))
        mask=[rng.random()<.1 for _ in row] if i%2 else [False]*16
        phase=(i//2)%12
        assert law([row],[mask],phase,1)[0]==brute(row,mask,phase,1)


def measure(pair,obs,direction):
    order=sorted(pair[0],reverse=direction==1)
    p,q = pair[::1 if not direction else -1]
    cum=size=power=0
    for x in order:
        cum+=p[x]
        if x==obs:
            tail=cum
        if cum<=Fraction(1,20):
            size=cum
            power+=q[x]
    return dict(p=float(tail),size=float(size),power=float(power),
                mean=float(sum(x*p[x] for x in order)))


def run():
    eligible()
    start=time.perf_counter()
    tiny()
    print('tiny',time.perf_counter()-start,flush=True)
    rows=m.eye()
    report={}
    tests=[]
    for view in ('full','masked'):
        masks = m.MASK if view=='masked' else [[0]*len(r) for r in rows]
        primary=read('eye')[view]['obs']
        report[view]=[]
        for phase in range(12):
            laws,rec=law(rows,masks,phase,24)
            assert rec['lag2']==primary[0]+primary[5]
            assert rec['T']==sum(x*w for x,w in zip(primary,(0,4,3,2,1)*2))
            for i,k in enumerate(['U','R']):
                rec[k]=measure(laws,rec['T'],i)
                tests.append(rec[k])
            report[view].append(rec)
        print(view,time.perf_counter()-start,flush=True)
    adj=0
    for i,r in enumerate(sorted(tests,key=lambda x:x['p'])):
        adj=min(1,max(adj,r['p']*(len(tests)-i)))
        r['holm']=adj
    m.save('exact',report)
    for view,v in report.items():
        for k in ['U','R']:
            print(view,k,[(key,min(z[k][key] for z in v),max(z[k][key] for z in v))
                          for key in ['mean','p','holm','power']])


if __name__=='__main__':
    run()
