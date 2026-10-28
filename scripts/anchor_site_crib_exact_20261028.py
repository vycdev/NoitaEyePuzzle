"""Exact sparse moving-card CP-SAT model on explicit synthetic crib packets.
A timeout is UNKNOWN. SAT in prefix mode is only prefix feasibility.
"""
import sys
sys.dont_write_bytecode = True
from pathlib import Path
import json,sys,time
from ortools.sat.python import cp_model

def solve(packet,seconds,mode='prefix',key=None,block=None,enumerate_limit=1,fixed_key=False):
    begin=time.monotonic();m=cp_model.CpModel();A=packet['A'];ct=packet['ciphertext'];known=packet['known']
    read=[m.new_int_var(0,82,f'r{a}') for a in range(A)]
    plus=[m.new_int_var(0,82,f'rplus{a}') for a in range(A)]
    dest=[m.new_int_var(0,82,f'z{a}') for a in range(A)]
    phi=[m.new_int_var(0,82,f'phi{c}') for c in range(83)]
    m.add_all_different(phi);m.add(phi[0]==0);m.add_all_different(read+plus)
    for a in range(A):
        m.add_modulo_equality(plus[a],read[a]+1,83)
        for r in read:m.add(dest[a]!=r)
        m.add(dest[a]!=plus[a])
    tokens=[]
    for j,row in enumerate(ct):
        length=len(known[j]) if mode=='prefix' else len(row)
        xs=[];zs=[];letters=[]
        for t in range(length):
            a=known[j][t] if t<len(known[j]) else m.new_int_var(0,A-1,f'a{j}_{t}')
            letters.append(a)
            if isinstance(a,int):r,z=read[a],dest[a]
            else:
                r=m.new_int_var(0,82,f'rr{j}_{t}');z=m.new_int_var(0,82,f'zz{j}_{t}')
                m.add_element(a,read,r);m.add_element(a,dest,z)
            x=m.new_int_var(0,82,f'x{j}_{t}');zrel=m.new_int_var(0,82,f'zrel{j}_{t}')
            m.add_modulo_equality(x,r+83-(t%83),83)
            m.add_modulo_equality(zrel,z+166-((t+1)%83),83)
            xs.append(x);zs.append(zrel)
        tokens.append(letters)
        for c in set(row[:length]):
            last=max(t for t in range(length) if row[t]==c);p=phi[c]
            for t in range(last+1):
                if row[t]==c:
                    m.add(p==xs[t]);p=zs[t]
                else:
                    m.add(p!=xs[t]);hit=m.new_bool_var(f'h{j}_{c}_{t}')
                    m.add(p==zs[t]).only_enforce_if(hit);m.add(p!=zs[t]).only_enforce_if(hit.Not())
                    q=m.new_int_var(0,82,f'p{j}_{c}_{t}')
                    m.add(q==xs[t]).only_enforce_if(hit);m.add(q==p).only_enforce_if(hit.Not());p=q
    if key:
        off=key['phi'][0]
        for variables,name in [(read,'read'),(dest,'dest'),(phi,'phi')]:
            for v,x in zip(variables,key[name]):
                m.add_hint(v,(x-off)%83)
                if fixed_key:m.add(v==(x-off)%83)
    if block:
        alternatives=[]
        for variables,name in [(read,'read'),(dest,'dest'),(phi,'phi')]:
            for i,v in enumerate(variables):
                b=m.new_bool_var(f'diff{name}{i}');m.add(v!=block[name][i]).only_enforce_if(b);m.add(v==block[name][i]).only_enforce_if(b.Not());alternatives.append(b)
        m.add_bool_or(alternatives)
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=1
    solver.parameters.max_time_in_seconds=max(.001,seconds-(time.monotonic()-begin))
    solver.parameters.random_seed=281703;solver.parameters.cp_model_presolve=True
    class Collector(cp_model.CpSolverSolutionCallback):
        def __init__(self):super().__init__();self.rows=[]
        def on_solution_callback(self):
            k={name:[self.value(v) for v in vv] for vv,name in [(read,'read'),(dest,'dest'),(phi,'phi')]}
            k['plaintext']=[[self.value(v) if not isinstance(v,int) else v for v in row] for row in tokens];self.rows.append(k)
            if len(self.rows)>=enumerate_limit:self.stop_search()
    cb=Collector();solver.parameters.enumerate_all_solutions=enumerate_limit>1
    status=solver.solve(m,cb)
    name=solver.status_name(status)
    return dict(status=name,mode=mode,seconds=time.monotonic()-begin,build_seconds=time.monotonic()-begin-solver.wall_time,
                variables=len(m.proto.variables),constraints=len(m.proto.constraints),branches=solver.num_branches,conflicts=solver.num_conflicts,
                solutions=cb.rows,count_exhaustive=status in [cp_model.OPTIMAL,cp_model.INFEASIBLE] and len(cb.rows)<enumerate_limit)
if __name__=='__main__':
    p=json.loads(Path(sys.argv[1]).read_text());key=json.loads(Path(sys.argv[5]).read_text()) if len(sys.argv)>5 else None
    r=solve(p,float(sys.argv[3]),sys.argv[4],key)
    with Path(sys.argv[2]).open('x') as f:json.dump(r,f,separators=(',',':'));f.write('\n')
    print(json.dumps({k:v for k,v in r.items() if k!='solutions'}),flush=True)
