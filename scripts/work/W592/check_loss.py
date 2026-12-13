"""Verify separators on independent reverse projections and by SAT duality."""
from time import process_time as cpu
from itertools import combinations
from math import comb
from pysat.solvers import Solver
from transport import load,save,flat,support,witness,trace

def cells(m):
    return [c for c in range(54) if m&(1<<c)]

def verify():
    start=cpu()
    p=load('inputs.json')
    text,wire,moves=p['text'],p['wire'],p['offers']+p['off']
    fixed=set(flat(wire))
    old=[i for i,t in enumerate(flat([r[30:] for r in text])) if t not in (20,21)]
    records=[]
    for m in moves:
        part,_=support(text,wire,m,True)
        records.append([dict(zip(old,key,strict=True)) for key in part])
    assert [len(r) for r in records]==[r['old'] for r in load('census9.json')['rows']]
    out={}
    for kind in ('cross','all'):
        obj=load('loss.json')[kind]
        edges=[e[0] for e in obj['clauses']]
        ts=obj['transversals']
        with Solver(name='g4') as f:
            for e in edges: f.add_clause([c+1 for c in cells(e)])
            for t in ts:
                assert all(t&e for e in edges)
                assert all(any(e&t==1<<c for e in edges) for c in cells(t))
                f.add_clause([-c-1 for c in cells(t)])
            assert not f.solve()
        tally=[0]*55
        for n in range(len(edges)+1):
            for subset in combinations(edges,n):
                union=0
                for e in subset: union|=e
                for k in range(55): tally[k]+=(-1)**n*comb(54-union.bit_count(),k)
        assert tally==obj['totals']
        for t in ts:
            indices=cells(t)
            assert set(indices)<=set(old)
            seen={}
            for i,group in enumerate(records):
                for pat in group:
                    # Fresh glyphs represented by first retained cell index plus 83.
                    novel={}
                    key=tuple(pat[j] if pat[j] in fixed else novel.setdefault(pat[j],83+j) for j in indices)
                    owner=i if kind=='all' else int(i>=8)
                    assert seen.setdefault(key,owner)==owner
        out[kind]=dict(checked=len(ts),masks=sum(tally))
    out['cpu']=cpu()-start
    print(out)
    save('dual.json',out)
if __name__=='__main__': verify()
