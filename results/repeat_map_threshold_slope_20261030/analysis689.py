"""Independent passage graph and threshold event machinery, step 689."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import json, collections, math
from scipy.stats import beta, binomtest
L=(98,102,117,101,136,123,118,119,113)
OFF=tuple(sum(L[:i]) for i in range(9)); N=sum(L)
ARMS=('K0','R_6_3','R_8_0','R_6_2','R_4_3'); P=(100,95,90,80,70)
T={p:tuple((p*x+99)//100 for x in (363,111,252)) for p in P}
def edges(hs):
 out=[]
 for h in hs:
  i,j=h['i'],h['j']; a,b=h['start'],h['other_start']; n=h['length']
  assert 0<=i<j<9 and n>0 and h['end']==a+n<=L[i] and h['other_end']==b+n<=L[j] and a>=0 and b>=0
  out.extend((OFF[i]+a+t,OFF[j]+b+t) for t in range(n))
 return out
def uf(es,n=N):
 parent=list(range(n)); sizes=[1]*n
 def root(v):
  while parent[v]!=v:
   parent[v]=parent[parent[v]]; v=parent[v]
  return v
 for a,b in es:
  a,b=root(a),root(b)
  if a!=b:
   if sizes[a]<sizes[b]: a,b=b,a
   parent[b]=a; sizes[a]+=sizes[b]
 groups=[sizes[i] for i in range(n) if parent[i]==i and sizes[i]>1]
 return sum(groups),len(groups),sum(k-1 for k in groups)
def bfs(es,n=N):
 adj=[[] for _ in range(n)]
 for a,b in es: adj[a].append(b); adj[b].append(a)
 visited=bytearray(n); R=J=M=0
 for a in range(n):
  if visited[a]: continue
  visited[a]=1; queue=[a]
  for v in queue:
   for w in adj[v]:
    if not visited[w]: visited[w]=1; queue.append(w)
  if len(queue)>1: R+=len(queue); J+=1; M+=len(queue)-1
 return R,J,M
def corner(r):
 c=r['lag_counts']; o=r['opportunities']
 assert len(c)==len(o)==64 and all(0<=x<=y for x,y in zip(c,o)) and sum(o[:4]) and sum(o[4:8])
 return (r['passages']>=18 and r['extras']>=13 and r['closures']>=69 and r['noncommuting']>=119 and r['triangle_agreements']>=25 and r['closure_status'] in ('EXACT','AT_LEAST') and r['triangle_failures']==0 and 45<=sum(c[:32])<=95 and sum(c[:4])*144<=6*sum(o[:4]) and sum(c[4:8])*144>=8*sum(o[4:8]))
def event_row(packet,r):
 assert (packet['trial'],packet['id'])==(r['trial'],r['id'])
 es=edges(packet['H']); x=uf(es); y=bfs(es); assert x==y and x[0]==x[1]+x[2]
 C=corner(r); assert all(r[k]==v for k,v in zip(('R','J','M'),x)) and C==r['group_corner']
 q={str(p):all(a>=b for a,b in zip(x,T[p])) for p in P}
 assert all(q[str(P[i])]<=q[str(P[i+1])] for i in range(4))
 return dict(trial=r['trial'],id=r['id'],language=r['language'],book=r['book']['id'],R=x[0],J=x[1],M=x[2],C=C,Q=q,E={str(p):C and q[str(p)] for p in P})
def ci(k,n):
 if not n: return None
 return [0.0 if k==0 else float(beta.ppf(.025,k,n-k+1)),1.0 if k==n else float(beta.ppf(.975,k+1,n-k))]
def summarize(rows):
 index={}
 for r in rows:
  k=(r['trial'],r['id']); assert k not in index; index[k]=r
 result={}; comparisons={}
 for arm in ARMS:
  for scope in ('all','en','fi'):
   rr=[r for r in rows if r['id']==arm and (scope=='all' or r['language']==scope)]
   result[arm+'/'+scope]={}
   for p in P:
    q=str(p); n=len(rr); c=sum(r['C'] for r in rr); v=sum(r['Q'][q] for r in rr); e=sum(r['E'][q] for r in rr)
    failures=collections.Counter(''.join(k for k,vv,tt in zip('RJM',(r['R'],r['J'],r['M']),T[p]) if vv<tt) or 'none' for r in rr if r['C'])
    ix=P.index(p); prev=str(P[ix-1]) if ix else None
    shell=sorted(r['trial'] for r in rr if r['E'][q] and (prev is None or not r['E'][prev]))
    result[arm+'/'+scope][q]={'n':n,'C':c,'C_CI':ci(c,n),'Q':v,'Q_CI':ci(v,n),'E':e,'E_CI':ci(e,n),'E_over_C': e/c if c else None,'E_over_C_CI':ci(e,c),'failures':dict(sorted(failures.items())),'new_E_ids':shell}
   if arm=='K0':continue
   pairs=[(index[(r['trial'],'K0')],r) for r in rr if (r['trial'],'K0') in index]; assert len(pairs)==len(rr)
   comparisons[arm+'/'+scope]={}
   for p in P:
    q=str(p); counts=collections.Counter((int(a['E'][q]),int(b['E'][q])) for a,b in pairs)
    a,b=counts[1,0],counts[0,1]; d=a+b
    comparisons[arm+'/'+scope][q]={'n':len(pairs),'K0_E':a+counts[1,1],'arm_E':b+counts[1,1],'00':counts[0,0],'01':b,'10':a,'11':counts[1,1],'arm_minus_K0':(b-a)/len(pairs) if pairs else None,'two_sided_p':float(binomtest(b,d,.5).pvalue) if d else 1.0}
 return {'thresholds':T,'summary':result,'paired':comparisons}
def markdown(result):
 lines=['| arm/scope | p | n | C | Q | E | E/C | 95% E interval |','|---|---:|---:|---:|---:|---:|---:|---|']
 for name,ts in result['summary'].items():
  for p,v in ts.items():
   frac='undefined' if v['E_over_C'] is None else f"{v['E_over_C']:.8f}"
   interval='undefined' if v['E_CI'] is None else '[%.8g, %.8g]'%tuple(v['E_CI'])
   lines.append(f"| {name} | {p} | {v['n']} | {v['C']} | {v['Q']} | {v['E']} | {frac} | {interval} |")
 lines.extend(['','| arm/scope | p | paired n | K0 E | arm E | 00 / 01 / 10 / 11 | difference | exact p |','|---|---:|---:|---:|---:|---|---:|---:|'])
 for name,ts in result['paired'].items():
  for p,v in ts.items():lines.append(f"| {name} | {p} | {v['n']} | {v['K0_E']} | {v['arm_E']} | {v['00']} / {v['01']} / {v['10']} / {v['11']} | {v['arm_minus_K0']:.8f} | {v['two_sided_p']:.8g} |")
 return '\n'.join(lines)+'\n'
