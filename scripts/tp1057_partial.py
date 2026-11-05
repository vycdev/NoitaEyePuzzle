"""Time-stop receipt without revealing plant answers before a full24stream seal."""
from tp1057_common import *
def main():
 clock('stage2_time_stop_receipt_before');s=read(R/'PILOT_OUTPUT_SEAL1057.json');assert not s['complete'];arms={};null_emissions=0
 for a in ['P1_48','TIED_48','TIED_0']:
  pos=[v for v in s['streams']if v['arm']==a and v['kind']=='plant'];neg=[v for v in s['streams']if v['arm']==a and v['kind']=='null'];emissions=sum(st['emissions']for v in neg for st in v['stages']);null_emissions+=emissions
  upper=4-len(pos)+sum(any(st['emissions'] for st in v['stages']) for v in pos)
  arms[a]=dict(owner_success_upper_bound=upper,threshold_impossible=emissions>0 or upper<3,owner_passes=None,exact=None,plant_trials_executed=len(pos),plant_trials_planned=4,plant_trials_graded=0,null_trials=len(neg),null_emissions=emissions,passes=False,anatomy='Notgraded: full24stream seal required before plantanswer access. Saved root/name traces preserved for completion under new direction.')
 write(R/'PILOT1057.json',dict(status='INCOMPLETE_STAGE2_TIME_LIMIT',complete=False,arms=arms,gate_admitted=False,owner_gate_credit=0,plant_answers_not_opened_for_grading=True,full24stream_seal_required=True,ties_no_gain_upper_bound=all(arms[a]['threshold_impossible'] for a in ['TIED_48','TIED_0']),completed_portfolios=len(s['streams']),planned_portfolios=24,reason=read(R/'PILOT_TIME_STOP1057.json'),no_zero_of_four_claim=True,null_emissions=null_emissions))
 write(R/'ANATOMY1057.json',dict(status='DEFERRED_UNTIL_FULL24STREAM_SEAL',rows=[dict(case=i,arm=a,executed=any(v['case']==f'pilot_plant{i}' and v['arm']==a for v in s['streams']),root_found=None,names_bound_right=None,names_unbound=None)for i in range(4)for a in ['P1_48','TIED_48','TIED_0']],reason='Openingplantedanswers nowwouldviolate sealedpilot requirement; existing root/name traces are preserved without answer-derived grading.'))
 clock('stage2_checkpoint',status='INCOMPLETE_STAGE2_TIME_LIMIT',completed_portfolios=len(s['streams']),planned_portfolios=24,null_emissions=null_emissions)
if __name__=='__main__':main()
