"""Exact forward odometer puzzle solver with the input bank eliminated.

H=W^-1 and Z=O^-1.  Equal source cells impose
H[Z[c_i]+s_i]-H[Z[c_j]+s_j]=s_i-s_j (mod n).
Only glyph coordinates and body dials are branched; modular H components
propagate these differences. Every H permutation induces one n-cycle
W*tau*W^-1, so no independent, possibly multicycle action is admitted.
"""
from ra1156_common import *
defs(ROOT/'scripts/rd1155_solver.py',{'literal','independent','draw_key','DSU'},globals())
CL=dict(id='FORWARD_R1_NONE_ODOMETER',path='FORWARD',rotors=1,stepping='ODOMETER',end='NONE')

def groups_for(ct,pt=None,equalities=()):
 cells=[(b,t) for b,r in enumerate(ct) for t in range(len(r))];ix={p:i for i,p in enumerate(cells)};p=list(range(len(cells)))
 def root(x):
  while p[x]!=x:x=p[x]
  return x
 def join(a,b):p[root(a)]=root(b)
 names={}
 if pt is not None:
  for (b,t),i in ix.items():
   a=pt[b][t]
   if a>=0:
    if a in names:join(i,names[a])
    else:names[a]=i
 for b,t,c,u,k in equalities:
  for j in range(k):join(ix[b,t+j],ix[c,u+j])
 buckets=collections.defaultdict(list)
 for c,i in ix.items():buckets[root(i)].append(c)
 named={root(i):a for a,i in names.items()}
 if len(named)!=len(names):return None
 keep=[r for r,cs in buckets.items() if len(cs)>1 or r in named];gid={r:i for i,r in enumerate(keep)}
 gs=[[gid.get(root(ix[b,t]),-1) for t in range(len(row))] for b,row in enumerate(ct)]
 return dict(groups=gs,count=len(keep),named={gid[r]:a for r,a in named.items()})

def dial_domains(ct,meta,n=83):
 """Exact necessary equal-phase conditions; no statistical dial decisions."""
 gs=meta['groups'];named=meta['named'];domains={};witnesses=[]
 for i in range(len(ct)):
  for j in range(i+1,len(ct)):
   ok=[]
   for delta in range(n): # d_j-d_i
    good=True
    for t,c in enumerate(ct[i]):
     for u in range((t-delta)%n,len(ct[j]),n):
      a,b=gs[i][t],gs[j][u]
      if a>=0 and b>=0:
       if (a==b and c!=ct[j][u]) or (a!=b and a in named and b in named and c==ct[j][u]):good=False;break
     if not good:break
    if good:ok.append(delta)
   domains[i,j]=ok
 return domains

def cycle_check(H):
 n=len(H);W=inverse(H);A=[W[(H[x]+1)%n] for x in range(n)];x=0;seen=[]
 while x not in seen:seen.append(x);x=A[x]
 assert x==0 and len(seen)==n
 return A

def certify(ct,H,Z,ds,A=27,pt=None,n=83):
 vals=[[(H[(Z[c]+ds[b]+t)%n]-ds[b]-t)%n for t,c in enumerate(row)] for b,row in enumerate(ct)]
 support=sorted(set(sum(vals,[])));assert len(support)<=A
 mapping={};used=set()
 if pt is not None:
  for pr,vr in zip(pt,vals):
   for a,v in zip(pr,vr):
    if a>=0:
     assert v not in mapping or mapping[v]==a
     mapping[v]=a;used.add(a)
 free=iter(a for a in range(A) if a not in used)
 for v in support:
  if v not in mapping:mapping[v]=next(free)
 bank=[-1]*A
 for v,a in mapping.items():assert bank[a] in [-1,v];bank[a]=v
 freev=iter(x for x in range(n) if x not in bank)
 bank=[next(freev) if v<0 else v for v in bank];plain=[[mapping[v] for v in row] for row in vals]
 key=dict(bank=bank,output=inverse(Z),rotors=[inverse(H)],end=list(range(n)),initials=[[d] for d in ds],cam=[])
 assert independent(CL,key,plain,n)==ct==literal(CL,key,plain,n)
 cycle=cycle_check(H)
 return dict(key=key,plaintext=plain,coordinates=vals,support=len(support),H=H,Z=Z,dials=ds,cycle=cycle,exact_reencrypts=True)

