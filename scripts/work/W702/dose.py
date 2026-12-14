"""Follow-up D. Histogram-preserving cross-panel triple additions."""
from collections import Counter
from random import Random
import sys
import time

import numpy as np
from screen import (CELLS, PAIRS, decks_checked, emit, eye, group, head,
                    inverse, matching, nulls, score, tail, write)
from replay import brute
from selector import spectrum

DOSES=(0,12,36,72)


def schedule(rng,dose):
    people=list(range(9))
    rng.shuffle(people)
    events=[]
    while len(events)<dose:
        rounds=list(range(9))
        rng.shuffle(rounds)
        for t in rounds:
            if len(events)>=dose:
                break
            games=[(people[(t+i)%9],people[(t-i)%9]) for i in range(1,5)]
            assert len(set(sum(games,())))==8
            rng.shuffle(games)
            events.extend(games)
    edges=Counter(tuple(sorted(x)) for x in events)
    assert len(events)==dose and all(n<=(1 if dose<=36 else 2) for n in edges.values())
    return events


def pick_pair(rng,pools,i,j,prev):
    # Forbid a within-block raw repeat on each side. Given the group, the
    # Cartesian product is uniform even with repeated raw labels in a pool.
    weights=[]
    total=0
    for a,(x,y) in enumerate(zip(pools[i],pools[j])):
        mass=(len(x)-x.count(prev[0]))*(len(y)-y.count(prev[1]))
        if mass:
            total+=mass
            weights.append((total,a))
    if not total:
        return None
    k=rng.randrange(total)
    a=next(a for stop,a in weights if k<stop)
    result=[]
    for panel,bad in zip([i,j],prev):
        pool=pools[panel][a]
        while True:
            index=rng.randrange(len(pool))
            if pool[index]!=bad:
                break
        result.append(pool.pop(index))
    return result


def generate(rng,hist,g,dose):
    for attempt in range(1,1001):
        schedule_pairs=schedule(rng,dose)
        pools=[[[] for _ in range(int(g.max())+1)] for _ in hist]
        for j,c in enumerate(hist):
            for x in sorted(c.elements()):
                pools[j][g[x]].append(x)
        pieces=[[] for _ in hist]
        for k,(i,j) in enumerate(schedule_pairs):
            prev=(-1,-1)
            u,v=[],[]
            for _ in range(3):
                prev=pick_pair(rng,pools,i,j,prev)
                if prev is None:
                    break
                u.append(prev[0])
                v.append(prev[1])
            if len(u)!=3:
                break
            pieces[i].append((k,u))
            pieces[j].append((k,v))
        else:
            positions=[{} for _ in hist]
            w=[]
            joins=0
            for i,parts in enumerate(pieces):
                parts.extend((-1,[v]) for pool in pools[i] for v in pool)
                for t in range(1,10001):
                    rng.shuffle(parts)
                    if all(x[1][-1]!=y[1][0] for x,y in zip(parts,parts[1:])):
                        break
                else:
                    break
                joins+=t
                msg=[]
                for k,chunk in parts:
                    if k>=0:
                        positions[i][k]=len(msg)
                    msg.extend(chunk)
                assert Counter(msg)==hist[i] and all(x!=y for x,y in zip(msg,msg[1:]))
                w.append(msg)
            if len(w)!=9:
                continue
            hits=np.zeros(36,np.int32)
            for k,(i,j) in enumerate(schedule_pairs):
                a,b=positions[i][k],positions[j][k]
                x,y=w[i][a:a+3],w[j][b:b+3]
                assert len(x)==len(y)==3 and np.array_equal(g[x],g[y])
                if all(p!=q for p,q in zip(x,y)):
                    hits[PAIRS.index(tuple(sorted((i,j))))]+=1
            return w,hits,attempt,joins
    raise RuntimeError('packet cap')


def disjoint3(x):
    # Early exit on three positive edges with no shared vertex.
    masks=[(1<<i)|(1<<j) for (i,j),n in zip(PAIRS,x) if n]
    for a,u in enumerate(masks):
        for b in range(a+1,len(masks)):
            if u&masks[b]:
                continue
            if any(not (u|masks[b])&v for v in masks[b+1:]):
                return True
    return False


def main(idx):
    t=time.perf_counter()
    cell=CELLS[idx]
    rng=Random(702)
    rng.seed('W702 copies '+str(rng.getrandbits(256))+' '+str(idx))
    d,d9=decks_checked()
    hist=list(map(Counter,eye(d)))
    slot=group(cell)
    inv=inverse([d,d9])
    lab=slot[inv]
    results={}
    for dose in DOSES:
        rows=[]
        for rep in range(128):
            gen=Random(rng.getrandbits(64))
            w,bound,attempts,joins=generate(gen,hist,lab[0],dose)
            sham=head(gen,d)
            v=emit(sham,emit(inv[0],w))
            m=slot[np.vstack((inv,nulls(gen,d,999)))]
            row=[attempts,joins,int(bound.sum())]
            for arm,u in enumerate([w,v]):
                h,_a,_s=spectrum(u,m)
                count=h[:,3]
                # Nulls begin at row 2. D9 is only a comparator.
                p=tail(np.r_[count[0],count[2:]])
                pairs=score(u,lab[:1])[0]
                assert pairs.sum()==count[0]
                if not arm:
                    assert (pairs>=bound).all()
                three=disjoint3(pairs)
                if rep<2:
                    assert brute(u,lab[0])==pairs.tolist()
                    assert three==(len(matching(pairs))>=3)
                    assert np.array_equal(score(u,m).sum(1),count)
                row.extend([int(count[0]),int(count[1]),p,int(three),
                            int(p<=.001 and three and count[0]>count[1])])
            rows.append(row)
        z=np.array(rows)
        flags=[[int((z[:,k+2]<=.0025).sum()),int(z[:,k+3].sum()),int(z[:,k+4].sum())]
               for k in (3,8)]
        r=dict(flags=flags,restarts=int(z[:,0].sum())-128,max_joins=int(z[:,1].max()),
               forced_mean=float(z[:,2].mean()),total_mean=float(z[:,3].mean()),data=rows)
        results[dose]=r
        print(cell,dose,flags,r['restarts'],r['forced_mean'],r['total_mean'],flush=True)
    threshold=next((k for k,r in results.items() if results[0]['flags'][0][0]<=8 and
                    r['flags'][0][0]>=96 and r['flags'][1][0]<=8),None)
    write(f'dose_{idx}.json',dict(cell=cell,seconds=time.perf_counter()-t,
          fields=['attempts','join_tries','forced']+
                 [a+b for a in ('plant_','sham_') for b in ('D','D9','p','matching3','strict')],
          results=results,first_passing_dose=threshold))


if __name__=='__main__':
    for i in sys.argv[1:]:
        main(int(i))
