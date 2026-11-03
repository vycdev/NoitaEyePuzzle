#!/usr/bin/env python3
"""Compact read-only status of owned receipts; no Eye/gate packet loader."""
from a27_eye952_common import *
now=datetime.datetime.now(datetime.timezone.utc)
print(json.dumps(dict(utc=now.isoformat(),awake_minutes=(now-datetime.datetime.fromisoformat(read(R/'START.json')['utc'])).total_seconds()/60,completed_machine_minutes=total_used()/60),sort_keys=True))
for rule in ['L1','H2','T1','H3','B2']:
 b=G/f'gate_{rule}'
 if not(b/'MANIFEST.json').exists():continue
 x=dict(rule=rule,assembled_cases=len(list((b/'outputs').glob('*.json'))),sealed=(b/'ALL_OUTPUTS_SEALED.json').exists())
 if(b/'PROGRESS.json').exists():
  p=read(b/'PROGRESS.json');x.update(gate_stage=p['label'],gate_chunks=p.get('new_chunks_this_session',0))
 if(b/'RESULT.json').exists():
  assert x['sealed'];v=read(b/'RESULT.json');x.update(gate=v['label'],plant_correct=[r['correct']for r in v['grades']if r['kind']=='PLANT'],null_keys=[r['accepted_keys']for r in v['grades']if r['kind']!='PLANT'])
 if(R/f'RUNNER_VALIDATION_{rule}.json').exists():x['runner']=read(R/f'RUNNER_VALIDATION_{rule}.json')['label']
 if(R/f'FREEZE_PUSHED_{rule}.json').exists():x['freeze_commit']=read(R/f'FREEZE_PUSHED_{rule}.json')['commit']
 e=G/f'eye_{rule}'
 if(e/'RESULT.json').exists():x['eye']=read(e/'RESULT.json')
 print(json.dumps(x,sort_keys=True))
 if(e/'ALERT_CANDIDATE.json').exists():print(json.dumps(dict(rule=rule,alert=read(e/'ALERT_CANDIDATE.json')),sort_keys=True))
if(R/'CONTROLLER_ERROR.json').exists():print(json.dumps(dict(controller_error=read(R/'CONTROLLER_ERROR.json'))))
if(R/'DEFERRED.json').exists():print(json.dumps(dict(deferred=read(R/'DEFERRED.json'))))
