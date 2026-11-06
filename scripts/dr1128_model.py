"""Exact unknown-codebook puzzle models; no language or assumed passage equations."""
import sys
sys.dont_write_bytecode = True
from dr1128_common import *
def permutation(D,n=83):
    return [0]+list(D)+[x for x in range(1,n) if x not in D]
def charts(P,B):
    out=[list(range(len(P)))]
    for _ in range(1,B):out.append([P[x] for x in out[-1]])
    return out
def encode(D,P,q,texts,sigma,switch=49):
    n=len(P);ph=charts(P,len(texts));out=[]
    for b,row in enumerate(texts):
        state=q;cy=[]
        for t,a in enumerate(row):
            state=(state+D[a])%n;cy.append(sigma[state if t<switch else ph[b][state]])
        out.append(cy)
    return out
def physical_facts(ct,n=83,switch=49):
    fs={}
    for b,row in enumerate(ct):
        if row:fs.setdefault((n,row[0],0,0 if switch else b),[]).append([b,0])
        for t in range(1,len(row)):
            fs.setdefault((row[t-1],row[t],0 if t-1<switch else b,0 if t<switch else b),[]).append([b,t-1,t])
    return [dict(id=i,edge=list(e),occurrences=occ) for i,(e,occ) in enumerate(sorted(fs.items()))]
def literal_check(spec,w):
    """Forward chart simulation checks a partial coordinate witness independently."""
    n=spec.get('n',83);A=spec.get('A',27);P=w['P'];D=P[1:A+1];pos=dict(w['assignment']);q=w['q']
    if sorted(P)!=list(range(n)) or P[0]!=0:return False
    if spec.get('rung','G1')=='G1' and P!=permutation(D,n):return False
    if len(set(pos.values()))!=len(pos) or any(not 0<=x<n for x in pos.values()):return False
    ph=charts(P,spec.get('B',9))
    for f in spec['facts']:
        u,v,p,c=f['edge'];target=pos[v]
        source=q if u==n else next(s for s in range(n) if ph[p][s]==pos[u])
        ok=False
        for d in D:
            s=source
            for _ in range(d):s=(s+1)%n
            if ph[c][s]==target:ok=True;break
        if not ok:return False
    if 'pin_D' in spec and D!=spec['pin_D']:return False
    if 'pin_P' in spec and P!=spec['pin_P']:return False
    return True
