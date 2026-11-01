print('785_RIG_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,time,signal
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common785 import *
tag=int(sys.argv[1]);stem='rig_'+str(tag);cap=240
signal.signal(signal.SIGPROF,signal.SIG_DFL);signal.setitimer(signal.ITIMER_PROF,max(.001,cap-time.process_time()))
sys.path.insert(0,str(FAIR/'generated/backend'));import runtime749;runtime749.ROOT=FAIR;import core765;core765.D=FAIR
from core765 import prepare
pk=json.loads((FAIR/f'generated/solver/packet{tag}.input.json').read_text());p=pk['params'];C=None;classes=[];active='imports'
def snap(final=False):save(f'generated/solver/{stem}.{"output" if final else "progress"}.json',dict(tag=tag,cpu=time.process_time(),classes=classes,active=active))
snap();c,sat,E,norm,labels,h=prepare(pk,'kissat404','M1');C=sat.CNF(E.model);active='cnf';snap();C.sync();active='solve';snap()
class Values:
 def __init__(self,truth):self.truth=truth
 def value(self,v):return C.value(self.truth,v)
try:
 while time.process_time()<cap:
  status=C.solver.solve_limited()
  if not status:active='EXHAUSTED';break
  v=Values(set(x for x in C.solver.get_model() if x>0));seq=[v.value(x) for x in E.flat];key=E.witness(v);text=split(seq,p['lengths'])
  if c.history().old.encode(key,text)!=norm['ciphertext']:E.refine(text,c.history().old.encode(key,text));C.sync();continue
  key=sat.unnormalize(key,labels,h);assert c.history().old.encode(key,text)==pk['ciphertext'] and probability(p,text)>0
  classes=[dict(found_cpu=time.process_time(),class_id=objsha(seq))];active='ACCEPTED';break
 snap(True)
finally:C.solver.delete()
