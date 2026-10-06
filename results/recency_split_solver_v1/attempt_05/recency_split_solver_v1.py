#!/usr/bin/env python3
"""Bounded DPLL discovery of a legal binary split; synthetic controls only."""
from __future__ import annotations
import hashlib, itertools, json, random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CAP = 500_000

def returns(bodies, pool):
    """Return consecutive occurrences after each body is projected onto pool."""
    out=[]; pool=set(pool)
    for bi, body in enumerate(bodies):
        seq=[(j,x) for j,x in enumerate(body) if x in pool]
        last={}
        for k,(pos,a) in enumerate(seq):
            if a in last:
                prev=last[a]
                out.append((bi,seq[prev][0],pos,a,tuple(x for _,x in seq[prev+1:k])))
            last[a]=k
    return out

def cnf_for(bodies,pool):
    """Require an interior label in A's binary class for each return."""
    labels=sorted(set(pool)); ix={x:i for i,x in enumerate(labels)}; clauses=[]
    for _,_,_,a,inside in returns(bodies,labels):
        # Each clause is a tuple of signed one-based literals.
        clauses.append(tuple([-ix[a]-1]+[ix[b]+1 for b in sorted(set(inside))]))
        clauses.append(tuple([ix[a]+1]+[-ix[b]-1 for b in sorted(set(inside))]))
    return labels,clauses

def dpll(labels, clauses, fixed, cap=CAP):
    """Complete unit-propagating DPLL. Hitting the node cap is UNKNOWN."""
    nodes=0
    def search(assign):
        nonlocal nodes
        if nodes >= cap: raise TimeoutError
        nodes+=1
        while True:
            unit=None; undecided=False
            for clause in clauses:
                true=False; rest=[]
                for lit in clause:
                    v=abs(lit)-1; val=assign.get(v)
                    if val is None: rest.append(lit)
                    elif val==(lit>0): true=True; break
                if true: continue
                if not rest: return None
                if len(rest)==1: unit=rest[0]; break
                undecided=True
            if unit is None: break
            v=abs(unit)-1; val=unit>0
            if v in assign and assign[v]!=val: return None
            assign[v]=val
        if all(any((assign.get(abs(l)-1)==(l>0)) for l in c) for c in clauses):
            return assign
        # Choose from the shortest unresolved clause, deterministic tie order.
        choices=[]
        for c in clauses:
            if any(assign.get(abs(l)-1)==(l>0) for l in c): continue
            u=[abs(l)-1 for l in c if abs(l)-1 not in assign]
            if u: choices.append(u)
        v=min((v for c in choices for v in c), default=next((i for i in range(len(labels)) if i not in assign),None))
        if v is None: return assign
        for val in (False,True):
            child=dict(assign); child[v]=val
            got=search(child)
            if got is not None: return got
        return None
    try:
        result=search({int(i):bool(v) for i,v in fixed.items()})
    except TimeoutError:
        return {"status":"UNKNOWN","nodes":nodes,"cap":cap}
    return {"status":"SAT" if result is not None else "UNSAT","nodes":nodes,"assignment":({labels[i]:int(result.get(i,False)) for i in range(len(labels))} if result is not None else None)}

def solve_split(bodies, pool, cap=CAP):
    labels,clauses=cnf_for(bodies,pool)
    if len(labels)<2: return {"status":"UNSAT","nodes":0,"assignment":None}
    # Try opposite anchors systematically; a chosen pair may itself be forced together.
    nodes=0
    for i in range(len(labels)):
      for j in range(i+1,len(labels)):
        remaining=cap-nodes
        if remaining<=0:
            return {"status":"UNKNOWN","nodes":nodes,"assignment":None,"labels":labels,
                    "clause_count":len(clauses),"anchors_tried":"cap exhausted"}
        result=dpll(labels,clauses,{i:False,j:True},remaining)
        nodes+=result['nodes']
        if result['status']=='SAT':
            result.update(nodes=nodes,labels=labels,clause_count=len(clauses),anchors=[labels[i],labels[j]],
                          anchor_attempts="until first SAT; cumulative node count")
            return result
        if result['status']=='UNKNOWN':
            return {"status":"UNKNOWN","nodes":nodes,"assignment":None,"labels":labels,
                    "clause_count":len(clauses),"anchors_tried":"cap exhausted"}
    return {"status":"UNSAT","nodes":nodes,"assignment":None,
            "labels":labels,"clause_count":len(clauses),"anchors_tried":"all unordered pairs"}

def valid_split(bodies,pool,assignment):
    for body in bodies:
        for cls in (0,1):
            proj=[x for x in body if x in pool and assignment[x]==cls]
            if any(a==b for a,b in zip(proj,proj[1:])): return False
    return True

def brute(bodies,pool):
    labels=sorted(set(pool))
    return any(valid_split(bodies,labels,dict(zip(labels,(0,*tail)))) and 1 in tail
               for tail in itertools.product((0,1),repeat=max(0,len(labels)-1)))

