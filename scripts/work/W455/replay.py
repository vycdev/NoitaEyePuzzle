"""Recompute coordinates and exact conditional laws independently of CSV scoring."""
import json
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
from math import comb
from time import perf_counter

import screen as sc
from work.W086.replay import physical_panels


def convolution(parts):
    ways = {0:1}
    for terms in parts:
        new = Counter()
        for x,w in ways.items():
            for y,v in terms.items():
                new[x+y] += w*v
        ways = new
    return ways


def tail(ways,obs):
    return Fraction(sum(v for i,v in ways.items() if i>=obs),sum(ways.values()))


def position_law(counts):
    return convolution([{i:comb(b,i)*comb(a,d+e-i) for i in range(max(0,d+e-a),min(b,d+e)+1)}
                        for (d,a),(e,b) in counts])


def attainable(counts):
    # For m identities in one window, optimal placement fills early cells first.
    # A null ties the global optimum iff every window ties its local optimum.
    ways = {0:(Fraction(1),[])}
    for w,((_,a),(_,b)) in enumerate(counts,1):
        more = {}
        for n,(p,plan) in ways.items():
            for m in range(min(10-n,a+b)+1):
                k = max(0,m-a)
                prob = p * Fraction(comb(a,m-k)*comb(b,k),comb(a+b,m))
                if n+m not in more or prob<more[n+m][0]:
                    more[n+m] = prob, plan+([(w,m)] if m else [])
        ways = more
    return {i:[str(p),float(p),plan] for i,(p,plan) in ways.items()}


def maxima(edges):
    # Independent source-support bound, allowing even incompatible destinations.
    best = 0
    for src in set(z[0] for z in edges.values()):
        sites = [edge for edge,(x,y) in edges.items() if x==src]
        for size in range(len(sites),best,-1):
            if any(len(set(sum(t,())))==2*size for t in combinations(sites,size)):
                best = size
                break
    return best


def verify(panels, spans, is_unique, record, quartiles):
    train_sites = set()
    observations = []
    for idx, (i,s,j,t,n) in enumerate(spans,1):
        left = panels[i][s+1:s+n+1]
        right = panels[j][t+1:t+n+1]
        assert len(left)==len(right)==n
        assert [left.index(a) for a in left]==[right.index(b) for b in right]
        for k,(x,y) in enumerate(zip(left,right)):
            edge = ((i,s+k),(j,t+k))
            if idx%2:
                train_sites.update(edge)
            observations.append((idx,k,n-k<=(n+3)//4,edge,x,y))
    owned,odd,held = set(),set(),set()
    diff,learn,source = Counter(),Counter(),Counter()
    bins = [[[0,0],[0,0]] for _ in spans]
    test,agreements = [],[]
    for w,k,q,edge,x,y in observations:
        if not is_unique or edge not in owned:
            bins[w-1][q][1] += 1
            bins[w-1][q][0] += x!=y
            source[x] += 1
            if x!=y:
                diff[x,y] += 1
            else:
                agreements.append((edge,x))
        owned.add(edge)
        if w%2:
            if x!=y and (not is_unique or edge not in odd):
                learn[x,y]+=1
            odd.add(edge)
        elif not train_sites.intersection(edge):
            if not is_unique or edge not in held:
                test.append((w,k,edge,x,y))
            held.add(edge)
    assert bins==record['by_window']
    summary = record['summary']
    top = sorted(diff,key=lambda p:(-diff[p],p))
    assert summary['n']==sum(source.values()) and summary['diff']==sum(diff.values())
    assert summary['types']==len(diff) and summary['top']==[[*p,diff[p]] for p in top[:3]]
    assert summary['exposures']==source[top[0][0]]
    exact = tail(position_law(bins),sum(z[1][0] for z in bins))
    sel = min(learn,key=lambda p:(-learn[p],p))
    x,y = sel
    transfer = record['transfer']
    assert [x,y,learn[sel]]==transfer['train']['top'][0]
    assert len(test)==transfer['test_n'] and (len(odd) if is_unique else sum(w%2 for w,*_ in observations))==transfer['train']['n']
    preds = [[w,k,q,list(a),list(b),u,v] for w,k,q,(a,b),u,v in observations
             if u==x and (w,k,(a,b),u,v) in test]
    assert preds==transfer['forecasts']
    assert sum(v!=y for *_,v in preds)==transfer['wrong']
    pool = next(g for g in quartiles if y in g)
    targets = defaultdict(list)
    for w,k,q,a,b,u,v in preds:
        targets[b[0]].append(v)
    law = convolution([Counter(dest.count(z) for z in pool) for dest in targets.values()])
    hits = sum(v==y for *_,v in preds)
    assert hits==transfer['panel']['observed']
    assert all(transfer['panel']['histogram'].get(str(j),0)==0 or law.get(j,0)>0 for j in range(len(preds)+1))
    return dict(agreements=agreements,position_exact=str(exact),best_position=attainable(bins),
                train_sites=len(train_sites),test_sites=len(set(sum(held,()))),
                test_edges_by_window=dict(Counter(w for w,*_ in test)),
                source_ceiling=maxima({e:(u,v) for w,k,e,u,v in test}),
                transfer_law=dict(law),transfer_exact=str(tail(law,hits)),
                source_supported=len(targets),ties=sorted(p for p in learn if learn[p]==learn[sel]))


def main():
    start = perf_counter()
    d = json.loads((sc.OUT/'screen.json').read_text())
    physical = physical_panels()
    panels = [[z[-1] for z in cells] for cells in physical.values()]
    freq = Counter(x for p in panels for x in p[1:])
    ranks = sorted(freq,key=lambda x:(freq[x],x))
    groups = [ranks[j:j+21] for j in range(0,83,21)]
    assert groups==d['quartiles']
    fixed = json.loads(sc.FIX.read_text())['windows']
    spans = [[w['bodies'][0],w['starts'][0],w['bodies'][1],w['starts'][1],w['width']] for w in fixed]
    result = dict(tiles=sum(map(len,panels)))
    for tag in ['repaired','original']:
        if tag=='original':
            spans = json.loads(sc.OLD.read_text())['windows']
        assert spans==d[tag]['windows']
        result[tag]={}
        for key in ['dedup','occurrence']:
            q = verify(panels,spans,key=='dedup',d[tag][key],groups)
            result[tag][key]=q
            print(tag,key,{k:v for k,v in q.items() if k not in ('best_position','ties')},len(q['ties']))
            print(next(item for item in q['best_position'].items() if item[1][1]<=.025))
    sc.save('replay.json',result,start)


if __name__=='__main__':
    main()
