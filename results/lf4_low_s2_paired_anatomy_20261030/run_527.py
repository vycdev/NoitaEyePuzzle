#!/usr/bin/env python3
"""Single serial controller; no historical driver invocation."""
import os
os.environ['PYTHONDONTWRITEBYTECODE']='1'
from anatomy_527 import *

def pins():return [filepin(O/x) for x in ('anatomy_527.py','factory_527.cjs','shared_counts_527.py','shared_floors_527.py','run_527.py','CONTRACT.md','ALLOWLIST.json','AUTHENTICATION.json','CONTROLS.json')]
def verify_pins():
 for p in load(O/'FREEZE.json')['pins']:
  assert filepin(ROOT/p['path'])==p,'frozen pin'

def historical_compare(originals,main):
 clock('before_historical_comparison',1200)
 # Embargo is lifted only by the already committed-to-disk census seal.
 assert (O/'CENSUS_SEAL.json').exists()
 base=Path('/Users/vycdev/code/NoitaEyePuzzle-lane15/results/lf4_independent_replication_20261029')
 expected=load(ROOT/'results/lf4_independent_replication_20261029/CLOSED_SEAL.json')['closed']
 b=(base/'generated/main_closed.jsonl').read_bytes();assert len(b)==expected['bytes'] and hashlib.sha256(b).hexdigest()==expected['sha256']
 closed=[json.loads(z) for z in b.splitlines()];lookup={};legacy_hashes=0
 for r in closed:
  q=r['row']
  if q['control'] or q['arm'] not in ARMS:continue
  legacy=copy.deepcopy(q);h=legacy['metrics']['returns']['run_histogram'];legacy['metrics']['returns']['run_histogram']={int(k):v for k,v in h.items()}
  assert sha(legacy)==r['sha256'],'legacy row digest';legacy_hashes+=1
  lookup[q['trial'],q['arm']]=q
 raw_metrics=guards=rows=chars=0
 for t in select():
  q=unseal(main/f'{t}.physical.json');old=originals[t]
  assert old['trial']==q['trial'] and old['language']==q['language'] and old['equal_common_arrays']
  for a in ARMS:
   v=q['arms'][a];wanted={'trial':t,'language':q['language'],'arm':a,'control':False,'S':v['S'],'H':v['H'],'metrics':v['metrics']}
   assert canon(wanted)==canon(lookup[t,a]),'all closed row fields'
   assert canon(v['metrics']['returns'])==canon(old['arms'][a]['measurement']),'all raw return fields';raw_metrics+=1
   g=sum(s['guard'] for b in v['trace'] for s in b)
   saved=old['arms'][a]['guards'];assert g==(sum(saved) if isinstance(saved,list) else saved),'raw guards';guards+=1
   rows+=1;chars+=sum(map(len,v['S']))
 result={'all_paired_original_closed_fields_exact':True,'closed_rows':rows,'legacy_row_hashes':legacy_hashes,'raw_return_records_exact':raw_metrics,'raw_guard_records_exact':guards,'characters':chars,'fields':'trial/language/arm/control/S/H/all returns incl 64 lag counts and opportunities, marginals155, run histogram and run measures/all six structure values+hits+joint/all scalar values','scope':'original K0/LF4 only; TB3 and nulls outside this conditional study','historical_closed_pin':expected}
 write(O/'HISTORICAL_COMPARISON.json',result);clock('historical_comparison_checkpoint',1200);return result

