"""Production finite-model runner. Receives assignments only as an argument."""
import sys,time,inspect,textwrap,os
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D));os.environ["XDG_CACHE_HOME"]=str(D/"generated/cache")
from runtime749 import *
from adapter749 import install,module
from methods753 import configure,hoist
BACKENDS=['cadical195','kissat404','maplechrono','lingeling','cpsat']
def fast_add(sat):
 src=textwrap.dedent(inspect.getsource(sat.CNF.add));old='if any(-x in row for x in row):return';new='seen=set(row)\n    if any(-x in seen for x in row):return';assert old in src
 ns={};exec(src.replace(old,new),sat.__dict__,ns);sat.CNF.add=ns['add'];sat._sync_source=textwrap.dedent(inspect.getsource(sat.CNF.sync)).replace('e=q.table;width=len(e.exprs);rows=[list(e.values)[i:i+width] for i in range(0,len(e.values),width)]','e=q.table;width=len(e.exprs);ev=list(e.values);rows=[ev[i:i+width] for i in range(0,len(ev),width)]');hoist(sat)
def prepare(packet,backend,encoding='M1',sink=None):
 c=install();sat=module('sat765_'+str(time.monotonic_ns()),D/'generated/code/sat555.py');import direct749;direct749.install(sat);fast_add(sat)
 if backend=='glucose41':sat.Solver=lambda name='g4':__import__('methods753').Tap(__import__('pysat.solvers',fromlist=['Solver']).Solver(name='g4'))
 else:configure(sat,'M1_'+backend)
 if sink is not None:sat.Solver=lambda name='g4':sink
 if encoding=='M6':
  from mux765 import mux_class
  sat.CNF=mux_class(sat)
 norm,labels,h=sat.normalized(packet);E=sat.Encoding(norm);n=packet['params']['n'];a=packet['params']['a']
 for b,row in enumerate(norm['ciphertext']):
  for t in range(min(2*n+1,len(row))):E.add_emission(b,t)
 M=E.model;M.add(E.R[0]==norm['ciphertext'][0][0]);high=next(v for v in M.proto.variables if v.name==f'max{len(E.flat)-1}')
 for j in range(1,a-1):
  unused=M.new_bool_var(f'unused{j}');M.add(high<j).only_enforce_if(unused);M.add(high>=j).only_enforce_if(unused.Not());M.add(E.R[j]<E.R[j+1]).only_enforce_if(unused)
 return c,sat,E,norm,labels,h

def run(tag,stem,cap,mode,backend,encoding='M1',assign=()):
 w=time.monotonic();cpu=time.process_time();before=calibration();packet=read(f'generated/solver/packet{tag}.input.json');classes=[];complete=False;refinements=[];C=None;active='model';first_hash=None
 def snap(final=False):
  out=dict(tag=tag,backend=backend,encoding=encoding,mode=mode,cap=cap,classes=classes,complete=complete,seconds=time.monotonic()-w,cpu=time.process_time()-cpu,active=active,refinements=refinements,stats=C.solver.accum_stats() if C else {},sat_variables=C.next if C else None,clauses=C.clauses if C else None,initial_cnf_sha256=first_hash,calibration_before=before)
  if final:out['calibration_after']=calibration()
  save(f'generated/solver/{stem}.{"output" if final else "progress"}.json',out);print('765_CPU',out['cpu'],active,flush=True);return out
 snap();c,sat,E,norm,labels,h=prepare(packet,backend,encoding);C=sat.CNF(E.model);active='cnf';snap();C.sync();first_hash=C.solver.digest.hexdigest();active='solving';snap()
 pins=[];names={v.name:i for i,v in enumerate(E.model.proto.variables)}
 for name,val in assign:pins.append(C.lit(names[name],val))
 if mode=='build':active='BUILD_ONLY';snap(True);C.solver.delete();return
 class Values:
  def __init__(self,truth):self.truth=truth
  def value(self,v):return C.value(self.truth,v)
 from source_probability import probability
 try:
  while time.monotonic()-w<cap-.8:
   active='solving';snap();C.solver.conf_budget(1000);status=C.solver.solve_limited(assumptions=pins)
   if time.monotonic()-w>=cap-.8:active='CAP';break
   if status is False:complete=True;active='EXHAUSTED';break
   if status is None:continue
   active='replay';snap();v=Values(set(x for x in C.solver.get_model() if x>0));flat=tuple(v.value(x) for x in E.flat);assert flat==canon(flat);key=E.witness(v);text=c.history().split(flat,packet['params']['lengths']);observed=physical(key,text)
   if observed!=norm['ciphertext']:
    refinements.append(E.refine(text,observed));C.sync();continue
   key=sat.unnormalize(key,labels,h);assert legal_key(key,packet['params']) and physical(key,text)==packet['ciphertext'];assert c.history().old.encode(key,text)==packet['ciphertext'];assert c.history().old.decode(key,packet['ciphertext'])==text
   likelihood=probability(packet['params'],text);assert likelihood>0;now=time.monotonic()-w
   if now>=cap-.8:active='CAP';break
   classes.append(dict(plaintext=flat,key=key,source=str(likelihood),found_seconds=now,found_cpu=time.process_time()-cpu,replay_done=now,physical_routines=2,found_conflicts=C.solver.accum_stats().get('conflicts')));active='ACCEPTED';snap()
   if mode=='first':break
   E.block_class(flat);C.sync()
  snap(True)
 finally:C.solver.delete()
