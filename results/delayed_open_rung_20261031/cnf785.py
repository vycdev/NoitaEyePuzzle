print('785_CNF_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,time,signal
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common785 import *
tag=int(sys.argv[1]);cap=float(sys.argv[2]);stem=sys.argv[3];spec=sys.argv[4] if len(sys.argv)>4 else ''
signal.signal(signal.SIGPROF,signal.SIG_DFL);signal.setitimer(signal.ITIMER_PROF,max(.001,cap-time.process_time()))
from cnf_model785 import *
pk=packet(tag);p=pk['params'];classes=[];active='imports';C=None;w=time.monotonic();oracle=read(spec) if spec else None
def guard(event,args):
 if event=='open' and isinstance(args[0],(str,bytes)) and any(s in str(args[0]) for s in ['finnish_language_fixture_private','evaluator','scratch/','model518.py']):raise PermissionError('785 input-only CNF guard')
sys.addaudithook(guard)
def snap(final=False):
 out=dict(tag=tag,backend='kissat404',cap_cpu=cap,cpu=time.process_time(),wall=time.monotonic()-w,classes=classes,active=active,stats=C.solver.accum_stats() if C else {},clauses=C.clauses if C else None,sat_variables=C.next if C else None)
 save(f'generated/solver/{stem}.{"output" if final else "progress"}.json',out);print('785_CNF_CPU',tag,out['cpu'],active,flush=True);return out
snap();E=Encoding(pk,fixed_key=oracle['key'] if oracle else None,two_actions=True);active='cnf';snap();C=compiler('kissat404')(E.model);C.sync();active='solve';snap()
try:
 status=C.solver.solve()
 if status:
  truth=set(x for x in C.solver.get_model() if x>0);v=lambda x:C.value(truth,x);seq=[v(x) for x in E.flat];key=E.witness(v);text=split(seq,p['lengths']);assert legal(key,p) and encode(key,text)==pk['ciphertext'] and positions(key,text)==pk['ciphertext'];pr=probability(p,text);assert pr>0
  if time.process_time()<cap:classes.append(dict(plaintext=canon(seq),raw_plaintext=seq,key=key,source=str(pr),physical_routines=2,class_id=objsha(canon(seq)),found_cpu=time.process_time(),found_conflicts=C.solver.accum_stats().get('conflicts')));active='ACCEPTED'
 else:active='EXHAUSTED'
 snap(True)
finally:C.solver.delete()