def cp_solve(spec,cap):
    from ortools.sat.python import cp_model
    began=time.monotonic();n=spec.get('n',83);A=spec.get('A',27);B=spec.get('B',9);m=cp_model.CpModel()
    labels=sorted({x for f in spec['facts'] for x in f['edge'][:2] if x!=n}|set(spec.get('labels',[])))
    pinned=spec.get('pin_P')
    if pinned is None and 'pin_D' in spec and spec.get('rung','G1')=='G1':pinned=permutation(spec['pin_D'],n)
    P=[m.new_int_var(0,n-1,f'P{i}') for i in range(n)];m.add_all_different(P);m.add(P[0]==0)
    if spec.get('rung','G1')=='G1':
        for i in range(A+1,n-1):m.add(P[i]<P[i+1])
    if 'pin_D' in spec:
        for p,d in zip(P[1:A+1],spec['pin_D']):m.add(p==d)
    if pinned is not None:
        for p,d in zip(P,pinned):m.add(p==d)
    D=P[1:A+1];pos={g:m.new_int_var(0,n-1,f'x{g}') for g in labels};m.add_all_different(list(pos.values()))
    q=m.new_int_var(0,n-1,'q');powers={};maxpower={g:0 for g in labels}
    for f in spec['facts']:
        u,v,p,c=f['edge']
        if u!=n:maxpower[u]=max(maxpower[u],p)
        maxpower[v]=max(maxpower[v],c)
    for g in labels:
        powers[0,g]=pos[g]
        for b in range(1,maxpower[g]+1):
            z=m.new_int_var(0,n-1,f'z{b}_{g}');powers[b,g]=z
            m.add_element(z,pinned if pinned is not None else P,powers[b-1,g])
    assumptions={}
    for i,f in enumerate(spec['facts']):
        u,v,p,c=f['edge'];source=q if u==n else powers[p,u];target=powers[c,v]
        delta=m.new_int_var(0,n-1,f'delta{i}');m.add_modulo_equality(delta,target-source+n,n)
        a=m.new_int_var(0,A-1,f'a{i}');chosen=m.new_int_var(1,n-1,f'chosen{i}')
        m.add_element(a,D,chosen);e=m.add(delta==chosen)
        if spec.get('core'):
            active=m.new_bool_var(f'fact{i}');e.only_enforce_if(active);m.add_assumption(active);assumptions[active.index]=i
    hint=spec.get('hint',{})
    if hint:
        m.add_hint(q,hint['q'])
        for g,x in hint['assignment']:
            if g in pos:m.add_hint(pos[g],x)
        for p,d in zip(P,hint['P']):m.add_hint(p,d)
    build_seconds=time.monotonic()-began
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.random_seed=1128000000
    solver.parameters.max_time_in_seconds=max(.001,cap-(time.monotonic()-began))
    enumerate_=bool(spec.get('enumerate'));solver.parameters.enumerate_all_solutions=enumerate_
    class Collect(cp_model.CpSolverSolutionCallback):
        def __init__(self):super().__init__();self.rows=[]
        def on_solution_callback(self):
            self.rows.append(dict(P=[self.value(p) for p in P],q=self.value(q),assignment=[[g,self.value(pos[g])] for g in labels]))
    collector=Collect();st=solver.solve(m,collector if enumerate_ else None)
    result=dict(status='UNSAT' if st==cp_model.INFEASIBLE else 'SAT' if st in [cp_model.OPTIMAL,cp_model.FEASIBLE] else 'CAPPED' if st==cp_model.UNKNOWN else 'MODEL_INVALID',solver_status=solver.status_name(st),seconds=time.monotonic()-began,build_seconds=build_seconds,branches=solver.num_branches,conflicts=solver.num_conflicts,model_variables=len(m.proto.variables),model_constraints=len(m.proto.constraints))
    if result['status']=='SAT':
        result['witnesses']=collector.rows if enumerate_ else [dict(P=[solver.value(p) for p in P],q=solver.value(q),assignment=[[g,solver.value(pos[g])] for g in labels])]
        result['enumeration_complete']=not enumerate_ or st==cp_model.OPTIMAL
    if st==cp_model.INFEASIBLE and spec.get('core'):result['core_indices']=[assumptions[i] for i in solver.sufficient_assumptions_for_infeasibility()]
    return result
def fixed_sat_solve(spec,cap):
    """Exact fixed-P specialization of the master with fact assumption clauses."""
    from pysat.solvers import Solver
    from pysat.card import CardEnc, EncType
    from pysat.formula import IDPool
    import signal
    began=time.monotonic();n=spec.get('n',83);A=spec.get('A',27);P=spec.get('pin_P') or permutation(spec['pin_D'],n);D=P[1:A+1]
    labels=sorted({x for f in spec['facts'] for x in f['edge'][:2]}|set(spec.get('labels',[])))
    if n not in labels:labels.append(n)
    pool=IDPool();x={(g,s):pool.id(('x',g,s)) for g in labels for s in range(n)};clauses=[]
    for g in labels:clauses.extend(CardEnc.equals([x[g,s] for s in range(n)],1,vpool=pool,encoding=EncType.seqcounter).clauses)
    for s in range(n):
        lits=[x[g,s] for g in labels if g!=n]
        if len(lits)>1:clauses.extend(CardEnc.atmost(lits,1,vpool=pool,encoding=EncType.seqcounter).clauses)
    ph=charts(P,spec.get('B',9));acts={}
    for i,f in enumerate(spec['facts']):
        u,v,p,c=f['edge'];forward=[set() for _ in range(n)];backward=[set() for _ in range(n)]
        for state in range(n):
            source=state if u==n else ph[p][state]
            for d in D:
                target=ph[c][(state+d)%n];forward[source].add(target);backward[target].add(source)
        prefix=[]
        if spec.get('core'):
            a=pool.id(('fact',i));acts[a]=i;prefix=[-a]
        for s in range(n):
            clauses.append(prefix+[-x[u,s]]+[x[v,t] for t in sorted(forward[s])])
            clauses.append(prefix+[-x[v,s]]+[x[u,t] for t in sorted(backward[s])])
    build_seconds=time.monotonic()-began
    with Solver(name='g4',bootstrap_with=clauses) as solver:
        hint=spec.get('hint')
        if hint:
            solver.set_phases([x[g,s] for g,s in hint['assignment'] if g in labels]+[x[n,hint['q']]])
        previous=signal.signal(signal.SIGALRM,lambda *_:solver.interrupt());signal.setitimer(signal.ITIMER_REAL,max(.001,cap-(time.monotonic()-began)))
        try:st=solver.solve_limited(assumptions=list(acts),expect_interrupt=True)
        finally:signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,previous)
        out=dict(status='SAT' if st is True else 'UNSAT' if st is False else 'CAPPED',engine='fixed_P_support_SAT',seconds=time.monotonic()-began,build_seconds=build_seconds,variables=pool.top,clauses=len(clauses),stats=solver.accum_stats())
        if st:
            model=set(solver.get_model());pos={g:next(s for s in range(n) if x[g,s] in model) for g in labels};out['witnesses']=[dict(P=P,q=pos[n],assignment=[[g,pos[g]] for g in labels if g!=n])]
        elif st is False and spec.get('core'):out['core_indices']=[acts[a] for a in solver.get_core() or []]
    return out
