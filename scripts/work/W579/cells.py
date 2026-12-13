"""Charge a relaxed copy violation to one or both physical endpoints, at most once."""
from collections import Counter
import itertools
from time import monotonic
import json

import networkx as nx
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix
from dual import UNIT, chains, separate
from forest import atlas, canonical, cuts, OUT, rng
from copies import ATLAS
from check import prove_forest, prove_path


def endpoint_pairs():
    physical = {}
    for rec,group in zip(json.loads(ATLAS.read_text())['rows'],atlas()):
        s,t = rec['bodies']
        for e in group:
            key = canonical(e)
            pair = tuple(sorted(((s,e[0]),(t,e[2]))))
            if pair in physical:
                assert physical[pair]==key
            physical[pair] = key
    return sorted((link,pair) for pair,link in physical.items())


def certificate(data,relations,pairs):
    # For each edge, split total witness weight over a charge to endpoints and a
    # remainder paid for as if the edge could always be dropped.
    weights = Counter()
    gain = 0
    for support,cap,kind,amount in data['witnesses']:
        assert amount>0 and len(set(support))==len(support)
        edges = [relations[i] for i in support]
        if kind=='forest':
            prove_forest(edges,cap,1)
        else:
            assert cap==len(edges)-1
            prove_path(edges)
        gain += amount*(len(edges)-cap)
        for i in support:
            weights[i] += amount
    vertices = Counter()
    assert len(pairs)==len(data['prices'])
    for i,((x,y),p) in enumerate(zip(pairs,data['prices'])):
        assert p>=0
        amount = min(weights[i],p)
        vertices[x] += amount
        vertices[y] += amount
        gain -= weights[i]-amount
    return gain-sum(max(0,z-data['unit']) for z in vertices.values())


def cover(relations,pairs,rounds):
    n = len(relations)
    vertices = sorted(set(itertools.chain(*pairs)))
    nv = len(vertices)
    vi = {v:i for i,v in enumerate(vertices)}
    edge = {e:i for i,e in enumerate(relations)}
    # Multiple physical constraints can induce the same time and label relation.
    # A forest uses one representative, chosen afresh by the separation routine.
    pool = {}
    windows = {}
    for a,j,d,f in cuts(relations):
        windows[a,j] = True
        key = tuple(sorted(edge[e] for e in f))
        if key not in pool or pool[key][0]>j-a:
            pool[key] = (j-a,'forest')
    for s in chains(relations):
        if s not in pool:
            pool[s] = (len(s)-1,'chain')
    if not pool:
        return dict(lower=0)
    best = None
    for it in range(rounds):
        keys = list(pool)
        row,col,vals,rhs = [],[],[],[]
        for i,(x,y) in enumerate(pairs):
            row.extend([i]*3)
            col.extend([i,n+vi[x],n+vi[y]])
            vals.extend([1,-1,-1])
            rhs.append(0)
        for j,s in enumerate(keys):
            row.extend([n+j]*len(s))
            col.extend(s)
            vals.extend([-1]*len(s))
            rhs.append(pool[s][0]-len(s))
        mat = csr_matrix((vals,(row,col)),shape=(len(rhs),n+nv))
        ans = linprog(np.r_[np.zeros(n),np.ones(nv)],mat,rhs,bounds=(0,1),
                      method='highs-ds',options={'threads':1})
        assert ans.success
        z = np.rint(-UNIT*ans.ineqlin.marginals).astype(np.int64).tolist()
        proof = dict(unit=UNIT,prices=z[:n],witnesses=[(s,*pool[s],z[n+i])
                    for i,s in enumerate(keys) if z[n+i]>0])
        score = certificate(proof,relations,pairs)
        assert score/UNIT<=ans.fun+1e-5
        if best is None or score>best['integer']:
            best = dict(integer=score,lower=-(-score//UNIT),**proof)
        updates = sorted(separate(relations,windows,1,1-ans.x[:n]),reverse=True)
        if n>100 and it%5==0:
            print(it,n,nv,len(keys),len(updates),score/UNIT,flush=True)
        if not updates:
            break
        # Discard zero-price cuts before the next separation to keep the LP small.
        pool = {s:pool[s] for i,s in enumerate(keys) if z[n+i]>0 or pool[s][1]=='chain'}
        for _,s,h in updates[:250]:
            if s not in pool or pool[s][0]>h:
                pool[s] = (h,'forest')
    best.update(rounds=it+1,remaining=len(updates))
    return best


def control():
    g = rng('vertex',0)
    for it in range(24):
        nodes = [(t,g.randrange(6)) for t in range(6)]
        links = sorted(g.sample(list(itertools.combinations(range(6),2)),10))
        rel = [(*nodes[a],*nodes[b]) for a,b in links]
        cert = cover(rel,links,5)
        truth = 6
        for mask in range(64):
            keep = [e for e,(a,b) in zip(rel,links) if not (mask>>a&1 or mask>>b&1)]
            if not list(cuts(keep)) and not list(chains(keep)):
                truth = min(truth,mask.bit_count())
        assert cert['lower']<=truth


def main():
    start = monotonic()
    control()
    rel,pairs = zip(*endpoint_pairs())
    graph = nx.Graph(pairs)
    indep = len(graph)-nx.number_connected_components(graph)
    degrees = sorted((d for v,d in graph.degree),reverse=True)
    threshold = read_bound()
    cheap = next(j for j in range(len(degrees)+1) if sum(degrees[:j])>=threshold)
    print(len(graph),len(rel),len(set(rel)),indep,Counter(degrees),cheap,flush=True)
    proof = cover(rel,pairs,40)
    out = dict(seconds=monotonic()-start,independent=indep,cells=len(graph),links=len(rel),
               degree_floor=cheap,from_links=threshold,proof=proof)
    (OUT/'cells.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
    print(out['seconds'],proof['integer'],proof['lower'],proof['remaining'])


def read_bound():
    # Use the forest-only receipt even if the second type is available.
    return json.loads((OUT/'dual.json').read_text())['results']['1']['lower']


if __name__=='__main__':
    main()