def cp_finish(ct,meta,pt,A,n,cap,Zfixed=None,dsfixed=None,q=None,fixed=None):
 """Fallback exact completion of difference components, never a bank lookup."""
 from ortools.sat.python import cp_model
 start=time.monotonic();m=cp_model.CpModel();N=meta['count'];const=n+N
 def var(tag):return m.new_int_var(0,n-1,tag)
 H=[var('H'+str(i)) for i in range(n)];Z=[var('Z'+str(i)) for i in range(n)];D=[var('d'+str(i)) for i in range(len(ct))]
 m.add_all_different(H);m.add_all_different(Z);m.add(D[0]==0)
 # Two exact boundary translations: Z[firstglyph]=0, H[0]=0.
 if fixed is None:m.add(Z[ct[0][0]]==0);m.add(H[0]==0)
 else:
  for vv,xx in [(H,fixed['H']),(Z,fixed['Z']),(D,fixed['dials'])]:
   for v,x in zip(vv,xx):m.add(v==x)
 if Zfixed is not None:
  for c,z in Zfixed.items():m.add(Z[c]==z)
 if dsfixed is not None:
  for b,d in enumerate(dsfixed):m.add(D[b]==d)
 Gv=[var('group'+str(g)) for g in range(N)]
 if meta['named']:m.add_all_different([Gv[g] for g in meta['named']])
 if q is not None:
  vv=H+Gv+[m.new_constant(0)];roots={}
  for x,v in enumerate(vv):
   r,d=q.find(x)
   if r not in roots:roots[r]=var('component'+str(r))
   m.add_modulo_equality(v,roots[r]+d,n)
 Vs=[]
 for b,row in enumerate(ct):
  vr=[]
  for t,c in enumerate(row):
   s=var(f's{b}_{t}');y=var(f'y{b}_{t}');h=var(f'h{b}_{t}');v=var(f'v{b}_{t}')
   m.add_modulo_equality(s,D[b]+t,n);m.add_modulo_equality(y,Z[c]+s,n);m.add_element(y,H,h);m.add_modulo_equality(v,h-s+n,n)
   g=meta['groups'][b][t]
   if g>=0:m.add(v==Gv[g])
   vr.append(v)
  Vs.append(vr)
 # Cardinality of contact support, exactly <=A; no source-letter variables.
 flags=[m.new_bool_var('used'+str(i)) for i in range(n)]
 for v in sum(Vs,[]):m.add_element(v,flags,1)
 m.add(sum(flags)<=A)
 for (i,j),domain in dial_domains(ct,meta,n).items():
  delta=var(f'delta{i}_{j}');m.add_modulo_equality(delta,D[j]-D[i]+n,n)
  if not domain:return dict(status='UNSAT',seconds=time.monotonic()-start,reason='EMPTY_EXACT_DIAL_DOMAIN')
  m.add_allowed_assignments([delta],[(d,) for d in domain])
 freq=collections.Counter(sum(ct,[]));m.add_decision_strategy([Z[c] for c in sorted(freq,key=lambda c:(-freq[c],c))],cp_model.CHOOSE_MIN_DOMAIN_SIZE,cp_model.SELECT_MIN_VALUE)
 s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=max(.001,cap-(time.monotonic()-start));s.parameters.random_seed=1156
 st=s.solve(m);out=dict(seconds=time.monotonic()-start,solver_status=s.status_name(st),branches=s.num_branches,conflicts=s.num_conflicts)
 assert st!=cp_model.MODEL_INVALID,s.response_stats()
 if st==cp_model.INFEASIBLE:return out|dict(status='UNSAT')
 if st not in [cp_model.OPTIMAL,cp_model.FEASIBLE]:return out|dict(status='UNKNOWN',execution_status='CAPPED')
 cert=certify(ct,[s.value(v) for v in H],[s.value(v) for v in Z],[s.value(v) for v in D],A,pt,n)
 return out|dict(status='SAT',**cert)

