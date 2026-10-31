"""Owned method variants; pinned baseline remains unedited."""
import hashlib,inspect,itertools,struct,textwrap
from types import SimpleNamespace
from pysat.solvers import Solver
BACKENDS=['cadical195','kissat404','maplechrono','lingeling','glucose42']
class Tap:
 def __init__(self,solver):self.solver=solver;self.digest=hashlib.sha256()
 def add_clause(self,row):
  self.digest.update(struct.pack('<I',len(row)));self.digest.update(struct.pack('<'+'i'*len(row),*row));return self.solver.add_clause(row)
 def conf_budget(self,n):
  try:return self.solver.conf_budget(n)
  except NotImplementedError:return None
 def solve_limited(self,assumptions=[]):
  try:return self.solver.solve_limited(assumptions=assumptions)
  except NotImplementedError:return self.solver.solve(assumptions=assumptions)

 def __getattr__(self,n):return getattr(self.solver,n)

def hoist(sat):
 # The sole change caches the already materialized table's value list once.
 src=textwrap.dedent(inspect.getsource(sat.CNF.sync))
 old='e=q.table;width=len(e.exprs);rows=[list(e.values)[i:i+width] for i in range(0,len(e.values),width)]'
 new='e=q.table;width=len(e.exprs);ev=list(e.values);rows=[ev[i:i+width] for i in range(0,len(ev),width)]'
 assert src.count(old)==1;ns={};exec(src.replace(old,new),sat.__dict__,ns);sat.CNF.sync=ns['sync']

def compact_class(sat):
 Base=sat.Encoding
 class Compact(Base):
  def __init__(self,packet,source=True,fixed_text=None,full_paths=False):
   self.packet=packet;p=packet['params'];n,a,m=p['n'],p['a'],p['m']
   assert len(packet['ciphertext'])==9 and p['f']>=a and min(p['f'],n-p['f'])>=2
   from direct749 import Model
   self.model=M=Model();V=M.new_int_var
   self.S=[V(0,n-1,f'S{x}') for x in range(n)];self.R=[V(0,n-1,f'R{j}') for j in range(a)]
   M.add_all_different(self.S);M.add_all_different(self.R);self.U=[];self.swap_vars=[]
   for j in range(a):
    previous=self.S;swaps=[]
    for q in range(m):
     x=V(0,n-1,f'swapx{j}_{q}');y=V(0,n-1,f'swapy{j}_{q}');M.add(x<y);swaps.append((x,y))
     vx=V(0,n-1,f'vx{j}_{q}');vy=V(0,n-1,f'vy{j}_{q}');M.add_element(x,previous,vx);M.add_element(y,previous,vy)
     row=[V(0,n-1,f'U{j}_{s}' if q==m-1 else f'layer{j}_{q}_{s}') for s in range(n)]
     for s in range(n):
      bx=M.new_bool_var(f'isx{j}_{q}_{s}');by=M.new_bool_var(f'isy{j}_{q}_{s}')
      M.add(x==s).only_enforce_if(bx);M.add(x!=s).only_enforce_if(bx.Not());M.add(y==s).only_enforce_if(by);M.add(y!=s).only_enforce_if(by.Not())
      M.add(row[s]==vy).only_enforce_if(bx);M.add(row[s]==vx).only_enforce_if(by);M.add(row[s]==previous[s]).only_enforce_if([bx.Not(),by.Not()])
     if q:
      px,py=swaps[-2];diff=[]
      for z,w in [(px,x),(px,y),(py,x),(py,y)]:
       b=M.new_bool_var(f'disjoint{j}_{q}_{len(diff)}');M.add(z!=w).only_enforce_if(b);M.add(z==w).only_enforce_if(b.Not());diff.append(b)
      comm=M.new_bool_var(f'comm{j}_{q}');M.add_bool_and(diff).only_enforce_if(comm);M.add_bool_or([b.Not() for b in diff]+[comm])
      M.add(px<=x).only_enforce_if(comm)
      same=M.new_bool_var(f'samex{j}_{q}');M.add(px==x).only_enforce_if(same);M.add(px!=x).only_enforce_if(same.Not());M.add(py<=y).only_enforce_if([comm,same])
     previous=row
    self.U.append(previous);self.swap_vars.append(swaps);M.add_all_different(previous)
    for k in range(a):
     z=V(0,n-1,f'nodouble{j}_{k}');M.add_element(self.R[k],previous,z);M.add(z!=self.R[j])
   self.uflat=[x for row in self.U for x in row]
   self.P=[[V(0,a-1,f'p{b}_{t}') for t in range(len(row))] for b,row in enumerate(packet['ciphertext'])];self.flat=[x for row in self.P for x in row]
   M.add(self.flat[0]==0);high=0
   for i,x in enumerate(self.flat[1:],1):
    M.add(x<=high+1);nxt=V(0,a-1,f'max{i}');M.add_max_equality(nxt,[high,x]);high=nxt
   if fixed_text is not None:
    for x,y in zip(self.flat,fixed_text):M.add(x==y)
   self.paths={};self.emissions=set();self.path_steps=0
   for b,row in enumerate(packet['ciphertext']):
    for t in range(len(row) if full_paths else min(7,len(row))):self.add_emission(b,t)
   if source:self.source()
  def witness(self,solver):
   p=self.packet['params'];n,a=p['n'],p['a'];R=[solver.value(x) for x in self.R];S=[solver.value(x) for x in self.S];pairs=[[[solver.value(x),solver.value(y)] for x,y in row] for row in self.swap_vars]
   return dict(n=n,a=a,m=p['m'],deck=list(range(n)),S=S,read=R,F=sorted(R+sorted(set(range(n))-set(R))[:p['f']-a]),actions=[[solver.value(x) for x in row] for row in self.U],pairs=pairs)
 return Compact

