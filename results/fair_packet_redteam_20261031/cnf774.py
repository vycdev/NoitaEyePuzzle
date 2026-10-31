print('774_CNF_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,time,signal,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common774 import *
# Hard cap is a child-owned CPU interval timer, including setup/import/translation.
# Default SIGPROF terminates an opaque native solve at the CPU budget; progress survives.
tag=int(sys.argv[1]);backend=sys.argv[2];cap=float(sys.argv[3]);stem=sys.argv[4];spec=sys.argv[5] if len(sys.argv)>5 else ''
signal.signal(signal.SIGPROF,signal.SIG_DFL);signal.setitimer(signal.ITIMER_PROF,max(.001,cap-time.process_time()))
sys.path.insert(0,str(D/'generated/backend'))
import runtime749;runtime749.ROOT=D
import core765;core765.D=D
from core765 import prepare
pk=packet(tag);p=pk['params'];classes=[];refinements=[];C=None;active='imports';w=time.monotonic();assign=json.loads(Path(spec).read_text()).get('assign',[]) if spec else []
def snap(final=False):
 out=dict(tag=tag,backend=backend,cap_cpu=cap,cpu=time.process_time(),wall=time.monotonic()-w,classes=classes,active=active,refinements=refinements,stats=C.solver.accum_stats() if C else {},clauses=C.clauses if C else None,sat_variables=C.next if C else None)
 save(f'generated/solver/{stem}.{"output" if final else "progress"}.json',out);print('774_CPU',out['cpu'],active,flush=True)
 return out
snap();c,sat,E,norm,labels,h=prepare(pk,backend,'M1');C=sat.CNF(E.model);active='cnf';snap();C.sync();active='solve';snap();names={v.name:i for i,v in enumerate(E.model.proto.variables)};pins=[C.lit(names[name],val) for name,val in assign]
class Values:
 def __init__(self,truth):self.truth=truth
 def value(self,v):return C.value(self.truth,v)
try:
 while time.process_time()<cap:
  # Match765's incremental-query snapshots for the optional backend before its
  # first case; Kissat exposes no conflict counter and makes one opaque query.
  if backend=='cadical195':snap()
  C.solver.conf_budget(1000);status=C.solver.solve_limited(assumptions=pins)
  if time.process_time()>=cap:break
  if status is False:active='EXHAUSTED';break
  if status is None:continue
  v=Values(set(x for x in C.solver.get_model() if x>0));flat=[v.value(x) for x in E.flat];assert flat==canon(flat);key=E.witness(v);text=split(flat,p['lengths']);observed=physical_gather(key,text)
  if observed!=norm['ciphertext']:
   refinements.append(E.refine(text,observed));C.sync();active='refined';snap();continue
  key=sat.unnormalize(key,labels,h);assert legal(key,p) and physical_gather(key,text)==pk['ciphertext'] and physical_positions(key,text)==pk['ciphertext'];prob=probability(p,text);assert prob>0
  if time.process_time()>=cap:break
  classes.append(dict(plaintext=flat,raw_plaintext=flat,key=key,source=str(prob),physical_routines=2,class_id=objsha(flat),found_cpu=time.process_time(),found_conflicts=C.solver.accum_stats().get('conflicts')));active='ACCEPTED';snap();break
 snap(True)
finally:C.solver.delete()