def solve(ct,pt=None,equalities=(),A=27,n=83,cap=300,custom_fraction=.8,fixed=None):
 start=time.monotonic();meta=groups_for(ct,pt,equalities)
 if meta is None:return dict(status='UNSAT',seconds=time.monotonic()-start,reason='CONFLICTING_NAMED_EQUALITIES')
 domains=dial_domains(ct,meta,n);sizes={str(k):len(v) for k,v in domains.items()}
 if any(not v for v in domains.values()):return dict(status='UNSAT',seconds=time.monotonic()-start,reason='EMPTY_EXACT_DIAL_DOMAIN',dial_domain_sizes=sizes)
 if fixed is not None:
  o=cp_finish(ct,meta,pt,A,n,cap,fixed=fixed);o['dial_domain_sizes']=sizes;return o
 # Custom depth-first permutation/difference propagation. Complete H is only
 # chosen in exact CP completion; each partial H must be injectively extendible.
 deadline=start+cap*custom_fraction;nodes=0;probes=0;leaves=0;answer=None;capped=False
 N=meta['count'];groups=meta['groups'];named=list(meta['named']);freq=collections.Counter(sum(ct,[]));order=sorted(freq,key=lambda c:(-freq[c],c));gauge=ct[0][0]
 def expired():return time.monotonic()>=deadline
 def glyph_search(ds):
  nonlocal nodes,probes,leaves,answer,capped
  records=collections.defaultdict(list)
  for b,row in enumerate(ct):
   for t,c in enumerate(row):
    if groups[b][t]>=0:records[c].append(((ds[b]+t)%n,groups[b][t]))
  q=DSU(n+N+1,n);q.join(0,n+N,0)
  def add(q,c,z):
   probes0=0
   for s,g in records[c]:
    if not q.join((z+s)%n,n+g,s):return False
   return q.injective(range(n)) and q.injective([n+g for g in named])
  if not add(q,gauge,0):return
  def dfs(q,zs):
   nonlocal nodes,probes,leaves,answer,capped
   nodes+=1
   if expired():capped=True;return
   left=[c for c in order if c not in zs]
   if not left:
    leaves+=1
    # Unseen glyphs are harmless naming completion, but must be bijective.
    unused=iter(x for x in range(n) if x not in zs.values());zf={c:zs[c] if c in zs else next(unused) for c in range(n)}
    o=cp_finish(ct,meta,pt,A,n,max(.001,deadline-time.monotonic()),Zfixed=zf,dsfixed=ds,q=q)
    if o['status']=='SAT':answer=o
    elif o['status']=='UNKNOWN':capped=True
    return
   # Most constrained glyphs first, with exact MRV on the leading4 scores.
   def score(c):
    return sum(q.find(n+g)[0] in {q.find(x)[0] for x in range(n)} for _,g in records[c]),len(records[c]),freq[c]
   candidates=sorted(left,key=lambda c:(score(c),-c),reverse=True)[:4];best=None
   for c in candidates:
    opts=[]
    for z in range(n):
     if z in zs.values():continue
     if expired():capped=True;return
     probes+=1;qq=q.copy()
     if add(qq,c,z):opts.append((z,qq))
    if not opts:return
    if best is None or len(opts)<len(best[1]):best=(c,opts)
    if len(opts)==1:break
   c,opts=best
   for z,qq in opts:
    dfs(qq,zs|{c:z})
    if answer or capped:return
  dfs(q,{gauge:0})
 def dsearch(ds):
  nonlocal nodes,capped
  nodes+=1
  if expired():capped=True;return
  if len(ds)==len(ct):glyph_search([ds[b] for b in range(len(ct))]);return
  choices=[]
  for b in range(len(ct)):
   if b in ds:continue
   opts=[d for d in range(n) if all(((d-v)%n in domains[i,b]) if i<b else ((v-d)%n in domains[b,i]) for i,v in ds.items())]
   if not opts:return
   choices.append((len(opts),b,opts))
  _,b,opts=min(choices)
  for d in opts:
   dsearch(ds|{b:d})
   if answer or capped:return
 dsearch({0:0})
 custom=dict(seconds=time.monotonic()-start,nodes=nodes,probes=probes,leaves=leaves,status='SAT' if answer else 'CAPPED' if capped else 'UNSAT')
 if answer:o=answer
 elif not capped:o=dict(status='UNSAT')
 else:o=cp_finish(ct,meta,pt,A,n,max(.001,cap-(time.monotonic()-start)))
 return o|dict(seconds=time.monotonic()-start,custom=custom,dial_domain_sizes=sizes,bank_eliminated=True,cycle_structure='H permutation induces exactly one n-cycle; component collisions forbid shorter cycles.')
