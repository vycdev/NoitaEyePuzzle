"""Summarize matched cases and independently score their paths and controls."""
import csv
import json
from math import sqrt
from random import Random
from time import perf_counter
import screen as sc
import matched
import replay
import recast


def interval(k,n):
    z=1.959963984540054
    f=k/n
    center=(f+z*z/(2*n))/(1+z*z/n)
    r=z*sqrt(f*(1-f)/n+z*z/(4*n*n))/(1+z*z/n)
    return [max(0,center-r),min(1,center+r)]


def counts(a):
    pairs=[]
    for i,x in enumerate(a):
        if i>=24 and x in a[i+1:i+9]:
            pairs.append((i,a.index(x,i+1,i+9)))
    return pairs


def direct(panels,lines):
    paths=list(map(counts,panels))
    stats=[]
    H=0
    for w in [0,6,7]:
        values=[]
        for d in sc.D:
            if w and d>=w:
                continue
            k=x=c=n=0
            for b,(a,L) in enumerate(zip(panels,lines)):
                def boundary(i,j):
                    return i//w!=j//w if w else L[i]!=L[j]
                n+=len(a)-24-d
                c+=sum(boundary(i,i+d) for i in range(24,len(a)-d))
                for i,j in paths[b]:
                    if j-i==d:
                        k+=1
                        x+=boundary(i,j)
            if not w:
                H+=x
            values.append((x-k*c/n)/sqrt(c*(1-c/n)*k*(1-k/n)/(n-1)))
        stats.append(values)
    return H,max(stats[0]),all(max(stats[0][:len(v)])>max(v) for v in stats[1:]) and max(stats[0])>0


def main():
    start=perf_counter()
    panels,lines=replay.physical()
    _,seams=sc.load()
    obs=json.loads((sc.OUT/'exact.json').read_text())
    rows=[]
    for j,q in enumerate(matched.Q):
        data=json.loads((sc.OUT/f'cases{j}.json').read_text())
        ref=obs['weights'][j]
        assert q==data['q']==ref['q']
        n=len(data['rows'])
        assert n==256
        tables=[matched.sampling(a,ss,q) for a,ss in zip(panels,seams)]
        for i,(h,top,adv,s,u,call) in enumerate(data['rows']):
            seed=45630000+10000*j+10*i
            bodies,_=matched.generate(panels,seams,tables,seed)
            got,peak,advantage=direct(bodies,lines)
            assert got==h and abs(peak-top)<1e-10 and advantage==adv
            assert bool(call)==bool(adv and s<=49 and u<=19)
            if i==0:
                assert replay.replay(bodies,seams,top,seed+1,seed+2)==[s,u]
        mean=sum(r[0] for r in data['rows'])/n
        err=(mean-ref['mean'])*sqrt(n)/ref['sd']
        assert abs(err)<5
        full=sum(r[5] for r in data['rows'])
        both=sum(r[3]<=49 and r[4]<=19 for r in data['rows'])
        pooled=sum(r[0]>=obs['threshold'] for r in data['rows'])
        rows.append(dict(q=q,mean=mean,SE_difference=err,pass_both=both,full=full,
                         interval=interval(full,n),pooled=pooled,pooled_interval=interval(pooled,n),
                         seconds=data['seconds']))
        print(rows[-1],flush=True)
    (sc.OUT/'check.json').write_text(json.dumps(dict(rows=rows,seconds=perf_counter()-start),indent=1)+'\n')


if __name__=='__main__':
    main()
