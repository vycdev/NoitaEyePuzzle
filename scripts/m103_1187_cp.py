"""Exact native CP-SAT table/automaton naming-hidden puzzle backend."""
from m103_1187_solver import *
from ortools.sat.python import cp_model

def cp_native(sp,seconds,tag):
 start=time.monotonic();M,A,S=sp['M'],sp['A'],len(sp['T']);model=cp_model.CpModel();domains=sp.get('domains',[(1<<M)-1]*M)
 q=[model.new_int_var_from_domain(cp_model.Domain.from_values([x for x in range(M) if (domains[g]>>x)&1]),f'q{g}') for g in range(M)]
 if sp.get('inject',True):model.add_all_different(q)
 # Strip completely unobserved-name permutations, a proof-safe symmetry only
 # when every such variable has the full identical domain. Observed naming and
 # all public coordinates/states remain free; no coordinate gauge is assumed.
 observed={o[0] for seg in sp['segments'] for o in seg};unused=[g for g in range(M) if g not in observed]
 if sp.get('inject',True) and all(domains[g]==(1<<M)-1 for g in unused):
  for g,h in zip(unused,unused[1:]):model.add(q[g]<q[h])
 if sp.get('forbid_q') is not None:
  bits=[]
  for g in sorted(observed):
   b=model.new_bool_var(f'diff{g}');model.add(q[g]!=sp['forbid_q'][g]).only_enforce_if(b);bits.append(b)
  model.add_bool_or(bits)
 # The automaton path uses the globally shared inverse glyph names themselves.
 # Public charts are implemented in its transition labels, with time-layered
 # states only if a segment crosses a chart change or contains a supplied crib.
 transitions={c:[(s,sp['charts'][c][sp['T'][s][a]],sp['N'][s][a]) for s in range(S) for a in range(A)] for c in range(len(sp['charts']))}
 for j,seg in enumerate(sp['segments']):
  if not seg:continue
  cs={o[1] for o in seg};hascrib=any(o[2]>=0 for o in seg)
  if len(cs)==1 and not hascrib:
   model.add_automaton([q[o[0]] for o in seg],0,list(range(S)),transitions[seg[0][1]])
  else:
   states=[model.new_constant(0)]+[model.new_int_var(0,S-1,f's{j}_{i}') for i in range(1,len(seg))]
   for i,(g,c,crib) in enumerate(seg):
    choices=range(A) if crib<0 else [crib]
    if i+1<len(seg):model.add_allowed_assignments([states[i],q[g],states[i+1]],[(s,sp['charts'][c][sp['T'][s][a]],sp['N'][s][a]) for s in range(S) for a in choices])
    else:model.add_allowed_assignments([states[i],q[g]],[(s,sp['charts'][c][sp['T'][s][a]]) for s in range(S) for a in choices])
  if time.monotonic()-start>=seconds:return dict(status='CAPPED',phase='CP_ENCODING',seconds=time.monotonic()-start)
 solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=max(.001,seconds-(time.monotonic()-start));solver.parameters.max_memory_in_mb=6000
 status=solver.solve(model);rr=dict(status='SAT' if status in (cp_model.OPTIMAL,cp_model.FEASIBLE) else 'UNSAT' if status==cp_model.INFEASIBLE else 'FAILED_CONTROL' if status==cp_model.MODEL_INVALID else 'CAPPED',seconds=time.monotonic()-start,backend='native_CP_SAT_automata',cp_status=solver.status_name(status),conflicts=solver.num_conflicts,branches=solver.num_branches,response=solver.response_stats())
 if rr['status']=='FAILED_CONTROL':raise RuntimeError(solver.response_stats())
 if rr['status']=='SAT':
  qq=[solver.value(x) for x in q];texts=[]
  for seg in sp['segments']:
   state=0;pt=[]
   for g,c,crib in seg:
    choices=[a for a in range(A) if (crib<0 or a==crib) and sp['charts'][c][sp['T'][state][a]]==qq[g]];assert len(choices)==1;a=choices[0];pt.append(a);state=sp['N'][state][a]
   texts.append(pt)
  if sp.get('inject',True):assert sorted(qq)==list(range(M))
  rr.update(q=qq,segments=texts,physical_checked=True)
 return rr
if __name__=='__main__':
 spec=read(sys.argv[1]);write(sys.argv[2],cp_native(spec['native_spec'],spec['seconds'],spec['tag']))
