"""Replication with two conditional controls for the same distinct-pair budget."""
import json, time, sys
from random import Random
from itertools import product, accumulate
from collections import defaultdict, Counter
from math import prod, comb
from bisect import bisect_right
from fractions import Fraction
import source as s
import audit
from run import write, score, classify, partition
from replay import adjudicate

def pop(x):
    return bin(x).count('1')

def contiguous(margin,final,text):
    aligned=defaultdict(list)
    for w,f in zip(margin,final):
        i,x,j,y,n=w
        aligned[i,j,y-x].append((w,f))
    law={0:1}
    brute=0
    peak=0
    for (i,j,d),items in aligned.items():
        required=len(s.ties([f for w,f in items]))
        err=sum(1<<x for a,x,b,y in s.ties([w for w,f in items]) if text[a][x]!=text[b][y])
        # Each interval has a possible start at every integer placement.
        choices=[[((1<<f[-1])-1)<<x for x in range(w[1],w[1]+w[-1]-f[-1]+1)]
                 for w,f in items]
        masks={0:1}
        for spans in sorted(choices,key=len):
            update=Counter()
            for u,weight in masks.items():
                for v in spans:
                    if pop(u|v)<=required: update[u|v]+=weight
                if len(update)>200000: return None,peak,brute
            masks=update
            peak=max(peak,len(masks))
        dist=Counter()
        for u,weight in masks.items():
            if pop(u)==required: dist[pop(u&err)]+=weight
        assert dist
        if prod(map(len,choices))<=10000:
            counts=Counter()
            for starts in product(*(range(w[1],w[1]+w[-1]-f[-1]+1) for w,f in items)):
                sites=set().union(*(set(range(x,x+f[-1])) for x,(_,f) in zip(starts,items)))
                if len(sites)==required: counts[sum(text[i][x]!=text[j][x+d] for x in sites)]+=1
            assert counts==dist
            brute+=1
        law=audit.convolution(law,dist)
    return law,peak,brute

def incidence(margin,final,text):
    keep=s.ties(final)
    law={0:1}
    for group in partition(margin):
        n,k,t=len(group),len(keep.intersection(group)),len(classify(group,text))
        law=audit.convolution(law,{x:comb(n-t,x)*comb(t,k-x) for x in range(max(0,k-t),min(k,n-t)+1)})
    return law

def experiment(detector,distance,books,master):
    lang='EN' if master%2 else 'FI'
    attempt,off,arms=s.twins(books[lang],master)
    c,text,windows=arms[0]
    assert text==audit.restore(books[lang],dict(master=master,offsets=off),windows)
    assert c==audit.circular(text,s.key(master+attempt*100000))
    raw=list(map(list,detector(c)))
    assert raw==distance(c)
    margin=[[i,x+4,j,y+4,n-8] for i,x,j,y,n in raw]
    p=dict(glyphs=c,opening_pairs=s.PAIRS,lengths=s.L,n=83)
    w=margin
    events=defaultdict(Counter)
    wanted=s.ties(windows)
    while True:
        try: trial,step=s.choose_trim(p,w)
        except ValueError as exc:
            if 'No further endpoint' not in str(exc): raise
            return dict(master=master,failure='nonempty')
        adjudicate(w,c,s.PAIRS,step,trial)
        if not step: break
        lost=set(step['lost_unique_pairs'])
        events[step['kind'].split()[0]].update(steps=1,lost=len(lost),true=len(classify(lost,text)),
              direct=len(lost&wanted),occ=sum(len(x['pairs']) for x in step['removed_occurrences']))
        w=trial
    law,peak,brute=contiguous(margin,w,text)
    before,after=score(margin,text,wanted),score(w,text,wanted)
    assert after['false'] in incidence(margin,w,text)
    assert law is None or after['false'] in law
    return dict(master=master,lang=lang,attempt=attempt,raw=score(raw,text,wanted),margin=before,final=after,
                cuts=events,contiguous=law,peak=peak,brute=brute,incidence=incidence(margin,w,text))

def compare(rows,name):
    rng=Random('W461-rep/'+name)
    eligible=[r for r in rows if r.get(name) and r['final']['pairs']]
    # Integers give exact ties for the mean across unequal denominators.
    from math import lcm
    unit=lcm(*(r['final']['pairs'] for r in eligible))
    diffs=[0]*9999
    expected=0
    for r in eligible:
        a,b=r['margin'],r['final']
        law=r[name]
        expected+=a['false']/a['pairs']-sum(k*v for k,v in law.items())/sum(law.values())/b['pairs']
        if len(law)==1: continue
        limits=list(accumulate(law.values()))
        gap=[(b['false']-x)*(unit//b['pairs']) for x in law]
        diffs=[x+gap[bisect_right(limits,rng.randrange(limits[-1]))] for x in diffs]
    return dict(n=len(eligible),expected=expected/len(eligible),p=(1+sum(x>=0 for x in diffs))/10000)

def stats(rows):
    from statistics import median
    completed=[r for r in rows if 'failure' not in r]
    result=dict(failed=len(rows)-len(completed),brute=sum(r['brute'] for r in completed),
                peak=max(r['peak'] for r in completed))
    for label,group in [('all',completed),('large',[r for r in completed if r['margin']['pairs']-r['final']['pairs']>=23]),
                        ('EN',[r for r in completed if r['lang']=='EN']),('FI',[r for r in completed if r['lang']=='FI'])]:
        if not group: continue
        totals={k:dict(sum((Counter(r[k]) for r in group),Counter())) for k in ('raw','margin','final')}
        totals['cuts']={k:dict(sum((Counter(r['cuts'].get(k,{})) for r in group),Counter()))
                        for k in ('same-alignment','composed')}
        ab=[(r['margin'],r['final']) for r in group if r['final']['pairs']]
        gains=[Fraction(b['true'],b['pairs'])-Fraction(a['true'],a['pairs']) for a,b in ab]
        result[label]=dict(n=len(group),eligible=len(ab),wins=sum(x>0 for x in gains),losses=sum(x<0 for x in gains),
                direct_wins=sum(b['direct']*a['pairs']>a['direct']*b['pairs'] for a,b in ab),
                changed=sum(a['pairs']!=b['pairs'] for a,b in ab),
                retention=median(b['true']/a['true'] for a,b in ab if a['true']),
                gain=float(sum(gains)/len(ab)),counts=totals)
    for name in ('incidence','contiguous'):
        result[name]=compare(completed,name)
    return result

def main():
    start=time.monotonic()
    books={x:s.corpus(x) for x in ('EN','FI')}
    detector=s.Detector(s.WORK)
    distance=audit.distance_detector()
    rows=[]
    for i in range(240):
        r=experiment(detector,distance,books,46200001+i)
        rows.append(r)
        if len(rows)%10==0:
            print(len(rows),round(time.monotonic()-start,2),flush=True)
            write('replicate.json',rows)
    summary=stats(rows)
    summary['seconds']=time.monotonic()-start
    print(summary)
    write('replicate_summary.json',summary)

if __name__=='__main__': main()
