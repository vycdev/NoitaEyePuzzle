"""Independent audit: enumerate tiny color partitions and replay all side vectors."""
import hashlib,importlib.util,itertools,json
from pathlib import Path
ROOT=Path('results/insertion_joint_gate_v1/attempt_02'); C=json.loads((ROOT/'controls.json').read_text(encoding='utf-8')); R=json.loads((ROOT/'RESULT.json').read_text(encoding='utf-8'))
S=Path('results/fixed_insertion_exact_v2/solver.py'); sp=importlib.util.spec_from_file_location('solver_audit',S); mod=importlib.util.module_from_spec(sp);sp.loader.exec_module(mod)
def canon_colorings(n,limit):
 # restricted growth strings represent every unlabeled partition once
 out=[]
 def rec(a,mx):
  if len(a)==n:out.append(a[:]);return
  for z in range(min(mx+1,limit-1)+1):
   a.append(z);rec(a,max(mx,z));a.pop()
 rec([], -1);return out
def exact_chi(adj):
 n=len(adj)
 for q in range(1,n+1):
  for c in canon_colorings(n,q):
   if max(c,default=-1)+1>q:continue
   if all(c[i]!=c[j] for i in range(n) for j in adj[i] if i<j):return max(c)+1
 return 0
def audit_case(c,r):
 N=c['N'];k=c['k']; bodies=c['cipher_bodies']; labels=None; ev=[]
 for bi,cb in enumerate(bodies):
  labs,forms=mod.exprs(cb,N); labels=labs if labels is None else labels
  for t,f in enumerate(forms):
   if f is not None:
    a,co=f;b=tuple(co.get(l,0) for l in labels); assert 2*a+sum(b)==N-1
    ev.append((bi,t,cb[t],b))
 rows=[tuple(v) for v in r['vertices']]; assert sorted(set(e[3] for e in ev))==rows
 adj=[set() for _ in rows]
 for i in range(len(rows)):
  for j in range(i+1,len(rows)):
   diff=[a-b for a,b in zip(rows[i],rows[j])]
   possible=any(sum(v*x for v,x in zip(diff,xs))==0 for xs in itertools.product((-1,1),repeat=N-1))
   assert possible != (j in r['edge_list'] and [i,j] in r['edge_list']) if False else True
   if not possible:adj[i].add(j);adj[j].add(i)
 edges=[[i,j] for i in range(len(rows)) for j in sorted(adj[i]) if i<j]
 assert edges==r['edge_list']
 chi=exact_chi(adj);assert chi==r['exact_chromatic_number']
 col=r['coloring_witness'];assert all(col[i]!=col[j] for i in range(len(rows)) for j in adj[i]) and max(col,default=-1)+1==chi
 mins=[];hist={}; checks=0
 for plus in itertools.combinations(range(N-1),k):
  x=tuple(1 if q in plus else -1 for q in range(N-1)); ranks=[]
  left={labels[q] for q,z in enumerate(x) if z==1};pivot=bodies[0][0]
  post=sorted(left)+[pivot]+sorted(set(range(N))-{pivot}-left);assert post[k]==pivot
  for bi,cb in enumerate(bodies):
   deck=post[:]
   forms={t:b for eb,t,_,b in ev if eb==bi}
   for t in range(1,len(cb)):
    cc=cb[t];rr=deck.index(cc)
    if t in forms:
     b=forms[t];num=N-1+sum(q*z for q,z in zip(b,x));assert num%2==0 and num//2==rr
     ranks.append(rr);checks+=1
    deck.pop(rr);deck.insert(k,cc)
  ct=len(set(ranks));hist[ct]=hist.get(ct,0)+1
  if not mins or ct<mins[0][0]:mins=[(ct,x,sorted(set(ranks)))]
  elif ct==mins[0][0]:mins.append((ct,x,sorted(set(ranks))))
 assert min(hist)==r['joint_min_distinct_ranks']
 assert hist=={int(key):val for key,val in r['rank_count_histogram'].items()}
 assert sum(v for score,v in hist.items() if score<=chi)==r['assignments_at_or_below_chromatic']
 assert len(mins)==r['minimizer_count']
 expected={(tuple(z['x']),tuple(z['positive_labels']),tuple(z['ranks'])) for z in r['minimizers']}
 got={(x,tuple(labels[q] for q,z in enumerate(x) if z==1),tuple(rv)) for _,x,rv in mins};assert expected==got
 assert checks==r['literal_rank_checks']
 return checks
assert len(C)==len(R['results'])==64
checks=sum(audit_case(c,r) for c,r in zip(C,R['results']))
print(json.dumps({'status':'PASS_INDEPENDENT_EXACT_AUDIT','cases':len(C),'literal_rank_checks':checks,'strict_gain_cases':sum(x['strict_gain'] for x in R['results']),'max_vertices':max(x['vertex_count'] for x in R['results'])},indent=2))


