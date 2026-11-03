"""Complete only the authorized H3 in-step path, with rolling stage admission."""
from h3a27963_common import *
PYTHON=sys.executable
STAGE_START=datetime.datetime.fromisoformat('2026-11-03T05:44:26.467628+00:00')
def call(name,*args):
 checkpoint(name+'_before');t=time.monotonic()
 with(G/(name+'_'+'_'.join(args).replace('/','_')+'.log')).open('w')as f:
  p=subprocess.run([PYTHON,'-B',str(ROOT/'scripts'/name),*args],stdout=f,stderr=subprocess.STDOUT)
 assert p.returncode==0,(name,args,p.returncode)
 return time.monotonic()-t
def admit(stage,forecast):
 elapsed=(datetime.datetime.now(datetime.timezone.utc)-STAGE_START).total_seconds();remaining=6600-elapsed
 p=dict(stage=stage,stage_elapsed_seconds=elapsed,remaining_stage_seconds=remaining,forecast_seconds=forecast,machine_remaining_seconds=14400-total_used(),decision='START'if forecast<remaining and forecast<14400-total_used()-1200 else'DEFERRED_TO_SLOT',utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 save(R/('ADMISSION_'+stage+'.json'),p)
 if p['decision']!='START':
  save(R/'DEFERRED_H3.json',dict(label='DEFERRED_TO_SLOT',measured_partial_machine_seconds=total_used(),admission=p,results_only=True,submitted=False,no_scheduler_request=True))
 return p['decision']=='START'
def push():
 subprocess.run(['git','add','--',*map(str,sorted((ROOT/'scripts').glob('h3a27963_*.py'))),str(R)],check=True)
 subprocess.run([PYTHON,'scripts/check_artifact_budget.py'],check=True)
 subprocess.run(['git','commit','-m','Freeze certified step963 H3 A27 Eye attempt'],check=True)
 for i in range(8):
  p=subprocess.run(['git','push','origin','main'],capture_output=True,text=True)
  if p.returncode==0:break
  save(R/f'PUSH_RETRY_{i}.json',dict(stdout=p.stdout,stderr=p.stderr));subprocess.run(['git','pull','--rebase','--autostash','origin','main'],check=True)
 else:raise RuntimeError('PUSH_BLOCKED')
 commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();r=dict(commit=commit,pushed=True,rule='H3',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),protocol_sha256=sha(R/'EYE_RUN963_H3.md'))
 save(R/'FREEZE_PUSHED.json',r);save(R/'FREEZE_PUSHED_H3.json',r);checkpoint('freeze_pushed',commit=commit)
def main():
 # The original gate call is already running. Never launch a second coordinator.
 while not any(json.loads(s)['stage']=='gate_H3_all'for s in(R/'MACHINE.jsonl').read_text().splitlines()):
  if not admit('wait_gate',3200):return
  time.sleep(30)
 result=read(G/'gate_H3/RESULT.json');save(R/'FIRST_COLLECTOR_H3.json',result)
 if not admit('second_collect_and_followon',1369+471+244+120):return
 collect=call('h3a27963_gate.py','--rule','H3','--mode','collect','--resume','--workers','1')
 if not read(G/'gate_H3/RESULT.json')['gate_pass']:
  save(R/'SUMMARY.json',dict(label='GATE_FAILS'));call('h3a27963_recount.py','H3');return
 if not admit('runner_and_eye',471+244+120):return
 call('h3a27963_runner.py','validate','H3')
 if read(R/'RUNNER_VALIDATION_H3.json')['label']!='RUNNER_VALIDATED':
  save(R/'SUMMARY.json',dict(label='FAILED_CONTROL',reason='RUNNER_BLOCKED'));return
 if not admit('freeze_and_eye',244+120):return
 call('h3a27963_freeze.py','H3');push()
 call('h3a27963_runner.py','frame')
 call('h3a27963_runner.py','eye','H3')
 call('h3a27963_recount.py','H3')
 save(R/'SUMMARY.json',dict(label=read(R/'EYE_RESULT_H3.json')['label'],gate=read(R/'GATE_COLLECTOR_H3.json')['label'],gate_correct=[x['correct']for x in read(R/'GATE_COLLECTOR_H3.json')['grades']if x['kind']=='PLANT'],machine_seconds=total_used(),second_collector_seconds=collect,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 checkpoint('stage1_complete')
if __name__=='__main__':
 try:main()
 except Exception as e:
  save(R/'CONTROLLER_ERROR.json',dict(error=repr(e),utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));raise
