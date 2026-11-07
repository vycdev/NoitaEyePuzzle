"""Exact additive 83-card puzzle with unknown common glyph names.

Emit reset[(3*a+s)%n], then s+=d[a]. Every body starts s=0.
Each d[a] avoids the whole reader bank at the just-read position, proving
no adjacent repeats for every source pair. No copied-span assumptions or
language constraints enter the consumer.
"""
from cm1164_common import *
from ortools.sat.python import cp_model as CP
def bank(n=83,A=27):return [(3*a)%n for a in range(A)]
def shift_options(a,n=83,A=27):
    B=bank(n,A);return [s for s in range(n) if B[a] not in {(x+s)%n for x in B}]
def draw(seed,n=83,A=27):
    r=random.Random(seed);sigma=list(range(n));r.shuffle(sigma)
    return dict(reset=sigma,shifts=[r.choice(shift_options(a,n,A)) for a in range(A)],n=n,A=A)
def emit(key,pt):
    n=key['n'];A=key['A'];B=bank(n,A);out=[]
    assert sorted(key['reset'])==list(range(n))
    assert all(s in shift_options(a,n,A) for a,s in enumerate(key['shifts']))
    for row in pt:
        s=0;cy=[]
        for a in row:cy.append(key['reset'][(B[a]+s)%n]);s=(s+key['shifts'][a])%n
        out.append(cy)
    return out
def independent_emit(key,pt):
    # Literal rotated card lists, independent of accumulated-state emission.
    ans=[];B=bank(key['n'],key['A'])
    for row in pt:
        deck=key['reset'][:];out=[]
        for a in row:
            out.append(deck[B[a]]);s=key['shifts'][a];deck=deck[s:]+deck[:s]
        ans.append(out)
    return ans
def verify(key,pt,ct,crib=None):
    assert emit(key,pt)==ct==independent_emit(key,pt)
    if crib:
        assert all(a is None or pt[b][t]==a for b,row in enumerate(crib) for t,a in enumerate(row))
    return True
def model(ct,n=83,A=27,crib=None,supplied_naming=None,supplied_shifts=None,mutant=False):
    m=CP.CpModel();B=bank(n,A);assert len(set(B))==A
    coord=[m.new_int_var(0,n-1,f'coord{g}') for g in range(n)];m.add_all_different(coord)
    if supplied_naming is not None:
        assert sorted(supplied_naming)==list(range(n))
        for site,g in enumerate(supplied_naming):m.add(coord[g]==site)
    shifts=[]
    for a in range(A):
        allowed=[0] if mutant else shift_options(a,n,A)
        d=m.new_int_var_from_domain(CP.Domain.from_values(allowed),f'd{a}');shifts.append(d)
        if supplied_shifts is not None:m.add(d==supplied_shifts[a])
    aa=[]
    for b,row in enumerate(ct):
        letters=[m.new_int_var(0,A-1,f'a{b}_{t}') for t in range(len(row))];aa.append(letters)
        if not row:continue
        if crib:
            for t,a in enumerate(crib[b][:len(row)]):
                if a is not None:m.add(letters[t]==a)
        readers=[]
        for t,a in enumerate(letters):
            z=m.new_int_var(0,n-1,f'r{b}_{t}');m.add_element(a,B,z);readers.append(z)
        m.add(coord[row[0]]==readers[0])
        for t in range(len(row)-1):
            ds=m.new_int_var(0,n-1,f'sel{b}_{t}');m.add_element(letters[t],shifts,ds)
            carry=m.new_int_var(-3,3,f'q{b}_{t}')
            m.add(coord[row[t+1]]-coord[row[t]]-ds+readers[t]-readers[t+1]==n*carry)
    return m,coord,shifts,aa
