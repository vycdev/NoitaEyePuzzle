print('762_CHECKPOINT_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base762 import *
def premain():
 c=list(rows(D/'CLOCK.jsonl'));before=next(x for x in c if x['stage']=='pilot_before_draws');first=next(x for x in c if x['stage']=='pilot_progress');overhead=first['awake_seconds']-before['awake_seconds']-first['seconds'];a=read(D/'MAIN_ALLOCATION.json');components=a['component_forecast'].copy();components['key_constructor_and_setup']=overhead*a['n']/256;double=2*sum(components.values());assert double<=4500
 save('PREMAIN_TOTAL_FORECAST.json',dict(status='DESCRIPTIVE_TIME_ACCOUNTING',pilot_observed_key_setup_seconds=overhead,components=components,doubled_seconds=double,cap_seconds=4500,full_allocation_still_fits=True,allocation_changed=False,clock=clock('before_main_complete_forecast')))
def audit():
 import decision762 as V
 c=list(rows(D/'CLOCK.jsonl'))
 def first(s):return next(x['awake_seconds'] for x in c if x['stage']==s)
 spans=dict(stage0_through_first_cohort=first('before_first_cohort'),stage1=first('stage1_complete')-first('stage1_start'),stage2=first('stage2_complete')-first('stage2_start'),stage3=first('stage3_complete')-first('stage3_start'),validation=first('validation_complete')-first('validation_start'))
 caps=dict(stage0_through_first_cohort=1500,stage1=1200,stage2=1200,stage3=4500,validation=1800);assert all(spans[k]<caps[k] for k in caps)
 save('STAGE_BUDGET_AUDIT.json',dict(spans_seconds=spans,caps_seconds=caps,all_pass=True,utc_elapsed_charged_as_awake=True,delivery_reserve_seconds=1500,cap_seconds=12600,clock=clock('stage_budget_audit')))
 rs=list(rows(G/'main/rows.jsonl'));out={}
 for arm in sorted({r['id'] for r in rs}):
  v=[r for r in rs if r['id']==arm];out[arm]=dict(n=len(v),singletons=describe([1027-r['R'] for r in v]))
 late=dict(status='LATE_DESCRIPTIVE',gate_input=False,convention='MAIN_TABLES class_histogram stores nontrivial detector components; reserved1 entry0 is not the full singleton count. Full singleton count1027-R is here.',cells=out)
 save('LATE_SINGLETONS.json',late)
 origin=read(D/'TIE_ORIGINS.json');checks={}
 for arm,v in origin['arms'].items():
  total=[sum(r['bins'][b] for r in rs if r['id']==arm) for b in range(5)];explained=[sum(x['ciphertext_returns'] for x in v['bins'][b].values())+v['unequal_plaintext_ciphertext_returns'][b] for b in range(5)];assert total==explained;checks[arm]=dict(raw_total=total,origins_total=explained)
 save('TIE_PARTITION_CHECK.json',dict(status='LATE_DESCRIPTIVE',all_pass=True,arms=checks))
 empty=G/'empty_rebuild';er=read(empty/'main_rows.json');assert canon(er)==canon(rs)
 reconstructed={}
 for arm in out:
  v=[r for r in er if r['id']==arm];reconstructed[arm]=dict(n=len(v),singletons=describe([1027-r['R'] for r in v]))
 assert canon(reconstructed)==canon(out);(empty/'late_singletons.json').write_text(canon(late))
 z=read(empty/'main_tables.json');summary={n:v['events']['CM'] for n,v in z['comparisons'].items() if n.endswith('/all')}
 if (D/'PAIRED_CM_SUMMARY.json').exists():assert canon(summary)==canon(read(D/'PAIRED_CM_SUMMARY.json'))
 (empty/'paired_cm_summary.json').write_text(canon(summary));save('LATE_TABLE_REBUILD.json',dict(status='LATE_DESCRIPTIVE',singleton_table_identical=True,paired_summary_identical=True,origins_partition_raw_bins=True))
 # Derive all post-report repair counts from the actual log and retain the label.
 repair=read(D/'REPAIRS.json');s=state();s.update(logic_repairs=repair['logic_repairs'],no_value_repairs=repair['no_value_repairs'],formatting_repairs=repair['formatting_repairs']);seal(s);label=V.finalizer(z);assert label==read(D/'FINAL_LABEL.json')['label'];assert V.renderer(z,label)==(D/'MAIN_TABLES.md').read_text();save('FINAL_DELIVERY_AUDIT.json',dict(state=s,label=label,ledger_sha256=sha(D/'CONTROL_LEDGER.json'),renderer_unchanged=True,prefix_replay=read(D/'PREFIX_IDENTICAL_REPLAY.json')['all_pass'],clock=clock('final_delivery_label_audit')))
 compact={a:{'S2':g['scalar']['S2'],'E8':g['scalar']['E8'],'bins':g['bins'],'CM':g['events']['CM'],'NOBIN':g['events']['NOBIN'],'joint_bin12':g['events']['joint_bin12']} for a in ['K0_F4_w2','R_6_3_F4_w2'] for g in [z['groups'][a+'/all']]}
 print('FINAL_PRIMARY '+canon(compact),flush=True);print('FINAL_PAIRS '+canon(summary),flush=True)
 print('FIRST_BIN_ORIGINS '+canon({a:{'classes':v['bins'][0],'unequal_plaintext_returns':v['unequal_plaintext_ciphertext_returns'][0]} for a,v in origin['arms'].items()}),flush=True)
if __name__=='__main__':globals()[sys.argv[1]]()
