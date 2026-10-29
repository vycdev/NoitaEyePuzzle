"""Step288 CNF trajectory model. No historical answer or language imports."""
from common import *
from pysat.solvers import Cadical195
from pysat.card import CardEnc,EncType
import pysat,math,shutil
from native_metrics import live_learned
class Deadline(Exception):pass
class CNF:
 def __init__(self,p,cap=1200,fixed=None,proof=False,progress=None):
  self.p=p;self.n=p['N'];self.A=p['A'];self.m=p['m'];self.start=time.monotonic();self.end=self.start+cap
  self.progress=progress;self.last_report=self.start;self.phase='construction'
  self.s=Cadical195(with_proof=proof);self.s.configure({'seed':288000000});self.s.add_clause([1]);self.top=1;self.clauses=1;self.raw_calls=0;self.fixed=fixed or {};self.rows=[];self.bcache={};self.cegar=0;self.blocked_actions=0;self.cuts=[];self.candidates=0
  self.build();self.build_seconds=time.monotonic()-self.start;self.initial_clauses=self.clauses;self.phase='solve'
 def check(self):
  now=time.monotonic()
  if self.progress and now-self.last_report>=5:
   save(self.progress,dict(status='RUNNING',**self.stats()));self.last_report=now
  if now>=self.end:raise Deadline()
 def var(self):self.top+=1;return self.top
 def add(self,c):
  self.raw_calls+=1
  if self.raw_calls%32768==0:self.check()
  if 1 in c:return
  c=[x for x in c if x!=-1]
  self.s.add_clause(c);self.clauses+=1
 def eq(self,a,b):
  if a==b:return
  self.add([-a,b]);self.add([a,-b])
 def card(self,lits,bound,equals=False):
  cnf=(CardEnc.equals if equals else CardEnc.atmost)(lits,bound=bound,top_id=self.top,encoding=EncType.seqcounter)
  self.top=max(self.top,cnf.nv)
  for c in cnf.clauses:self.add(c)
 def row(self,constant=None):
  if constant is not None:return tuple(1 if i==constant else -1 for i in range(self.n))
  r=tuple(self.var() for _ in range(self.n));self.card(list(r),1,True);self.rows.append(r);return r
 def matrix(self,fixed=None):
  M=[self.row(None if fixed is None else fixed[i]) for i in range(self.n)]
  if fixed is None:
   for j in range(self.n):self.card([M[i][j] for i in range(self.n)],1)
  else:
   if sorted(fixed)!=list(range(self.n)):self.add([])
  return M
 def bits(self,row):
  if row in self.bcache:return self.bcache[row]
  const=next((i for i,x in enumerate(row) if x==1),None)
  if const is not None:b=tuple(1 if const>>k&1 else -1 for k in range((self.n-1).bit_length()))
  else:
   bs=[]
   for k in range((self.n-1).bit_length()):
    q=self.var();bs.append(q)
    self.add([-q]+[x for i,x in enumerate(row) if i>>k&1]);self.add([q]+[x for i,x in enumerate(row) if not i>>k&1])
   b=tuple(bs)
  self.bcache[row]=b;return b
 def element(self,M,index,result):
  # Exactly-one index chooses a matrix row; binary shadows equal result.
  if 1 in M[0]:
   for i,q in enumerate(index):self.eq(q,result[M[i].index(1)])
   return
  c=next((i for i,x in enumerate(index) if x==1),None)
  if c is not None:
   for a,b in zip(M[c],result):self.eq(a,b)
   return
  c=next((i for i,x in enumerate(result) if x==1),None)
  if c is not None:
   # Permutation columns make both implications redundant but useful.
   for i,q in enumerate(index):self.eq(q,M[i][c])
   return
  rb=self.bits(result)
  for i,q in enumerate(index):
   if q==-1:continue
   for x,y in zip(self.bits(M[i]),rb):
    if x==y:continue
    self.add([-q,-x,y]);self.add([-q,x,-y])
 def build(self):
  n=self.n;A=self.A;fixed=self.fixed
  self.R=[self.row(None if 'r' not in fixed else fixed['r'][a]) for a in range(A)]
  for i in range(n):self.card([r[i] for r in self.R],1)
  self.S=self.matrix(fixed.get('S'));self.U=[self.matrix(None if 'U' not in fixed else fixed['U'][a]) for a in range(A)]
  self.T=[]
  for a in range(A):
   if 'U' in fixed and 'S' in fixed:
    si=inverse(fixed['S']);t=[si[y] for y in fixed['U'][a]];T=self.matrix(t)
   else:T=self.matrix()
   self.T.append(T)
   moved=[-T[i][i] for i in range(n)]
   # Constants are handled explicitly for supplied-key controls.
   known=sum(x==1 for x in moved);unknown=[x for x in moved if abs(x)!=1]
   if known>2*self.m:self.add([])
   elif len(unknown)>2*self.m-known:self.card(unknown,2*self.m-known)
   for i in range(n):self.element(self.S,T[i],self.U[a][i])
  bank=[self.var() for _ in range(n)]
  for i,b in enumerate(bank):
   for row in self.R:self.add([-row[i],b])
   self.add([-b]+[row[i] for row in self.R])
  for a in range(A):
   for i in range(n):
    for j in range(n):self.add([-bank[i],-self.U[a][i][j],-self.R[a][j]])
  if self.p['cell'].startswith('uniform'):
   for i in range(n):
    for j in range(n):self.add([-bank[i],-self.S[i][j],-bank[j]])
   # Exact N-cycle: an N-step orbit from zero visits every site once.
   orbit=[self.row(0)]+[self.row() for _ in range(n-1)]
   for j in range(n):self.card([row[j] for row in orbit],1)
   for t in range(n):self.element(self.S,orbit[t],orbit[(t+1)%n])
  # Build common prefix trie and only trajectories of cards observed below it.
  tr=[dict(parent=-1,letter=-1,child={},obs={},q={})]
  for b in self.p['known']:
   node=0
   for a,c in zip(b['pt'],b['ct']):
    if a in tr[node]['obs'] and tr[node]['obs'][a]!=c:self.add([])
    tr[node]['obs'][a]=c
    if a not in tr[node]['child']:
     tr[node]['child'][a]=len(tr);tr.append(dict(parent=node,letter=a,child={},obs={},q={}))
    node=tr[node]['child'][a]
  # Merge observations with reader rows before allocating trajectory vectors.
  parents=list(range(A+n));const={A+i:i for i in range(n)}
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
   if q in vals:
    for x,y in zip(vals[q],self.R[a]):self.eq(x,y)
   else:vals[q]=self.R[a]
  for x,c in const.items():
   q=root(x);row=self.row(c)
   if q in vals:
    for u,v in zip(vals[q],row):self.eq(u,v)
   else:vals[q]=row
  for a,x,z in trace:
   x=root(x);z=root(z)
   if x not in vals:vals[x]=self.row()
   if z not in vals:vals[z]=self.row()
   # physical gather D' = D composed U => U(new_position)=old_position.
   self.element(self.U[a],vals[x],vals[z])
  self.trie_nodes=len(tr);self.trajectory_edges=len(trace)
  self.key_rows=self.R+self.S+[r for M in self.U for r in M]
 def value(self,row,model):
  return next(i for i,x in enumerate(row) if x==1 or x in model)
 def key(self,model):
  return dict(D=list(range(self.n)),r=[self.value(r,model) for r in self.R],S=[self.value(r,model) for r in self.S],U=[[self.value(r,model) for r in M] for M in self.U])
 def stats(self):
  return dict(phase=self.phase,live_learned_clauses=live_learned(self.s),seconds=time.monotonic()-self.start,build_seconds=getattr(self,'build_seconds',None),variables=self.top,original_clauses=getattr(self,"initial_clauses",self.clauses),submitted_clauses=self.clauses,live_irredundant_clauses=self.s.nof_clauses(),solver=self.s.accum_stats(),cegar_iterations=self.cegar,blocked_actions=self.blocked_actions,candidates=self.candidates,trie_nodes=getattr(self,'trie_nodes',None),trajectory_edges=getattr(self,'trajectory_edges',None))
 def solve(self,progress=None):
  while True:
   self.check();self.s.conf_budget(1000);status=self.s.solve_limited();self.check()
   if progress:save(progress,dict(status='RUNNING',**self.stats()))
   if status is None:continue
   if not status:return dict(status='UNSAT',**self.stats())
   self.candidates+=1;model=set(self.s.get_model());k=self.key(model);si=inverse(k['S']);bad=[]
   for a,u in enumerate(k['U']):
    t=[si[y] for y in u];d=distance(t)
    if d>self.m or (self.m-d)%2:bad.append((a,t,d))
   if not bad:return dict(status='SAT',key=k,**self.stats())
   self.cegar+=1
   for a,t,d in bad:
    # Forbid only this complete relative-action permutation. Its exact distance
    # or parity is illegal independently of all other components and histories.
    cut=[-self.T[a][i][t[i]] for i in range(self.n)];self.add(cut);self.blocked_actions+=1
    self.cuts.append(dict(action=a,distance=d,images=t))
 def block_key(self,k):
  self.add([-row[q] for row,q in zip(self.key_rows,k['r']+k['S']+[q for u in k['U'] for q in u])])
 def proof_stats(self,dest=None):
  if not self.s.prfile:return dict(enabled=False)
  import pysolvers
  pysolvers.flushpr(self.s.prfp);f=self.s.prfile;f.seek(0);adds=dels=0;expect_op=True;bytes_=0
  out=open(dest,'wb') if dest else None
  while True:
   b=f.read(1<<20)
   if not b:break
   bytes_+=len(b)
   if out:out.write(b)
   for x in b:
    if expect_op:
     assert x in (97,100),x
     adds+=x==97;dels+=x==100;expect_op=False
    elif x==0:expect_op=True
  if out:out.close()
  assert expect_op
  return dict(enabled=True,binary_drat_bytes=bytes_,derived_clause_additions=adds,clause_deletions=dels,definition='DRAT additions include CDCL learned clauses and preprocessing/inprocessing derivations; exact conflict-learned count is not exposed by PySAT')
