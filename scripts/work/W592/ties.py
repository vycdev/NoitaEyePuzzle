"""Smallest loss with cross-list ambiguity but no wrong singleton."""
import heapq
from itertools import combinations
from time import process_time as cpu
from pysat.card import CardEnc
from pysat.solvers import Solver
from loss import (flat,load,save,forward,restrict,align,difference,bits,minimal,
                  actual,masks,verified,U)

def tie_sets(i,x,data,groups,free,old):
    # For one offered wire collect minimal differences to any other offer.
    # A lower bound from old reads lets us skip unnecessary full comparisons.
    edges=set()
    lower=set()
    def dominated(d): return any(e&d==e for e in edges)
    for j in range(8):
        if j==i: continue
        needed=set()
        for key,y in groups[j].items():
            for d in masks(x,y,free,old):
                lower.add(d)
                if dominated(d): continue
                z=align(x,y,list(bits(U^d)),free)
                edges.add(difference(x,z))
                if not dominated(d): needed.add(key)
        if needed:
            for y in data[j]:
                if restrict(y,old,free) in needed:
                    edges.update(masks(x,y,free,range(54)))
        edges=set(minimal(edges))
    return minimal(edges),minimal(lower)

def certify(roots,clauses,limit,relax):
    # Each concrete pair sharing all retained reads forces some other offer to fit.
    with Solver(name='g4') as f:
        ids={}
        def conjunction(d):
            if d not in ids:
                v=55+len(ids)
                ids[d]=v
                for c in bits(d): f.add_clause([-v,c+1])
                f.add_clause([v]+[-(c+1) for c in bits(d)])
            return ids[d]
        f.add_clause([conjunction(d) for d in roots])
        for r in clauses:
            f.add_clause([-conjunction(r['diff'])]+[conjunction(e) for e in r['lower' if relax else 'ties']])
        f.append_formula(CardEnc.atmost(list(range(1,55)),bound=limit-1,top_id=54+len(ids)))
        return not f.solve()

def main():
    start=cpu()
    p=load('inputs.json')
    text,wire,moves=p['text'],p['wire'],p['offers']+p['off']
    free=sorted(set(range(83))-set(flat(wire)))
    old=[i for i,t in enumerate(flat([r[30:] for r in text])) if t not in (20,21)]
    data,groups=forward(text,wire,moves,old,free)
    roots=[r[0] for r in load('loss.json')['cross']['clauses']]
    queue=[]
    seen=set()
    clauses=[]
    def push(d):
        if d not in seen:
            heapq.heappush(queue,(d.bit_count(),d))
            seen.add(d)
    def learn(result):
        j,y,i,x=result['example']
        x,y=bytes.fromhex(x),bytes.fromhex(y)
        diff=difference(x,y)
        assert i<8<=j
        verified(i,x,j,y,data,free,text,wire,moves)
        ties,lower=tie_sets(i,x,data,groups,free,old)
        assert not any(e&diff==e for e in ties)
        clauses.append(dict(diff=diff,example=result['example'],ties=ties,lower=lower))
    def query(d):
        assert cpu()-start<1180
        result=actual(data,free,d,text,wire,moves)
        assert result['cross']
        print('query',result['erase'],result['cross'],result['false'],flush=True)
        if result['false']: learn(result)
        return result
    initial=[]
    for d in roots:
        push(d)
        initial.append(query(d))
    checked=0
    while queue:
        size,d=heapq.heappop(queue)
        checked+=1
        for r in clauses:
            if d&r['diff']==r['diff'] and not any(e&d==e for e in r['ties']):
                for e in r['ties']: push(d|e)
                break
        else:
            result=query(d)
            if not result['false']:
                assert certify(roots,clauses,size,False)
                relaxed=certify(roots,clauses,size,True)
                save('ties.json',dict(roots=initial,best=result,clauses=clauses,checked=checked,
                                      relaxed=relaxed,cpu=cpu()-start))
                print('best',size,checked,relaxed,cpu()-start,flush=True)
                return
            for e in clauses[-1]['ties']: push(d|e)
    raise AssertionError('erasing all cells must tie')

if __name__=='__main__': main()
