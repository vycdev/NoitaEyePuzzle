"""Alternative physical enumeration by candidate training subsets."""
import csv
import json
from collections import Counter, defaultdict
from itertools import combinations
from time import perf_counter

import screen as sc
from work.W086.replay import physical_panels


def constraints(edges,panels,allowed):
    src,dst = {},{}
    for a,b in edges:
        for forced,(body,k) in [(src,a),(dst,b)]:
            x = panels[body][k]
            if forced.setdefault(body,x)!=x:
                return False
    if any(src[i]==dst[i] for i in src.keys()&dst.keys()):
        return False
    if allowed is None:
        return True
    images = [set.intersection(*(allowed[i,x] for i,x in side.items())) for side in (src,dst)]
    return all(images) and len(set.union(*images))>1


def ceiling(train,test,panels,allowed):
    counts = Counter()
    for group in combinations(test,3):
        if len(set(sum(group,())))<6 or len(set.union(*(test[e] for e in group)))<2:
            continue
        if not constraints(group,panels,None):
            counts['role_conflict']+=1
            continue
        if not constraints(group,panels,allowed):
            counts['stratum_conflict']+=1
            continue
        can = [e for e in train if constraints(group+(e,),panels,allowed)]
        for size in range(len(can),-1,-1):
            if any(constraints(group+extra,panels,allowed) for extra in combinations(can,size)):
                counts[str(size)]+=1
                break
    return dict(counts)


def chart(e):
    (i,s),(j,t) = e
    return (i,j,t-s)


def main():
    start = perf_counter()
    physical = physical_panels()
    panels = [[z[-1] for z in tiles[1:]] for tiles in physical.values()]
    data,recur,reach = [json.loads((sc.OUT/(p+'.json')).read_text()) for p in ('screen','recurrence','reach')]
    freq = Counter(sum(panels,[]))
    rank = sorted(freq,key=lambda x:(freq[x],x))
    bins = {x:set(rank[j:j+21]) for j in range(0,83,21) for x in rank[j:j+21]}
    quartile = {(i,x):bins[x] for i in range(9) for x in freq}
    exact = {(i,x):{y for y in freq if c[y]==c[x]} for i,p in enumerate(panels)
             for c in [Counter(p[24:])] for x in c}
    report = {}
    detail = []
    for key in ('repaired','original'):
        if key=='repaired':
            windows = json.loads(sc.WIN.read_text())['layout']['windows']
        else:
            windows = json.loads(sc.OLD.read_text())['windows']
        occurrence = defaultdict(set)
        pairs = {}
        order = []
        for w,(i,s,j,t,n) in enumerate(windows,1):
            for k in range(n):
                e = (i,s+k),(j,t+k)
                x,y = panels[i][s+k],panels[j][t+k]
                pairs[e]=x,y
                occurrence[e].add(w)
                order.append((e,w,k,x,y,n))
        train = {e for e,ws in occurrence.items() if any(w%2 for w in ws)}
        blocked = set(sum(train,()))
        test = {e:ws for e,ws in occurrence.items() if blocked.isdisjoint(e)}
        for mode,allowed in [('free',None),('quartile',quartile),('exact',exact)]:
            numbers = ceiling(train,test,panels,allowed)
            assert numbers==reach[key][mode]['max_training_hist']
        # Sort all edge pairs instead of bucketing by directed change.
        collisions = [0]*5
        rec = set()
        four = set()
        for e,f in combinations(pairs,2):
            x,y = pairs[e]
            if x==y or pairs[f]!=(x,y):
                continue
            if occurrence[e]&occurrence[f]:
                k = 0
            elif chart(e)==chart(f):
                k = 1
            elif set(e)&set(f):
                k = 2
            else:
                rec.add((x,y))
                if len({site[0] for site in e+f})==4:
                    four.add((x,y))
                    k = 4
                else:
                    k = 3
            collisions[k]+=1
        assert collisions==recur[key]['details']['collisions']
        assert [len(rec),len(four)]==recur[key]['observed'][:2]
        assert all(any(a==x and b!=y for a,b in pairs.values()) for x,y in rec)
        indep = Counter((x,y) for x,y in pairs.values() if x!=y)
        maximum = max(indep.values())
        assert maximum<4
        leader = min(p for p in indep if indep[p]==maximum)
        targets = Counter(b for a,b in pairs.values() if a==leader[0])
        train_c = Counter(pairs[e] for e in train if pairs[e][0]!=pairs[e][1])
        choices = sorted(p for p in train_c if train_c[p]==max(train_c.values()))
        results = [[x,y,[b for a,b in map(pairs.get,test) if a==x]] for x,y in choices]
        report[key]=dict(maximum=maximum,leading_ties=sum(n==maximum for n in indep.values()),
                         top_pair=leader,destinations=dict(targets),cross_chart=sorted(rec),
                         all_tied_train=results,even_unique=sum(any(w%2==0 for w in ws) for ws in occurrence.values()),
                         train_n=len(train),test_n=len(test),n_sites=len(set(sum(pairs,()))),
                         charts=len(set(map(chart,pairs))),replayed_bounds=True)
        for e,w,k,x,y,n in order:
            (i,s),(j,t) = e
            state = 'train' if w%2 else 'test' if e in test else 'excluded'
            detail.append([key,w,k,sc.NAMES[i],s,sc.NAMES[j],t,x,y,int(x!=y),int(4*(k+1)>3*n),
                           int(min(occurrence[e])==w),state])
        print(key,report[key])
    with (sc.OUT/'edges.csv').open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow('view window offset left body_i right body_j x y mismatch late first_owner split'.split())
        writer.writerows(detail)
    sc.save('certificate.json',report,start)


if __name__=='__main__':
    main()
