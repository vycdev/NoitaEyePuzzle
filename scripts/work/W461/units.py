"""Sensitivity to deletion units, nested endpoint null, and stage attribution."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from random import Random
from math import prod
import json,time,sys
import source as s
from run import write, classify
from audit import convolution
from replicate import pop, contiguous, compare
import diagnose

def summarize(samples,observed):
    gains=[sum(col)/len(col) for col in zip(*samples)]
    return dict(observed=float(observed),expected=float(sum(gains)/len(gains)),
                p=(1+sum(x>=observed for x in gains))/400)

def units():
    start=time.monotonic()
    books={x:s.corpus(x) for x in ('EN','FI')}
    s.law_free=diagnose.fast_audit
    rows=json.loads((s.OUT/'plant.json').read_text())
    actual=Fraction()
    occ=[]
    quota=[]
    sizes=[]
    restarts=0
    details=[]
    for r in rows:
        m=r['master']
        base,_=s.tree_source(books[r['lang']],s.derive(m,'source'),'P')
        text=s.graph_copy(base,s.FULL)
        margin=[s.coordinates(w)[4:-4] for w in r['raw']]
        keep=s.ties(r['final'])
        union=set().union(*margin)
        good=classify(union,text)
        before=Fraction(len(good),len(union))
        actual+=Fraction(len(good&keep),len(keep))-before
        demands=[]
        if r['steps']:
            c=s.encode(*s.key(m+r['attempt']*100000),text)
            ws=[[i,x+4,j,y+4,n-8] for i,x,j,y,n in r['raw']]
        for step in r['steps']:
            ws,cut=s.choose_trim(dict(lengths=s.L,glyphs=c,opening_pairs=s.PAIRS,n=83),ws)
            missing=set(map(tuple,step['lost']))
            assert missing==set(cut['lost_unique_pairs'])
            for drop in cut['removed_occurrences']:
                h=drop['window']
                owned=missing.intersection(drop['pairs'])
                if owned: demands.append((h-1,len(owned)))
                missing-=owned
            assert not missing
        assert sum(q for h,q in demands)==len(union)-len(keep)
        rngs=[Random(f'W461/occ/{m}/margin/{i}') for i in range(len(margin))]
        rng=Random(f'W461/quota/{m}')
        os,qs,ns=[],[],[]
        for _ in range(399):
            subset=set()
            for group,w,gen in zip(margin,r['final'],rngs):
                subset.update(gen.sample(group,w[-1]))
            ns.append(len(subset))
            os.append(Fraction(len(subset&good),len(subset))-before)
            for _ in range(10000):
                lost=set()
                for h,k in demands:
                    eligible=[x for x in margin[h] if x not in lost]
                    if len(eligible)<k:
                        restarts+=1
                        break
                    lost.update(rng.sample(eligible,k))
                else: break
            else: raise RuntimeError(m)
            assert len(union-lost)==len(keep)
            qs.append(Fraction(len(good-lost),len(keep))-before)
        occ.append(os)
        quota.append(qs)
        sizes.append(ns)
        details.append(dict(master=m,quotas=demands,observed=len(keep),
                range_distinct=[min(ns),max(ns)],occ=float(sum(os)/399),quota=float(sum(qs)/399)))
    totals=list(map(sum,zip(*sizes)))
    result=dict(occurrence=summarize(occ,actual/24),quota=summarize(quota,actual/24),
        distinct=[min(totals),sum(totals)/399,max(totals)],restarts=restarts,packets=details,
        seconds=time.monotonic()-start)
    write('units.json',result)
    print({k:v for k,v in result.items() if k!='packets'})

def nested(a,b,c,text):
    groups=defaultdict(list)
    for w,m,f in zip(a,b,c):
        groups[w[0],w[2],w[3]-w[1]].append((w,m,f))
    law={0:1}
    brute=peak=0
    for (i,j,d),items in groups.items():
        required=[len(s.ties([it[h] for it in items])) for h in (1,2)]
        err=sum(1<<x for _,x,_,y in s.ties([it[0] for it in items]) if text[i][x]!=text[j][y])
        choices=[]
        for w,m,f in items:
            choices.append([(((1<<m[-1])-1)<<x,((1<<f[-1])-1)<<y)
                 for x in range(w[1],w[1]+w[-1]-m[-1]+1)
                 for y in range(x,x+m[-1]-f[-1]+1)])
        masks={(0,0):1}
        for spans in sorted(choices,key=len):
            update=Counter()
            for (p,q),n in masks.items():
                for x,y in spans:
                    if pop(p|x)<=required[0] and pop(q|y)<=required[1]:
                        update[p|x,q|y]+=n
                if len(update)>200000: return None,peak,brute
            masks=update
            peak=max(peak,len(masks))
        dist=Counter()
        for (p,q),n in masks.items():
            if [pop(p),pop(q)]==required: dist[pop(q&err)]+=n
        assert dist
        if prod(map(len,choices))<=2000:
            verify=Counter()
            for path in product(*choices):
                u=v=0
                for x,y in path: u|=x; v|=y
                if [pop(u),pop(v)]==required: verify[pop(v&err)]+=1
            assert verify==dist
            brute+=1
        law=convolution(law,dist)
    return law,peak,brute

def stages():
    start=time.monotonic()
    rows=json.loads((s.OUT/'replicate.json').read_text())
    info=json.loads((s.OUT/'diagnose.json').read_text())['replicate']['packets']
    books={x:s.corpus(x) for x in ('EN','FI')}
    detector=s.Detector(s.WORK)
    s.law_free=diagnose.fast_audit
    laws=defaultdict(list)
    bench=defaultdict(Counter)
    details=[]
    for r,q in zip(rows,info):
        assert r['master']==q['master']
        if r['cuts']:
            _,_,arms=s.twins(books[r['lang']],r['master'])
            cipher,text,_=arms[0]
            a=[[i,x+4,j,y+4,n-8] for i,x,j,y,n in detector(cipher)]
            c=b=a
            while True:
                trial,step=s.choose_trim(dict(lengths=s.L,glyphs=cipher,opening_pairs=s.PAIRS,n=83),c)
                if not step: break
                if 'conflict' in step: b=trial
                c=trial
            for ws,label in [(a,'before'),(b,'middle'),(c,'after')]:
                es=s.ties(ws)
                assert [len(es),len(es-classify(es,text))]==[q[label]['pairs'],q[label]['false']]
        log=dict(master=r['master'])
        for label,left,right in [('direct','before','middle'),('composed','middle','after'),('joint','before','after')]:
            x,y=q[left],q[right]
            if not r['cuts']:
                law={y['false']:1}
            else:
                law,peak,checked=(nested(a,b,c,text) if label=='joint' else
                                contiguous(a,b,text) if label=='direct' else contiguous(b,c,text))
                bench[label]['peak']=max(peak,bench[label]['peak'])
                bench[label]['checks']+=checked
            assert law is None or y['false'] in law
            laws[label].append(dict(margin=x,final=y,contiguous=law))
            log[label]=law
        details.append(log)
    results={}
    for name,p in laws.items():
        selected=[x for x in p if x['contiguous']]
        results[name]=compare(p,'contiguous')
        results[name]['gain']=sum(x['margin']['false']/x['margin']['pairs']-
            x['final']['false']/x['final']['pairs'] for x in selected)/len(selected)
    print(results,bench,time.monotonic()-start)
    write('stages.json',dict(stats=results,checks=bench,laws=details,seconds=time.monotonic()-start))

if __name__=='__main__':
    if 'stages' in sys.argv: stages()
    else: units()
