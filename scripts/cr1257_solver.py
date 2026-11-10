"""Exact cut generation: every cut is a sufficient retained-equality conflict."""
from cr1257_common import *
from cr1257_exact import tests
import ctypes
from ortools.sat.python import cp_model
lib=ctypes.CDLL(str(G/'oracle_scoped.dylib'));fn=lib.cr1257_oracle;fn.restype=ctypes.c_char_p
fastlib=ctypes.CDLL(str(G/'fast_encode.dylib'));fastfn=fastlib.cr1257_survives;fastfn.restype=ctypes.c_int
P=ctypes.POINTER(ctypes.c_int);fastfn.argtypes=[P,P,ctypes.c_int,P,ctypes.c_int,P,ctypes.c_int]
fn.argtypes=[P,P,ctypes.c_int,ctypes.c_int,P,ctypes.c_int,P,ctypes.c_int,P,ctypes.c_int]
def arr(xs):return (ctypes.c_int*len(xs))(*xs)
class Instance:
 def __init__(self,ct,ws,base,lens=None,n=83):
  self.ct=ct;self.ws=ws;self.base=base;self.lens=lens or list(map(len,ct));self.n=n;self.off=[sum(self.lens[:b])for b in range(len(ct))]
  self.atoms=[dict(window=w['id'],offset=k,left=[w['i'],w['s']+k],right=[w['j'],w['t']+k])for w in ws for k in range(w['n'])]
  self.cta=arr(sum(ct,[]));self.la=arr(self.lens);self.ea=arr([self.off[c[0]]+c[1]for a in self.atoms for c in (a['left'],a['right'])]);self.ba=arr([self.off[c[0]]+c[1]for ab in base for c in ab])
 def fastclose(self,ct):
  ww=arr([w[k]for w in self.ws for k in ('i','s','j','t','n')]);empty=arr([])
  return bool(fastfn(arr(sum(ct,[])),ww,len(self.ws),self.ba,len(self.base),empty,0))
 def oracle(self,removed=(),mode=2,only=None):
  active=[int(k not in removed and (only is None or k in only))for k in range(len(self.atoms))]
  return json.loads(fn(self.cta,self.la,len(self.ct),self.n,self.ea,len(self.atoms),self.ba,len(self.base),arr(active),mode))
 def runs(self,removed):
  removed=set(removed);out=[];a=0
  for w in self.ws:
   start=None
   for k in range(w['n']+1):
    keep=k<w['n']and a+k not in removed
    if keep and start is None:start=k
    if not keep and start is not None:out.append(dict(w,i=w['i'],s=w['s']+start,j=w['j'],t=w['t']+start,n=k-start));start=None
   a+=w['n']
  return out
 def solve(self,kind='close',drops=False,cap=120,extension_cap=2,initial=(),verbose=False,window_conflicts=(),minimum=0):
  beg=time.monotonic();m=cp_model.CpModel();ss=[m.new_bool_var('s'+str(a))for a in range(len(self.atoms))];ds={w['id']:m.new_bool_var('d'+str(w['id']))for w in self.ws}if drops else {}
  for a,s in enumerate(ss):
   if drops:m.add(s+ds[self.atoms[a]['window']]<=1)

  if drops:
   for s in ss:m.add(s==0) # A unit-price whole drop dominates every split of that window.
  touched={}
  for w in self.ws:
   vv=[ss[a]for a,v in enumerate(self.atoms)if v['window']==w['id']]+([ds[w['id']]]if drops else[])
   touched[w['id']]=m.new_bool_var('t'+str(w['id']));m.add_max_equality(touched[w['id']],vv)
  for cc in window_conflicts:m.add_bool_or([touched[w]for w in cc])
  cost=sum(ss)+sum(ds.values());m.add(cost>=minimum);m.minimize(cost);cuts=set();iterations=0;lb=0;last=None;exts=[]
  def add(core):
   core=tuple(sorted(core));assert core,'FIXED_BACKGROUND_CONTRADICTION'
   if core in cuts:return False
   cuts.add(core);lits=[ss[a]for a in core]+[ds[w]for w in sorted({self.atoms[a]['window']for a in core})]if drops else[ss[a]for a in core]
   m.add_bool_or(lits);return True
  for core in initial:add(core)
  while time.monotonic()-beg<cap:
   solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.random_seed=1257;solver.parameters.max_time_in_seconds=min(20,max(.01,cap-(time.monotonic()-beg)))
   code=solver.solve(m);lb=max(lb,math.ceil(solver.best_objective_bound-1e-7))
   if code not in (cp_model.FEASIBLE,cp_model.OPTIMAL):break
   edits=[a for a in range(len(ss))if solver.value(ss[a])];dropids=[w for w,v in ds.items()if solver.value(v)];removed=set(edits)|{a for a,v in enumerate(self.atoms)if v['window']in dropids};value=len(edits)+len(dropids)
   out=self.oracle(removed,mode=0 if kind=='close'else 2);iterations+=1;last=dict(cost=value,edits=edits,drops=dropids,removed=sorted(removed),maps=out['maps'])
   if out['cores']:
    for core in out['cores']:add(core)
   elif kind=='close':
    return dict(status='EXACT'if code==cp_model.OPTIMAL else'BOUNDED',lower=lb,upper=value,**last,cuts=len(cuts),iterations=iterations,seconds=time.monotonic()-beg,cut_supports=[list(c)for c in sorted(cuts)])
   else:
    ext=tests(out['maps'],self.n,extension_cap);exts.append({k:{q:v for q,v in ext[k].items()if q not in ('permutations','H','exponents','trace')}for k in ('b','c')});last['extensions']=ext
    if ext['b']['status']=='INFEASIBLE':add([a for a in range(len(ss))if a not in removed])
    else:
     return dict(status=('EXACT'if code==cp_model.OPTIMAL else'BOUNDED')if ext['b']['status']=='FEASIBLE'else'EXTENSION_CAPPED_LOWER_BOUND',lower=lb,upper=value if ext['b']['status']=='FEASIBLE'else None,**last,cuts=len(cuts),iterations=iterations,seconds=time.monotonic()-beg,cut_supports=[list(c)for c in sorted(cuts)],extension_calls=exts)
   if verbose and iterations%20==0:print(kind,'drops',drops,'iterations',iterations,'lb',lb,'cuts',len(cuts),'seconds',round(time.monotonic()-beg,2),flush=True)
  return dict(status='TIME_CAPPED_LOWER_BOUND',lower=lb,upper=None,last_candidate=last,cuts=len(cuts),iterations=iterations,seconds=time.monotonic()-beg,cut_supports=[list(c)for c in sorted(cuts)],extension_calls=exts)
def compact(x):return {k:v for k,v in x.items()if k not in ('maps','cut_supports','extensions','last_candidate','removed','background_obstruction')}|dict(extensions={k:{q:v for q,v in x.get('extensions',{}).get(k,{}).items()if q not in ('permutations','H','exponents','trace')}for k in ('b','c')})
