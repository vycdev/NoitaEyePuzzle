"""Exact TOFFOLI19 puzzle decoder for A30: abcdefghijklmnopqrstuvwxyzåäö(space).

Known and hidden naming both use one-worker CP-SAT with the explicit30point
bank and independent complete physical replay. A cap remains UNKNOWN. This
port claims no decoder support for the other historical design families.
"""
from tc1177_models import *
from ortools.sat.python import cp_model
from tc1177_decoder import independent_encrypt
ABC="abcdefghijklmnopqrstuvwxyzåäö "
B=tuple(pow(a+1,5,83)for a in range(30))

def naming_draw(seed):
    s=list(range(83));random.Random(seed^0x11690000).shuffle(s);return s

def physical(name,key,sigma,pt):return independent_encrypt(pt,key,sigma,30)

def known(name,ct,sigma,crib=None,supplied=None,all_domains=False):
    inv={g:x for x,g in enumerate(sigma)};raw=[[inv[g] for g in row] for row in ct]
    out=consume(name,raw,crib=crib,supplied=supplied,all_domains=all_domains)
    if out['status']=='SAT':
        assert physical(name,out['key'],sigma,out['plaintext'])==ct
        out['sigma']=sigma;out['exact_reencryption']=True
    return out

def build(name,ct,crib=None,supplied_sigma=None,supplied_key=None,restricted=None,naming_options=None):
    assert name=='TOFFOLI19'
    model=cp_model.CpModel();P=DESIGNS[name]
    Q=[model.new_int_var(0,82,'q'+str(g)) for g in range(83)];model.add_all_different(Q)
    if naming_options is not None:model.add_allowed_assignments(Q,[[sigma.index(g) for g in range(83)] for sigma in naming_options])
    if supplied_sigma is not None:
        for x,g in enumerate(supplied_sigma):model.add(Q[g]==x)
    keys=[]
    for j in range(P):
        if name=='TRIADIC17':k=[model.new_int_var(0,5,f'k{j}_{d}') for d in range(4)]+[model.new_int_var(0,82,f'w{j}')]
        elif name=='TOFFOLI19':k=[model.new_int_var(0,63,f'k{j}'),model.new_int_var(0,82,f'w{j}')]
        elif name=='CUTEX13':
            k=[model.new_int_var(1,81,f'i{j}'),model.new_int_var(2,82,f'j{j}'),model.new_int_var(0,82,f'w{j}')];model.add(k[0]<k[1])
        else:k=[model.new_int_var(0,82,f'p{j}'),model.new_int_var(0,82,f'w{j}')]
        if supplied_key is not None:
            for v,z in zip(k,supplied_key[j]):model.add(v==z)
        if restricted is not None:model.add_allowed_assignments(k,restricted[j])
        keys.append(k)
    pt=[];source_cache={};distinct_groups=collections.defaultdict(list);iv0=[0]+[pow(x,81,83) for x in range(1,83)]
    toffoli=[[k,a,value('TOFFOLI19',[k,0],B[a])] for k in range(64) for a in range(30)]
    digit_tables=[[[k,a,PERMS[k][B[a]//3**d%3]] for k in range(6) for a in range(30)] for d in range(4)]
    for b,row in enumerate(ct):
        chars=[];C=list(chart(b));inverse=[C.index(g) for g in range(83)]
        for t,g in enumerate(row):
            j=phase(name,b,t);k=keys[j];context=(j,-1 if t<49 else b,g)
            if context in source_cache:
                a=source_cache[context];chars.append(a)
                if crib is not None and t<len(crib[b]) and crib[b][t] is not None:model.add(a==crib[b][t])
                continue
            a=model.new_int_var(0,29,f'a{b}_{t}');source_cache[context]=a;distinct_groups[context[:2]].append(a);chars.append(a)
            if crib is not None and t<len(crib[b]) and crib[b][t] is not None:model.add(a==crib[b][t])
            x=model.new_int_var(0,82,f'x{b}_{t}');model.add_element(a,list(B),x)
            r=Q[g]
            if t>=49:
                r=model.new_int_var(0,82,f'r{b}_{t}');model.add_element(Q[g],inverse,r)
            z=model.new_int_var(0,82,f'z{b}_{t}')
            if name=='TRIADIC17':
                digits=[model.new_int_var(0,2,f'd{b}_{t}_{d}') for d in range(4)]
                for d in range(4):model.add_allowed_assignments([k[d],a,digits[d]],digit_tables[d])
                active=model.new_bool_var(f'act{b}_{t}');model.add(x<81).only_enforce_if(active);model.add(x>=81).only_enforce_if(active.Not())
                model.add(z==sum(digits[d]*3**d for d in range(4))).only_enforce_if(active);model.add(z==x).only_enforce_if(active.Not())
            elif name=='TOFFOLI19':model.add_allowed_assignments([k[0],a,z],toffoli)
            elif name=='CUTEX13':
                first=model.new_bool_var(f'left{b}_{t}');second=model.new_bool_var(f'mid{b}_{t}')
                model.add(x<k[0]).only_enforce_if(first);model.add(x>=k[0]).only_enforce_if(first.Not())
                model.add(x<k[1]).only_enforce_if(second);model.add(x>=k[1]).only_enforce_if(second.Not())
                model.add(z==x+k[1]-k[0]).only_enforce_if(first)
                model.add(z==x-k[0]).only_enforce_if([first.Not(),second])
                model.add(z==x).only_enforce_if(second.Not())
            else:
                d=model.new_int_var(0,82,f'pole{b}_{t}');model.add_modulo_equality(d,x-k[0]+83,83);model.add_element(d,iv0,z)
            model.add_modulo_equality(r,z+k[-1],83)
        pt.append(chars)
    for group in distinct_groups.values():model.add_all_different(group)
    return model,Q,keys,pt

def solve_once(name,ct,crib,seconds,supplied_sigma=None,supplied_key=None,restricted=None):
    tick=time.monotonic();model,Q,keys,pt=build(name,ct,crib,supplied_sigma,supplied_key,restricted)
    invalid=model.validate();assert not invalid,invalid
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=max(.01,seconds-(time.monotonic()-tick));solver.parameters.random_seed=1169
    result=solver.solve(model);status=solver.status_name(result);out=dict(status='SAT' if result in (cp_model.OPTIMAL,cp_model.FEASIBLE) else 'UNSAT' if result==cp_model.INFEASIBLE else 'CAPPED',cp_status=status,seconds=time.monotonic()-tick,branches=solver.num_branches,conflicts=solver.num_conflicts,alphabet=30,cells=sum(map(len,ct)),model_variables=len(model.proto.variables),model_constraints=len(model.proto.constraints))
    if out['status']=='SAT':
        q=[solver.value(v) for v in Q];sigma=[q.index(x) for x in range(83)];key=[[solver.value(v) for v in k] for k in keys];plain=[[solver.value(a) for a in row] for row in pt]
        assert sorted(sigma)==list(range(83)) and physical(name,key,sigma,plain)==ct
        out.update(key=key,sigma=sigma,plaintext=plain,exact_reencryption=True,solved_horizon=sum(map(len,ct)),key_class_count=None)
    return out

def known(name,ct,sigma,crib=None,supplied=None,all_domains=False,seconds=590):
    # A30 has its own bank; never route through the inherited A27 catalog.
    return solve_once(name,ct,crib,seconds,supplied_sigma=sigma,supplied_key=supplied)

def prefix(ct,h):
    out=[];left=h
    for row in ct:
        if left<=0:break
        out.append(row[:left]);left-=len(out[-1])
    return out

def consume_named(name,ct,crib=None,sigma=None,supplied=None,seconds=590,horizons=False,restricted=None):
    if sigma is not None:return known(name,ct,sigma,crib,supplied)
    tick=time.monotonic();N=sum(map(len,ct));certified=0;trace=[]
    # Exact prefix witnesses before full search; they do not imply named-text recovery.
    if horizons:
        for h in (49,98):
            if h>=N:continue
            pp=prefix(ct,h);pc=None if crib is None else [row[:len(pp[b])] for b,row in enumerate(crib[:len(pp)])]
            probe=solve_once(name,pp,pc,min(15,max(1,seconds-(time.monotonic()-tick)-10)))
            trace.append(dict(horizon=h,**{k:probe[k] for k in ('status','seconds','branches','conflicts')}))
            if probe['status']=='SAT':certified=h
            if probe['status']=='UNSAT':return probe|dict(first_death_bracket=[certified+1,h],solved_horizon=certified,prefix_trace=trace,full_implied_unsat=True)
    remain=max(.05,seconds-(time.monotonic()-tick));out=solve_once(name,ct,crib,remain,restricted=restricted)
    out['prefix_trace']=trace;out['largest_certified_sat_prefix']=N if out['status']=='SAT' else certified
    if out['status']!='SAT':out.update(solved_horizon=certified,first_death_bracket=[certified+1,N] if out['status']=='UNSAT' else None)
    out['total_seconds']=time.monotonic()-tick
    return out
if __name__=='__main__':
    spec=read(sys.argv[1]);write(sys.argv[2],consume_named(**spec))
