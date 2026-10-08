"""Exact tiny-deck joint rank-cardinality versus incompatibility coloring."""
import hashlib,importlib.util,itertools,json
from pathlib import Path
ROOT=Path('results/insertion_joint_gate_v1/attempt_02')
CONTROL=ROOT/'controls.json'; SOLVER=Path('results/fixed_insertion_exact_v2/solver.py')
SOLVER_HASH='7bff47c0645e1580ad8e5e3ffc671c08e45b44c99748a9a300631fdf75461d86'
assert hashlib.sha256(SOLVER.read_bytes()).hexdigest()==SOLVER_HASH
spec=importlib.util.spec_from_file_location('solver',SOLVER); solver=importlib.util.module_from_spec(spec); spec.loader.exec_module(solver)

def event_rows(bodies,N):
 labels=None; events=[]
 for bi,cb in enumerate(bodies):
  labs,forms=solver.exprs(cb,N)
  if labels is None: labels=labs
  assert labels==labs
  for t,f in enumerate(forms):
   if f is not None:
    a,co=f; b=tuple(co.get(label,0) for label in labels)
    assert 2*a+sum(b)==N-1
    events.append({'body':bi,'time':t,'cipher_label':cb[t],'b':b})
 return labels,events

def make_graph(events,d):
 rows=sorted(set(e['b'] for e in events)); index={r:i for i,r in enumerate(rows)}
 allx=list(itertools.product((-1,1),repeat=d)); adj=[set() for _ in rows]
 for i in range(len(rows)):
  for j in range(i+1,len(rows)):
   diff=[a-b for a,b in zip(rows[i],rows[j])]
   if not any(sum(q*x for q,x in zip(diff,xv))==0 for xv in allx):
    adj[i].add(j);adj[j].add(i)
 return rows,index,adj

def greedy_coloring(adj):
 n=len(adj); c=[-1]*n
 while -1 in c:
  vs=[i for i,z in enumerate(c) if z<0]
  v=min(vs,key=lambda i:(-len({c[j] for j in adj[i] if c[j]>=0}),-len(adj[i]),i))
  used={c[j] for j in adj[v] if c[j]>=0}; z=0
  while z in used:z+=1
  c[v]=z
 return c

def exact_chromatic(adj):
 n=len(adj); best=greedy_coloring(adj); bestn=max(best,default=-1)+1; bestwit=best[:]
 c=[-1]*n
 def visit(used):
  nonlocal bestn,bestwit
  if all(z>=0 for z in c):
   if used<bestn: bestn=used;bestwit=c[:]
   return
  vs=[i for i,z in enumerate(c) if z<0]
  v=min(vs,key=lambda i:(-len({c[j] for j in adj[i] if c[j]>=0}),-len(adj[i]),i))
  forbidden={c[j] for j in adj[v] if c[j]>=0}
  for z in range(min(used,bestn-1)+1):
   if z in forbidden:continue
   c[v]=z;visit(max(used,z+1));c[v]=-1
 visit(0)
 return bestn,bestwit

def literal_verify(bodies,N,k,labels,events,x):
 left={lab for lab,z in zip(labels,x) if z==1}; pivot=bodies[0][0]
 assert len(left)==k and pivot not in left
 post=sorted(left)+[pivot]+sorted(set(range(N))-{pivot}-left)
 assert len(post)==N and post[k]==pivot
 checks=0
 bybody={i:[] for i in range(len(bodies))}
 for e in events:bybody[e['body']].append(e)
 for bi,cb in enumerate(bodies):
  deck=post[:]; forms={e['time']:e for e in bybody[bi]}
  for t in range(1,len(cb)):
   c=cb[t];rank=deck.index(c)
   if t in forms:
    formula=(N-1+sum(q*z for q,z in zip(forms[t]['b'],x)))//2
    assert (N-1+sum(q*z for q,z in zip(forms[t]['b'],x)))%2==0
    assert formula==rank,(N,bi,t,formula,rank,x)
    checks+=1
   deck.pop(rank);deck.insert(k,c)
 return checks,post

def solve_case(c):
 N=c['N'];k=c['k']; bodies=c['cipher_bodies']; labels,events=event_rows(bodies,N);d=N-1
 rows,index,adj=make_graph(events,d); chi,color=exact_chromatic(adj)
 best=10**9; mins=[]; by_count={}; assignments=0; replay=0
 for plus in itertools.combinations(range(d),k):
  x=tuple(1 if j in plus else -1 for j in range(d));assignments+=1
  vals=[(N-1+sum(q*z for q,z in zip(e['b'],x)))//2 for e in events]
  assert all((N-1+sum(q*z for q,z in zip(e['b'],x)))%2==0 for e in events)
  cnt=len(set(vals));by_count[cnt]=by_count.get(cnt,0)+1
  if cnt<best:best=cnt;mins=[]
  if cnt==best:mins.append({'x':list(x),'positive_labels':[labels[j] for j,z in enumerate(x) if z==1],'ranks':sorted(set(vals))})
  # Literal oracle for every enumerated side assignment, not only minimizers.
  chk,_=literal_verify(bodies,N,k,labels,events,x);replay+=chk
 return {'N':N,'k':k,'seed':c['seed'],'case':c['case'],'bodies':bodies,'event_count':len(events),'vertex_count':len(rows),'edge_count':sum(map(len,adj))//2,'exact_chromatic_number':chi,'coloring_witness':color,'vertices':[list(r) for r in rows],'edge_list':[[i,j] for i in range(len(adj)) for j in sorted(adj[i]) if i<j],'joint_min_distinct_ranks':best,'strict_gain':best>chi,'side_assignment_count':assignments,'rank_count_histogram':dict(sorted(by_count.items())),'assignments_at_or_below_chromatic':sum(v for q,v in by_count.items() if q<=chi),'minimizer_count':len(mins),'minimizers':mins,'literal_rank_checks':replay}

def main():
 menu=json.loads((ROOT/'STARTED.json').read_text(encoding='utf-8-sig'))
 assert menu['status']=='FROZEN_BEFORE_ENUMERATION'
 assert hashlib.sha256(CONTROL.read_bytes()).hexdigest()==menu['controls_sha256']
 controls=json.loads(CONTROL.read_text(encoding='utf-8')); results=[solve_case(c) for c in controls]
 out={'status':'EXACT_TINY_JOINT_ENUMERATION','source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'controls_sha256':hashlib.sha256(CONTROL.read_bytes()).hexdigest(),'case_count':len(results),'strict_gain_count':sum(r['strict_gain'] for r in results),'results':results}
 (ROOT/'RESULT.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({'case_count':len(results),'strict_gain_count':out['strict_gain_count'],'gains':[{'N':r['N'],'case':r['case'],'chi':r['exact_chromatic_number'],'joint':r['joint_min_distinct_ranks']} for r in results if r['strict_gain']],'max_vertices':max(r['vertex_count'] for r in results),'literal_checks':sum(r['literal_rank_checks'] for r in results)},indent=2))
if __name__=='__main__':main()
