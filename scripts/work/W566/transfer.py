"""Estimate conditional power. Commands: transfer.py N / low / test [0 or 1]."""
import sys
import math
from bisect import bisect_right
from main import (P, FREE, L, Panel, OUT, json, time, eyes, save, rng, Counter, replay)
from local import Scan

CAL=65535
TEST=8192
MENU=[(0,0)]+[(w,k*w//6) for w in (6,12,24) for k in range(3,7)]

class Fast:
    def __init__(self,j,w,arm):
        self.j=j
        self.s=Scan(j,w)
        self.pan=Panel(w,FREE[j],arm=='low')
        self.pairs=[(d,i) for d,i in self.s.windows if d in (6,12,24)]
        self.ends=self.s.ends
        self.low=set(self.pan.move)
        self.ones=[w[i] for i in self.low if w.count(w[i])==1]
        self.others=[w[i] for i in self.low if w.count(w[i])>1]

    def prep(self,ranks):
        self.rank=[[10**9]*25 for _ in range(25)]
        for (d,k),v in self.s.table.items():
            self.rank[d][k]=ranks[v]
        self.empty=(self.rank[2][0],self.j,2,self.s.windows[0][1],0)

    def evaluate(self,b,verify=False):
        bits=b.translate(self.pan.mark)
        points=[i for i in self.pan.f if bits[i]]
        best=self.empty
        edges=0
        for a,x in enumerate(points):
            end=min(self.ends[x],x+23)
            if x+1<=end: best=min(best,(self.rank[2][bits[x+1]+1],self.j,2,x,bits[x+1]+1))
            if x-1 in self.ends: best=min(best,(self.rank[2][bits[x-1]+1],self.j,2,x-1,bits[x-1]+1))
            for z in range(a+1,len(points)):
                y=points[z]
                if y>end: break
                d=y-x+1
                k=z-a+1
                edges+=int(d==2)
                rank=self.rank[d][k]
                if rank<=best[0]: best=min(best,(rank,self.j,d,x,k))
        if verify:
            assert edges==self.pan.check(b)==replay(b,self.j)
            v=self.s.direct(b)
            assert v[1:]==best[1:] and self.rank[v[2]][v[4]]==best[0]
        return edges,best,bits

    def forced(self,r,where,k):
        slots=r.sample(where,k)
        chosen=set(slots)
        rest=[i for i in self.pan.move if i not in chosen]
        marks=self.ones[:]
        b=bytearray(self.pan.w)
        for t in range(100000):
            r.shuffle(marks)
            for i,x in zip(slots,marks): b[i]=x
            pool=self.others+marks[k:]
            r.shuffle(pool)
            for i,x in zip(rest,pool): b[i]=x
            if all(x!=y for x,y in zip(b,b[1:])):
                assert all(self.pan.mark[b[i]] for i in slots)
                return bytes(b),t+1
        raise RuntimeError('forced cap')

def setup(arm):
    panels=[Fast(j,w,arm) for j,w in enumerate(eyes())]
    scores=sorted({v for s in panels for v in s.s.table.values()})
    for s in panels: s.prep(dict(zip(scores,range(len(scores)))))
    return panels,scores

def calibrate(arm):
    t=time.perf_counter()
    panels,scores=setup(arm)
    extreme=[len(scores)]*CAL
    pooled=[0]*CAL
    result=[]
    exact=json.loads((OUT/'exact.json').read_text())[arm]
    for j,s in enumerate(panels):
        r=rng('transfer-'+arm,j)
        h=exact['panels'][j]['hist']
        counts=[0]*len(h)
        windows={(d,i):[0]*(d+1) for d,i in s.pairs} if arm=='low' else {}
        for a in range(CAL):
            b=s.pan.draw(r)
            e,x,bits=s.evaluate(b,a%1024==0)
            counts[e]+=1
            pooled[a]+=e
            extreme[a]=min(x[0],extreme[a])
            for (d,i),hist in windows.items():
                hist[bits[i:i+d].count(1)]+=1
        # Sup of empirical CDF deviations from the conditional placement law.
        ks=max(abs(sum(counts[:k])/CAL-sum(h[:k])/sum(h)) for k in range(1,len(h)+1))
        result.append(dict(edges=counts,ks=ks,tries=s.pan.tries,
                           windows=[[d,i,h] for (d,i),h in windows.items()]))
        print(arm,P[j],ks,time.perf_counter()-t,flush=True)
    dist=Counter(extreme)
    # First failing sorted draw under inclusive plus-one calibration.
    first_bad=sorted(extreme)[math.floor((CAL+1)*.0125)-1]
    assert all((bisect_right(sorted(extreme),k)+1<=.0125*(1+CAL))==(k<first_bad) for k in [first_bad-1,first_bad])
    receipt=dict(arm=arm,panels=result,pooled=sorted(Counter(pooled).items()),
                 extreme=sorted(dist.items()),first_bad=first_bad,score=str(scores[first_bad]),
                 seconds=time.perf_counter()-t)
    (OUT/('transfer_'+arm+'.json')).write_text(json.dumps(receipt,separators=(',',':'))+'\n')
    print(arm,first_bad,receipt['score'])

def measure(part):
    t=time.perf_counter()
    panels,scores=setup('low')
    reference=[json.loads((OUT/('transfer_'+arm+'.json')).read_text()) for arm in ['N','low']]
    cut=min(m['first_bad'] for m in reference)
    for m in reference:
        total=0
        for rank,n in m['extreme']:
            total+=n
            assert (rank<m['first_bad'])==((total+1)/(CAL+1)<=.0125)
        assert total==CAL
    oracle=[{(d,i):h for d,i,h in row['windows']} for row in reference[1]['panels']]
    exact=json.loads((OUT/'exact.json').read_text())
    means=[row['mean'] for row in exact['N']['panels']]
    results=[]
    for d,k in MENU[part::2]:
        opts=[(s.j,i,[x for x in range(i,i+d) if x in s.low]) for s in panels for w,i in s.pairs
              if w==d and len(s.ones)>=k and sum(x in s.low for x in range(i,i+d))>=k]
        info=dict(width=d,k=k,starts=len(opts),by_panel=dict(Counter(j for j,_,_ in opts)))
        results.append(info)
        if d and not opts: continue
        r=rng(f'transfer-{d}-{k}')
        counts=Counter()
        for a in range(TEST):
            target,i,where=r.choice(opts) if d else (-1,None,None)
            total=above=0
            best=(10**9,)
            for j,s in enumerate(panels):
                if j==target:
                    b,tries=s.forced(r,where,k)
                    counts['proposals']+=tries
                else:
                    b=s.pan.draw(r)
                e,x,bits=s.evaluate(b,a%256==0)
                total+=e
                above+=e>means[j]
                best=min(best,x)
                if j==target:
                    m=sum(bits[i:i+d])
                    assert m>=k
                    counts['marked']+=m
                    counts['oracle']+=int((1+sum(oracle[j][d,i][m:]))/(1+CAL)<=.05)
            counts['pooled']+=int(total>=exact['cut'] and above>=5)
            if best[0]<cut:
                counts['scan']+=1
                _,u,w,start,_=best
                if u==target:
                    counts['panel']+=1
                    counts['located']+=int(2*(min(start+w,i+d)-max(i,start))>=d)
        info.update(n=TEST,counts=dict(counts))
        print(info,flush=True)
        save('transfer_test'+str(part),dict(cells=results,seconds=time.perf_counter()-t))
    save('transfer_test'+str(part),dict(cells=results,seconds=time.perf_counter()-t))

if __name__=='__main__':
    if sys.argv[1]=='test': measure(int(sys.argv[2]))
    else: calibrate(sys.argv[1])
