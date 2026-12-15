"""Literal forward/inverse comparison, shared split test and anonymous decisions."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from math import prod
from time import process_time
import json
import sys
from core import (IDS, L, base, old, prepare, keyed, ROUTES, RULES, CLEAR, rng, clock, OUT,
                  ROOT, HERE, check_path, verify, fmt, tapes, invoke, save, digest)


def read(name):
    return json.loads((OUT/(name+'.json')).read_text())


def packets(group):
    w = L.eye_wires()
    assert [len(v)-1 for v in w] == [98,102,117,101,136,123,118,119,113]
    for i, t in ((0,25),(6,21)):
        assert len({tuple(v[1:t]) for v in w[i:i+3]}) == 1
        assert len({v[t] for v in w[i:i+3]}) == 3
    if group == 'eyes':
        yield 'eyes', w, base.decks()
        return
    assert group == 'null'
    for i in range(8):
        p = list(range(83))
        rng('body',i).shuffle(p)
        yield 'R'+str(i), [[z[0]]+[p[g] for g in z[1:]] for z in w],base.decks()
    for i in range(8):
        p = list(range(74))
        rng('head',i).shuffle(p)
        yield 'H'+str(i),w,{k:tuple(B[x] for x in p)+B[74:] for k,B in base.decks().items()}


def splits(w):
    table = json.loads((ROOT/'results/work/W756/split.json').read_text())
    out = []
    for cid in range(48):
        c = L.Cell(cid)
        ys = [L.trace(c,z) for z in w]
        ok, events = old.eyes.split_check_table(c,ys)
        ok2, failure = old.eyes.split_check_physical(c,w)
        assert ok == ok2 == (cid in IDS)
        if not ok:
            assert failure[0] == events[-1]['t']
            assert failure[1] == events[-1]['panels']
        row = dict(cid=cid,label=c.label(),split_ok=ok,fail_t=None if ok else failure[0],
                   fail_panels=None if ok else events[-1]['panels'],
                   split_events=[[e['t'],e['nvals'],len(e['rows'])] for e in events if e['nvals']>1])
        assert row == table[cid]
        out.append([cid,None if ok else c.frame+failure[0]])
    save('splits',out)


def history(w, c, pairs):
    # Include the differences between clearing and each of the saved rules.
    equal = {}
    opp = {}
    for rule in RULES:
        ks = pairs[rule][0]
        base_k = pairs['ZV' if rule[1]=='V' else 'Z+'][0]
        equal[rule] = sum(x!=y for u,v in zip(ks,base_k) for x,y in zip(u,v))
        opp[rule] = sum(g==h and ks[i][t]!=ks[j][t] for i,j in combinations(range(9),2)
                        for t,(g,h) in enumerate(zip(w[i][c.frame:-1],w[j][c.frame:-1]),1))
    return dict(changed=equal,opposing=opp)


def make(group):
    cases = []
    literals = {}
    inputs = {}
    complete = []
    seen = set()
    for name,w,decks in packets(group):
        if group=='eyes':
            splits(w)
        cache = {}
        for cid in IDS:
            c = old.cell(cid,decks)
            ys,ev = old.traces(c,w)
            tag = f'{name}_{cid}'
            info = inputs[tag] = dict(events=ev,frame=c.frame)
            if ys is None:
                assert all(z[c.frame]==c.B[0] for z in w) and c.frame==1
                info['failure'] = 'barred'
                continue
            if ev[-1][2]==0:
                info['failure'] = c.frame+ev[-1][0]
            key = (c.start,c.frame)
            if key not in cache:
                cache[key] = {rule:tapes(c,w,rule) for rule in RULES+CLEAR}
            pairs = cache[key]
            if group=='eyes':
                info.update(history(w,c,pairs))
            info['sha'] = {}
            orders = [keyed(c,k) for k in L.KEYS]
            assert len(set(map(tuple,orders))) == 8
            for rule,(ka,kb) in pairs.items():
                label = tag+'_'+rule
                lengths = []
                longest = ''
                for i,pi in enumerate(orders):
                    row = []
                    for j,z in enumerate(w):
                        js = check_path(c,z,ys[j],rule,ka[j],kb[j],30,pi)
                        row.append(len(js))
                        if len(js)>len(longest):
                            longest = ''.join(c.alpha[x] for x in js)
                        if len(js)==len(ys[j]):
                            complete.append([label,L.KEYS[i],base.PANELS[j],''.join(c.alpha[x] for x in js)])
                    lengths.append(row)
                literals[label] = dict(lens=lengths,longest=longest)
                a = fmt(label,c,ys,ka)
                b = fmt(label,c,ys,kb)
                assert a==b
                h = digest(a.partition(' ')[2].encode())
                info['sha'][rule] = h
                seen.add(h)
                if 'failure' not in info:
                    weight = prod(n for t,nv,n in ev if nv>1)
                    cases.append((weight,label,a,b,c,w,ys,rule))
    save(group+'_inputs',inputs)
    save(group+'_literal',dict(data=literals,complete=complete,distinct=len(seen)))
    print(clock(),group,'grid',len(inputs),'to decide',len(cases),'distinct',len(seen),
          'complete',complete,flush=True)
    if complete:
        raise RuntimeError('Read completed panels before proceeding')
    # Fewest legal combinations across forks first. Stable ties in packet/ID/rule order.
    return sorted(cases,key=lambda case:case[0])


def solve(group,route,cases):
    budget = 1200 if group=='eyes' else 475
    start = clock()
    records = []
    cost = 0.
    for i,(weight,tag,a,b,c,w,ys,rule) in enumerate(cases):
        limit = (budget-cost)/(len(cases)-i)
        assert limit > 0
        rec,wit = invoke(route,[(a if route=='rows' else b,limit,-1)])[0]
        if wit:
            verify(c,w,ys,rule,wit)
            rec['regenerated'] = True
        cost += rec['sec']
        records.append(rec)
        if (i+1)%24==0 or i+1==len(cases):
            print(clock(),group,route,i+1,weight,round(cost,3),Counter(r['status'] for r in records),flush=True)
            save(group+'_'+route,dict(start=start,end=clock(),cpu=cost,records=records))
    assert cost<=budget
    return records


def main(group):
    assert read('tiny')['zero_cap'] and len(read('forks')['data'])==8
    for route in ROUTES:
        assert len(read('practice_'+route)['records'])==360
    t = process_time()
    start = clock()
    prepare(real=True)
    sources = {p.name:digest(p.read_bytes()) for p in HERE.glob('*.py')}
    cases = make(group)
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = [pool.submit(solve,group,route,cases) for route in ROUTES]
        a,b = [j.result() for j in jobs]
    for r,s in zip(a,b):
        assert r['tag']==s['tag'] and (r['status']==s['status'] or 'CAP' in (r['status'],s['status']))
    save(group+'_run',dict(start=start,end=clock(),python=process_time()-t,sources=sources))


if __name__ == '__main__':
    main(sys.argv[1])
