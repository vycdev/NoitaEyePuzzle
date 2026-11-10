"""Robust common permutation estimate, residual hitting sets, exact word completion."""
import time as _startup_time
_PROCESS_START=_startup_time.monotonic()
from sb1250_model import *
from ortools.sat.python import cp_model
def robust(p,eqs,seconds,tag):
 weights={};n=p['n'];s=p['s']
 for word,x,y,*_ in eqs:
  d=len(word)
  if 0<d<=48:weights[d,x,y]=math.exp(-max(0,s-1)*d/n)
 ip=G/'tmp'/(tag+'_consensus.txt');op=G/'outputs'/(tag+'_consensus.json');seed=int(sha(tag.encode())[:12],16)
 ip.write_text(f'{n} {len(weights)} {seconds} {seed}\n'+''.join(f'{d} {x} {y} {w:.12g}\n'for(d,x,y),w in sorted(weights.items())))
 start=time.monotonic();child=subprocess.Popen([str(G/'consensus'),str(ip),str(op),'v1'],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
 try:_,err=child.communicate(timeout=seconds+5)
 except subprocess.TimeoutExpired:child.kill();_,err=child.communicate();raise RuntimeError('OWN_CONSENSUS_TIMEOUT_REAPED')
 assert child.returncode==0,err.decode();r=read(op);r.update(child_pid=child.pid,launch_to_reap=time.monotonic()-start,equations=len(weights));return r
class Completion:
 def __init__(self,p,base,eqs,fixed=False,forced=None):
  self.p=p;self.n=n=p['n'];a=p['a'];m=self.m=cp_model.CpModel();self.fixed=fixed;self.memo={};self.added=set();self.hits=0
  self.B=base if fixed else[m.NewIntVar(0,n-1,f'B{i}')for i in range(n)]
  if not fixed:
   m.AddAllDifferent(self.B)
   for v,h in zip(self.B,base):m.AddHint(v,h)
  self.T=[[m.NewIntVar(0,n-1,f'T{z}_{i}')for i in range(n)]for z in range(a)];self.S=[]
  for z,row in enumerate(self.T):
   m.AddAllDifferent(row);ss=[]
   for i,v in enumerate(row):
    b=m.NewBoolVar(f'S{z}_{i}');m.Add(v!=i).OnlyEnforceIf(b);m.Add(v==i).OnlyEnforceIf(b.Not());ss.append(b);m.AddHint(v,i)
   m.Add(sum(ss)<=p['s']);self.S.append(ss)
  if forced:
   for name,array in [('B',self.B),('T',self.T)]:
    if name not in forced:continue
    if name=='B':
     for v,h in zip(array,forced[name]):m.Add(v==h)
    else:
     for row,rr in zip(array,forced[name]):
      for v,h in zip(row,rr):m.Add(v==h)
  # Failed base-only equations force at least one first-divergence support row.
  if fixed:
   clauses=set()
   for word,x,y,*_ in eqs:
    v=x;route=[]
    for z in word:route.append((z,v));v=base[v]
    if v!=y:
     support=tuple(sorted(set(route)))
     if support not in clauses:m.AddBoolOr([self.S[z][i]for z,i in support]);clauses.add(support)
   self.hits=len(clauses)
 def term(self,word,x):
  k=(word,x)
  if not word:return x
  if k in self.memo:return self.memo[k]
  v=self.term(word[:-1],x);z=word[-1];t=self.m.NewIntVar(0,self.n-1,'residual');self.m.AddElement(v,self.T[z],t)
  u=self.m.NewIntVar(0,self.n-1,'common');self.m.AddElement(t,self.B,u);self.memo[k]=u;return u
 def add(self,e):
  word,x,y,*_=e;k=(word,x,y)
  if k in self.added:return
  self.m.Add(self.term(word,x)==y);self.added.add(k)
 def solve(self,seconds,seed=1):
  solver=cp_model.CpSolver();solver.parameters.max_time_in_seconds=max(.001,seconds);solver.parameters.num_search_workers=1;solver.parameters.random_seed=seed;solver.parameters.cp_model_presolve=True
  start=time.monotonic();status=solver.Solve(self.m);receipt=dict(status=solver.StatusName(status),seconds=time.monotonic()-start,branches=solver.NumBranches(),conflicts=solver.NumConflicts(),word_terms=len(self.memo),equations=len(self.added),support_hitting_clauses=self.hits)
  if status not in(cp_model.OPTIMAL,cp_model.FEASIBLE):return None,receipt
  B=self.B if self.fixed else[solver.Value(v)for v in self.B];T=[[solver.Value(v)for v in row]for row in self.T];return dict(B=B,T=T,q=self.p['q'],plaintext=self.p['crib']),receipt
def exact(p,base,eqs,seconds,fixed=False,forced=None):
 start=time.monotonic();m=Completion(p,base,eqs,fixed,forced);steps=[]
 # Shortest equations first, then counterexample refinement of exact observations.
 unique=[];seen=set()
 for e in eqs:
  if e[:3]not in seen:unique.append(e);seen.add(e[:3])
 for e in unique[:max(16,p['n'])]:m.add(e)
 while time.monotonic()-start<seconds:
  left=seconds-(time.monotonic()-start);k,r=m.solve(left);steps.append(r)
  if k is None:return None,dict(steps=steps,seconds=time.monotonic()-start)
  U=moves(k['B'],k['T']);bad=[]
  for e in unique:
   w,x,y,*_=e;v=x
   for z in w:v=U[z][v]
   if v!=y:bad.append(e)
  if not bad:
   verify(p,k);return k,dict(steps=steps,seconds=time.monotonic()-start,verified=True)
  for e in bad[:32]:m.add(e)
 return None,dict(steps=steps,seconds=time.monotonic()-start)
def solve(p,budget,tag,progress=None):
 start=time.monotonic();eqs=equations(p);r=robust(p,eqs,max(.01,budget*.20),tag);base=r['B'];out=dict(status='UNKNOWN',robust=r,stages=[],n_equations=len(eqs))
 if progress:write(progress,out)
 # Fixed consensus can fail without excluding an unknown common base.
 for fixed,allocation in[(True,budget*.30),(False,budget*.50)]:
  left=min(allocation,budget-(time.monotonic()-start)-1)
  if left<=0:break
  k,receipt=exact(p,base,eqs,left,fixed=fixed);out['stages'].append(dict(fixed_B=fixed,**receipt))
  if progress:write(progress,out)
  if k:
   out.update(status='CERTIFIED',key=k);break
 out['seconds']=time.monotonic()-start;return out
def main():
 p=read(sys.argv[1]);budget=float(sys.argv[3]);tag=Path(sys.argv[2]).stem;clock('solver_'+tag);startup=_startup_time.monotonic()-_PROCESS_START;effective=max(.01,budget-startup-3);r=solve(p,effective,tag,G/'outputs'/(tag+'_progress.json'));r['startup_seconds']=startup;r['inclusive_budget']=budget;write(sys.argv[2],r)
if __name__=='__main__':main()
