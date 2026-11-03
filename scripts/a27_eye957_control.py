#!/usr/bin/env python3
"""Sequential rolling controller; no scientific code/settings are edited."""
from a27_eye957_common import *
from a27_eye957_plan import plan,ORDER
PYTHON=sys.executable

def call(script,*args,log=None):
 checkpoint(script+'_'+('_'.join(args))+'_launch')
 cmd=[PYTHON,'-B',str(ROOT/'scripts'/script),*args]
 if log:
  with(G/log).open('w')as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
 else:r=subprocess.run(cmd)
 if r.returncode:raise RuntimeError((script,args,r.returncode))

def push_freeze(rule):
 subprocess.run(['git','add','--',*map(str,sorted((ROOT/'scripts').glob('a27_eye957_*.py'))),str(R)],check=True)
 subprocess.run([PYTHON,'scripts/check_artifact_budget.py'],check=True)
 subprocess.run(['git','commit','-m',f'Freeze certified {rule} A27 Eye attempt for step957'],check=True)
 for i in range(5):
  r=subprocess.run(['git','push','origin','main'],capture_output=True,text=True)
  if r.returncode==0:break
  save(R/f'PUSH_RETRY_{rule}_{i}.json',dict(stdout=r.stdout,stderr=r.stderr))
  subprocess.run(['git','pull','--rebase','origin','main'],check=True)
 else:raise RuntimeError('FREEZE_PUSH_BLOCKED')
 commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
 receipt=dict(commit=commit,rule=rule,pushed=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),protocol_sha256=sha(R/f'EYE_RUN957_{rule}.md'))
 save(R/f'FREEZE_PUSHED_{rule}.json',receipt);save(R/'FREEZE_PUSHED.json',receipt);checkpoint('freeze_'+rule+'_pushed',commit=commit)

def finish_rule(rule):
 call('a27_eye957_gate.py','--rule',rule,'--mode','collect','--resume','--workers','1',log=f'{rule}_collect.log')
 result=read(G/f'gate_{rule}/RESULT.json')
 if result['gate_pass']:
  call('a27_eye957_runner.py','validate',rule,log=f'{rule}_validate.log')
  validation=read(R/f'RUNNER_VALIDATION_{rule}.json')
  if validation['label']=='RUNNER_VALIDATED':
   call('a27_eye957_freeze.py',rule,log=f'{rule}_freeze.log');push_freeze(rule)
   if not(G/'EYE_INPUT.json').exists():call('a27_eye957_runner.py','frame',log=f'{rule}_frame.log')
   call('a27_eye957_runner.py','eye',rule,log=f'{rule}_eye.log')
 call('a27_eye957_recount.py',rule,log=f'{rule}_recount.log')
 records=[json.loads(s)for s in(R/'MACHINE.jsonl').read_text().splitlines()]
 allrow=next(x for x in records if x['stage']==f'gate_{rule}_all');collect=next(x for x in records if x['stage']==f'gate_{rule}_collect')
 relevant=[x for x in records if rule in x['stage']]
 runner=sum(x['seconds']for x in relevant if x['stage']==f'stage2_validate_{rule}')
 eye=sum(x['seconds']for x in relevant if x['stage']==f'stage4_eye_{rule}')
 other=sum(x['seconds']for x in relevant if x['stage']in[f'freeze_{rule}',f'recount_{rule}'])
 cost=dict(rule=rule,workers=read(R/f'PLAN_{rule}.json')['workers'],gate_all_elapsed=allrow['elapsed_seconds'],gate_collect_elapsed=collect['elapsed_seconds'],gate_native_extra=allrow['native_extra_seconds'],runner_elapsed=runner,eye_elapsed=eye,other_elapsed=other,machine_seconds=sum(x['seconds']for x in relevant),gate_label=result['label'])
 save(R/f'COST_{rule}.json',cost);checkpoint('rule_'+rule+'_complete',rule=rule,cost=cost)

def main(start,after_all=False):
 for rule in ORDER[ORDER.index(start):]:
  try:
   if not(after_all and rule==start):
    p=plan(rule)
    if p['decision']!='START':
     save(R/'DEFERRED.json',dict(rules=ORDER[ORDER.index(rule):]+['B2'],reason='rolling measured forecast exceeds remaining budget minus1200s closeout reserve',plan=p));break
    call('a27_eye957_gate.py','--rule',rule,'--mode','all','--resume','--workers',str(p['workers']),log=f'{rule}_all.log')
   finish_rule(rule)
  except Exception as e:
   save(R/'CONTROLLER_ERROR.json',dict(rule=rule,error=repr(e),utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));raise
 checkpoint('rolling_loop_complete')
if __name__=='__main__':
 if len(sys.argv)>2 and sys.argv[2]=='wait-all':
  # Sleep between own completion-receipt checks; no numerical polling work.
  while not any(json.loads(s)['stage']==f'gate_{sys.argv[1]}_all'for s in(R/'MACHINE.jsonl').read_text().splitlines()):time.sleep(30)
  main(sys.argv[1],True)
 else:main(sys.argv[1],len(sys.argv)>2 and sys.argv[2]=='after-all')
