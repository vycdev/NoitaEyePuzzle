"""One fixed paired calibration. Run from repository root with python3 -B."""
import json, statistics, time
from fractions import Fraction
from random import Random
from math import comb
from collections import defaultdict, Counter
import source as s
from replay import adjudicate

def classify(edges,plain):
    return {e for e in edges if plain[e[0]][e[1]]==plain[e[2]][e[3]]}

def score(ws,plain,wanted):
    es=s.ties(ws)
    good=classify(es,plain)
    assert wanted & es <= good
    return dict(windows=len(ws),occ=sum(x[-1] for x in ws),pairs=len(es),true=len(good),
                false=len(es-good),direct=len(wanted&es))

def partition(ws):
    cover=defaultdict(list)
    for i,w in enumerate(ws):
        for e in s.coordinates(w):
            cover[e].append(i)
    groups=defaultdict(list)
    for e,ids in cover.items():
        groups[tuple(ids)].append(e)
    return list(groups.values())

def null(before,after,plain,seed):
    # A uniform random order assigns candidate identities to deletion slots.
    # Only the final slots matter for a given contrast, so sample them directly.
    groups=partition(before)
    keep=s.ties(after)
    draws=[0]*399
    expected=Fraction()
    var=Fraction()
    strata=[]
    for h,group in enumerate(groups):
        k=len(keep.intersection(group))
        n=len(group)
        a=len(classify(group,plain))
        strata.append([n,a,k,len(classify(keep.intersection(group),plain))])
        expected+=Fraction(k*a,n)
        if n>1: var+=Fraction(k*(n-k)*a*(n-a),n*n*(n-1))
        if k in (0,n) or a in (0,n):
            draws=[z+k*a//n for z in draws]
        else:
            rng=Random(f'{seed}/{h}')
            for i in range(len(draws)):
                draws[i]+=sum(x<a for x in rng.sample(range(n),k))
    return dict(strata=strata,expect=float(expected),var=float(var),draws=draws)

def evaluate(detector,master,c,plain,windows,kind,recheck=True):
    ws=[list(w) for w in detector(c)]
    if recheck: assert ws==[list(w) for w in s.scan(c)]
    p=dict(glyphs=c,opening_pairs=s.PAIRS,lengths=s.L,n=83)
    wanted=s.ties(windows)
    assert classify(wanted,plain)==wanted
    margin=[[i,x+4,j,y+4,n-8] for i,x,j,y,n in ws]
    current=margin
    steps=[]
    while True:
        trial,step=s.choose_trim(p,current)
        adjudicate(current,c,s.PAIRS,step,trial)
        if not step: break
        lost=set(step['lost_unique_pairs'])
        steps.append(dict(kind=step['kind'].split()[0],
                          removed=[[x['window'],len(x['pairs'])] for x in step['removed_occurrences']],
                          lost=sorted(lost),true=len(classify(lost,plain)),direct=len(lost&wanted)))
        current=trial
    stages=dict(raw=ws,margin=margin,final=current)
    counts={name:score(w,plain,wanted) for name,w in stages.items()}
    for field in ('true','direct','pairs'):
        assert sum(len(x['lost']) if field=='pairs' else x[field] for x in steps)==counts['margin'][field]-counts['final'][field]
    def compare(a,b):
        return null(stages[a],stages[b],plain,f'461/{master}/{kind}/{a}')
    return dict(kind=kind,master=master,counts=counts,raw=ws,final=current,steps=steps,
                tests=dict(conflict=compare('margin','final'),margin=compare('raw','margin'),
                           total=compare('raw','final')))

def summarize(rows,contrast):
    before,after={'conflict':('margin','final'),'margin':('raw','margin'),'total':('raw','final')}[contrast]
    ret,member,gains=[],[],[]
    nulls=[Fraction()]*399
    expected=variance=0.
    for r in rows:
        a,b=[r['counts'][stage] for stage in (before,after)]
        if a['true']: ret.append(b['true']/a['true'])
        if a['direct']: member.append(b['direct']/a['direct'])
        if not b['pairs']: continue
        baseline=Fraction(a['true'],a['pairs'])
        gains.append(Fraction(b['true'],b['pairs'])-baseline)
        test=r['tests'][contrast]
        nulls=[x+Fraction(t,b['pairs'])-baseline for x,t in zip(nulls,test['draws'])]
        expected+=test['expect']/b['pairs']-float(baseline)
        variance+=test['var']/b['pairs']**2
    n=len(gains)
    if not n: return {'eligible':0}
    return dict(eligible=n,wins=sum(x>0 for x in gains),losses=sum(x<0 for x in gains),
                median_retention=statistics.median(ret) if ret else None,
                median_membership_retention=statistics.median(member) if member else None,
                mean_gain=float(sum(gains)/n),p=(1+sum(x>=sum(gains) for x in nulls))/400,
                null_mean=float(sum(nulls)/399/n),exact_null_mean=expected/n,exact_null_sd=variance**.5/n)

def totals(rows):
    return {k:dict(sum((Counter(r['counts'][k]) for r in rows),Counter())) for k in ('raw','margin','final')}

def write(name,obj):
    data=json.dumps(obj,separators=(',',':'),sort_keys=True,allow_nan=False)
    assert len(data)<1048576
    (s.OUT/name).write_text(data+'\n')

def main():
    start=time.monotonic()
    books={x:s.corpus(x) for x in ('EN','FI')}
    detector=s.Detector(s.WORK)
    rows=[]
    for i in range(24):
        master=46100001+i
        lang=('EN','FI')[i%2]
        attempt,offsets,arms=s.twins(books[lang],master)
        for arm,kind in zip(arms,('plant','control')):
            r=evaluate(detector,master,*arm,kind)
            rows.append(dict(r,lang=lang,attempt=attempt,offsets=offsets))
            print(master,kind,[x['pairs'] for x in r['counts'].values()],len(r['steps']),flush=True)
    stats={}
    for kind in ('plant','control'):
        group=[r for r in rows if r['kind']==kind]
        write(kind+'.json',group)
        stats[kind]=dict(counts=totals(group),**{t:summarize(group,t) for t in ('conflict','margin','total')})
    stats['seconds']=time.monotonic()-start
    stats['pins']=s.pins
    stats['geometry']=s.FULL
    write('summary.json',stats)
    print(stats['plant'],stats['control'],stats['seconds'])

if __name__=='__main__': main()
