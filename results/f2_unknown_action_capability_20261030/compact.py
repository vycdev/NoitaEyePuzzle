"""Step344 compact exact TC-m encodings; single-threaded PySAT CaDiCaL195."""
from common import *
from pysat.solvers import Cadical195
from pysat.card import CardEnc,EncType
import resource,platform
MEMORY_LIMIT=int(os.environ.get('F2_CONTROL_MEMORY_LIMIT',8*1024**3))
class Deadline(Exception):pass
class MemoryLimit(Exception):pass

def canonical_pairs(t):
 # T = tau_0 o ... o tau_(d-1), with strictly increasing larger endpoints.
 q=t[:];out=[]
 for b in range(len(q)-1,0,-1):
  if q[b]!=b:
   a=q.index(b);assert a<b
   out.append((a,b));q[a],q[b]=q[b],q[a]
 assert q==list(range(len(t)))
 return list(reversed(out))

class Compact:
 def __init__(self,p,encoding,cap=300,fixed=None,progress=None,count_only=False):
  self.p=p;self.n=p['N'];self.A=p['A'];self.m=p['m'];self.B=(self.n-1).bit_length();self.encoding=encoding
  self.start=time.monotonic();self.end=self.start+cap;self.last_report=self.start;self.phase='construction';self.progress=progress
  self.s=Cadical195();self.s.configure({'seed':344000000});self.s.add_clause([1]);self.top=1;self.clauses=1;self.calls=0
  self.cegar=0;self.cuts=0;self.candidates=0;self.fixed=fixed or {};self.lookup_cache={};self.fixed_preprocessing=[]
  self.order=list(range(self.n));self.coordinate=list(range(self.n));self.cycle_coordinates=False
  fs=self.fixed.get('S')
  if fs is not None and sorted(fs)==list(range(self.n)):
   seen=[];v=0
   for _ in range(self.n):seen.append(v);v=fs[v]
   if v==0 and len(set(seen))==self.n:
    self.order=seen;self.coordinate=inverse(seen);self.cycle_coordinates=True
  self.build();self.build_seconds=time.monotonic()-self.start;self.initial_clauses=self.clauses;self.phase='ready' if count_only else 'solve'
 def rss(self):return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if platform.system()=='Darwin' else 1024)
 def check(self):
  now=time.monotonic()
  if self.rss()>=MEMORY_LIMIT:raise MemoryLimit()
  if self.progress and now-self.last_report>=5:
   save(self.progress,dict(status='RUNNING',**self.stats()));self.last_report=now
  if now>=self.end:raise Deadline()
 def var(self):self.top+=1;return self.top
 def add(self,c):
  self.calls+=1
  if self.calls%32768==0:self.check()
  if 1 in c:return
  c=[x for x in c if x!=-1]
  if any(-x in c for x in c):return
  self.s.add_clause(c);self.clauses+=1
 def const(self,x,width=None):return tuple(1 if x>>i&1 else -1 for i in range(width or self.B))
 def and_(self,ls):
  ls=list(dict.fromkeys(ls))
  if -1 in ls or any(-x in ls for x in ls):return -1
  ls=[x for x in ls if x!=1]
  if not ls:return 1
  if len(ls)==1:return ls[0]
  q=self.var()
  for x in ls:self.add([-q,x])
  self.add([q]+[-x for x in ls]);return q
 def xor(self,a,b):
  if a==b:return -1
  if a==-b:return 1
  if abs(a)==1:return -b if a==1 else b
  if abs(b)==1:return -a if b==1 else a
  q=self.var();self.add([-q,a,b]);self.add([-q,-a,-b]);self.add([q,-a,b]);self.add([q,a,-b]);return q
 def equal(self,x,y):
  return self.and_([-self.xor(a,b) for a,b in zip(x,y)])
 def eq_if(self,guard,x,y):
  for a,b in zip(x,y):
   if a==b:continue
   self.add([-guard,-a,b]);self.add([-guard,a,-b])
 def lt(self,x,y):
  # Ripple comparator, little-endian inputs, exact Tseitin definitions.
  q=-1
  for a,b in zip(x,y):
   low=self.and_([-a,b]);same=-self.xor(a,b);tail=self.and_([same,q]);q=-self.and_([-low,-tail])
  return q
 def site(self,bound=None,width=None,constant=None):
  width=width or self.B;bound=self.n if bound is None else bound
  if constant is not None:return self.const(constant,width)
  x=tuple(self.var() for _ in range(width))
  if bound<(1<<width):self.add([self.lt(x,self.const(bound,width))])
  return x
 def alldiff(self,rows):
  for i,x in enumerate(rows):
   for y in rows[:i]:self.add([-self.equal(x,y)])
 def muxbit(self,c,a,b):
  if c==1:return a
  if c==-1:return b
  if a==b:return a
  q=self.var();self.add([-c,-q,a]);self.add([-c,q,-a]);self.add([c,-q,b]);self.add([c,q,-b]);return q
 def predecessor(self,x):
  if x in self.lookup_cache:return self.lookup_cache[x]
  if all(abs(z)==1 for z in x):
   v=sum((z==1)<<i for i,z in enumerate(x));ans=self.const((v-1)%self.n)
  else:
   zero=self.equal(x,self.const(0));raw=[];borrow=1
   for a in x:raw.append(self.xor(a,borrow));borrow=self.and_([borrow,-a])
   ans=tuple(self.muxbit(zero,c,b) for c,b in zip(self.const(self.n-1),raw))
  self.lookup_cache[x]=ans;return ans
 def lookup(self,table,index,result):
  for i,row in enumerate(table):self.eq_if(self.equal(index,self.const(i)),row,result)
 def relation(self,a,new,old):
  out=self.action(a,new)
  if self.cycle_coordinates:self.eq_if(1,out,self.predecessor(old))
  elif 'S' in self.fixed:
   si=inverse(self.fixed['S'])
   for i,y in enumerate(si):
    mismatch=[-z if i>>j&1 else z for j,z in enumerate(old)]
    for bit,q in enumerate(out):self.add(mismatch+[q if y>>bit&1 else -q])
  else:self.lookup(self.S,out,old)
 def action(self,a,x):
  if self.encoding=='F1':
   for left,right,active in reversed(self.actions[a]):
    hitl=self.and_([active,self.equal(x,left)]);hitr=self.and_([active,self.equal(x,right)])
    y=tuple(self.var() for _ in range(self.B));self.eq_if(hitl,y,right);self.eq_if(hitr,y,left)
    for u,v in zip(y,x):self.add([hitl,hitr,-u,v]);self.add([hitl,hitr,u,-v])
    x=y
   return x
  y=tuple(self.var() for _ in range(self.B));hits=[]
  for site,image,rank in self.actions[a]:
   hit=self.equal(x,site);hits.append(hit);self.eq_if(hit,y,image)
  for u,v in zip(y,x):self.add(hits+[-u,v]);self.add(hits+[u,-v])
  return y
 def build_action(self,a,fixed_t=None):
  params=[]
  if self.encoding=='F1':
   pairs=canonical_pairs(fixed_t) if fixed_t is not None else None
   if pairs is not None and len(pairs)>self.m:
    self.add([]);self.fixed_preprocessing.append(dict(action=a,reason='unique minimum factorization exceeds slot count',distance=len(pairs)));pairs=pairs[:self.m]
   slots=[];parity=-1
   for j in range(self.m):
    if pairs is None:
     active=self.var();left=self.site();right=self.site();params.extend([active,*left,*right])
    else:
     active=1 if j<len(pairs) else -1;left,right=[self.const(v) for v in (pairs[j] if j<len(pairs) else (0,0))]
    self.add([-active,self.lt(left,right)])
    self.eq_if(-active,left,self.const(0));self.eq_if(-active,right,self.const(0))
    if j:
     self.add([-active,slots[-1][2]]);self.add([-active,self.lt(slots[-1][1],right)])
    slots.append((left,right,active));parity=self.xor(parity,active)
   self.add([parity if self.m%2 else -parity]);self.actions.append(slots)
  else:
   K=min(2*self.m,self.n);W=max(1,(K-1).bit_length());sites=[];ranks=[];active=[]
   supp=[i for i,y in enumerate(fixed_t or []) if i!=y] if fixed_t is not None else None
   if supp is not None and len(supp)>K:
    self.add([]);self.fixed_preprocessing.append(dict(action=a,reason='moved support exceeds 2m',support=len(supp)));supp=supp[:K]
   for j in range(K):
    site=self.site(self.n+1,self.B,constant=(supp[j] if j<len(supp) else self.n) if supp is not None else None)
    if supp is None:rank=self.site(K,W);params.extend([*site,*rank])
    else:
     image=fixed_t[supp[j]] if j<len(supp) else None
     rank=self.const(supp.index(image) if image in supp else j,W)
    sites.append(site);ranks.append(rank);active.append(-self.equal(site,self.const(self.n)))
    self.eq_if(-active[-1],rank,self.const(j,W));self.add([-active[-1],-self.equal(rank,self.const(j,W))])
    if j:
     self.add([-active[-1],active[-2]]);self.add([-active[-1],self.lt(sites[-2],site)])
   self.alldiff(ranks);slots=[]
   for j in range(K):
    if supp is not None:
     r=sum((z==1)<<i for i,z in enumerate(ranks[j]));image=sites[r]
    else:
     image=self.site(self.n+1,self.B)
     for h in range(K):self.eq_if(self.equal(ranks[j],self.const(h,W)),image,sites[h])
    slots.append((sites[j],image,ranks[j]))
   self.actions.append(slots)
  self.action_params.append(params)
 def build(self):
  n=self.n;A=self.A;f=self.fixed
  self.R=[self.site(constant=self.coordinate[f['r'][a]] if 'r' in f else None) for a in range(A)];self.alldiff(self.R)
  self.S=[self.site(constant=self.coordinate[f['S'][self.order[i]]] if 'S' in f else None) for i in range(n)]
  self.alldiff(self.S)
  if self.p['cell'].startswith('uniform'):
   if 'S' in f:
    if distance(f['S'])!=n-1:self.add([])
   else:
    orbit=[self.const(0)]+[self.site() for _ in range(n-1)];self.alldiff(orbit)
    for i in range(n):self.lookup(self.S,orbit[i],orbit[(i+1)%n])
   for rb in self.R:
    if 'S' in f:
     # Fixed cycle: independence can be verified directly for fixed readers.
     if 'r' in f:
      if set(f['r'])&{f['S'][x] for x in f['r']}:self.add([])
      break
    sb=self.site();self.lookup(self.S,rb,sb)
    for rc in self.R:self.add([-self.equal(sb,rc)])
  self.actions=[];self.action_params=[];self.fixed_t=[]
  for a in range(A):
   t=None
   if 'U' in f and 'S' in f and f['U'][a] is not None:
    si=inverse(f['S']);t=[self.coordinate[si[f['U'][a][self.order[i]]]] for i in range(n)]
   self.fixed_t.append(t);self.build_action(a,t)
  self.key_variables=self.top;self.key_clauses=self.clauses
  # Universal no-double constraint on every reader site, equivalent to 288's
  # universal bank formulation; injective R lists the whole bank exactly.
  for a in range(A):
   for rb in self.R:
    y=self.action(a,rb)
    if self.cycle_coordinates:self.add([-self.equal(y,self.predecessor(self.R[a]))])
    else:
     z=self.site();self.lookup(self.S,y,z);self.add([-self.equal(z,self.R[a])])
  # Same common plaintext-prefix trie and observed-card paths as step288.
  tr=[dict(parent=-1,letter=-1,child={},obs={},q={})]
  for b in self.p['known']:
   node=0
   for a,c in zip(b['pt'],b['ct']):
    if a in tr[node]['obs'] and tr[node]['obs'][a]!=c:self.add([])
    tr[node]['obs'][a]=c
    if a not in tr[node]['child']:
     tr[node]['child'][a]=len(tr);tr.append(dict(parent=node,letter=a,child={},obs={},q={}))
    node=tr[node]['child'][a]
  parents=list(range(A+n));const={}
  self.deck_positions=[self.site() for _ in range(n)] if f.get('deck_unknown',False) else [self.const(self.coordinate[i]) for i in range(n)]
  if f.get('deck_unknown',False):self.alldiff(self.deck_positions)
  def new():q=len(parents);parents.append(q);return q
  def root(x):
   while parents[x]!=x:parents[x]=parents[parents[x]];x=parents[x]
   return x
  def union(x,y):
   x=root(x);y=root(y)
   if x!=y:parents[y]=x
  trace=[]
  def position(node,c):
   stack=[]
   while node and c not in tr[node]['q']:stack.append(node);node=tr[node]['parent']
   old=tr[node]['q'][c] if node else A+c;tr[0]['q'][c]=A+c
   for nd in reversed(stack):
    v=new();tr[nd]['q'][c]=v;trace.append((tr[nd]['letter'],v,old));old=v
   return old
  for nd,t in enumerate(tr):
   for a,c in t['obs'].items():union(position(nd,c),a)
  vals={}
  for a in range(A):
   q=root(a)
   if q in vals:self.eq_if(1,vals[q],self.R[a])
   else:vals[q]=self.R[a]
  for i,row in enumerate(self.deck_positions):
   q=root(A+i)
   if q in vals:self.eq_if(1,vals[q],row)
   else:vals[q]=row
  for a,x,z in trace:
   x=root(x);z=root(z)
   if x not in vals:vals[x]=self.site()
   if z not in vals:vals[z]=self.site()
   self.relation(a,vals[x],vals[z])
  self.trie_nodes=len(tr);self.trajectory_edges=len(trace)
  self.projection=[q for row in self.R+self.S+self.deck_positions for q in row]+[q for params in self.action_params for q in params]
 def number(self,bits,model):return sum((x==1 or (x!=-1 and x in model))<<i for i,x in enumerate(bits))
 def key(self,model):
  ts=[]
  for a,slots in enumerate(self.actions):
   t=list(range(self.n))
   if self.encoding=='F1':
    for left,right,active in slots:
     if active==1 or active!=-1 and active in model:
      x=self.number(left,model);y=self.number(right,model);t[x],t[y]=t[y],t[x]
   else:
    for site,image,rank in slots:
     x=self.number(site,model)
     if x<self.n:t[x]=self.number(image,model)
   ts.append(t)
  scoord=[self.number(row,model) for row in self.S];r=[self.order[self.number(row,model)] for row in self.R]
  S=[self.order[scoord[self.coordinate[i]]] for i in range(self.n)]
  U=[[self.order[scoord[t[self.coordinate[i]]]] for i in range(self.n)] for t in ts]
  pos=[self.order[self.number(row,model)] for row in self.deck_positions]
  return dict(D=inverse(pos),r=r,S=S,U=U),ts
 def stats(self):
  return dict(encoding=self.encoding,phase=self.phase,seconds=time.monotonic()-self.start,build_seconds=getattr(self,'build_seconds',None),variables=self.top,original_clauses=getattr(self,'initial_clauses',self.clauses),submitted_clauses=self.clauses,key_variables=getattr(self,'key_variables',None),key_clauses=getattr(self,'key_clauses',None),solver=self.s.accum_stats(),cegar_iterations=self.cegar,action_cuts=self.cuts,candidates=self.candidates,max_resident_bytes=self.rss(),trie_nodes=getattr(self,'trie_nodes',None),trajectory_edges=getattr(self,'trajectory_edges',None),cycle_coordinates=self.cycle_coordinates,fixed_preprocessing=self.fixed_preprocessing)
 def solve(self):
  while True:
   self.check();self.s.conf_budget(500);status=self.s.solve_limited();self.check()
   if status is None:continue
   if not status:return dict(status='UNSAT',**self.stats())
   model=set(self.s.get_model());self.last_model=model;key,ts=self.key(model);self.candidates+=1;bad=[]
   for a,t in enumerate(ts):
    d=distance(t)
    if d>self.m or (self.m-d)%2:bad.append(a)
   if not bad:return dict(status='SAT',key=key,**self.stats())
   assert self.encoding=='F2','F1 exact model returned an illegal action'
   self.cegar+=1
   for a in bad:
    params=self.action_params[a]
    if not params:self.add([])
    else:self.add([-q if q in model else q for q in params])
    self.cuts+=1
 def block_key(self):
  model=self.last_model;self.add([-q if q in model else q for q in self.projection if abs(q)!=1])
