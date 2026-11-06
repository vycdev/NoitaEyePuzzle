"""Record conditional stages without pretending a skipped gate was attempted."""
from lt1105_common import *
def main():
 clock('stage4_before');e=read(R/'EYE_LEGALITY1105.json');p=read(R/'PRICE1105.json');reason='PRICE_OVER' if p['status']=='PRICE_OVER' else 'EYE_TICK_DEAD' if e['verdict']=='EYE_TICK_DEAD' else 'UNRESOLVED_LEGALITY'
 assert p['status']=='PRICE_OVER' or e['verdict']=='EYE_TICK_DEAD','In-budget OPEN would require executing the fresh gate, not this skip wrapper'
 write(R/'OWNER_GATE1105.json',dict(status='NOT_RUN_'+reason,attempted_cases=0,recoveries=0,passed=False,gate_credit=0,reason=reason,subset_policy='Eye unary legality is an exact structural filter, not a naming/language fit. This alone grants no recovery credit.',future_gate_entry='scripts/lt1105_longjob.py --run-frozen-draft; unsubmitted'))
 clock('stage4_complete',status='NOT_RUN_'+reason);checkpoint('stage4 record conditional fresh gate not run without gate credit')
 clock('stage5_before');write(R/'EYE_SWEEP1105.json',dict(status='NOT_RUN',parent_recovery_sweeps=0,parent_selectors=0,top5=[],reason='No fresh owner gate passed; PRICE_OVER is replaced by an unsubmitted concrete long-job draft where any legal subset remains.',readable_text=False));clock('stage5_complete',sweeps=0);checkpoint('stage5 record no authorized Eye recovery sweep and retain draft path')
if __name__=='__main__':main()
