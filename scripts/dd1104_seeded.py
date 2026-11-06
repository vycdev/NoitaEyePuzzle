"""Exact inherited1099 census in inverse-naming coordinates, seeded by domains."""
from dd1104_domain import *
from ortools.sat.python import cp_model

def conditioned(base,pair):
 d=copy.deepcopy(base);d.fail=None
 for path in d.paths:
  for t,a in enumerate(pair):d.narrow(d.letters[path[t]],1<<a,dict(kind='PAIR',offset=t))
 return d.run()

def solve_seeded(m,ct,pair,cap=5,limit=256,base=None):
 tick=time.monotonic();d=conditioned(base,pair)if base is not None else Domain(m,ct,crib=[list(pair)for _ in ct]).run()
 if d.fail:return dict(status='COMPLETE',witnesses=[],seconds=time.monotonic()-tick,domain=d.summary(),domain_proved_EMPTY=True,branches=0,conflicts=0)
 model=cp_model.CpModel();vs=[]
 for i,mask in enumerate(d.values):vs.append(model.NewIntVarFromDomain(cp_model.Domain.FromValues(list(bits(mask))),f'{d.kind[i]}_{i}'))
 model.AddAllDifferent([vs[v]for v in d.names])
 for a,p in d.source_rel:model.AddElement(vs[a],[vs[v]for v in d.H],vs[p])
 for p,y,xs in d.swaps:model.AddElement(vs[p],[vs[v]for v in xs],vs[y])
 for a,g,xs,node in d.observations:model.AddElement(vs[a],[vs[v]for v in xs],vs[g])
 ordered=[vs[d.letters[node]]for node in sorted(d.letters)]
 witnesses=[];status='UNRESOLVED_TIME';branches=0;conflicts=0;rounds=0
 while time.monotonic()-tick<cap:
  solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=max(.001,cap-(time.monotonic()-tick));solver.parameters.random_seed=1086000000;solver.parameters.log_search_progress=False
  st=solver.Solve(model);rounds+=1;branches+=solver.NumBranches();conflicts+=solver.NumConflicts()
  if st==cp_model.INFEASIBLE:status='COMPLETE';break
  if st not in [cp_model.OPTIMAL,cp_model.FEASIBLE]:break
  text=[[solver.Value(vs[d.letters[node]])for node in path]for path in d.paths];inv=[solver.Value(vs[v])for v in d.names];naming=[inv.index(s)for s in range(d.n)];h=[solver.Value(vs[v])for v in d.H]
  assert encode(m,text,naming,h)==ct
  if len(witnesses)>=limit:status='UNRESOLVED_STORAGE';break
  witnesses.append(dict(text=text,naming=naming,classmap=h));model.AddForbiddenAssignments(ordered,[[solver.Value(v)for v in ordered]])
 return dict(status=status,witnesses=witnesses,seconds=time.monotonic()-tick,domain=d.summary(),domain_proved_EMPTY=False,branches=branches,conflicts=conflicts,rounds=rounds)
