print('784_CLOSE_SCIENCE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common784 import *
from collections import Counter
def main():
    tables=[];tot=Counter()
    for stage in ['pilot','main','forms']:
        for slot in [0,1]:
            p=D/(stage.upper()+f'_VALIDATION_PART{slot}.json');v=read(p);assert v['passed'];tables.append({'stage':stage,'slot':slot,**v})
            tot.update(v['counts']);assert len(v['replay_trials'])==4
    assert read(D/'EMPTY_REBUILD.json')['passed']
    assert read(D/'LATE_INDEPENDENT_FLOORS_SAVED.json')['passed']
    assert read(D/'NULL_CORNER_RECOUNT.json')['passed']
    assert tot['originals']==33024 and tot['nulls']==5696 and tot['characters']==33024*1027,tot
    assert read(D/'MAIN_COMPLETE.json')['actual_quota_complete']
    labels=read(D/'FINAL_LABEL.json')['labels'];assert labels=={'A':'FAILED_CONTROL','B':'FAILED_CONTROL'}
    write(D/'VALIDATION.json',{'utc':utc(),'passed':True,'physical_and_numerical_validation_only':True,'formal_control_status':'FAILED_CONTROL','all_originals_physical_reencrypt_and_decode':True,'every_null_replayed':True,'every_final_source_separately_checked':True,'global_no24_all_final_sources':True,'new_detector_and_Omega_recount':'16 balanced per primary plus every fresh CMm5 corner, including full separate Python floor/cycle audit','eight_balanced_trial_object_regeneration_per_stage':True,'empty_canonical_tables':True,'input_row_counts_asserted_first':True,'counts':dict(tot),'parts':tables,'repairs':read(D/'REPAIRS.json'),'no_blind_rebuild_credit':True,'no_recovery_credit':True})
    write(D/'STAGE_BUDGET_AUDIT.json',{'utc':utc(),'start':START,'elapsed_awake_s':time.time()-datetime.datetime.fromisoformat(START).timestamp(),'hard_cap_s':14400,'delivery_reserve_s':1500,'nominal_stage_limits_s':{'pins':900,'saved':1500,'rebuild':1800,'pilot':900,'main':6600,'validation':1200,'delivery':1500},'clock_receipt':'CLOCK.jsonl','accounting':'Stage0/1/2 setup tasks overlap across two workers. No durations are added twice; UTC elapsed is charged awake. Late descriptive saved/floor and validation audits use unspent stage time and are not prospective control credit. No main quota was cut.','no_stage_limit_cut_a_cell':True})
    checkpoint('science_complete',counts=dict(tot),formal_labels=labels)
if __name__=='__main__':main()