def implied(sat):
 Original=sat.Encoding
 class Implied(Original):
  def __init__(self,*args,**kw):
   super().__init__(*args,**kw);M=self.model;n=self.packet['params']['n'];a=self.packet['params']['a'];m=self.packet['params']['m'];self.implied_diffs=[]
   # At most 4m sites differ between actions, since each m-swap action
   # differs from common S on at most 2m sites. Unary sequential counter.
   for j,k in itertools.combinations(range(a),2):
    ds=[]
    for x in range(n):
     d=M.new_bool_var(f'diff{j}_{k}_{x}');M.add(self.U[j][x]!=self.U[k][x]).only_enforce_if(d);M.add(self.U[j][x]==self.U[k][x]).only_enforce_if(d.Not());ds.append(d)
    self.implied_diffs.append(ds)
   # All equal ciphertext prefixes decode to equal token prefixes under a
   # deterministic reader bank, regardless of the source law.
   for b in range(9):
    for c in range(b+1,9):
     for t,(x,y) in enumerate(zip(self.packet['ciphertext'][b],self.packet['ciphertext'][c])):
      if x!=y:break
      M.add(self.P[b][t]==self.P[c][t])
 class ImpliedCNF(sat.CNF):
  def sync(self):
   super().sync()
   if getattr(self,'implied_done',False):return
   self.implied_done=True
   from pysat.card import CardEnc,EncType
   groups={}
   for i,v in enumerate(self.model.proto.variables):
    if v.name.startswith('diff'):
     stem=v.name.rsplit('_',1)[0];groups.setdefault(stem,[]).append(self.lit(i,1))
   # m recovered only from input-independent bound attached by configure.
   bound=getattr(self.model,'implied_bound')
   for ds in groups.values():
    enc=CardEnc.atmost(ds,bound=bound,top_id=self.next,encoding=EncType.seqcounter);self.next=max(self.next,enc.nv)
    for row in enc.clauses:self.add(row)
 orig_init=Implied.__init__
 def init(self,*args,**kw):
  orig_init(self,*args,**kw);self.model.implied_bound=4*self.packet['params']['m']
 Implied.__init__=init;sat.Encoding=Implied;sat.CNF=ImpliedCNF

def configure(sat,method):
 if method.startswith('M1_'):
  backend=method[3:];sat.Solver=lambda name='g4':Tap(Solver(name=backend))
 elif method=='M2':implied(sat)
 elif method=='M3':sat.Encoding=compact_class(sat)
 elif method=='M3_hoist':hoist(sat)
 elif method=='M4':pass
 else:raise ValueError(method)

class CPSatCNF:
 """Boolean CP-SAT backend for exactly the emitted CNF, one worker."""
 def __init__(self):
  from ortools.sat.python import cp_model
  self.cp=cp_model;self.model=cp_model.CpModel();self.vars=[];self.pending=[];self.last=None;self.stats=dict(conflicts=0,decisions=0,propagations=0,restarts=0)
 def add_clause(self,row):self.pending.append(list(row))
 def conf_budget(self,n):pass
 def solve_limited(self,assumptions=[]):
  maximum=max([abs(x) for row in self.pending for x in row]+[len(self.vars)])
  while len(self.vars)<maximum:self.vars.append(self.model.new_bool_var(f'v{len(self.vars)+1}'))
  def lit(x):return self.vars[x-1] if x>0 else self.vars[-x-1].Not()
  for row in self.pending:self.model.add_bool_or([lit(x) for x in row])
  self.pending=[];self.model.clear_assumptions();self.model.add_assumptions([lit(x) for x in assumptions]);s=self.cp.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=30;s.parameters.random_seed=753000001
  status=s.solve(self.model);self.last=s
  self.stats['conflicts']+=s.num_conflicts;self.stats['decisions']+=s.num_branches
  if status==self.cp.INFEASIBLE:return False
  if status in [self.cp.OPTIMAL,self.cp.FEASIBLE]:return True
  return None
 def accum_stats(self):return self.stats.copy()
 def get_model(self):return [i+1 if self.last.boolean_value(v) else -i-1 for i,v in enumerate(self.vars)]
 def delete(self):pass

_original_configure=configure
def configure(sat,method):
 if method=='M1_cpsat':sat.Solver=lambda name='g4':Tap(CPSatCNF())
 else:_original_configure(sat,method)

class KissatQueries:
 """Exact CNF queries for PySAT's non-incremental Kissat404 interface.
 No post-solve add is ever sent to a native instance; assumptions become units.
 Native conflicts are unmeasured, because this binding exposes no statistics.
 """
 def __init__(self):self.rows=[];self.last=None;self.status=None;self.queries=0
 def add_clause(self,row):self.rows.append(list(row))
 def conf_budget(self,n):pass
 def solve_limited(self,assumptions=[]):
  if self.last is not None:self.last.delete()
  self.last=Solver(name='kissat404',bootstrap_with=self.rows)
  for x in assumptions:self.last.add_clause([x])
  self.queries+=1;self.status=self.last.solve();return self.status
 def accum_stats(self):return dict(conflicts=None,queries=self.queries)
 def get_model(self):return self.last.get_model()
 def delete(self):
  if self.last is not None:self.last.delete();self.last=None

_configure_before_kissat=configure
def configure(sat,method):
 if method=='M1_kissat404':sat.Solver=lambda name='g4':Tap(KissatQueries())
 else:_configure_before_kissat(sat,method)
