import os
for v in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[v]='1'
import json,sys,time,datetime,itertools,collections,math,pathlib,hashlib,random
from scipy.stats import beta
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'
def save(p,v): p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);start=datetime.datetime.fromisoformat('2026-10-30T10:04:36+00:00'); sec=(now-start).total_seconds();assert sec<7200
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,utc=now.isoformat(),elapsed=sec))+'\n')
 return sec
def read(p):
 with p.open() as f:return [json.loads(s) for s in f if s.strip()]
def windows(S):
 hits=[0]*64; opp=[0]*64
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   a,b=S[i],S[j];n=min(len(a),len(b));d=0
   while d<n and a[d]==b[d]:d+=1
   if d==0 or d==n:continue
   for k in range(1,min(64,n-d-1)+1):opp[k-1]+=1;hits[k-1]+=a[d+k]==b[d+k]
 return hits,opp
def windows2(S):
 h=[0]*64;o=[0]*64
 for a,b in itertools.combinations(S,2):
  dif=[i for i,(x,y) in enumerate(zip(a,b)) if x!=y]
  if not dif or dif[0]==0:continue
  d=dif[0]
  for k in range(64):
   t=d+k+1
   if t<len(a) and t<len(b):o[k]+=1;h[k]+=int(a[t]==b[t])
 return h,o
