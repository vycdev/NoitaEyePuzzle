print('782_CLOSE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from base782 import *
def validate():
 import finalextras782 as E,validation782 as Q,supplement782 as S0,flat782 as F0
 E.count_guard();Q.run();S0.run();F0.run();E.counts779();Q.rebuild()
def report():
 import report782 as R0
 clock('delivery_before',delivery=True);cl=list(rows(D/'CLOCK.jsonl'))
 def at(name):return next(r['awake_seconds']for r in cl if r['stage']==name)
 ends={name:at(name)for name in ['stage0_extra_checkpoint','stage1_checkpoint','stage2_checkpoint','stage3_power_checkpoint','stage4_checkpoint','validation_checkpoint']}
 timing=dict(start_utc=START.isoformat(),stage0_seconds=ends['stage0_extra_checkpoint'],stage1_seconds=ends['stage1_checkpoint']-at('stage1_before'),stage2_seconds=ends['stage2_checkpoint']-at('stage2_before'),stage3_seconds=ends['stage3_power_checkpoint']-at('pilot_before'),stage4_seconds=ends['stage4_checkpoint']-at('main_before'),validation_seconds=ends['validation_checkpoint']-at('validation_planned_counts_before'),cell_cuts=[],unstarted=[],delivery_reserve_seconds=1500,hard_limit_seconds=14400)
 timing['stage4_nominal_overrun_seconds']=max(0,timing['stage4_seconds']-6900);timing['unused_stage0123_seconds']=sum(max(0,budget-timing[name+'_seconds'])for name,budget in [('stage0',900),('stage1',1500),('stage2',900),('stage3',900)]);save('STAGE_TIMING.json',timing);R0.write();R0.manifest()
