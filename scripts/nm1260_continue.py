"""Honor the owner's first0/2 stop after a nonzero, nonpassing k8 pilot.

No worker, seed, budget, converter or success threshold changes. The original
driver had an overly restrictive scheduling branch for a1/2 result.
"""
from nm1260_campaign import *

def main():
 clock('continue_declared_k26');ensure_freeze();prior=read(R/'CAMPAIGN1260.json');g8=read(R/'GRADE_pilot8.json');assert len(prior['done'])==1 and g8['certified']==1 and not g8['pilot_pass'];assert not (R/'INPUTS_pilot26.json').exists()
 dump('SCHEDULE_CORRECTION1260',dict(utc=utc(),before_k26_plants=True,owner_instruction='Pilot at k=8 then k=26. Stop at the first0/2.',reason='Frozen driver incorrectly stopped on any nonpassing pilot, including1/2. Continue the already declared k26 stage; preserve worker/settings/success rule and every prior result.',base_freeze=pin(R/'FREEZE1260.json'),driver=pin(Path(__file__)),seeds_unchanged=True,budget_unchanged=True,solver_unchanged=True,success_rule_unchanged=True))
 checkpoint('Honor owner first0of2 stop and retain declared k26 schedule')
 cases=make_cases('pilot26',26,1260000005001);rows=run_cases('pilot26',cases);g=grade('pilot26',cases,rows);done=prior['done']+[dict(stage='pilot26',k=26,certified=g['certified'],pass_rule=g['pilot_pass'])];checkpoint('Stage2 declared k26 pilot sealed and graded')
 if not g['pilot_pass']:
  dump('CAMPAIGN1260',dict(utc=utc(),done=done,highest_passing_k=None,cohort='NOT_ELIGIBLE',L100='NOT_ELIGIBLE',stop='FIRST0OF2' if g['certified']==0 else 'STAGE2_COMPLETE_NOT_PASSING',k16='NOT_ELIGIBLE: freshk8didnotpass2of2'));return
 cases=make_cases('cohort26',26,1260000007000,count=4,controls=False,nulls=True);rows=run_cases('cohort26',cases);cg=grade('cohort26',cases,rows);done.append(dict(stage='cohort26',k=26,certified=cg['certified'],pass_rule=cg['cohort_pass']));checkpoint('Stage3 k26 cohort sealed and graded');partial='NOT_ELIGIBLE'
 if cg['cohort_pass']:
  if (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>1500:
   clock('stage4_L100');ensure_freeze();tag='L100_plant0_EN';p,ans=plant('EN',1260000008000,26,600,'L100','pilot');write(G/'inputs'/(tag+'.json'),p);write(G/'answers'/(tag+'.json'),ans);cases=[dict(tag=tag,type='plant',language='EN',k=26,seed=1260000008000,role='pilot',rung='L100',input=pin(G/'inputs'/(tag+'.json')),answer=pin(G/'answers'/(tag+'.json')))];dump('INPUTS_L100',dict(utc=utc(),cases=cases,before_calls=True));rows=run_cases('L100',cases);pg=grade('L100',cases,rows);done.append(dict(stage='L100',k=26,certified=pg['certified'],pass_rule=False));partial=dict(certified=pg['certified'],plants=1,known_letters=sum(v is not None for rr in p['crib'] for v in rr),correct_characters=[x.get('exact_characters') for x in pg['rows']]);checkpoint('Stage4 conditional L100 pilot sealed and graded')
  else:partial='TIME_LIMIT: cannot fit600s call plus900s closeout reserve'
 dump('CAMPAIGN1260',dict(utc=utc(),done=done,highest_passing_k=26,cohort=dict(certified=cg['certified'],null_legal=cg['null_legal'],passed=cg['cohort_pass']),L100=partial,stop='COHORT_COMPLETE'))

if __name__=='__main__':main()
