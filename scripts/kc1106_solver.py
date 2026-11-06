"""Exact feasibility/census by the 1086 sparse right-composition circuit."""
from kc1106_model import *
from ortools.sat.python import cp_model
def solve(m,ct,label,cap=120,supplied=None,fixed_h=None,enumerate_text=False,limit=65536):
    tick=time.monotonic();n=m['n'];A=m['A'];K=m['K']
    # Necessary action-local invariant, independent of any hidden map/naming.
    # An adjacent double would require bank[a] == U_h[a](bank[b]).
    B=set(m['bank']);disjoint=all(not B&{U[x] for x in B} for U in m['actions'])
    double=next(((b,t) for b,row in enumerate(ct) for t in range(len(row)-1) if row[t]==row[t+1]),None)
    if disjoint and double is not None:
        out=dict(status='COMPLETE' if enumerate_text else 'UNSAT',last_cp_status='EXACT_ADJACENT_RANGE_CERTIFICATE',seconds=time.monotonic()-tick,cap_seconds=cap,witnesses=[],certificate=dict(body=double[0],offset=double[1],glyph=ct[double[0]][double[1]],bank=m['bank'],images=[[U[x] for x in m['bank']] for U in m['actions']]))
        ip=G/f'inputs/{label}.json';op=G/f'outputs/{label}.json';write(ip,dict(model=m,ciphertext=ct,supplied_naming=supplied,fixed_h=fixed_h));write(op,out)
        call={k:v for k,v in out.items() if k not in ['witnesses','certificate']};call.update(label=label,recipe=m['name'],K=K,input=pin(ip),output=pin(op),witnesses=0)
        with (G/'calls.jsonl').open('a') as f:f.write(canon(call)+'\n')
        return out,call
    model=cp_model.CpModel();initial=[model.NewIntVar(0,n-1,f'D{x}') for x in range(n)];model.AddAllDifferent(initial)
    if supplied is not None:
        for x,y in enumerate(supplied):model.Add(initial[x]==y)
    H=[model.NewIntVar(0,K-1,f'h{a}') for a in range(A)]
    if fixed_h is not None:
        for a,h in enumerate(fixed_h):model.Add(H[a]==h)
    trie=[dict(parent=-1,g=-1,depth=0,ch={})];body_nodes=[]
    for row in ct:
        node=0;path=[]
        for g in row:
            if g not in trie[node]['ch']:
                child=len(trie);trie[node]['ch'][g]=child;trie.append(dict(parent=node,g=g,depth=trie[node]['depth']+1,ch={}))
            node=trie[node]['ch'][g];path.append(node)
        body_nodes.append(path)
    # U_c=tau_c C; E_t=D_t C^-t, hence E_next=E_t(C^t tau_c C^-t).
    taus=[[U[(x-1)%n] for x in range(n)] for U in m['actions']]
    changed=sorted({x for tau in taus for x in range(n) if tau[x]!=x})
    after={0:initial};letters={};event_count=0
    for node in range(1,len(trie)):
        info=trie[node];t=info['depth']-1;deck=after[info['parent']]
        a=model.NewIntVar(0,A-1,f'a{node}');letters[node]=a
        model.AddElement(a,[deck[(x+t)%n] for x in m['bank']],info['g'])
        if not info['ch']:continue
        h=model.NewIntVar(0,K-1,f'action{node}');model.AddElement(a,H,h)
        cond=[model.NewBoolVar(f'c{node}_{c}') for c in range(K)]
        model.AddExactlyOne(cond)
        for c in range(K):model.Add(h==c).OnlyEnforceIf(cond[c])
        new=deck.copy()
        for x in changed:
            site=(x+t)%n;z=model.NewIntVar(0,n-1,f'E{node}_{site}');new[site]=z
            for c,tau in enumerate(taus):model.Add(z==deck[(tau[x]+t)%n]).OnlyEnforceIf(cond[c])
            event_count+=1
        after[node]=new
    setup=time.monotonic()-tick;witnesses=[];branches=conflicts=rounds=0;status='UNKNOWN';last=None;tight=[]
    ordered=[letters[v] for v in range(1,len(trie))]
    while time.monotonic()-tick<cap:
        solver=cp_model.CpSolver();solver.parameters.num_search_workers=1
        solver.parameters.max_time_in_seconds=max(.001,cap-(time.monotonic()-tick));solver.parameters.random_seed=1106000000
        solver.parameters.fill_tightened_domains_in_response=True
        st=solver.Solve(model);rounds+=1;branches+=solver.NumBranches();conflicts+=solver.NumConflicts();last=solver.StatusName(st)
        response=solver.ResponseProto();tight=[dict(name=v.name,domain=list(v.domain)) for v in response.tightened_variables if re.fullmatch(r'h\d+',v.name)]
        if st==cp_model.MODEL_INVALID:raise RuntimeError(solver.ResponseStats())
        if st==cp_model.INFEASIBLE:status='COMPLETE' if enumerate_text else 'UNSAT';break
        if st not in [cp_model.OPTIMAL,cp_model.FEASIBLE]:break
        text=[[solver.Value(letters[v]) for v in row] for row in body_nodes]
        naming=[solver.Value(v) for v in initial];h=[solver.Value(v) for v in H]
        assert literal_encode(m,text,naming,h)==ct and inverse(m,ct,naming,h)==text
        witnesses.append(dict(text=text,naming=naming,h=h))
        if not enumerate_text:status='SAT';break
        if len(witnesses)>=limit:status='STORAGE_CAP';break
        model.AddForbiddenAssignments(ordered,[[solver.Value(v) for v in ordered]])
    elapsed=time.monotonic()-tick
    out=dict(status=status,last_cp_status=last,seconds=elapsed,setup_seconds=setup,cap_seconds=cap,branches=branches,conflicts=conflicts,rounds=rounds,trie_nodes=len(trie)-1,swap_variables=event_count,model_variables=len(model.Proto().variables),model_constraints=len(model.Proto().constraints),h_tightened_domains=tight,h_nonsingleton=sum(sum(b-a+1 for a,b in zip(z['domain'][::2],z['domain'][1::2]))>1 for z in tight),h_domain_caveat='Sound CP-SAT reported tightened domains; non-singleton is not a count of globally viable maps. No map-count claim from UNKNOWN.',witnesses=witnesses)
    ip=G/f'inputs/{label}.json';op=G/f'outputs/{label}.json'
    write(ip,dict(model=m,ciphertext=ct,supplied_naming=supplied,fixed_h=fixed_h));write(op,out)
    call={k:v for k,v in out.items() if k not in ['witnesses','h_tightened_domains']};call.update(label=label,recipe=m['name'],K=K,input=pin(ip),output=pin(op),h_domains=tight,supplied_naming=supplied is not None,h_fixed=fixed_h is not None,witnesses=len(witnesses))
    with (G/'calls.jsonl').open('a') as f:f.write(canon(call)+'\n')
    print(canon({k:v for k,v in call.items() if k not in ['h_domains','input','output']}),flush=True)
    return out,call
