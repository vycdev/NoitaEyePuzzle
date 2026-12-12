"""Uniform reinsertion of the single-use symbols within each movable segment."""
from itertools import groupby, combinations
from functools import lru_cache
from math import comb
from main import (P, FREE, Counter, Panel, eyes, save, rng, synthetic, plant,
                  replay, legal, time)
from exact import mean,tail,combine

def law(m,g,h):
    if not m:
        assert not h
        return [1]
    d=[0]*m
    for t in range(max(h,1),min(g,m)+1):
        d[m-t]=comb(g-h,t-h)*comb(m-1,t-1)
    assert sum(d)==comb(m-h+g-1,g-1)
    while not d[-1]: d.pop()
    return d

def walk(m,prefix,body,suffix):
    @lru_cache(None)
    def step(rem,i,mark):
        if not rem and i==len(body):
            return Counter({0:1}) if mark or (body[i-1] if i else prefix)!=suffix else Counter()
        out=Counter()
        if rem:
            out.update({k+mark:v for k,v in step(rem-1,i,True).items()})
        if i<len(body) and (mark or (body[i-1] if i else prefix)!=body[i]):
            out.update(step(rem,i+1,False))
        return out
    d=step(m,0,False)
    step.cache_clear()
    return [d[i] for i in range(max(d)+1)]

class Gap:
    def __init__(self,w,lo,hi):
        self.lo=lo
        self.hi=hi
        self.body=[x for x in w[lo:hi] if w.count(x)>1]
        self.ones=[x for x in w[lo:hi] if w.count(x)==1]
        self.m=len(self.ones)
        self.g=len(self.body)+1
        left=w[lo-1] if lo else -1
        right=w[hi] if hi<len(w) else -2
        self.need=[a==b for a,b in zip([left]+self.body,self.body+[right])]
        self.extra=self.m-sum(self.need)
        self.hist=law(self.m,self.g,sum(self.need))
        assert self.hist==walk(self.m,left,self.body,right)
        self.mobile=self.m if sum(self.hist)>1 else 0

    def draw(self,r):
        # Stars and bars on free marks, then give mandatory gaps one each.
        ends=sorted(r.sample(range(self.extra+self.g-1),self.extra))
        amounts=list(map(int,self.need))
        for k,pos in enumerate(ends):
            amounts[pos-k]+=1
        ones=self.ones[:]
        r.shuffle(ones)
        out=[]
        for i,k in enumerate(amounts):
            out.extend(ones.pop() for _ in range(k))
            if i<len(self.body): out.append(self.body[i])
        return out

def segments(w,pan):
    return [Gap(w,cells[0],cells[-1]+1) for _,g in groupby(enumerate(pan.move),lambda x:x[1]-x[0])
            for cells in [[v for i,v in g]]]

def tiny():
    n=0
    for g in range(1,8):
        for h in range(g+1):
            for m in range(h,9):
                d=Counter()
                for slots in combinations(range(g+m-1),m):
                    occupied={x-i for i,x in enumerate(slots)}
                    if set(range(h))<=occupied: d[m-len(occupied)]+=1
                assert [d[i] for i in range(max(d)+1)]==law(m,g,h)
                n+=1
    return n

def check(wires,tag,i,n):
    obs=[replay(w,j) for j,w in enumerate(wires)]
    score=sum(obs)
    res={'score':score}
    for arm in ['N','low']:
        r=rng('order-'+tag+'-'+arm,i)
        panels=[]
        samples=[]
        for j,(w,f) in enumerate(zip(wires,FREE)):
            pan=Panel(w,f,arm=='low')
            pieces=segments(w,pan)
            laws=[g.hist for g in pieces]
            hist=combine(laws,[0]*len(laws))[0]
            assert hist[obs[j]]
            samples.append([])
            for k in range(n):
                b=bytearray(w)
                for g in pieces:
                    b[g.lo:g.hi]=bytes(g.draw(r))
                b=bytes(b)
                s=pan.score(b)
                assert legal(b) and hist[s]
                if tag=='eye' or k==0:
                    assert pan.check(b)==replay(b,j)
                    for g in pieces:
                        v=b[g.lo:g.hi]
                        assert sorted(v)==sorted(w[g.lo:g.hi])
                        assert [x for x in v if not pan.mark[x]]==g.body
                samples[-1].append(s)
            panels.append(dict(hist=hist,mobile=sum(g.mobile for g in pieces),
                               mean=float(mean(hist)),segments=len(pieces),sample=sum(samples[-1])/n))
        hs=[p['hist'] for p in panels]
        pooled=combine(hs,[0]*9)[0]
        dist=list(map(sum,zip(*samples)))
        res[arm]=dict(p=(1+sum(s>=score for s in dist))/(1+n),exact=float(tail(pooled,score)),
                      mean=float(mean(pooled)),sample=sum(dist)/n,mobile=sum(t['mobile'] for t in panels),
                      min=next(i for i,v in enumerate(pooled) if v),max=len(pooled)-1)
        if tag=='eye':
            res[arm].update(panels=panels,hist=pooled)
        if arm=='N':
            res['breadth']=sum(v*n>sum(d) for v,d in zip(obs,samples))
            res['exact_breadth']=sum(v>mean(h) for v,h in zip(obs,hs))
    for k,b,key in [('p','breadth','call'),('exact','exact_breadth','exact_call')]:
        u,v=sorted(res[a][k] for a in ('N','low'))
        res[key]=u<=.025 and v<=.05 and res[b]>=5
    return res

if __name__=='__main__':
    t=time.perf_counter()
    runs=[]
    tests=tiny()
    for i in range(24):
        pos,neg=plant(synthetic(i)[0],i)
        d={k:check(w,k,i,199) for k,w in [('pos',pos),('neg',neg)]}
        runs.append(d)
        print(i,d['pos']['call'],d['neg']['call'],flush=True)
    calls=[sum(d[k]['call'] for d in runs) for k in ('pos','neg')]
    eye=check(eyes(),'eye',0,999)
    save('gaps',dict(calls=calls,tiny=tests,trials=runs,eye=eye,seconds=time.perf_counter()-t))
    print(calls,[(k,{x:y for x,y in eye[k].items() if x not in ('panels','hist')}) for k in ('N','low')])