def z3_solve(spec,cap):
    """Second encoding: bounded integers, array selections and modular equations."""
    import z3
    began=time.monotonic();n=spec.get('n',83);A=spec.get('A',27);B=spec.get('B',9);s=z3.Solver();s.set(threads=1)
    labels=sorted({x for f in spec['facts'] for x in f['edge'][:2] if x!=n}|set(spec.get('labels',[])))
    P=[z3.Int(f'P{i}') for i in range(n)];pos={g:z3.Int(f'x{g}') for g in labels};q=z3.Int('q')
    s.add(*[z3.And(x>=0,x<n) for x in [*P,*pos.values(),q]],z3.Distinct(P),P[0]==0)
    if pos:s.add(z3.Distinct(list(pos.values())))
    if spec.get('rung','G1')=='G1':s.add(*[P[i]<P[i+1] for i in range(A+1,n-1)])
    if 'pin_D' in spec:s.add(*[p==d for p,d in zip(P[1:A+1],spec['pin_D'])])
    if 'pin_P' in spec:s.add(*[p==d for p,d in zip(P,spec['pin_P'])])
    arr=z3.Array('perm',z3.IntSort(),z3.IntSort());s.add(*[z3.Select(arr,i)==p for i,p in enumerate(P)])
    power={}
    def coord(b,g):
        if (b,g) in power:return power[b,g]
        if not b:power[b,g]=pos[g]
        else:
            v=z3.Int(f'z{b}_{g}');s.add(v>=0,v<n,z3.Select(arr,v)==coord(b-1,g));power[b,g]=v
        return power[b,g]
    for f in spec['facts']:
        u,v,p,c=f['edge'];delta=(coord(c,v)-(q if u==n else coord(p,u)))%n
        s.add(z3.Or(*[delta==d for d in P[1:A+1]]))
    s.set(timeout=max(1,int(1000*(cap-(time.monotonic()-began)))))
    status=s.check();out=dict(status='SAT' if status==z3.sat else 'UNSAT' if status==z3.unsat else 'CAPPED',seconds=time.monotonic()-began)
    if status==z3.sat:
        w=s.model();out['witnesses']=[dict(P=[w.eval(p).as_long() for p in P],q=w.eval(q,model_completion=True).as_long(),assignment=[[g,w.eval(p).as_long()] for g,p in pos.items()])]
    if status==z3.unknown:out['reason']=s.reason_unknown()
    return out
def exhaustive(spec):
    """Small-ring oracle, enumerating every P, reset and full glyph naming."""
    n=spec['n'];A=spec['A'];out=[]
    for tail in itertools.permutations(range(1,n)):
        P=[0,*tail];D=P[1:A+1]
        if spec.get('rung','G1')=='G1' and P!=permutation(D,n):continue
        if 'pin_D' in spec and spec['pin_D']!=D:continue
        for naming in itertools.permutations(range(n)):
            assignment=[[g,naming.index(g)] for g in range(n)]
            for q in range(n):
                w=dict(P=P,q=q,assignment=assignment)
                if literal_check(spec,w):out.append(w)
    return out
