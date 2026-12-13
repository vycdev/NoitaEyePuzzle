"""Minimum observation sets by lazy exact transversal, minimum distance via matching."""
from itertools import combinations
from functools import lru_cache
from time import process_time as cpu
from unittest.mock import patch
from collections import defaultdict, Counter
import numpy as np
from scipy.optimize import linear_sum_assignment
from pysat.solvers import Solver
from pysat.card import CardEnc
from link import support, maps, rivals, replay
from transport import flat, load, save, restrict, witness, sha256

def bits(mask):
    while mask:
        b=mask&-mask
        yield b.bit_length()-1
        mask-=b

def minimal(masks):
    out=[]
    for m in sorted(set(masks),key=lambda x:(x.bit_count(),x)):
        assert m
        if not any((m&x)==x for x in out): out.append(m)
    return tuple(out)

def hit(masks):
    # Every transversal must intersect the first surviving edge.
    @lru_cache(None)
    def visit(edges,k):
        if not edges: return 0
        if not k: return None
        for c in bits(edges[0]):
            b=1<<c
            sub=visit(tuple(e for e in edges if not e&b),k-1)
            if sub is not None: return b|sub
        return None
    for k in range(55):
        v=visit(masks,k)
        if v is not None:
            assert v.bit_count()==k
            return list(bits(v))

def certify(masks,k):
    with Solver(name='g4') as f:
        for m in masks: f.add_clause([c+1 for c in bits(m)])
        f.append_formula(CardEnc.atmost(list(range(1,55)),bound=k-1))
        assert not f.solve()

def difference(x,y):
    return sum(1<<j for j,(a,b) in enumerate(zip(x,y)) if a!=b)

def align(x,y,cells,free):
    """Match fresh labels to maximize agreements on cells. Rename y into x."""
    index={v:i for i,v in enumerate(free)}
    mat=np.zeros((len(free),len(free)),dtype=int)
    for c in cells:
        if x[c] in index and y[c] in index:
            mat[index[x[c]],index[y[c]]]+=1
    r,s=linear_sum_assignment(mat,maximize=True)
    perm={free[j]:free[i] for i,j in zip(r,s)}
    return bytes(perm.get(a,a) for a in y)

def collision(data,cells,free,all_moves):
    seen={}
    for i,records in enumerate(data):
        if i>=8 and not all_moves and not seen: break
        for x in records:
            key=restrict(x,cells,free)
            if key in seen:
                j,y=seen[key]
                if (all_moves and i!=j) or (not all_moves and i>=8):
                    return (j,y,i,x)
            elif all_moves or i<8:
                seen[key]=(i,x)

def minimum(data,groups,free,all_moves):
    # Numeric pairs, even without optimizing fresh names, give valid necessary clauses.
    edges={}
    for i,j in combinations(range(len(groups)),2):
        if not all_moves and not i<8<=j: continue
        for x in groups[i].values():
            for y in groups[j].values():
                d=difference(x,y)
                edges.setdefault(d,(i,x,j,y))
    steps=0
    while True:
        masks=minimal(edges)
        cells=hit(masks)
        bad=collision(data,cells,free,all_moves)
        if not bad: break
        i,x,j,y=bad
        z=align(x,y,cells,free)
        assert all(x[c]==z[c] for c in cells)
        d=difference(x,z)
        assert d and d not in edges
        edges[d]=(i,x,j,z)
        steps+=1
    certify(masks,len(cells))
    print('minimum',all_moves,cells,len(masks),steps,flush=True)
    return dict(cells=cells,rounds=steps,clauses=[[d,i,x.hex(),j,y.hex()] for d in masks
                for i,x,j,y in [edges[d]]])

def distance(data,groups,old,free,text,wire,moves):
    # The optimal assignment on old reads alone gives a lower bound on full distance.
    lower=55
    pairs=[]
    for i in range(8):
        for j in range(8,len(groups)):
            for a,x in groups[i].items():
                for b,y in groups[j].items():
                    z=align(x,y,old,free)
                    d=sum(x[c]!=z[c] for c in old)
                    if d<lower:
                        lower=d
                        pairs=[]
                    if d==lower: pairs.append((i,j,a,b))
    print('distance lower',lower,len(pairs),flush=True)
    # Search for an attaining pair. First compare old representatives,
    # then all extensions of the closest old patterns if necessary.
    cells=list(range(54))
    for exhaustive in (False,True):
        for i,j,a,b in pairs:
            xs=[groups[i][a]]
            ys=[groups[j][b]]
            if exhaustive:
                xs=[x for x in data[i] if restrict(x,old,free)==a]
                ys=[y for y in data[j] if restrict(y,old,free)==b]
            for x in xs:
                for y in ys:
                    z=align(x,y,cells,free)
                    diff=list(bits(difference(x,z)))
                    if len(diff)!=lower: continue
                    keep=[c for c in cells if c not in diff]
                    target=restrict(x,keep,free)
                    matches=[q for q,records in enumerate(data[:8])
                             if any(restrict(r,keep,free)==target for r in records)]
                    proofs=[]
                    for q,sig,base in [(i,x,x),(j,z,y)]:
                        w=witness(text,wire,moves[q],data[q][base],cells,sig)
                        replay(text,wire,sig,moves[q],w)
                        proofs.append(w)
                    return dict(lower=lower,closest=len(pairs),indices=[i,j],erased=diff,
                                offers=matches,keys=proofs,observations=[list(x),list(z)])
    return dict(lower=lower,closest=len(pairs))

def forward(text,wire,moves,old,free):
    data=[]
    groups=[]
    reference=load('census9.json')
    with patch.object(maps,'components',rivals.faster()):
        for m,row in zip(moves,reference['rows'],strict=True):
            proj,extend=support(text,wire,m)
            records=extend(sorted(proj))
            assert sha256(b''.join(sorted(records))).hexdigest()==row['digest']
            data.append({s:bytes(w['sites']) for s,w in records.items()})
            group={restrict(s,old,free):s for s in records}
            assert group.keys()==proj.keys()
            groups.append(group)
    return data,groups

def main():
    start=cpu()
    p=load('inputs.json')
    text,wire,moves=p['text'],p['wire'],p['offers']+p['off']
    free=sorted(set(range(83))-set(flat(wire)))
    old=[i for i,t in enumerate(flat([r[30:] for r in text])) if t not in (20,21)]
    data,groups=forward(text,wire,moves,old,free)
    print('forward',cpu()-start,flush=True)
    result=dict(forward=cpu()-start)
    for name in ('cross','all'):
        result[name]=minimum(data,groups,free,name=='all')
        save('separation.json',result)
    result['distance']=distance(data,groups,old,free,text,wire,moves)
    result['cpu']=cpu()-start
    save('separation.json',result)
    print(result['distance'].get('erased'),result['cpu'])
if __name__=='__main__': main()
