from analysis685 import *
from power685 import power
def main():
    clock('stage3_power_and_stop_before');sel=load(D/'SELECTION.json');assert sel['status']=='ALL_KILLED' and all(v=='MAP_KILL' for v in sel['kills'].values())
    pw=power(4096,1024);d=load(G/'pilot/packets.jsonl.TIMING.json');p=load(D/'PILOT_CHECKPOINT.json');n=4096;null_n=1024;arms=2;ref=1024;originals=(arms+1)*n+ref;nulls=(arms+1)*null_n
    forecast=dict(fixed_setup=load(D/'PHYSICAL_CHECKPOINT.json')['generation_seconds'],source=d['source_seconds']/d['blocks']*n,originals=d['original_seconds']/d['originals']*originals,nulls=d['null_seconds']/d['nulls']*nulls,scoring=p['scoring_seconds']/p['packets']*(originals+nulls),validation=900)
    forecast['doubled_total']=2*sum(forecast.values());forecast['fits']=forecast['doubled_total']<clock('stage3_forecast_before');save('RUNTIME_FORECAST.json',dict(planned_main=n,planned_nulls=null_n,report_only_reference=ref,components=forecast,executed_main=0,rule_stop='Both eligible arms hit pooled MAP_KILL in fresh pilot; no main or replacement is authorized. Forecast is component accounting, not permission to bypass that rule.'))
    rs=list(rows(G/'pilot/rows.jsonl'));v=finalizer(rs,load(D/'ELIGIBILITY.json')['eligible'],status='MAP_KILL',kills=sel['kills']);save('VERDICT.json',dict(stage='PILOT_RULE_STOP',main_n=0,pilot_n=256,scopes=v,weights={},power=pw['status'],readable_unknown_text=False));(D/'VERDICT.md').write_text('Pilot only; main n=0 under the binding all-arm kill rule.\n\n'+markdown(v))
    save('MAIN_STATUS.json',dict(status='NOT_RUN_RULE_STOP',verdict='MAP_KILL',main_n=0,blocker='The owner-specified Stage3 MAP_KILL rule bars both eligible arms after paired medianJ losses greater than10. A refill is authorized only when fewer than2 arms pass Stage2; exactly2 passed, so no pilot replacement/refill is permitted.',power=pw['status'],time_is_not_blocker=True,kept=[],eligible_before_pilot=load(D/'ELIGIBILITY.json')['eligible']))
    (D/'MAIN_TABLES.md').write_text('Main cohort: NOT_RUN_RULE_STOP; n=0 for PORTAL41, LATIN_SAFE, K0, own nulls and R_6_3. Both eligible arms hit the frozen pilot MAP_KILL; main counts, intervals and likelihood ratios are unmeasured. The pilot tables are descriptive selection data and do not substitute for a main result.\n')
    clock('stage3_checkpoint')
if __name__=='__main__':main()
