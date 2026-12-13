"""Conditional pseudo-label sampling, with two independently built preference orders."""
from common import OUT,TMP,t,CELLS
from stats635 import holm
from math import lcm
import hashlib,json,time,random,sys,statistics
from collections import defaultdict
MULT=lcm(*range(1,35))
B=9999

def preferences(c,r):
    freq=[sorted([c[a],c[b]]) for a,b in t.PAIRS]
    ans=[]
    for p in t.select(r):
        x,y=freq[p]
        rank=sorted(range(t.D),key=lambda q:(abs(x-freq[q][0])+abs(y-freq[q][1]),abs(r[p]-r[q]),q))
        # At most 195 (FI) aliases and at most 33 used alternatives.
        ans.append((p,rank[:229]))
    return ans

def checkorder(c,r):
    by=defaultdict(list)
    for j,(a,b) in enumerate(t.PAIRS):
        by[min(c[a],c[b]),max(c[a],c[b])].append(j)
    top=sorted(zip((-x for x in r),range(t.D)))[:34]
    ans=[]
    for neg,p in top:
        x,y=sorted(c[v] for v in t.PAIRS[p])
        buckets=defaultdict(list)
        for (u,v),qs in by.items():
            buckets[abs(u-x)+abs(v-y)].extend(qs)
        ranks=[]
        for d in sorted(buckets):
            ranks.extend(sorted(buckets[d],key=lambda q:(abs(r[q]+neg),q)))
            if len(ranks)>=229: break
        ans.append((p,ranks[:229]))
    return ans

def fast(order,labels):
    ans=[]
    used=set()
    pairs=t.PAIRS
    for p,rank in order:
        a,b=pairs[p]
        if labels[a]!=labels[b]: continue
        for q in rank:
            u,v=pairs[q]
            if labels[u]!=labels[v] and q not in used:
                ans.append((p,q))
                used.add(q)
                break
        else: raise AssertionError
    return ans

def alternate(order,labels):
    # Encode alias flags by all combinations in each pool.
    where=defaultdict(list)
    aliases=set()
    for b,s in enumerate(labels):
        for a in where[s]: aliases.add(a*(165-a)//2+b-a-1)
        where[s].append(b)
    unavailable=aliases.copy()
    result=[]
    for p,rank in order:
        if p in aliases:
            q=next(j for j in rank if j not in unavailable)
            result.append((p,q))
            unavailable.add(q)
    return result

def analyze(tag):
    tic=time.monotonic()
    totals={h:[0]*(B+1) for h in 'BCE'}
    rows=json.loads((OUT/(tag+'.json')).read_text())['rows']
    for i,line in enumerate((TMP/(tag+'.jsonl')).open()):
        key,v=json.loads(line)
        g=t.rng('placebo-'+tag,i)
        orders={}
        for z in 'AD':
            order=preferences(*v[z])
            assert order==checkorder(*v[z])
            orders[z]=order
        for k in range(B+1):
            labels=g.sample(key,83) if k else key
            for z,arms in [('A','BC'),('D','E')]:
                chosen=fast(orders[z],labels)
                if k==0 or k%100==0: assert chosen==alternate(orders[z],labels)
                if not k: assert chosen==[tuple(x[:2]) for x in rows[i][z]]
                if not chosen: continue
                for h in arms:
                    r=v[h][1]
                    totals[h][k]+=sum(r[p]-r[q] for p,q in chosen)*(MULT//len(chosen))
        if i%16==15: print(tag,i+1,time.monotonic()-tic,flush=True)
    assert i==63
    scale=64*MULT*199
    data={}
    for h,(obs,*ref) in totals.items():
        ref.sort()
        ge=sum(x>=obs for x in ref)
        data[tag+'-'+h]=dict(observed=obs/scale,expected=statistics.mean(ref)/scale,
               quantiles=[ref[q]/scale for q in (249,4999,9749)],p=(1+ge)/(B+1),ge=ge)
    return data,time.monotonic()-tic

if __name__=='__main__':
    tests={}
    times={}
    for tag in CELLS:
        data,times[tag]=analyze(tag)
        tests.update(data)
    holm(tests)
    print(json.dumps(tests))
    (OUT/'placebo.json').write_text(json.dumps(dict(seconds=times,tests=tests),indent=1)+'\n')
