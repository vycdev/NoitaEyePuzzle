"""Run controls.py, forks.py, then this file. No fitted text or choices are saved."""
from collections import Counter
import json
from time import process_time
from model import I, L, OUT, DEPTHS, prepare, cells, split, literal, replay, save
from decide import Back, Forward, Budget, Cap


def route(alg,c,w,ys,remaining):
    start = process_time()
    budget = Budget(remaining)
    obj = alg(c,ys)
    rows = []
    statuses = []
    for m in DEPTHS:
        cap = False
        counts,coords = Counter(),Counter()
        old = budget.n
        for u in range(1,c.A):
            if cap: break
            for v in range(c.A):
                try:
                    ans = obj.decide(m,u,v,budget)
                except Cap:
                    cap = True
                    break
                if ans is not None:
                    replay(c,w,ys,m,ans[0],u,v,ans[1])
                statuses.append(bool(ans))
                counts['yes' if ans is not None else 'no'] += 1
                if alg is Back:
                    if obj.empty is not None: coords[obj.empty] += 1
                    counts['backward_passes'] += obj.calls
                else:
                    if obj.cut is not None:
                        coords[obj.cut] += 1
                        counts['panel'+str(obj.panel)] += 1
                    counts['exact_calls'] += obj.tried
        rows.append(dict(m=m,counts=dict(counts),first_cut=dict(coords),
                         splits=budget.n-old,cap=cap))
    return dict(cpu=process_time()-start,starts=len(obj.starts),rows=rows),statuses


def packet(tag,w,decks,balance):
    start = process_time()
    target = tag=='eyes'
    splits = []
    survivors = []
    lengths = Counter()
    best = ['']
    complete = []
    literals = []
    distinct = set()
    for c in cells(decks):
        ys,record = split(c,w,target)
        splits.append(record)
        if record['status']=='pass':
            survivors.append((c,ys))
        for key,kind,m,b,lens,texts in literal(c,w,ys):
            distinct.add((c.cid,L.base.keyed(key,c.lang),b,m))
            lengths.update(lens)
            if target:
                literals.append([c.cid,key,kind,m,lens])
            for i,t in enumerate(texts):
                if len(t)>len(best[0]): best = [t]
                if len(t)==len(best[0]) and t not in best: best.append(t)
                if len(t)==len(w[i])-c.frame:
                    complete.append([c.cid,key,kind,m,i,t])
    if target:
        assert tuple(c.cid for c,ys in survivors)==I.IDS
        save('literal',literals)
    shared = process_time()-start
    for name in balance: balance[name] -= shared
    decisions = []
    for c,ys in survivors:
        rec = {'id':c.cid}
        checks = []
        for alg in (Back,Forward):
            name = alg.__name__
            row,statuses = route(alg,c,w,ys,balance[name])
            balance[name] -= row['cpu']
            assert balance[name]>0
            rec[name] = row
            checks.append(statuses)
        assert checks[0]==checks[1] and len(checks[0])==3*c.A*(c.A-1)
        assert rec['Back']['starts']==rec['Forward']['starts']
        decisions.append(rec)
        print(tag,c.cid,len(checks[0]),sum(checks[0]),'yes',balance,flush=True)
    return dict(packet=tag,splits=splits,decisions=decisions,common_cpu=shared,
                literal=dict(lens=dict(lengths),longest=best,complete=complete,distinct=len(distinct)))


def main():
    assert all((OUT/(name+'.json')).exists() for name in ['tiny','practice','forks'])
    prepare(True)
    balance = {'Back':600,'Forward':600}
    for tag,w,decks in I.packets():
        if tag=='eyes':
            balance = {'Back':1500,'Forward':1500}
        rec = packet(tag,w,decks,balance)
        save(tag,rec)
        print(tag,len(rec['decisions']),'survivors',rec['literal'],flush=True)
        if rec['literal']['complete']: break


if __name__=='__main__':
    main()
