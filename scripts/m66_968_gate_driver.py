"""Cheapest-first aggregate owner-gate controller; no Eye access."""
from m66_968_common import *
import m66_968_campaign as C

def order():return[r['machine']for r in sorted(read(R/'PILOT.json')['rows'],key=lambda r:r['forecast_seconds'])if r['label']=='PILOT_RECOVERS']
def freeze():
 clock('stage3_before');C.readiness();C.auxiliary();assert not(R/'STAGE3_START.json').exists();write(R/'STAGE3_START.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),budget_seconds=3600,machines=order()))
 for m in order():C.freeze_gate(m)
 write(R/'GATE_STATUS.json',dict(label='FROZEN',rows=[dict(machine=m,label='FROZEN')for m in order()],before_generation=True));clock('stage3_freeze_checkpoint',machines=order())
def run():
 C.readiness();rows=[]
 for m in order():
  elapsed=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(read(R/'STAGE3_START.json')['utc'])).total_seconds()
  if elapsed>=3590:rows.append(dict(machine=m,label='DEFERRED',reason='3600second aggregate gate-stage budget'));continue
  try:stage('gate_'+m,lambda:C.gate(m))
  except AssertionError as e:
   if 'Stage3time limit'not in str(e):raise
   rows.append(dict(machine=m,label='DEFERRED',reason=str(e)));continue
  rows.append(read(R/f'GATE_{m}_RESULT.json'));write(R/'GATE_STATUS.json',dict(label='GATES_GRADED',rows=rows))
 write(R/'GATE_STATUS.json',dict(label='GATES_GRADED',rows=rows));clock('stage3_checkpoint',passed=sum(r['label']=='GATE_PASSES'for r in rows),deferred=sum(r['label']=='DEFERRED'for r in rows))
if __name__=='__main__':stage('stage3_'+sys.argv[1],globals()[sys.argv[1]])
