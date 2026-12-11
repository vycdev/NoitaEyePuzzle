"""Generate realizable schedules at matched gaps and run the complete detector."""
from math import comb
from fractions import Fraction
from random import Random
from time import perf_counter
import json
import sys
import screen as sc

Q=[1,1.5,2,3,4,8]


def sampling(a,seams,q):
    num,den=Fraction(q).as_integer_ratio()
    rows=[]
    for d,mask in zip(sc.D,sc.events(a)):
        k=sc.pop(mask)
        if not k:
            continue
        pools=[[],[]]
        for i in range(24,len(a)-d):
            pools[any(i<s<=i+d for s in seams)].append(i)
        u,c=map(len,pools)
        weights=[comb(c,x)*comb(u,k-x)*num**x*den**(k-x) for x in range(k+1)]
        rows.append((d,k,pools,weights))
    return rows


def sample(rows,rng):
    while True:
        picked={}
        used=set()
        H=0
        for d,k,(inside,cross),weights in rows:
            coin=rng.randrange(sum(weights))
            for x,mass in enumerate(weights):
                coin-=mass
                if coin<0:
                    break
            H+=x
            choices=rng.sample(cross,x)+rng.sample(inside,k-x)
            if any(i in used or i+d in picked for i in choices):
                break
            used.update(choices)
            picked.update((i+d,i) for i in choices)
        else:
            return picked,H


def render(panels,plans,rng):
    while True:
        result=[]
        for a,(plan,_) in zip(panels,plans):
            body=a[:24]
            last={}
            for j in range(24,len(a)):
                if j in plan:
                    x=body[plan[j]]
                else:
                    x=rng.randrange(83)
                    while x==body[-1] or j-last.get(x,-100)<=8:
                        x=rng.randrange(83)
                assert x!=body[-1] and (last.get(x) if j-last.get(x,-100)<=8 else None)==plan.get(j)
                last[x]=j
                body.append(x)
            assert list(map(sc.pop,sc.events(body)))==list(map(sc.pop,sc.events(a)))
            result.append(body)
        if len(set().union(*result))==83:
            return result


def generate(panels,seams,tables,seed):
    rng=Random(seed)
    plans=[sample(t,rng) for t in tables]
    bodies=render(panels,plans,rng)
    H=sum(h for p,h in plans)
    assert H==sum(any(i<s<=j for s in ss) for (plan,_),ss in zip(plans,seams)
                  for j,i in plan.items())
    return bodies,H


def run(j):
    panels,seams=sc.load()
    design=sc.Design(panels,seams)
    start=perf_counter()
    tables=[sampling(a,ss,Q[j]) for a,ss in zip(panels,seams)]
    results=[]
    for i in range(256):
        seed=45630000+10000*j+10*i
        bodies,H=generate(panels,seams,tables,seed)
        rec=sc.test(design,bodies,Random(seed+1),Random(seed+2))
        results.append([H,rec['top'],int(rec['advantage']),*rec['ties_or_higher'],int(rec['call'])])
        if (i+1)%32==0:
            print(j,i+1,round(perf_counter()-start,2),flush=True)
    info=dict(q=Q[j],seconds=perf_counter()-start,fields='H peak advantage shifts shuffles call',rows=results)
    (sc.OUT/f'cases{j}.json').write_text(json.dumps(info,separators=(',',':'))+'\n')


if __name__=='__main__':
    for j in map(int,sys.argv[1:]):
        run(j)