ANCH={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def structure(S,H):
 maps=[dict(h['arrows']) for h in H];extras=[(h['i'],h['j'],h['start'],h['other_start'],h['length']) not in ANCH for h in H];adj=collections.defaultdict(list);off=collections.defaultdict(set);edges=[]
 for i,h in enumerate(H):
  f=maps[i]; assert len(f)==len(h['arrows']) and len(set(f.values()))==len(f)
  assert all(f[x]==y for x,y in zip(S[h['i']][h['start']:h['end']],S[h['j']][h['other_start']:h['other_end']]))
  off[h['i'],h['j']].add(h['offset'])
  for e in [(h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*i),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{y:x for x,y in f.items()},2*i+1)]:adj[e[0]].append(e);edges.append(e)
 nc=0
 for i,j in itertools.combinations(range(len(H)),2):
  if not (extras[i] or extras[j]):continue
  f,g=maps[i],maps[j]
  for x in f.keys()&g.keys():
   if g[x] in f and f[x] in g:nc+=f[g[x]]!=g[f[x]]
 best=bad=0
 for a,b,lo,hi,shift,f,_ in edges:
  for v in adj[b]:
   if v[1]==a:continue
   for w in adj[v[1]]:
    if w[1]!=a or shift+v[4]+w[4]:continue
    l=max(lo,v[2]-shift,w[2]-shift-v[4]);h=min(hi,v[3]-shift,w[3]-shift-v[4])
    if l>=h:continue
    checks=[w[5][v[5][f[x]]]==x for x in set(S[a][l:h])];bad+=checks.count(False)
    if all(checks):best=max(best,len(checks))
 found=nodes=0;unknown=False
 def visit(root,node,seen,shift,lo,hi,first,last,depth):
  nonlocal found,nodes,unknown
  nodes+=1
  if nodes>20000000:unknown=True;return
  for e in adj[node]:
   if e[6]==(last^1):continue
   l=max(lo,e[2]-shift);h=min(hi,e[3]-shift)
   if l>=h:continue
   if e[1]==root:
    if depth+1<=8 and shift+e[4]==0 and first<(e[6]^1):found+=1
   elif depth+1<8 and e[1]>root and e[1] not in seen:visit(root,e[1],seen|{e[1]},shift+e[4],l,h,first,e[6],depth+1)
   if unknown or found>=69:return
 for root in range(len(S)):
  for e in adj[root]:
   if e[1]>root:visit(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
   if unknown or found>=69:break
  if unknown or found>=69:break
 return dict(passages=len(H),extras=sum(extras),max_offsets=max(map(len,off.values()),default=0),closures=found,closure_status='UNKNOWN' if unknown else 'AT_LEAST' if found>=69 else 'EXACT',noncommuting=nc,triangle_agreements=best,triangle_failures=bad)
def predicate(r):
 h,o=r['lag_counts'],r['opportunities'];s=sum(h[:32]);a=sum(o[:4]);d=sum(o[4:8]);B=45<=s<=95;A=(144*sum(h[:4])<=6*a) if a else None;D=(144*sum(h[4:8])>=8*d) if d else None
 J=r['passages']>=18 and r['extras']>=13 and r['closures']>=69 and r['closure_status']!='UNKNOWN' and r['noncommuting']>=119 and r['triangle_agreements']>=25 and r['triangle_failures']==0
 R=B and A is True and D is True
 return dict(J=J,B=B,A=A,D=D,R=R,C=J and R,J6=J and r['max_offsets']>=4,C6=J and R and r['max_offsets']>=4,S2=s)
def cp(k,n):return None if not n else [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def table(rows,x,y):return [[sum(not r[x] and not r[y] for r in rows),sum(not r[x] and r[y] for r in rows)],[sum(r[x] and not r[y] for r in rows),sum(r[x] and r[y] for r in rows)]]
def summary(rows):
 n=len(rows);J=sum(r['J'] for r in rows);R=sum(r['R'] for r in rows);C=sum(r['C'] for r in rows); t={v:table(rows,'J',v) for v in ('R','B','A','D')};tab=t['R']; odds=tab[0][0]*tab[1][1]/(tab[0][1]*tab[1][0]) if tab[0][1]*tab[1][0] else None
 patterns={''.join(map(str,p)):sum(tuple(bool(r[v]) for v in ('B','A','D'))==p for r in rows) for p in itertools.product((False,True),repeat=3)}
 joint=[r for r in rows if r['J']];jp={''.join(map(str,p)):sum(tuple(bool(r[v]) for v in ('B','A','D'))==p for r in joint) for p in itertools.product((False,True),repeat=3)}
 gate_stats={}
 for gate,tab0 in t.items():
  a,b=tab0[0];c,d=tab0[1];g=b+d
  gate_stats[gate]=dict(covariance=d/n-(J/n)*(g/n) if n else None,conditional_rate_difference=(d/J-b/(n-J)) if J and n>J else None,odds_ratio=(a*d/(b*c)) if b*c else None)
 return dict(gate_stats=gate_stats,n=n,J=J,R=R,C=C,C_given_J=C/J if J else None,J_given_R=C/R if R else None,covariance=C/n-(J/n)*(R/n) if n else None,conditional_R_difference=(C/J-(R-C)/(n-J)) if J and n>J else None,odds_ratio=odds,independence_reference=J*R/n**2 if n else None,observed_C_rate=C/n if n else None,corner_interval_nominal=cp(C,n),patterns=patterns,patterns_given_J=jp,tables=t,J6=sum(r['J6'] for r in rows),C6=sum(r['C6'] for r in rows))
def writer(data):
 lines=['|Group|n|J|R|C|C/J|J/R|cov(J,R)|odds ratio|','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
 def fmt(v):return 'undefined' if v is None else f'{v:.4f}' if isinstance(v,float) else str(v)
 for k,v in sorted(data.items()):lines.append('|'+k+'|'+'|'.join(fmt(v[x]) for x in ('n','J','R','C','C_given_J','J_given_R','covariance','odds_ratio'))+'|')
 return '\n'.join(lines)+'\n'
def render_status(data, failure=None):
 return "FAILED: "+failure+"\n" if failure else writer(data)
def physical(q):
 k=q['key'];n=len(k['deck']); inv=[]
 for a in k['actions']:
  z=[0]*n
  for i,x in enumerate(a):z[x]=i
  inv.append(z)
 def run(seq,decode):
  pos=[0]*n
  for site,x in enumerate(k['deck']):pos[x]=site
  history=[];last=None;out=[]
  for val in seq:
   shift=sum(history) if k['kind']=='LF4' else 0;A=len(k['read']);sites=[k['read'][(shift-a)%A] if k['kind']=='LF4' else k['read'][a] for a in range(A)]
   if last is not None and pos[last] in sites:sites[sites.index(pos[last])]=k['spare']
   a=sites.index(pos[val]) if decode else val;c=val if decode else pos.index(sites[a]);out.append(a if decode else c);pos=[inv[a][p] for p in pos]
   if k['kind']=='LF4':history=(history+[a])[-3:]
   last=c
  return out
 for p,s in zip(q['pt'],q['S']):assert run(p,False)==s and run(s,True)==p
 return sum(map(len,q['S']))
def verify(q,r,do_structure=True):
 h,o=windows(q['S']);h2,o2=windows2(q['S']);assert (h,o)==(h2,o2)==(r['lag_counts'],r['opportunities'])
 if do_structure:
  z=structure(q['S'],q['H'])
  for k in z:assert z[k]==r[k],(q['trial'],q['id'],k,z[k],r[k])
 else:z={k:r[k] for k in ('passages','extras','max_offsets','closures','closure_status','noncommuting','triangle_agreements','triangle_failures')}
 z.update(lag_counts=h,opportunities=o);return predicate(z)
