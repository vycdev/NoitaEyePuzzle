"""One CP-SAT call. Split charts share reset variables only."""
import json,sys,time
from unittest.mock import patch
from tc1481_model import Chart, Puzzle, Contradiction, cp_model, is_l1249

def physical(job,w):
    n=job['n']
    assert sorted(w['deck'])==list(range(n))
    count=0
    for i,(cipher,known) in enumerate(zip(job['messages'],job['known'],strict=True)):
        readers,rows=w['banks'][i%len(w['banks'])]
        assert len(set(readers))==len(readers)==len(rows)==job['alphabet']
        assert all(0<=r<n for r in readers)
        assert all(len(row)==n and is_l1249(row) for row in rows)
        deck=w['deck'][:]
        for g,a in zip(cipher,known,strict=True):
            if a is None: a=readers.index(deck.index(g))
            assert deck[readers[a]]==g
            shifted=deck[-1:]+deck[:-1]
            for s,d in enumerate(rows[a]): deck[d]=shifted[s]
            count+=1
    return count

def extract(parts,s):
    banks=[]
    for p in parts:
        p.replay(s)
        rows=[]
        for row in p.rows:
            move=list(range(p.n))
            for x,y in zip(row[:4],row[4:],strict=True):
                if s.value(x)<p.n: move[s.value(x)]=s.value(y)
            rows.append(move)
        banks.append([[s.value(x) for x in p.reader],rows])
    deck=[None]*p.n
    for g,x in p.reset.items(): deck[s.value(x)]=g
    spare=iter(sorted(set(range(p.n))-set(p.reset)))
    return dict(deck=[g if g is not None else next(spare) for g in deck],banks=banks)

def build(job,split):
    m,k,n,a=(job[x] for x in ('messages','known','n','alphabet'))
    charts=[Chart([x],[y],n,a) for x,y in zip(m,k,strict=True)] if split else [Chart(m,k,n,a)]
    model=cp_model.CpModel()
    parts=[]
    # Extend each root to the same glyph set *before* applying rotation symmetry.
    # Fresh root-only slots have no outgoing arcs.
    for c in charts:
        for g in sorted(set(sum(m,[]))-set(c.slots[0])):
            c.slots[0][g]=len(c.parents)
            c.parents.append(len(c.parents))
        with patch.object(cp_model,'CpModel',return_value=model):
            p=Puzzle(c,n,a,job.get('fixed_key'))
        if parts:
            for g,x in p.reset.items(): model.add(x==parts[0].reset[g])
        parts.append(p)
    return model,parts

def solve(job,split):
    t=time.process_time()
    try: model,parts=build(job,split)
    except Contradiction as e: return dict(status='UNSAT',reason=str(e))
    s=cp_model.CpSolver()
    p=s.parameters
    p.num_search_workers=1
    p.random_seed=1481
    p.cp_model_probing_level=p.linearization_level=p.symmetry_level=0
    p.cp_model_use_sat_presolve=False
    p.max_presolve_iterations=2
    print(json.dumps(dict(build=time.process_time()-t,variables=len(model.proto.variables),
                          constraints=len(model.proto.constraints))),flush=True)
    status=s.solve(model)
    if status==cp_model.MODEL_INVALID: raise ValueError(s.solution_info())
    r=dict(branches=s.num_branches,conflicts=s.num_conflicts,status='UNKNOWN')
    if status==cp_model.INFEASIBLE: r['status']='UNSAT'
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        w=extract(parts,s)
        r.update(status='SAT',w=w,verified=physical(job,w))
    return r

if __name__=='__main__':
    data=json.loads(sys.stdin.readline())
    print('ready',flush=True)
    input()
    r=solve(**data)
    print(json.dumps(r),flush=True)
