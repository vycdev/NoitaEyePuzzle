"""Decompose paired score differences, leaving every original denominator fixed."""
from collections import Counter,defaultdict
from itertools import combinations
from math import comb
from statistics import mean,pstdev
from time import perf_counter
from run import LANG,ARMS,FREE,MID,observed,features,dump
from transfer import FULL,INTERIOR,cohort,corpus,win_test


def parts(obs,k):
    f = features(obs)
    groups = defaultdict(list)
    for x,y,z in obs[1]:
        groups[y].append((x,z))
    out = [[0.]*16 for _ in range(4)]
    pairs = [0]*3
    for start,lo,hi in [(0,2,4),(8,5,8)]:
        out[0][start:start+2] = f[start:start+2]
        bins = [[],[],[]]
        for y,g in groups.items():
            if lo<=len(g)<=hi:
                j = 0 if y in k else (1 if any(x in k or z in k for x,z in g) else 2)
                bins[j].append(y)
                if start==0:
                    n = sum(a==b for a,b in combinations(g,2))
                    assert n==sum(comb(m,2) for m in Counter(g).values())
                    pairs[j]+=n
        for j,ranks in enumerate(bins):
            if ranks:
                sub = features(obs,set(ranks))
                for i in range(start+2,start+8):
                    out[j+1][i] = sub[i]*len(ranks)/f[start]
                if not start:
                    assert abs(out[j+1][4]*f[0]-pairs[j])<1e-10
    assert all(abs(x-sum(t))<1e-10 for x,t in zip(f,zip(*out)))
    return f,out,pairs


def scorer(tr):
    mu = {a:list(map(mean,zip(*(v for b,v in tr if b==a)))) for a in ARMS}
    sd = list(map(pstdev,zip(*(v for a,v in tr))))
    def compare(d,r,arm):
        def dist(v,b):
            return sum(((x-m)/s)**2 for x,m,s in zip(v,mu[b],sd) if s)
        val = (dist(d[0],arm)-dist(d[0],'D'))-(dist(r[0],arm)-dist(r[0],'D'))
        slopes = [2*(x-y)/s**2 if s else 0 for x,y,s in zip(mu['D'],mu[arm],sd)]
        effects = [sum(w*(x-y) for w,x,y in zip(slopes,v,u)) for v,u in zip(d[1],r[1])]
        assert abs(sum(effects)-val)<1e-9
        return [val]+effects
    return compare


def experiment(lang):
    top,(train,held) = corpus(lang)
    views = [('masked',FREE,MID),('full',FULL,INTERIOR)]
    tr = {name:[] for name,_,_ in views}
    for i,m,p,_ in cohort(lang,'train',train,top):
        for name,f,g in views:
            tr[name].extend((a,features(observed(rows,free=f,mid=g))) for a,rows in zip(ARMS,p))
    models = {n:scorer(z) for n,z in tr.items()}
    result = {n:[] for n in tr}
    for i,m,p,reject in cohort(lang,'blind',held,top,512,'trace'):
        for name,f,g in views:
            result[name].append([parts(observed(rows,free=f,mid=g),m['reserved']) for rows in p])
    summary = {}
    for name,cases in result.items():
        effect = [list(map(mean,zip(*(models[name](t[0],t[j],ARMS[j]) for t in cases)))) for j in [1,2]]
        counts = [[sum(t[j][2][q] for t in cases) for q in range(3)] for j in range(3)]
        gap = [mean(t[0][1][q][4]-t[1][1][q][4] for t in cases) for q in range(1,4)]
        win = win_test([d[0][4]-o[0][4] for d,o,a in cases])
        any_true = sum(d[2][0]>0 for d,o,a in cases)
        summary[name] = dict(effect=effect,counts=counts,gap=gap,wins=win,any_true=any_true)
        print(lang,name,summary[name],flush=True)
    return dict(summary=summary,draws=reject)


if __name__=='__main__':
    start = perf_counter()
    dump('trace.json',{l:experiment(l) for l in LANG})
    print(perf_counter()-start)
