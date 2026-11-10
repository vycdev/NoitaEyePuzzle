"""Incremental exact cardinality optimisation for copy-edit puzzle costs."""
from cr1257_solver import *
from pysat.solvers import Minisat22
from pysat.card import ITotalizer

def solve_sat(self,kind='close',drops=False,cap=120,extension_cap=2,initial=(),verbose=False,window_conflicts=(),minimum=0,known_upper=None,**kwargs):
 beg=time.monotonic();na=len(self.atoms);nw=len(self.ws)
 background=self.oracle(only=set(),mode=0 if kind=='close'else 4)
 if background['cores']:
  assert []in background['cores'],'FIXED_BACKGROUND_SUPPORT_EXPECTED'
  return dict(status='INFEASIBLE_FIXED_BACKGROUND',infinite=True,lower=(nw if drops else na)+1,upper=None,cuts=0,iterations=0,seconds=time.monotonic()-beg,cut_supports=[],background_obstruction=background,background_reason=dict(closure=background['close'],failed_squares=background['failed_squares']),extensions={k:dict(status='INFEASIBLE',method='fixed_background_obstruction_no_window_repair')for k in ('b','c')}if kind=='comm'else{})
 windows=[w['id']for w in self.ws];wi={w:k for k,w in enumerate(windows)}
 # Drops dominate splits at equal unit cost, so drops-allowed uses only drops.
 soft=list(range(1,(nw if drops else na)+1));top=len(soft);touch={}
 hard=[]
 for w in windows:
  if drops:touch[w]=wi[w]+1
  else:
   top+=1;touch[w]=top;aa=[a+1 for a,v in enumerate(self.atoms)if v['window']==w]
   hard.append([-top]+aa);hard.extend([[-a,top]for a in aa])
 hard.extend([[touch[w]for w in c]for c in window_conflicts]);cuts=set();iterations=0;lb=minimum;exts=[];last=None
 # All unit costs are represented exactly, including bounds above the initial
 # totalizer range. No search-budget exhaustion is interpreted as UNSAT.
 ub=min(len(soft),max(32,minimum+16));total=ITotalizer(lits=soft,ubound=ub,top_id=top);hard.extend(total.cnf.clauses)
 with Minisat22(bootstrap_with=hard)as solver:
  cache=getattr(self,'proof_cache',{});self.proof_cache=cache
  proof_stats=dict(rebuilt_supports=0,full_active_fallbacks=0,discarded_initial_supports=0)
  def add(core,context=None):
   core=tuple(sorted(core));assert core,'FIXED_BACKGROUND_CONTRADICTION'
   if core in cuts:return False
   token=(kind,core)
   if token not in cache:
    probe=self.oracle(mode=0 if kind=='close'else 2,only=set(core));valid=bool(probe['cores'])
    if not valid and kind=='comm':valid=bool(self.oracle(mode=4,only=set(core))['cores'])
    cache[token]=valid;proof_stats['rebuilt_supports']+=1
   if not cache[token]:
    if context is None:proof_stats['discarded_initial_supports']+=1;return False
    core=tuple(sorted(context));proof_stats['full_active_fallbacks']+=1
    assert self.oracle(mode=0 if kind=='close'else 4,only=set(core))['cores'],'FULL_ACTIVE_CONFLICT_NOT_REPLAYED'
    if core in cuts:return False
   cuts.add(core);cl=sorted({touch[self.atoms[a]['window']]for a in core})if drops else[a+1 for a in core];solver.add_clause(cl);return True
  for core in initial:add(core)
  while time.monotonic()-beg<cap:
   if (G/'STOP').exists():break
   if lb>=len(total.rhs):
    if lb>=len(soft):assumptions=[]
    else:
     old=len(total.cnf.clauses);total.increase(ubound=min(len(soft),max(lb+1,2*ub)));ub=total.ubound
     for c in total.cnf.clauses[old:]:solver.add_clause(c)
     assumptions=[-total.rhs[lb]]
   else:assumptions=[-total.rhs[lb]]
   while time.monotonic()-beg<cap:
    solver.conf_budget(5000);ok=solver.solve_limited(assumptions=assumptions)
    if ok is not None:break
   else:break
   if not ok:lb+=1;continue
   model=set(solver.get_model());dropids=[w for w in windows if touch[w]in model]if drops else[];edits=[]if drops else[a for a in range(na)if a+1 in model]
   removed=set(edits)|{a for a,v in enumerate(self.atoms)if v['window']in dropids};value=len(edits)+len(dropids)
   assert value<=lb
   out=self.oracle(removed,0 if kind=='close'else 4);iterations+=1;last=dict(cost=value,edits=edits,drops=dropids,removed=sorted(removed),maps=out['maps'])
   if out['cores']:
    for core in out['cores']:add(core,context=set(range(na))-removed)
   elif kind=='close':
    total.delete();return dict(status='EXACT',lower=lb,upper=value,**last,cuts=len(cuts),iterations=iterations,seconds=time.monotonic()-beg,proof_stats=proof_stats,cut_supports=[list(c)for c in sorted(cuts)])
   else:
    ext=tests(out['maps'],self.n,extension_cap)
    if ext['c']['status']=='FEASIBLE'and ext['b']['status']=='CAPPED':
     import cr1257_exact as exact
     ps=[power(ext['c']['H'],e)for e in ext['c']['exponents']];assert exact.extends(ps,exact.canonical(out['maps']),self.n)and exact.commuting(ps)
     ext['b']=dict(status='FEASIBLE',method='verified_common_H_witness_implies_commuting',permutations=ps)
    last['extensions']=ext;exts.append({k:{q:v for q,v in ext[k].items()if q not in ('permutations','H','exponents','trace')}for k in ('b','c')})
    if ext['b']['status']=='INFEASIBLE':
     if len(removed)==na:
      total.delete();return dict(status='INFEASIBLE_FIXED_BACKGROUND',infinite=True,lower=(nw if drops else na)+1,upper=None,cuts=len(cuts),iterations=iterations,seconds=time.monotonic()-beg,cut_supports=[list(c)for c in sorted(cuts)],extensions=ext,background_reason=dict(exact_global_b_infeasible=True))
     add([a for a in range(na)if a not in removed])
    else:
     total.delete();return dict(status='EXACT'if ext['b']['status']=='FEASIBLE'else'EXTENSION_CAPPED_LOWER_BOUND',lower=lb,upper=value if ext['b']['status']=='FEASIBLE'else known_upper,**last,cuts=len(cuts),iterations=iterations,seconds=time.monotonic()-beg,proof_stats=proof_stats,cut_supports=[list(c)for c in sorted(cuts)],extension_calls=exts)
   if verbose and iterations%50==0:print(kind,'drops',drops,'iterations',iterations,'lb',lb,'cuts',len(cuts),'seconds',round(time.monotonic()-beg,2),flush=True)
 total.delete();return dict(status='TIME_CAPPED_LOWER_BOUND',lower=lb,upper=known_upper,last_candidate=last,cuts=len(cuts),iterations=iterations,seconds=time.monotonic()-beg,proof_stats=proof_stats,cut_supports=[list(c)for c in sorted(cuts)],extension_calls=exts)
Instance.solve=solve_sat
