"""Exact conditional decoder-table feasibility, with constructive witnesses."""
from osf999_common import *
from osf999_laws import states,capacity
def exact_copy(ct,m,pairs,A):
 ss=states(ct,m);nodes=sorted({(s,c)for row,z in zip(ct,ss)for s,c in zip(z,row)});parent={x:x for x in nodes}
 def root(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 for i,s,j,t,n in pairs:
  for z in range(n):a,b=(ss[i][s+z],ct[i][s+z]),(ss[j][t+z],ct[j][t+z]);parent[root(a)]=root(b)
 components=sorted({root(x)for x in nodes});idx={x:i for i,x in enumerate(components)};rows=[[]for _ in range(m['r'])];adj=[set()for _ in components]
 for x in nodes:rows[x[0]].append((x[1],idx[root(x)]))
 for s,row in enumerate(rows):
  ids=[i for c,i in row]
  if len(ids)>A:return dict(label='COPY_CONSISTENCY_FAILS',reason='CAPACITY',state=s,count=len(ids),bound=A)
  if len(set(ids))!=len(ids):return dict(label='COPY_CONSISTENCY_FAILS',reason='ROW_INJECTIVITY',state=s,row=row)
  for a,b in itertools.combinations(ids,2):adj[a].add(b);adj[b].add(a)
 color={}
 for i in sorted(range(len(components)),key=lambda i:(-len(adj[i]),i)):
  banned={color[j]for j in adj[i]if j in color};color[i]=next(j for j in range(len(components)+1)if j not in banned)
 method='constructive greedy coloring'
 if max(color.values(),default=-1)>=A:
  from ortools.sat.python import cp_model
  cp=cp_model.CpModel();v=[cp.new_int_var(0,A-1,'d'+str(i))for i in range(len(components))]
  for row in rows:
   if row:cp.add_all_different([v[i]for c,i in row])
  first=next((row for row in rows if row),[])
  for j,(c,i)in enumerate(first):cp.add(v[i]==j)
  solver=cp_model.CpSolver();solver.parameters.num_search_workers=2;solver.parameters.max_time_in_seconds=5;solver.parameters.random_seed=999070000;st=solver.solve(cp)
  if st==cp_model.INFEASIBLE:return dict(label='COPY_CONSISTENCY_FAILS',reason='EXACT_COLORING_UNSAT',components=len(components))
  if st not in[cp_model.OPTIMAL,cp_model.FEASIBLE]:return dict(label='COPY_CONSISTENCY_UNKNOWN',reason='5s coloring cap',components=len(components))
  color={i:solver.value(v[i])for i in range(len(components))};method='CP-SAT exact legal witness'
 D={x:color[idx[root(x)]]for x in nodes}
 assert all(len({D[(s,c)]for c,i in row})==len(row)for s,row in enumerate(rows))
 for i,s,j,t,n in pairs:
  for z in range(n):assert D[(ss[i][s+z],ct[i][s+z])]==D[(ss[j][t+z],ct[j][t+z])]
 return dict(label='COPY_CONSISTENCY_HOLDS',method=method,components=len(components),decoder_witness=[[s,c,a]for(s,c),a in sorted(D.items())],scope='Conditional identical-plaintext interpretation only; no language or plaintext names inferred.')
def freeze():
 write(R/'COPY_EXACT_FREEZE999.json',dict(before_eye=True,source_sha256=sha(Path(__file__)),method='Union observed decoder entries along supplied copy equalities; require all different within each observed state row and at most A colors. Greedy coloring is only an explicit SAT witness, otherwise CP-SAT exact infeasibility/SAT or UNKNOWN on5s cap.',copy_premise_not_established=True))
if __name__=='__main__':stage('stage1_copy_exact_freeze',freeze)
