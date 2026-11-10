"""Extract a small sufficient clause set for the reported edit lower bound."""
from cr1257_sat import *
from pysat.card import CardEnc
from pysat.solvers import Solver
def FastSolver(**kwargs):
 for name in ('cadical195','cadical153','glucose42','glucose3'):
  try:return Solver(name=name,**kwargs)
  except Exception:pass
 raise RuntimeError('No alternate SAT solver available')

def run(tag,drops):
 clock('lower_proof_before',tag=tag,drops=drops);beg=time.monotonic();ws,q=geometry();q=q[tag];inst=Instance(eye(),ws[:18 if tag=='S3'else 29],q['background']);out=read(G/f'eye_final_{tag}_comm_{drops}.json');pre=next(r for r in read(R/'EYE_PAIR_PREPASS.json')['rows']if r['tag']==tag)
 seed=max(read(G/f'eye_final_{tag}_close_{drops}.json')['lower'],pre['lower'])
 if not drops:seed=max(seed,read(G/f'eye_final_{tag}_comm_True.json')['lower'])
 cuts=out['cut_supports'];selected=[];first=0
 if not out.get('infinite')and out['lower']>seed:
  windows=[w['id']for w in inst.ws];wi={w:k+1 for k,w in enumerate(windows)};soft=list(wi.values())if drops else list(range(1,len(inst.atoms)+1));hard=[]
  for cc in [c['not_all']for c in q['copy_flag_clauses']]+pre['window_conflicts']:hard.append([wi[w]for w in cc]if drops else[a+1 for a,v in enumerate(inst.atoms)if v['window']in cc])
  enc=CardEnc.atmost(soft,bound=out['lower']-1,top_id=max(soft));low=CardEnc.atleast(soft,bound=seed,top_id=enc.nv);hard+=enc.clauses+low.clauses;top=low.nv
  guarded=[]
  for k,c in enumerate(cuts):guarded.append([-top-k-1]+(sorted({wi[inst.atoms[a]['window']]for a in c})if drops else[a+1 for a in c]))
  assumptions=list(range(top+1,top+len(cuts)+1))
  with FastSolver(bootstrap_with=hard+guarded)as solver:
   def decide(aa,seconds):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
     solver.conf_budget(5000);ok=solver.solve_limited(assumptions=aa)
     if ok is not None:return ok
    return None
   ok=decide(assumptions,60);assert ok is not True,'LOWER_BOUND_CLAUSES_SAT'
   current=solver.get_core()if ok is False else assumptions;first=len(current)
   # Every retained subset is accepted only after a definitive UNSAT result.
   chunk=max(1,len(current)//16);index=0
   while len(current)>1 and time.monotonic()-beg<90 and index<len(current):
    trial=current[:index]+current[index+chunk:];ok=decide(trial,min(.75,max(.01,90-(time.monotonic()-beg))))
    if ok is False:current=solver.get_core();index=0;chunk=max(1,len(current)//16)
    else:index+=chunk
   selected=[cuts[v-top-1]for v in current]
  # A separate unguarded solve checks the extracted certificate.
  clauses=hard+[(sorted({wi[inst.atoms[a]['window']]for a in c})if drops else[a+1 for a in c])for c in selected]
  with FastSolver(bootstrap_with=clauses)as check:
   end=time.monotonic()+30;ok=None
   while time.monotonic()<end:
    check.conf_budget(5000);ok=check.solve_limited()
    if ok is not None:break
   assert ok is not True,'EXTRACTED_PROOF_NOT_UNSAT'
   fresh_recheck='UNSAT'if ok is False else'CAPPED'
 else:fresh_recheck='INFINITE'if out.get('infinite')else'SEED_ONLY'
 proof=dict(tag=tag,drops_allowed=drops,lower=out['lower'],seed=seed,infinite=out.get('infinite',False),all_exploratory_cuts=len(cuts),fresh_recheck=fresh_recheck,first_core=first,essential_cuts=len(selected),cut_supports=selected,seconds=time.monotonic()-beg,scope='These supported clauses, the independently replayed whole-window pair cuts, and the stated previously certified lower seed suffice for the reported lower bound. Other exploratory cuts are not needed for this claim.')
 p=G/f'lower_proof_{tag}_{drops}.json';write(p,proof);dump(f'LOWER_PROOF_{tag}_{drops}',dict({k:v for k,v in proof.items()if k!='cut_supports'},bulk=pin(p,False)));clock('lower_proof_complete',tag=tag,drops=drops,essential=len(selected),all_cuts=len(cuts))
if __name__=='__main__':run(sys.argv[1],sys.argv[2]=='True')