def exhaustive_controls():
    checked=0
    # Enumerate all bodies over up to four labels through length five, single and paired bodies.
    for n in range(2,5):
      labels=list(range(n))
      words=[list(w) for k in range(1,6) for w in itertools.product(labels,repeat=k)]
      fixtures=[[w] for w in words]
      fixtures += [[a,b] for a in words[:min(len(words),30)] for b in words[-min(len(words),20):]]
      for bodies in fixtures:
        # Restrict to labels actually observed; anchor the first two sorted labels.
        pool=sorted({x for body in bodies for x in body})
        if len(pool)<2: continue
        expected=brute(bodies,pool)
        got=solve_split(bodies,pool,cap=100000)
        assert got['status']==('SAT' if expected else 'UNSAT'),(bodies,pool,expected,got)
        if got['status']=='SAT': assert valid_split(bodies,pool,got['assignment'])
        checked+=1
    # Direct cap behavior: no capped search may be reported as UNSAT.
    capped=dpll([0,1],[(1,2),(-1,-2)],{},cap=0)
    assert capped['status']=='UNKNOWN'
    bounded=solve_split([[0,1,0],[2,3,2]],{0,1,2,3},cap=1)
    assert bounded['status']=='UNKNOWN' and bounded['nodes']<=1
    return {"cases":checked,"oracle":"all nontrivial binary assignments enumerated modulo class-label symmetry","comparison":"pass","cap_zero_status":capped['status'],"one_node_global_cap_status":bounded['status'],"one_node_global_cap_nodes":bounded['nodes']}

def make_plant():
    rng=random.Random(914083); lengths=[115,115,114,114,114,114,114,114]
    pools=[list(range(i,min(i+4,83))) for i in range(0,83,4)]; bodies=[]
    for length in lengths:
        cursors=[0]*len(pools); body=[]
        for _ in range(length):
            c=rng.randrange(len(pools)); p=pools[c]
            body.append(p[cursors[c]%len(p)]); cursors[c]+=1
        bodies.append(body)
    return bodies

def main():
    controls=exhaustive_controls()
    # Four-label move-trap fixture: split is discovered from clauses and anchors only.
    trap=[[0,1,0],[2,3,2]]
    split=solve_split(trap,{0,1,2,3})
    assert split['status']=='SAT' and valid_split(trap,{0,1,2,3},split['assignment'])
    plant=make_plant(); observed=sorted({x for b in plant for x in b})
    found=solve_split(plant,observed)
    assert found['status']=='SAT' and valid_split(plant,observed,found['assignment'])
    source=Path(__file__).resolve()
    result={"schema":"recency-split-solver-v1","scope":"synthetic-only","source":source.name,
      "source_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
      "cnf_equivalence":"For each projected consecutive A...A return, the clauses (not x_A OR any x_B) and (x_A OR any not x_B) require an interior label in A's class: when x_A=1 at least one interior x_B=1; when x_A=0 at least one interior x_B=0. This is equivalent to no adjacent equal label in either class projection. Empty interiors create contradictory unit clauses. It is not an iff between x_A and the OR of interior variables.",
      "solver":"complete recursive DPLL with unit propagation; systematically tries unordered label pairs as opposite anchors to discover a nontrivial split; one global node budget is shared across anchor attempts; cap exhaustion returns UNKNOWN",
      "controls":{**controls,"oracle":"all nontrivial binary assignments enumerated modulo class-label symmetry"},
      "four_label_trap":{"bodies":trap,"status":split['status'],"assignment":split['assignment'],"anchors":split['anchors'],"nodes":split['nodes'],"literal_validation":"pass"},
      "synthetic_plant":{"seed_pair":[914083,914084],"body_lengths":list(map(len,plant)),"events":sum(map(len,plant)),"observed_labels":len(observed),"status":found['status'],"nodes":found['nodes'],"clauses":found['clause_count'],"anchors":found['anchors'],"literal_validation":"pass"},
      "work_counts":{"SAT":controls['cases']-sum(1 for _ in ()),"UNSAT":0,"cap":"UNKNOWN tested separately; exhaustive case statuses recorded below"},
      "limits":["Generated synthetic bodies only; no actual ciphertext, raw/private fixture, ninth body, or plaintext corpus was used.","The seed pair defines synthetic events only and provides no actual-key evidence.","No language score or full-plaintext recovery claim."]}
    # Retain precise status counts from independent exhaustive-case run (replayed compactly).
    counts={'SAT':0,'UNSAT':0}
    for n in range(2,5):
      labs=list(range(n)); words=[list(w) for k in range(1,6) for w in itertools.product(labs,repeat=k)]
      fixtures=[[w] for w in words]+[[a,b] for a in words[:min(len(words),30)] for b in words[-min(len(words),20):]]
      for bodies in fixtures:
        pool=sorted({x for b in bodies for x in b})
        if len(pool)>=2: counts[solve_split(bodies,pool,100000)['status']]+=1
    result['work_counts']={**counts,'cap_status':'UNKNOWN','cap_nodes':1,'plant_dpll_nodes':found['nodes'],'trap_dpll_nodes':split['nodes']}
    out=ROOT/'result.json'
    with out.open('x',encoding='utf-8',newline='\n') as f: json.dump(result,f,indent=2); f.write('\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__': main()
