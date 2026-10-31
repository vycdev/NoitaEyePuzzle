from common750 import *
from analysis750 import seal_state,finalize_primitives
import shutil

def main():
 clock('stage1_preflight_before');assert load(P/'CONTROLS.json')['status']=='PASS'
 # All inherited source/machine/detector files checked against747's individual authentication.
 pins=[]
 for r in load(OLD/'AUTHENTICATION.json')['files']:
  src=ROOT/r['path'];assert src.stat().st_size==r['bytes'] and sha(src)==r['sha256'];pins.append(pin(src))
 save('AUTHENTICATION.json',dict(status='PASS',inherited_files=pins,old_input=pin(OLD/'INPUT.json'),old_source=pin(OLD/'source747.py'),old_analysis=pin(OLD/'analysis747.py'),no748_749=True,raw_eye_reads=0))
 from power750 import exact_caps,necessary,paired_power
 assert exact(6,0)>=.01 and exact(7,0)<.01 and exact(0,0)==1
 assert necessary(1024,0,0,'independent')==0 and paired_power(1024,0,0,'nested')==0
 exact_caps()
 names={}
 def add(vals,kind,receipt):
  for n in vals:names[n]=dict(**{'class':kind},status='DONE',receipt=receipt)
 add(['source_Gibbs_identity','R0_seed_hash8','K0_R0_S2_E8_control','opening_map_site_union_find','minimum_site_deletion','fork_inequalities','ties_at_correct_clock','sameclock24_kill','realized_tie_counts','placement_feasibility','machine_hash_pins'],'VERDICT','SITES.json;PLACEMENTS.json;R0_SOURCE_IDENTITY.json;CONTROLS.json;MACHINE_IDENTITY.json;FAULTY_CONSUMERS.json')
 add([*FLOORS,'lag_counts','opportunities','S2','E8','occupancy_bins','R','J','M','nontrivial_components','doubles','joint','C5','CM','closure_UNKNOWN','triangle_failures','nine_body_score'],'VERDICT','CONTROLS.json;FAULTY_CONSUMERS.json;FINALIZER_REHEARSAL.json')
 add(['whole_cohort_validator','arm_source_book_joins','exact_paired_tests','exact_intervals','median_reducers','dial_choice','required_NO_STAR','all_required_no_star_stop',*LABELS,'real_finalizer','real_renderer','repair_state_seal','necessary_cap_independent_nested','whole_rule_power_adapter','main_allocation_forecast'],'VERDICT','FINALIZER_REHEARSAL.json;FAULTY_CONSUMERS.json;NECESSARY_TEST_CAPS.json;POWER_ADAPTER_CONTROLS.json')
 add(['transfer_at_tied_sites','transfer83_bins_and_pairgroups','paired_excess_transfer','13_runs_plain_counts','E1W1_mask_exact','pair_return_shares','class_mean','classes_above5','floor_values','overshoot_T','source_divergence','language_splits','whole_block2000_bootstrap','common_block_S2_band_2x2','null_channel_validation','physical_validation'],'DESCRIPTIVE','CONTROL_EXPECTED.json;CONTROLS.json;FAULTY_CONSUMERS.json;FINALIZER_REHEARSAL.json')
 # Rehearsed whole-rule adapter calls actual serialized primitive finalizer; all downstream labels already exercised with rows.
 s=dict(controls_pass=True,complete=True,construction_limited=False,instrument_pass=True,powered=True,logic_repairs=0,no_value_repairs=0,formatting_repairs=0);d={m:dict(rate=0,lower=0,upper=.0036,vs_null=1,**{'vs_'+o:1 for o in MAIN if o!=m}) for m in MAIN}
 assert finalize_primitives(json.loads(json.dumps(s)),json.loads(json.dumps(d)))=='NEITHER_REACHES'
 save('POWER_ADAPTER_CONTROLS.json',dict(status='PASS',production_function='analysis750.finalize_primitives',all_zero_allocation='NEITHER_REACHES',six_discordances_fail_seven_pass=True,all_serialized_label_receipt='FINALIZER_REHEARSAL.json'))
 save('CONTROL_CHECKLIST.json',dict(status='PASS',before_first_stage2=True,items=names,late_descriptive=[]))
 save('CONTROL_LEDGER.json',dict(controls_pass=True,complete=True,construction_limited=False,instrument_pass=True,powered=True,items=names,repairs=load(P/'REPAIRS.json')));seal_state()
 prediction={
 'K0':dict(transfer_bins='positive at all five bins; decay with fork distance; strongest1-8',S2='rises with w, potential middle dial star',map='highest strict retention at R0; adding map-node ties may merge/extend components'),
 'R_6_3':dict(transfer_bins='lower1-4 than K0 owing to delayed read context; recovery5-8 under contiguous ties; later isolated ties weak',S2='rises with w; star may require larger w than K0',map='strict retention below K0; CM joint survival uncertain'),
 'IRREG_R6_3':dict(transfer_bins='similar delay penalty1-4, recovery5-8; weaker isolated9-64 ties than runs',S2='rises with w, star perhaps above parent',map='below K0 strict retention; no assumed CM gain'),
 'R_8_0':dict(transfer_bins='similar K0 early excess with no delay; later bins decay',S2='middle dial plausible',map='retention can be partial despite high J'),
 'UP_SUM3':dict(transfer_bins='small isolated-site excess all bins; longer runs can synchronize local previous-letter term but phase persists',S2='increases modestly with density',map='conditional retention, no CM prediction'),
 'FRAME_PRODUCT_c32':dict(transfer_bins='may retain strong early and late transfer before shutter close; later more variable',S2='largest transfer and smallest w star plausible',map='component merges may offset retention')}
 save('PROTOCOL.json',dict(start=START.isoformat(),stage_limits_minutes=[25,45,45,20,50],reserve_minutes=25,scope='Synthetic only; entire design, all83 sites, map and reopening after747 stop are posthoc. No evidence map/site ties are plaintext equality. No Eye key or machine fit.',placements=pin(P/'PLACEMENTS.json'),dials=['R0',0,1,2,4,8,16],machines=MACHINES,required=MAIN,selection='feasible median S2>=45 closest66; tie smaller w; no star largest median S2 flagged NO_STAR; all3 required none -> CONSTRUCTION_LIMITED before pilot',prediction=prediction,CM=load(OLD/'PROTOCOL.json')['CM'],instrument='128 fresh paired R0 K0 J > R63 one-sided exact sign p<.01',pilot=[128,32],main=[1024,512],shrink=[512,256],labels=LABELS,retention_rule='R63 median strict>=.90 and paired median difference vsK0>=-.05',null_channel='unchanged747 protected-block shuffle/output permutation; inverse null channel then legal parent decoder',couplings='independent binds whole-rule power unless pilot joint mechanism makes nested plausible; nested sensitivity only without mechanism',power_rule='UNPOWERED only if no frozen evidence branch has lower95 plugin reachability>=.8; main still runs when another branch reachable, including all-zero NEITHER_REACHES; no rare-count gate',permuted='report-only; cyclic derangement preserves pair/bin counts before global closure; actual deficits reported',transfer='fixed83 primary w0 sites vs same sites R0; whole-block paired excess, five bins and3 groups; main also reports actual selected tie set'))
 save('PRE_SCREEN_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=[pin(p) for p in sorted(P.iterdir()) if p.suffix in ('.py','.cjs') or p.name in ('PROTOCOL.json','SITES.json','PLACEMENTS.json','CONTROL_CHECKLIST.json','CONTROL_LEDGER.json','CONTROL_STATE_SEAL.json')]))
 clock('stage1_checkpoint')
if __name__=='__main__':main()
