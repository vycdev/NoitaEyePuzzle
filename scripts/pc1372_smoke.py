"""Real tiny-budget restart/kill/resume smoke on an old development plant."""
import os,sys
sys.dont_write_bytecode=True
from gr1372_prepare import *
import signal
PY='/Users/vycdev/eyeloop/venv/bin/python'
clock('stage2_smoke_before')
S=G/'smoke/repo';S.mkdir(parents=True,exist_ok=True)
assert not (S/'results/portfolio_cont_1372/generated/CHECKPOINT.json').exists(),'FRESH_SMOKE_DIRECTORY_REQUIRED'
h=read(ROOT/'results/portfolio_1360_20261117/LONGJOB_HANDOFF.json');f=read(ROOT/h['freeze']['path'])
files=[p['path'] for p in h['solver_pins']]+[h[k]['path'] for k in ('freeze','rule_source','portfolio_source')]+[f[k]['path'] for k in ('driver_source','dev_separation')]
files+=['scripts/tq1283_replay.py','scripts/pc1372_job.py','results/portfolio_1360_20261117/LONGJOB_HANDOFF.json','results/portfolio_cont_1372/FREEZE.json']
files += [c['input']['path'] for c in h['cases']]+['generated/pf1360/inputs/'+Path(c['input']['path']).name for c in h['cases']]
for path in dict.fromkeys(files):
 dest=S/path;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/path,dest)
original=L1/'generated/rg1346/inputs/en0_r716.json'
# This is an already-used development packet in the frozen 75-state panel.
dev=read(ROOT/'results/portfolio_1360_20261117/DEV_SEPARATION.json')
rec=next(x['input_pin'] for x in dev['rows'] if x['packet']=='generated/rg1346/inputs/en0_r716.json')
check(original,rec)
dest=S/'generated/gr1372/dev_en.json';dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(original,dest)
write(S/'generated/gr1372/SMOKE_SPEC.json',dict(development_only=True,tag='dev_en',input='generated/gr1372/dev_en.json',input_pin=dict(path='generated/gr1372/dev_en.json',bytes=rec['bytes'],sha256=rec['sha256']),cap=45))
env=os.environ.copy();env['LONGJOB_WORKERS']='1'
cmd=[PY,'-B','scripts/pc1372_job.py','--resume','--smoke']
b=S/'results/portfolio_cont_1372/generated'
children=[]
def launch(name):
 fd=(G/('smoke_'+name+'.log')).open('w');p=subprocess.Popen(cmd,cwd=S,stdout=fd,stderr=subprocess.STDOUT,env=env);children.append((p,fd));return p
try:
 p=launch('first');deadline=time.monotonic()+110
 while time.monotonic()<deadline:
  if p.poll() is not None:raise RuntimeError(('EARLY_EXIT',p.returncode,(G/'smoke_first.log').read_text()))
  cp=b/'CHECKPOINT.json'
  if cp.exists():
   state=read(cp)
   if len(state['completed'])==1 and len(state['reservations'])==2:
    first=state['completed'][0];firsthash=pin(S/first['output']['path']);break
  time.sleep(1)
 else:raise RuntimeError('NO_FIRST_FINISH')
 # Hard-kill only our own coordinator; its own guardian reaps its worker group.
 p.kill();p.wait();children[0][1].close()
 summary=S/state['reservations'][1]['summary'];deadline=time.monotonic()+15
 while not summary.exists() and time.monotonic()<deadline:time.sleep(.5)
 assert summary.exists() and read(summary)['worker_reaped']
 time.sleep(1)
 q=launch('resume');q.wait(timeout=25);assert q.returncode==0,(G/'smoke_resume.log').read_text()
 result=read(b/'RESULT.json');assert len(result['reservations'])==2 and len(result['completed'])==2
 assert pin(S/first['output']['path'])==firsthash
 assert len({r['seed'] for r in result['reservations']})==2
 before=pin(b/'RESULT.json');third=launch('again');third.wait(timeout=20);assert third.returncode==0
 after=read(b/'RESULT.json');assert after['reservations']==result['reservations'] and after['completed']==result['completed']
 guards=[]
 for label,argv,extra in [('disk',[PY,'-B','scripts/pc1372_job.py','--guard-check','1',str(6*1024**3-1)],{}),('workers',[PY,'-B','scripts/pc1372_job.py','--resume','--smoke'],{'LONGJOB_WORKERS':'3'})]:
  g=subprocess.run(argv,cwd=S,env=dict(env,**extra),capture_output=True,text=True);assert g.returncode!=0
  text=g.stdout+g.stderr;assert ('DISK_BELOW_6_GIB' if label=='disk' else 'WORKERS_MUST_BE_1_OR_2') in text
  guards.append(dict(check=label,returncode=g.returncode,reason=text.splitlines()[-1]))
 write(P/'SMOKE.json',dict(status='PASS',utc=utc(),development_source=pin(original),development_only=True,smoke_cap=45,workers=1,coordinator_returncodes=[p.returncode,q.returncode,third.returncode],first_output=firsthash,first_output_unchanged=True,reservations=len(result['reservations']),completed=result['completed'],no_finished_restart_repeated=True,interrupted_seed_spent_without_replay=True,guardian=read(summary),guards=guards,progress=pin(b/'PROGRESS.json'),checkpoint=pin(b/'CHECKPOINT.json'),result=pin(b/'RESULT.json'),clock=clock('stage2_smoke_complete')))
 print('SMOKE PASS: completed seed unchanged, interrupted seed spent, third invocation no new seeds, disk/workers guards pass')
finally:
 for p,fd in children:
  if p.poll() is None:p.terminate();p.wait(timeout=15)
  fd.close()
