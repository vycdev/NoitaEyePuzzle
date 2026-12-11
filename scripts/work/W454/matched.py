"""Inject separations while retaining each site's multiset and local validity."""
import csv
import json
import random
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from time import perf_counter
from blocks import indicator
from screen import E, DATA, ORDER, OUT, PROBES, SPLITS, read, common
from power import DOSES, canonical, rank, replay


def distinct(counts,prefix=()):
    if len(prefix)==9:
        yield bytes(prefix)
        return
    for v,n in enumerate(counts):
        if n>0:
            counts[v]-=1
            yield from distinct(counts,prefix+(v,))
            counts[v]+=1


@lru_cache(None)
def bins(counts):
    return [set(subset) for k in range(1,5) for subset in combinations([v for v,n in enumerate(counts) if n],k)
            if sum(counts[v] for v in subset)==5]


def menus(p,x,raw):
    counts=tuple(x.count(i) for i in range(5))
    allowed=[]
    for panel in raw:
        t=next(t for t in panel['trigrams'] if list(p) in t['coordinates'])
        j=t['index']
        w=5**(2-t['coordinates'].index(list(p)))
        neighbors=panel['values'][j-1:j]+panel['values'][j+1:j+2]
        allowed.append({v for v in set(x) if (t['value']+(v-t['digits'][t['coordinates'].index(list(p))])*w
                                             in set(range(83))-set(neighbors))})
    pools=[]
    side=defaultdict(list)
    stages=defaultdict(set)
    if not bins(counts):
        return pools,side,{}
    for y in distinct(list(counts)):
        ok=all(v in a for v,a in zip(y,allowed))
        if ok:
            pools.append(y)
        elif p not in PROBES:
            continue
        for vals in bins(counts):
            s=tuple(i for i,v in enumerate(y) if v in vals)
            if p in PROBES:
                for h in s:
                    stages['disjoint'].add((s,h))
                    if counts[y[h]]>1:
                        stages['repeat'].add((s,h))
                    if ok:
                        stages['legal'].add((s,h))
                        if counts[y[h]]>1:
                            stages['legal_repeat'].add((s,h))
            if ok:
                side[s].append(y)
    return pools,side,{k:len(v) for k,v in stages.items()}


@lru_cache(None)
def scores(x):
    return tuple(sum(indicator(x,s)[0]) for s in SPLITS)


def main():
    start=perf_counter()
    rng=random.Random(45404)
    cells=common(read())
    raw=json.loads((DATA/'messages.json').read_text())['messages']
    boards=[raw[name] for name in ORDER]
    address={tuple(p):t['index'] for t in boards[0]['trigrams'] for p in t['coordinates']}
    with (DATA/'trigrams.csv').open() as f:
        csv_rows=list(csv.DictReader(f))
    originals=[[int(t['value']) for t in csv_rows if t['message']==name] for name in ORDER]
    assert all(v==m['values'] and all(0<=a<=82 for a in v) and all(a!=b for a,b in zip(v,v[1:]))
               for v,m in zip(originals,boards))
    def verify(p,y):
        r,c=p
        u=r-r%2
        l=c-c%3
        down=r%2+c%3>=2
        pos=([(u+1,l+2),(u+1,l+1),(u,l+2)] if down else [(u,l),(u,l+1),(u+1,l)])
        j=26*(r//2)+2*(c//3)+int(down)
        assert j==address[p] and sorted(y)==sorted(cells[p])
        for i,v in enumerate(originals):
            digits=[y[i] if q==p else cells[q][i] for q in pos]
            value=int(''.join(map(str,digits)),5)
            assert 0<=value<=82 and value not in v[j-1:j]+v[j+1:j+2]
    choices={}
    diagnostics={}
    for p,x in cells.items():
        if address[p]<26:
            continue
        pool,side,stats=menus(p,x,boards)
        if p in PROBES:
            diagnostics[str(p)]=dict(stats,pool=len(pool))
        if side:
            choices[p]=(pool,side)
    print(diagnostics,len(choices),flush=True)
    ref={p:scores(canonical(x)) for p,x in cells.items()}
    base=[sum(v) for v in zip(*ref.values())]
    n=Counter()
    counts=Counter()
    reps=Counter()
    eligible=[]
    checked=0
    for i,s in enumerate(SPLITS):
        sites=[p for p,(_,side) in choices.items() if p not in PROBES and s in side]
        for h in s:
            probes={p:[y for y in choices[p][1].get(s,[]) if y.count(y[h])>1] for p in PROBES}
            if not all(probes.values()):
                continue
            eligible.append([list(s),h,len(sites)])
            for rep in range(8):
                free=sites.copy()
                rng.shuffle(free)
                blocked=set()
                totals=[base.copy(),base.copy()]
                current=[{},{}]
                k=0
                for p in list(PROBES)+free:
                    j=address[p]
                    if j in blocked:
                        assert p not in PROBES
                        continue
                    k+=1
                    blocked.update([j-1,j,j+1])
                    common_pool,sep=choices[p]
                    for arm,menu in enumerate([common_pool,probes.get(p,sep[s])]):
                        y=rng.choice(menu)
                        verify(p,y)
                        checked+=1
                        current[arm][p]=y
                        totals[arm]=[a+b-c for a,b,c in zip(totals[arm],scores(canonical(y)),ref[p])]
                        if k in DOSES:
                            good=all(indicator(current[arm][q],s)[0][h]==1 for q in PROBES)
                            if arm:
                                assert good
                            r=rank(totals[arm],i)
                            if not n[k,arm]:
                                temp=cells.copy()
                                temp.update(current[arm])
                                assert replay(temp,i,h)==(totals[arm],good)
                            n[k,arm]+=1
                            counts[k,arm,'rank']+=r<=6
                            counts[k,arm,'full']+=r<=6 and good
                            reps[i,h,k]+=1
                    if k==max(DOSES):
                        break
    rates={k:dict(pairs=sum(j==k for i,h,j in reps),n=n[k,0],
                  shared=[counts[k,0,t] for t in ('rank','full')],
                  separate=[counts[k,1,t] for t in ('rank','full')]) for k in DOSES}
    out=dict(probes=diagnostics,feasible=len(eligible),sites=len(choices),checked=checked,
             rates=rates,elapsed=perf_counter()-start)
    print(out)
    with (OUT/'matched_support.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['east_indices','distinguished','feasible_other_sites']+list(DOSES))
        for s,h,m in eligible:
            w.writerow([' '.join(map(str,s)),h,m]+[reps[SPLITS.index(tuple(s)),h,k]//2 for k in DOSES])
    (OUT/'matched.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