def solve(ct,seconds,n=83,A=27,crib=None,supplied_naming=None,supplied_shifts=None,mutant=False,enumerate_keys=False):
    tick=time.monotonic();m,coord,d,aa=model(ct,n,A,crib,supplied_naming,supplied_shifts,mutant)
    solver=CP.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.random_seed=1164000011;solver.parameters.max_time_in_seconds=max(.01,seconds-(time.monotonic()-tick));solver.parameters.cp_model_presolve=True
    if enumerate_keys:
        keys=set()
        class Callback(CP.CpSolverSolutionCallback):
            def on_solution_callback(self):keys.add((tuple(self.value(x) for x in coord),tuple(self.value(x) for x in d)))
        cb=Callback();solver.parameters.enumerate_all_solutions=True;status=solver.solve(m,cb)
        return dict(status='COMPLETE' if status in (CP.OPTIMAL,CP.INFEASIBLE) else 'CAPPED',keys=sorted(keys),seconds=time.monotonic()-tick,solver_status=solver.status_name(status))
    status=solver.solve(m);out=dict(status='SAT' if status in (CP.OPTIMAL,CP.FEASIBLE) else 'UNSAT' if status==CP.INFEASIBLE else 'CAPPED',seconds=time.monotonic()-tick,solver_status=solver.status_name(status),conflicts=solver.num_conflicts,branches=solver.num_branches,cells=sum(map(len,ct)),complete=status in (CP.OPTIMAL,CP.FEASIBLE,CP.INFEASIBLE))
    if out['status']=='SAT':
        reset=[0]*n
        for g,x in enumerate(coord):reset[solver.value(x)]=g
        key=dict(n=n,A=A,reset=reset,shifts=[solver.value(x) for x in d]);pt=[[solver.value(a) for a in row] for row in aa]
        verify(key,pt,ct,crib);out.update(key=key,plaintext=pt,exact_reencryption=True,selection='First exact CP-SAT witness, fixed seed, one worker; no language/source scoring')
    return out
def prefix(ct,k):
    out=[]
    for row in ct:
        out.append(row[:max(0,k)]);k-=len(row)
    return out
def consume(spec):
    ct=spec['ciphertext'];cap=spec['seconds'];tick=time.monotonic();total=sum(map(len,ct));args={k:spec[k] for k in ('n','A','crib','supplied_naming','supplied_shifts','mutant') if k in spec}
    if spec.get('single_full'):
        return solve(ct,cap-2,**args)
    trace=[];reached=0;death_hi=None;last=None
    horizons=sorted(set(min(total,k) for k in (49,128,256,512,total)))
    for k in horizons:
        remaining=cap-3-(time.monotonic()-tick)
        if remaining<=.1:break
        # Shorter horizons measure actual prefix witnesses; the final call gets
        # all remaining time. A capped prefix is followed by stronger constraints.
        budget=remaining if k==total else min(15,remaining/max(1,len(horizons)))
        o=solve(prefix(ct,k),budget,**args);trace.append({x:y for x,y in o.items() if x not in ('key','plaintext')});last=o
        if o['status']=='SAT':reached=k
        elif o['status']=='UNSAT':death_hi=k;break
    first=None
    if death_hi is not None:
        lo=reached;hi=death_hi
        while hi-lo>1 and cap-3-(time.monotonic()-tick)>.5:
            mid=(lo+hi)//2;remaining=cap-3-(time.monotonic()-tick);o=solve(prefix(ct,mid),min(20,remaining),**args);trace.append({x:y for x,y in o.items() if x not in ('key','plaintext')})
            if o['status']=='SAT':lo=mid;reached=max(reached,mid)
            elif o['status']=='UNSAT':hi=mid
            else:break
        first=hi if hi-lo==1 else None
        return dict(status='UNSAT',complete=True,full_horizon=total,first_death=first,first_death_bracket=[lo+1,hi],first_death_complete=first is not None,proven_sat_horizon=reached,passed_255_bound=reached>255,trace=trace,seconds=time.monotonic()-tick)
    if last and last['status']=='SAT' and last['cells']==total:
        return last|dict(first_death=None,proven_sat_horizon=total,passed_255_bound=total>255,trace=trace,seconds=time.monotonic()-tick)
    return dict(status='CAPPED',complete=False,first_death=None,proven_sat_horizon=reached,passed_255_bound=reached>255,trace=trace,seconds=time.monotonic()-tick,scope='Exact additive-puzzle feasibility unresolved; no rejection')
if __name__=='__main__':write(sys.argv[2],consume(read(sys.argv[1])))
