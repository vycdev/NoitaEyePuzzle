"""Post-seal explicit field binding to frozen engine; fixes no frozen code.
Disclosure: this binding was written after seeing historical table schemas.
"""
import os
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
import json,pathlib,math,hashlib
from engine468 import analyse,grading,matching,h
R=pathlib.Path(os.environ.get('N9_468_DEST',pathlib.Path(__file__).resolve().parent)).resolve();G=R/'generated'
P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane5/results/ciphertext_only_n9_v4_20261030')
Q=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane15/results/n9_miss_bootstrap_independent_rebuild_20261030')
if not (R/'POOL_SEAL.json').exists():raise SystemExit('pool seal required')
miss=json.loads((P/'STAGE2.json').read_text())['rows'];dev=json.loads((P/'DEVELOPMENT.json').read_text())['rows'];rung=json.loads((P/'RUNG.json').read_text());old=json.loads((Q/'MEASUREMENTS.json').read_text())['results']
lookup={str(x['tag']):x for x in miss};dl={str(x['tag']):x for x in dev};rl={str(x['tag']):x for x in rung['rows']};nl={str(x['tag']):x for x in rung['nulls']};ol={str(x['tag']):x for x in old}
out={}
for tag in sorted(set(lookup)|set(dl)|set(rl)|set(nl)):
 packet=json.loads((G/'exports'/f'{tag}.json').read_text());summary,p=analyse(packet,476); agg=packet['aggregate']
 base={'group':packet['group'],'status':packet['status'],'draws':summary['draws'],'seeds':summary['num_seeds'],'classes':summary['discovered_classes'],'positive_classes':summary['positive_classes'],'selected':summary['selected'],'per_seed':summary['per_seed'],'agreement':summary['agreement'],'prefixes':summary['prefixes'],'physical_seeds':[s['physical'] for s in packet['seeds']],'physical_aggregate':agg['physical'] if agg else None,'aggregate_selection_matches':json.loads((G/'pools'/f'{tag}.json').read_text()).get('selected_matches_aggregate')}
 if tag in nl:
  v=nl[tag];base['shared']={'kind':'null','completed':v['completed'],'accepted':v['accepted']};base['coarse']='NULL_REJECTION' if v['completed'] and not v['accepted'] and packet['status']=='complete' else 'NULL_ACCEPTED' if v['completed'] and v['accepted'] else 'INCOMPLETE';out[tag]=base;continue
 if tag in lookup:v=lookup[tag];d=v; success=v.get('pooled_success')
 elif tag in dl:v=dl[tag];d=v['diagnostic'];success=v.get('success')
 else:
  v=rl[tag];base['shared']={'kind':'plant','success':v.get('success'),'distance':v.get('distance'),'certificate':v.get('residual_equivalence_certified'),'reencryption':v.get('exact_reencryption')};base['coarse']='SUCCESS' if v.get('success') else 'DISCOVERY' if not summary['discovered_classes'] else 'UNKNOWN';out[tag]=base;continue
 meta={'discovered':d.get('planted_class_discovered'),'conditional':d.get('planted_class_discovered_conditional_mass'),'posterior':d.get('pooled_planted_class_posterior'),'success':success,'reversal':d.get('reversal_of_original_choice')}
 base['shared']={'kind':'plant',**meta,'distance':d.get('pooled_selected_distance'),'certificate':v.get('residual_equivalence_certified')};matches=matching(p,meta);base['compatible_hashes']=None if matches is None else [h(t) for t in matches];result=grading(p,meta,summary);base['grading']=result;base['coarse']=result['coarse'];base['producer_label']=d.get('classification',v.get('miss_cause'))
 if tag in ol:
  ref=ol[tag];x={'selected_hash_equal':(summary['selected']['centre'] if summary['selected'] else None)==ref['selected_hash'],'seed_hashes_equal':[q['centre'] for q in summary['per_seed']]==ref['seed_hashes'],'draws_equal':summary['draws']==ref['draws'],'agreement_equal':summary['agreement']==ref['agreement'] if summary['agreement'] is not None else ref['agreement'] is None,'class_counts_equal':summary['discovered_classes']==ref['classes'] and summary['positive_classes']==ref['positive_classes'],'labels':ref['classification_without_reversal'],'compatible_count_equal':result.get('compatible')==ref['compatible_count']}
  # Compare every candidate against every saved option without using an interval to select a candidate.
  diffs=[]
  for z in result.get('diagnostics',[]):
   for o in ref.get('options',[]):
    if z['gap_interval'] is not None and o['interval'] is not None:diffs.append({'delta_abs':abs(z['delta']-o['delta']),'sd_abs':abs(z['seed_sd']-o['seed_sd']),'interval_abs':[abs(a-b) for a,b in zip(z['gap_interval'],o['interval'])]})
  x['all_candidate_option_differences']=diffs;base['comparison423']=x
 out[tag]=base
path=G/'bound_results.json';path.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('bound',len(out),hashlib.sha256(path.read_bytes()).hexdigest())