def canonical(w):return tuple(w['P']),w['q'],tuple(map(tuple,w['assignment']))
def pair_core_solve(spec,cap):
    """Disclosed per-core fixed-P encoding: intersect same-pair relations.

    Relation construction uses forward chart application and literal step
    addition. Intersecting constraints on an identical coordinate pair is
    exactly conjunction; no added observation or guessed coordinate is used.
    """
    from ortools.sat.python import cp_model
    began=time.monotonic();n=spec.get('n',83);A=spec.get('A',27)
    P=spec.get('pin_P') or permutation(spec['pin_D'],n);D=P[1:A+1]
    ph=charts(P,spec.get('B',9));labels=sorted({g for f in spec['facts'] for g in f['edge'][:2]}|set(spec.get('labels',[])))
    if n not in labels:labels.append(n)
    domains={g:set(range(n)) for g in labels};tables={}
    for f in spec['facts']:
        u,v,p,c=f['edge'];tuples=set()
        for s in range(n):
            x=s if u==n else ph[p][s]
            for d in D:
                y=ph[c][(s+d)%n]
                if u==v and x!=y:continue
                if u!=v and u!=n and v!=n and x==y:continue
                tuples.add((x,y))
        if u==v:domains[u]&={x for x,y in tuples};continue
        pair=(min(u,v),max(u,v))
        if u>v:tuples={(y,x) for x,y in tuples}
        tables[pair]=tables[pair]&tuples if pair in tables else tuples
    changed=True
    while changed:
        changed=False
        for (u,v),pairs in tables.items():
            active={(x,y) for x,y in pairs if x in domains[u] and y in domains[v]}
            du={x for x,y in active};dv={y for x,y in active}
            if domains[u]!=du:domains[u]=du;changed=True
            if domains[v]!=dv:domains[v]=dv;changed=True
    m=cp_model.CpModel();pos={g:m.new_int_var_from_domain(cp_model.Domain.from_values(sorted(domains[g]) or [0]),f'x{g}') for g in labels}
    if any(not domains[g] for g in labels):m.add(False)
    m.add_all_different([pos[g] for g in labels if g!=n])
    if sorted(P)!=list(range(n)) or P[0]!=0 or (spec.get('rung','G1')=='G1' and P!=permutation(D,n)):m.add(False)
    for (u,v),pairs in tables.items():
        m.add_allowed_assignments([pos[u],pos[v]],sorted((x,y) for x,y in pairs if x in domains[u] and y in domains[v]))
    hint=spec.get('hint')
    if hint:
        for g,x in hint['assignment']:
            if g in pos:m.add_hint(pos[g],x)
        m.add_hint(pos[n],hint['q'])
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.random_seed=1128000000
    solver.parameters.max_time_in_seconds=max(.001,cap-(time.monotonic()-began));build=time.monotonic()-began
    st=solver.solve(m);out=dict(status='UNSAT' if st==cp_model.INFEASIBLE else 'SAT' if st in [cp_model.OPTIMAL,cp_model.FEASIBLE] else 'CAPPED' if st==cp_model.UNKNOWN else 'MODEL_INVALID',engine='per_core_pair_intersection',seconds=time.monotonic()-began,build_seconds=build,branches=solver.num_branches,conflicts=solver.num_conflicts,pair_tables=len(tables),model_variables=len(m.proto.variables),model_constraints=len(m.proto.constraints))
    if out['status']=='SAT':out['witnesses']=[dict(P=P,q=solver.value(pos[n]),assignment=[[g,solver.value(pos[g])] for g in labels if g!=n])]
    if out['status']=='UNSAT' and spec.get('core'):out['core_indices']=list(range(len(spec['facts'])))
    return out

if __name__=='__main__':
    spec=read(sys.argv[2]);engine=sys.argv[1];cap=float(sys.argv[3])
    if spec.get('speed_lever'):assert read(R/'LEVER_CONTROLS1128.json')['status']=='PASS'
    fixed=engine=='cp' and not spec.get('enumerate') and ('pin_P' in spec or ('pin_D' in spec and spec.get('rung','G1')=='G1'))
    obj=pair_core_solve(spec,cap) if spec.get('speed_lever')=='per_core_pair_intersection' else fixed_sat_solve(spec,cap) if fixed else cp_solve(spec,cap) if engine=='cp' else z3_solve(spec,cap) if engine=='z3' else dict(status='SAT',witnesses=exhaustive(spec),enumeration_complete=True)
    # The parent persists the returned status/result before validating a witness.
    print(json.dumps(obj,sort_keys=True))