def run():
 clock('before_freeze',1200);assert load(O/'CONTROLS.json')['status']=='PASS';ids=select();assert ids==load(ROOT/'results/lf4_independent_replication_20261029/STUDY_SEAL.json')['main_ids']
 freeze={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'ids':ids,'pilot_ids':ids[:8],'pilot_included':True,'strata':STRATA,'lags':[1,32],'split':[8,9],'controls_passed_before_pilot':True,'pins':pins(),'raw_authenticated':load(O/'AUTHENTICATION.json')['raw'],'success':'exact accounting and inverse/ciphertext agreement; full rebuild equality; no inferential or recovery endpoint','no_optimization':True}
 write(O/'FREEZE.json',freeze);verify_pins();clock('freeze_checkpoint',1200)
 rawpath=Path(freeze['raw_authenticated']['path']);originals={g['trial']:g for g in map(json.loads,rawpath.read_text().splitlines())};assert list(originals)==ids
 clock('before_included_pilot',1200);t0=time.monotonic();plants=node({'mode':'factory','ids':ids[:8]});p=G/'pilot_final';T=build(p,plants,originals);validate_route(p,plants)
 reg=node({'mode':'factory','ids':ids[:8]});assert reg==plants;pr=G/'pilot_final_rebuild';build(pr,reg,originals);assert directory_manifest(p)==directory_manifest(pr)
 seconds=time.monotonic()-t0;forecast=2*seconds*64/8;used=clock('pilot_checkpoint',1200);assert forecast+1200<10800-used,'doubled full-study/rebuild forecast'
 write(O/'PILOT.json',{'ids':ids[:8],'groups':8,'balanced':{'en':4,'fi':4},'build_validate_regenerate_rebuild_seconds':seconds,'doubled_full_study_rebuild_forecast_seconds':forecast,'reserved_seconds':1200,'remaining_seconds_at_checkpoint':10800-used,'paired_paths_equal':True,'inverse_and_ciphertext_agree':True,'source_key_rebuild_equal':True,'complete_artifact_rebuild_equal':True,'partition':T['pooled']['partition'],'K0_S2':T['pooled']['arms']['K0']['S2_total'],'LF4_S2':T['pooled']['arms']['LF4']['S2_total'],'manifest':directory_manifest(p)})
 verify_pins();clock('before_census',1200);plants=node({'mode':'factory','ids':ids});assert plants[:8]==reg
 main=G/'main';build(main,plants,originals)
 # Seal before any detailed comparison with historical tables/closed fields.
 write(O/'CENSUS_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'groups':64,'packets':128,'ids':ids,'historical_comparison_started':False,'files':directory_manifest(main),'frozen_pins':pins()});clock('census_seal_checkpoint',1200)
 verify_pins();clock('before_census_validation',1200);T=validate_route(main,plants);clock('census_validation_checkpoint',1200)
 clock('before_empty_rebuild',1200);again=node({'mode':'factory','ids':ids});assert plants==again;fresh=G/'empty_rebuild';build(fresh,again,originals);assert directory_manifest(main)==directory_manifest(fresh),'full empty rebuild'
 write(O/'REBUILD.json',{'source_keys_exact':True,'all_physical_opportunity_table_prose_bytes_exact':True,'files':directory_manifest(fresh),'original_groups':64,'inverse_forward_and_decode_checked':True});clock('empty_rebuild_checkpoint',1200)
 historical_compare(originals,main)
 write(O/'TABLES.json',T);(O/'NUMERICAL_REPORT.md').write_text(render(T));write(O/'VALIDATION.json',{'status':'PASS','groups':64,'original_packets':128,'original_characters':128*1027,'dyads':64*36,'opportunities':T['pooled']['opportunities'],'all_accounting_identities_exact':True,'source_key_identity':True,'original_ciphertexts_exact':True,'paired_decks_at_every_tick_equal':True,'inverse_location_and_decode':True,'ciphertext_counter_all64lags':True,'all_rebuilt_bytes_equal':True,'historical_fields_equal':True,'floor_evaluator_shared':True,'passage_discovery_shared':True,'source_key_factory_shared':True,'no_causal_or_independent_replication_claim':True});clock('scientific_completion',1200)
 print(json.dumps({s:{k:v for k,v in c.items() if k in ('n','partition','gap','signed_relation','signed_relation_share','availability','floor_intersection','guards')} for s,c in [('pooled',T['pooled']),*T['strata'].items()]},indent=2),flush=True)

if __name__=='__main__':run()
