"""Finite Euler controls and pre-acceptance probabilities."""
from draws import *
import euler_support,fast,trails
import itertools,time,math
from collections import Counter

def tiny(row,key,t):
    b=row[:t+9]
    baseline=Counter(zip(b[t:],b[t+1:]))
    hist=[Counter(),Counter()]
    total=0
    for p in set(itertools.permutations(b[t+1:-1])):
        x=b[:t+1]+list(p)+b[-1:]
        if Counter(zip(x[t:],x[t+1:]))!=baseline:continue
        total+=1
        high=max(running.ranks([x])[0][t:])
        for arm,lim in enumerate([29,26]):
            if high<lim:hist[arm][hamming([b],[x])]+=1
    assert total==euler_support.trail_count(b[t:])
    for d in (False,True):
        for module in (fast,trails):
            assert module.enumerate_body(b,key,26,t,d)[1]==hist
    return [total,sum(hist[0].values()),sum(hist[1].values())]

cuts=[36,48,60,72]
def test(c,i):
    wire,key=c['wire'],c['key']
    prior=next(r for r in ledger if r['case']==i and r['key']==key)
    counts=[]
    checks=[]
    extra=None
    for j,(row,rec) in enumerate(zip(wire,prior['panels'])):
        checks.append(tiny(row,key,24))
        if not extra:
            for t in range(24,len(row)-8):
                r=fast.enumerate_body(row[:t+9],key,26,t,False)
                if sum(r[1][0].values())>1:
                    extra=[j,t,tiny(row,key,t)]
                    break
        total=euler_support.trail_count(row[24:])
        numer=sum(rec['hist'][0].values()) if rec['hist'] else total
        counts.append([total,numer]+[euler_support.trail_count(row[t:]) for t in cuts])
    denom=math.prod(x[0] for x in counts)
    p=math.prod(x[1] for x in counts)/denom
    intact=[]
    for j,t in enumerate(cuts,2):
        ways=[1]
        for x in counts:
            ways=[a*x[j]+b*(x[0]-x[j]) for a,b in zip([0]+ways,ways+[0])]
        assert sum(ways)==denom
        intact.append(sum(ways[3:])/denom)
    samplers=[samples.EulerSampler(row[24:]) for row in wire]
    rng=rng_for('W608','uniform',i)
    reject=letters=0
    hits=[0]*4
    for _ in range(1024):
        new=[b[:24]+s.draw(rng) for b,s in zip(wire,samplers)]
        reject+=hamming(wire,new)<199
        for j,t in enumerate(cuts):
            hits[j]+=sum(x[:t+1]==y[:t+1] for x,y in zip(wire,new))>=3
        letters+=max(map(max,running.ranks(new)))<29
    print(i,p,intact,hits,extra,flush=True)
    return dict(case=i,panels=counts,prob=intact,upper=p,hits=hits,reject=reject,letters=letters,
                tiny=checks,extra=extra)

if __name__=='__main__':
    start=time.process_time()
    ledger=read(OUT/'fast.json')['rows']
    records=[test(c,i) for i,c in enumerate(generate(samples.load_books(),'development',False))]
    fast.worker.stdin.close()
    assert fast.worker.wait()==0
    write(OUT/'uniform.json',dict(records=records,cpu=time.process_time()-start))
