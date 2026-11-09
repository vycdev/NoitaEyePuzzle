"""Autonomous, bounded entrance-law rounds after mandatory red-team agreement."""
from sh1223_common import *
def main():
 clock('stage4_start');assert read(R/'CROSSCHECK1223.json')['status']=='PASS';assert read(R/'STAGE2_1223.json')['status']=='PASS'
 from sh1223_transport_campaign import freeze,run_round
 from sh1223_controls import prepare,pilots
 from sh1223_gate import freeze_gate,gate,freeze_eye,eye
 dump('TAIL_QUEUE1223',dict(utc=utc(),initial_exact_legality_queue=[],reason='All12prescribedvariantsdroppedbeforeadmission; no admittedinitialvariantwithoutanEyecall.',new_rounds='Public body rotations and deterministic83-slot continuing-image matching; rounds1..82, zero added unknown bits per variant, each separately frozen. New rounds use the full controls/pilot/gate/Eye chain; no ungatedRcall bypass.',stop='Deadline minus25min; full frozen caps never shortened.'))
 rounds=[dict(round=r['round'],admitted=r['admitted'],retained=r['retained'])for r in [read(p)for p in sorted(R.glob('ROUND1223_*.json'))]]
 previous=[int(p.stem.rsplit('_',1)[1])for p in R.glob('ROUND_FREEZE1223_*.json')]
 for number in range(max(previous,default=0)+1,83):
  remaining=(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()
  if remaining<1590:break
  freeze(number);result=run_round(number);rounds.append(dict(round=number,admitted=result['admitted'],retained=result['retained']));dump('TAIL_PROGRESS1223',dict(utc=utc(),rounds=rounds))
  if not result['retained']:continue
  if (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<2100:
   dump('ROUND_TIME_LIMIT1223_'+str(number),dict(utc=utc(),status='UNRUN_TIME_LIMIT',reason='Controls plus a full1800spilot and25mincloseout cannot fit; no pilot or Eye cap shortened.'));continue
  prepare(number)
  if (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<3308:
   dump('PILOT_TIME_LIMIT1223_'+str(number),dict(utc=utc(),status='UNRUN_TIME_LIMIT',reason='Full1800spilot+25mincloseout cannot fit after controls; frozen cap unchanged.'));continue
  pp=pilots(number)
  powered=sorted([r for r in pp['rows']if r['POWERED']],key=lambda r:(min(3600,8*max(x['seconds']for x in r['plants'])),r['name']))
  for row in powered:
   name=row['name']
   if not freeze_gate(number,name):continue
   result=gate(name)
   if result['status']=='PASS':freeze_eye(name);eye(name)
 dump('TAIL1223',dict(utc=utc(),rounds=rounds,elapsed=clock('stage4_complete'),reason='Reached complete-round/full-call launch floor before the25mincloseout reserve.'))
 checkpoint('stage4 bounded entrance-law tail complete')
if __name__=='__main__':main()
