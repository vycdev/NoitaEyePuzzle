"""Can panel-wise renaming ever produce a transferable learned change?"""
from collections import Counter, defaultdict
from itertools import combinations
from random import Random
from time import perf_counter

import screen as sc
import recurrence as rc


def requirements(r):
    return ((r.a[0],0,r.x),(r.b[0],1,r.y))


def compatible(req):
    # Both role->name and name->role must be functions within panel.
    return len(req)==len({(i,role) for i,role,x in req})==len({(i,x) for i,role,x in req})


def possible(req,classes):
    ok = [set(range(83)),set(range(83))]
    for i,role,x in req:
        ok[role].intersection_update(classes[i,x])
    for a in sorted(ok[0]):
        for b in sorted(ok[1]):
            if a!=b:
                return a,b


def enumeration(train,test):
    geometries = []
    for t in combinations(test,3):
        if len({r.w for r in t})<2 or len({site for r in t for site in r.edge})<6:
            continue
        base = frozenset(q for r in t for q in requirements(r))
        if not compatible(base):
            geometries.append((t,None))
            continue
        states = {base}
        for e in train:
            addition = frozenset(requirements(e))
            states.update([state|addition for state in states if compatible(state|addition)])
        scored = [(sum(state.issuperset(requirements(e)) for e in train),tuple(sorted(state))) for state in states]
        geometries.append((t,scored))
    return geometries


def bounds(geometries,pools):
    classes = {(i,x):g for i,gs in enumerate(pools) for g in gs for x in g}
    stats = Counter()
    best = None
    for t,entries in geometries:
        if entries is None:
            stats['role_conflict']+=1
            continue
        count = -1
        for n,state in entries:
            pair = possible(state,classes)
            if pair is None:
                continue
            count = max(count,n)
            candidate = (-n,pair,tuple((r.w,r.k) for r in t),state)
            if best is None or candidate<best:
                best = candidate
        stats['stratum_conflict' if count<0 else str(count)]+=1
    return dict(triples=len(geometries),max_training_hist=dict(stats),best=best)


def complete(v,pools,forced,rng):
    maps = []
    for i,gs in enumerate(pools):
        fixed = {x:y for panel,x,y in forced if panel==i}
        for _ in range(1000):
            m = list(range(83))
            for g in gs:
                free = [x for x in g if x not in fixed]
                available = [y for y in g if y not in fixed.values()]
                assert len(free)==len(available)
                rng.shuffle(available)
                for x,y in zip(free,available):
                    m[x]=y
            for x,y in fixed.items():
                m[x]=y
            if m[v[i,24]]!=v[i,23]:
                break
        else:
            raise AssertionError('join')
        maps.append(m)
    if len({maps[i][v[i,24]] for i in range(3)})!=3:
        return None
    return maps


def end_constraints(edges,groups,v):
    bank = defaultdict(list)
    for r in edges:
        bank[r.a[0],r.b[0],r.b[1]-r.a[1],r.x].append(r)
    old,new = set(),set()
    forced = []
    coverage = 0
    for cluster in bank.values():
        if any(r.last for r in cluster):
            continue
        r = cluster[0]
        a,b = r.a[0],r.b[0]
        if (a,r.x) in old or (b,r.y) in old or v[a,24]==r.x or v[b,24]==r.y:
            continue
        for group in groups:
            if r.x not in group or r.y not in group:
                continue
            available = [z for z in group if (a,z) not in new and (b,z) not in new
                         and z not in (v[a,23],v[b,23],v[a,24],v[b,24])]
            if available:
                z = min(available)
                forced.extend([(a,r.x,z),(b,r.y,z)])
                new.update([(a,z),(b,z)])
                old.update([(a,r.x),(b,r.y)])
                coverage+=len(cluster)
    return forced,coverage


def trial(v,layouts,pools,forced,seed,goal=None):
    rng = Random(seed)
    summary = Counter()
    support = Counter()
    for draw in range(128):
        maps = None
        for _ in range(1000):
            maps = complete(v,pools,forced,rng)
            if maps:
                break
        assert maps
        rc.check(v,maps,layouts,'check')
        change = {(i,k):x if k<24 else maps[i][x] for (i,k),x in v.items()}
        rr = sc.rows(change,layouts['repaired'])
        if goal:
            tr = sc.forecast(rr,True,sc.bins(change),seed+10*draw)
            learned = tuple(tr['train']['top'][0][:2])
            train,test = sc.split(rr,True)
            hits = [r for r in test if (r.x,r.y)==goal]
            assert sc.witness(hits)
            c = Counter((r.x,r.y) for r in train if r.x!=r.y)
            support[c[goal]]+=1
            summary.update(dict(chosen=learned==goal,tied_max=c[goal]==max(c.values()) and
                                sum(score==c[goal] for score in c.values())>1,
                                wrong_goal=sum(r.x==goal[0] and r.y!=goal[1] for r in test),
                                goal_pass=learned==goal and tr['detected'],any_pass=tr['detected']))
        else:
            distinct = sc.unique(rr)
            pos = sc.concentration(distinct,Random(seed+10*draw))
            (d,a),(e,b) = sc.position(distinct)
            summary.update(dict(end=pos['adjusted']<=.05 and d*b<e*a and pos['observed']>pos['mean'],
                                early_id=a-d,late_id=b-e))
    return dict(counts=dict(summary),training_support=dict(support),n=128,forced=forced)


def main():
    start = perf_counter()
    v,layouts = sc.inputs()
    out = {}
    for tag,layout in layouts.items():
        rr = sc.rows(v,layout)
        train,test = sc.split(rr,True)
        geometries = enumeration(train,test)
        out[tag]={}
        for i,mode in enumerate(('free','quartile','exact')):
            pools = [[list(range(83))]]*9 if mode=='free' else rc.strata(v,mode)
            report = bounds(geometries,pools)
            out[tag][mode]=report
            print(tag,mode,report,flush=True)
            if report['best'] and tag=='repaired':
                neg,pair,sites,state = report['best']
                forced = [(p,x,pair[role]) for p,role,x in state]
                d = trial(v,layouts,pools,forced,460000+2000*i,pair)
                report['plant']=d
                print(d,flush=True)
    pools = rc.strata(v,'quartile')
    fixed,n = end_constraints(sc.unique(sc.rows(v,layouts['repaired'])),pools[0],v)
    print('forced early',n,flush=True)
    out['forced_early']=n
    for j,key in enumerate(('end','control')):
        out[key]=trial(v,layouts,pools,fixed if not j else [],468000+j*2000)
        print(key,out[key]['counts'],flush=True)
    sc.save('reach.json',out,start)


if __name__=='__main__':
    main()
