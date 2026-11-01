print('795_WORKER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,time,signal,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
tag=int(sys.argv[1]);cap=float(sys.argv[2]);stem=sys.argv[3];mode=sys.argv[4]
assert mode in ['unknown','two_actions','full_key','impossible']
signal.signal(signal.SIGPROF,signal.SIG_DFL);signal.setitimer(signal.ITIMER_PROF,max(.001,cap-time.process_time()))
from common795 import *
# Install before any scientific library import. Allow only task scientific files,
# exact input, output and explicitly requested component-only oracle.
allowed_input=str(G/'solver'/f'packet{tag}.input.json');allowed_oracle=str(G/'oracle'/f'{tag}.json')
denials=[]
def guard(event,args):
 if event=='open' and isinstance(args[0],(str,bytes)):
  path=str(args[0]);norm=str(Path(path).absolute())
  if any(s in path for s in ['finnish_language_fixture_private','evaluator','scratch/','source_model795.py','model518.py','generate795.py','study795.py','evaluate795.py','setup795.py','controller795.py']):raise PermissionError('795 search input boundary')
  if '/oracle/' in path and (mode!='two_actions' and mode!='full_key' or norm!=allowed_oracle):raise PermissionError('795 oracle boundary')
  if path.endswith('.input.json') and norm!=allowed_input:raise PermissionError('795 other packet')
sys.addaudithook(guard)
boundaries={}
for name,path in [('answers',str(G/'evaluator'/'probe.json'))]+([('oracle',str(G/'oracle'/f'{tag}.json'))] if mode=='unknown' else []):
 try:open(path);raise RuntimeError('search boundary did not reject '+name)
 except PermissionError:boundaries[name]=True
from cnf_model795 import *
pk=packet(tag);p=pk['params'];classes=[];active='imports';C=None;stages=[]
def snap(final=False):
 out=dict(tag=tag,mode=mode,cap_cpu=cap,cpu=time.process_time(),classes=classes,active=active,stages=stages,boundaries=boundaries,stats=C.solver.accum_stats() if C else {},clauses=C.clauses if C else None,sat_variables=C.next if C else None)
 save(f'generated/solver/{stem}.{"output" if final else "progress"}.json',out);print('795_PROGRESS',tag,active,round(out['cpu'],4),flush=True)
def stage(name):
 global active
 active=name;stages.append(dict(stage=name,cpu=time.process_time()));snap()
snap();oracle=read(f'generated/oracle/{tag}.json') if mode in ['two_actions','full_key'] else None
E=Encoding(pk,fixed_key=oracle['key'] if oracle else None,two_actions=mode=='two_actions')
stage('construction_done');C=compiler('kissat404')(E.model);C.sync();stage('cnf_done');status=C.solver.solve();stage('search_done')
try:
 if status:
  truth=set(x for x in C.solver.get_model() if x>0);v=lambda x:C.value(truth,x);seq=[v(x) for x in E.flat];key=E.witness(v);text=split(seq,p['lengths'])
  assert legal(key,p) and encode(key,text)==pk['ciphertext'] and positions(key,text)==pk['ciphertext'];pr=probability(p,text);assert pr>0
  event=time.process_time()
  if event<=cap:classes.append(dict(raw_plaintext=seq,plaintext=canon(seq),key=key,source=str(pr),found_cpu=event,class_id=objsha(canon(seq))));active='ACCEPTED'
 else:active='EXHAUSTED'
 snap(True)
finally:C.solver.delete()
