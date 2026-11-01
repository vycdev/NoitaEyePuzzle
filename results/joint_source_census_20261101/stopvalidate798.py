print('798_STOP_VALIDATE_ENTRY',flush=True)
from base798 import *
from production798 import *
from independent798 import ind_aggregate,check_attribution,check_measure
from main798 import proposals_from_history
from sourcecheck798 import rebuild
from budgetmodel798 import COUNTS,MODEL,predict,validate_counts
from pilotfreeze798 import metrics

def run():
 clock('stage4_stop_validation_before',delivery=True)
 pilot=read(D/'PILOT.json');assert pilot['label']=='PILOT_TOO_SLOW' and not pilot['pass'] and not pilot['weak']
 assert not (D/'FREEZE.json').exists()
 for n in ['main_sources.jsonl','census_sources.jsonl','main_measured.jsonl','donor_attribution.jsonl']:assert not (G/n).exists(),n
 empty=G/'final_empty_rebuild';empty.mkdir(exist_ok=False)
 assert read(D/'budget_corrected_full_fixture_replay.json')['status']=='PASS'
 assert read(D/'control_empty_validation.json')['faulty_consumers_rejected']==79
 validate_counts(read(D/'ALLOCATION_MODEL.json'));assert MODEL['version']==2
 assert sha(D/'budgetmodel798.py')==read(D/'ALLOCATION_PIN.json')['implementation']
 ms=[metrics(t) for t in ['empty','warm']];p=predict(ms);assert p==pilot['forecast']
 # Independently sum the allocations from the immutable input/output counts,
 # with the full 25% applied to all measured variable phases.
 independent=dict(node=max(m['node_variable_seconds']/15 for m in ms)*33052,observation=max(m['observation_seconds']/15 for m in ms)*28956,suffix=max(m['warm_suffix_seconds']/10 for m in ms)*(19304+8192),attribution=max(max(m['historical_attribution_seconds']/10,m['large_attribution_seconds']) for m in ms)*4096,validation=max(max(m['historical_validation_seconds']/10,m['large_validation_seconds']) for m in ms)*4096,balanced=max(m['measurement_validation_seconds']/15 for m in ms)*24,serialization=max(m['serialization_seconds']/15 for m in ms)*33052,proposal_join=2*max(m['join_seconds'] for m in ms)*9652/5,donor_aggregation=2*max(m['donor_aggregation_seconds'] for m in ms)*4096/10,renderer_json=1200*max(m['renderer_seconds']/m['renderer_rows'] for m in ms),attribution_serialization=4096*max(m['large_serialization_seconds'] for m in ms))
 for k,v in independent.items():assert abs(v-p['variable_seconds'][k])<1e-8,(k,v,p['variable_seconds'][k])
 fixed=2*max(m['node_fixed_seconds'] for m in ms)+9*max(m['python_fixed_seconds'] for m in ms)+3*max(m['python_book_setup_seconds'] for m in ms)+2*max(m['planning_seconds'] for m in ms)+max(m['control_replay_seconds'] for m in ms)
 assert abs(fixed+1.25*sum(independent.values())-p['forecast_seconds'])<1e-8
 assert p['forecast_seconds']>pilot['available_seconds']
 props,_,original=proposals_from_history();assert len(props)==9652
 unknown=join(props,[]);bounds=aggregate(unknown);assert bounds==ind_aggregate(unknown)
 assert bounds['missing']==28956 and all(v['known']==0 and v['unknown']==v['n'] and v['A0_bounds']==v['A3_bounds']==[0,v['n']] for v in bounds['groups'].values())
 save('HISTORICAL_DENOMINATOR_BOUNDS.json',dict(scope='Original781 ledger denominators only; no source census or A measurement',summary=bounds,original_counts=original))
 for kind in ['FILTER','PATTERN','RATIO']:
  text=render(kind,bounds);validate_render(kind,text,ind_aggregate(unknown));(empty/(kind+'_MISSING.md')).write_text(text)
 (D/'MISSING_BOUNDS_TABLE.md').write_text(render('FILTER',bounds))
 historical_patterns=collections.Counter(''.join(str(int(l not in r['bad_laws'])) for l in LAWS) for r in props)
 assert historical_patterns['111']==3072
 for law,local,discard in [('CIRCULATION_URN',7985,4913),('RECORD_LEMMA_FIELDS',7026,3954)]:
  g=bounds['groups'];assert g[law+'/all/local']['n']==local and g[law+'/all/companion_discard']['n']==discard
 source_checks=suffix_checks=large_checks=0
 for tag in ['empty','warm']:
  stream=list(rows(G/('pilot_'+tag+'_sources.jsonl')));assert len(stream)==15
  assert stream==list(rows(ROOT/'results/joint_source_filter_20261101/generated/pilot_sources.jsonl'))
  for row in stream:
   q=row['source'];assert check_measure(q,measure(q));source_checks+=1
   if q['law'] in SELECTED:assert rebuild(q);suffix_checks+=1
  large=read(G/('timing_'+tag)/'large_fixture.json')
  for a in large['attribution']:check_attribution(large['q'],a);large_checks+=1
 # Re-read every exact allowlisted input, including predecessor receipts. No
 # recursive input discovery and no historical source/body substitution.
 preservation=[]
 for pin in read(D/'INPUT_ALLOWLIST.json')['files']:
  assert pathlib.Path(pin['path']).stat().st_size==pin['bytes'] and sha(pin['path'])==pin['sha256'],pin['path']
  preservation.append(dict(path=pin['path'],sha256=pin['sha256'],unchanged=True))
 save('PRESERVATION.json',dict(all_unchanged=True,files=preservation))
 decision=dict(label='PILOT_TOO_SLOW',scientific_controls_pass=True,control_order='BEFORE_ANY_PRODUCTION',source_input_missing=0,forecast_seconds=p['forecast_seconds'],available_seconds=pilot['available_seconds'],proposal_coverage=[0,9652],source_object_coverage=[0,28956],accepted_attribution_coverage=[0,4096],real_companion_bias='UNKNOWN; no source measurement',real_above5_attribution='UNKNOWN',historical_781='FAILED_CONTROL unchanged',historical_793='CONTROL_ORDER_MISSED unchanged',historical_796='FAILED_CONTROL unchanged',family_credit=0,card_credit=0,key_bits=0,gate_credit=0,readable_eye_text_sought=False,readable_eye_text_produced=False,stop='Unchanged complete census not authorized by the passing-budget condition; no partial study, replacement fixture, source law or sample refit')
 save('DECISION.json',decision)
 save('VALIDATION.json',dict(status='PASS_WITHIN_FIXTURE_AND_STOP_SCOPE',independent_budget_recount=True,source_fixture_rechecks=source_checks,independent_suffix_rechecks=suffix_checks,large_graph_rechecks=large_checks,original_ledger_proposals=len(props),historical_acceptance_patterns={format(i,'03b'):historical_patterns.get(format(i,'03b'),0) for i in range(8)},production_observation_patterns='UNKNOWN; 0/9652',all_denominator_partitions=True,per_language_and_book_missing_bounds=True,all_original_pins_unchanged=True,scientific_faults_after_one_pilot_correction=0,control_order='BEFORE_ANY_PRODUCTION',clock=clock('stage4_stop_validation_after',delivery=True)))
 print(canon(decision),flush=True)

if __name__=='__main__':run()
