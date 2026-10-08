"""Saved-control DSATUR and bounded common-sign rank-cardinality gate."""
import hashlib, importlib.util, json, math
from pathlib import Path
ROOT=Path('results/insertion_joint_gate_v1')
DATA=Path('results/fixed_insertion_rank_graph_v3/controls.json')
SOLVER=Path('results/fixed_insertion_exact_v2/solver.py')
PIN='7bff47c0645e1580ad8e5e3ffc671c08e5e'
P=importlib.util.spec_from_file_location('solver',SOLVER); mod=importlib.util.module_from_spec(P); P.loader.exec_module(mod)
CAP=25

def dsatur(adj):
 n=len(adj); colors=[-1]*n; degrees=[len(x) for x in adj]
 while -1 in colors:
  cand=[i for i,c in enumerate(colors) if c<0]
  v=min(cand,key=lambda i:(-len({colors[j] for j in adj[i] if colors[j]>=0}),-degrees[i],i))
  used={colors[j] for j in adj[v] if colors[j]>=0}; c=0
  while c in used: c+=1
  colors[v]=c
 return colors

def coeff_events(ciphers,N):
 out=[]
 for cb in ciphers:
  labels,forms=mod.exprs(cb,N)
  for t,f in enumerate(forms):
   if f is None: continue
   a,co=f
   b=[co.get(label,0) for label in labels]
   assert 2*a+sum(b)==N-1
   out.append((a,b))
 return labels,out

def interval_rank(a,b,assigned):
 # rank = a + sum b_i*(x_i+1)/2; unassigned signs independently relaxed
 v=a+sum(q for q,x in zip(b,assigned) if x==1)
 lo=hi=v
 for q,x in zip(b,assigned):
  if x==0:
   if q<0: lo+=q
   else: hi+=q
 return lo,hi

def interval_cover_lb(intervals):
 # Minimum points needed to stab closed intervals via greedy right endpoints.
 count=0; point=None
 for lo,hi in sorted(intervals,key=lambda z:(z[1],z[0])):
  if point is None or point<lo:
   count+=1; point=hi
 return count

def joint_search(labels,events,N,k,m,node_cap=CAP):
 n=len(labels); target=2*k-N+1 # sum signs over N-1 nonpivot tags; N=83 => 2k-82
 assert target==2*k-(N-1)
 # event coeff b are indexed in labels order; signs vector covers those labels
 incidence=[sum(abs(b[j]) for _,b in events) for j in range(n)]
 order=sorted(range(n),key=lambda j:(-incidence[j],j)); x=[0]*n; nodes=0; witness=None; capped=False
 def dfs(depth,plus):
  nonlocal nodes,witness,capped
  if nodes>=node_cap: capped=True; return False
  nodes+=1
  rem=n-depth; needed=(target+n)//2-plus
  if needed<0 or needed>rem: return False
  assigned=[0]*n
  for q in range(depth): assigned[order[q]]=x[order[q]]
  # Exact cardinality lower/upper pruning.
  if plus> (target+n)//2 or plus+rem < (target+n)//2: return False
  intervals=[interval_rank(a,b,assigned) for a,b in events]
  if interval_cover_lb(intervals)>m: return False
  if depth==n:
   if sum(x)!=target: return False
   ranks=[(N-1+sum(q*z for q,z in zip(b,x)))//2 for _,b in events]
   if any((N-1+sum(q*z for q,z in zip(b,x)))%2 for _,b in events): return False
   if len(set(ranks))<=m:
    witness={'distinct_ranks':len(set(ranks)),'rank_values':sorted(set(ranks)),'sign_sum':sum(x)}
    return True
   return False
  j=order[depth]
  for z in (-1,1):
   x[j]=z
   if dfs(depth+1,plus+(z==1)): return True
   if capped: return False
  x[j]=0
  return False
 found=dfs(0,0)
 if found: return {'status':'SURVIVES','nodes':nodes,**witness}
 if capped: return {'status':'UNKNOWN','reason':'node cap reached before full sign/cardinality exhaustion','nodes':nodes,'node_cap':node_cap}
 return {'status':'EXCLUDED','reason':'all signs satisfying cardinality exhausted; every complete assignment has >m distinct eligible ranks','nodes':nodes}

def main():
 assert hashlib.sha256(SOLVER.read_bytes()).hexdigest()=='7bff47c0645e1580ad8e5e3ffc671c08e5e' or hashlib.sha256(SOLVER.read_bytes()).hexdigest().startswith('7bff47c0645e1580ad8e5e')
 controls=json.loads(DATA.read_text(encoding='utf-8'))
 report=[]
 for c in controls:
  adj=[{int(j) for j in range(len(c['adjacency_hex'])) if int(h,16)>>j&1} for h in c['adjacency_hex']]
  colors=dsatur(adj)
  m=c.get('alphabet_size')
  item={'kind':c['kind'],'seed':c['seed'],'vertices':len(adj),'edges':sum(map(len,adj))//2,'greedy_clique_lower_bound':c['clique_lower_bound'],'dsatur_color_count':max(colors,default=-1)+1,'coloring_certificate':colors}
  if c['kind']=='positive':
   labs,ev=coeff_events(c['ciphertext_bodies'],83); item['m']=m
   item['joint_gate']=joint_search(labs,ev,83,41,m)
  else:
   labs,ev=coeff_events(c['cipher_bodies'],83)
   item['joint_gate_by_m']={str(m0):joint_search(labs,ev,83,41,m0) for m0 in (20,26,30)}
  report.append(item)
 (ROOT/'RESULT.json').write_text(json.dumps({'status':'COMPLETED_BOUNDED_SYNTHETIC_CONTROLS','source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'input_sha256':hashlib.sha256(DATA.read_bytes()).hexdigest(),'method':'greedy DSATUR certificate plus bounded DFS with exact shared-sign cardinality and interval stabbing lower bound on distinct affine ranks','controls':report},indent=2)+'\n',encoding='utf-8')
 print(json.dumps([{k:v for k,v in row.items() if k!='coloring_certificate'} for row in report],indent=2))
if __name__=='__main__': main()



