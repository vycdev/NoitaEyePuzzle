#!/usr/bin/env python3
import json,pathlib,math
from fractions import Fraction as F
from rebuild423 import load,dump,dist
R=pathlib.Path(__file__).parent; G=R/'generated'; P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane5/results/ciphertext_only_n9_v4_20261030')
own=load(G/'own_measurements.json'); stage={r['tag']:r for r in load(P/'STAGE2.json')['rows']}; centres={r['tag']:r for r in load(P/'SEED_CENTRES.json')['rows']}; report=[]
for o in own['results']:
 tag=o['tag']; s=stage[tag]; p=load(G/('pool001.json' if tag==289100001 else f'pool{tag}.json')); c=centres[tag]['centres']; exact=[];diff={}
 def ck(name,a,b):exact.append((name,a==b))
 def num(name,a,b):
  if a is None or b is None: ck(name,a,b)
  else: diff[name]=abs(a-b)
 ck('seed_hashes',o['seed_hashes'],s['seed_selected_center_hashes']);ck('label',o['classification_without_reversal'],s['classification']);
 if o['options']:
  ck('draws',o['draws'],s['seed_draws']);ck('classes',o['classes'],s['classes']);ck('selected_hash',o['selected_hash'],s['pooled_selected_center_sha256']);ck('agreement',o['agreement'],s['agreement_with_pooled_ball']);ck('replicates',len(o['draws']),s['replicates']);ck('compressed',own['vector_count'],s['bootstrap_compressed_resamples']);ck('ordered',own['multiplicity_total'],s['bootstrap_ordered_resamples']);
 if o['options']:
  a=o['options'][0];ck('selected_distance',a['distance'],s['pooled_selected_distance']);
  for field,old in [('selected_mass',s['selected_ball']['pooled_mass']),('plant_mass',s['planted_ball']['pooled_mass']),('delta',s['selected_minus_planted_ball_mass']),('seed_sd',s['seed_delta_sd']),('class_posterior',s['pooled_planted_class_posterior'])]:num(field,a[field],old)
  for i in range(2):num('interval_'+str(i),a['interval'][i],s['bootstrap_delta_95'][i])
  plant=p['hashes'].index(a['plant_sha256']);
  for i,z in enumerate(c):
   ck('seed_id_'+str(i),p['seeds'][i],z['seed']);ck('seed_draw_'+str(i),p['draws'][i],z['draws']);ck('seed_centre_'+str(i),o['seed_hashes'][i],z['center_sha256']);ck('seed_distance_'+str(i),dist(p['tokens'][p['seed_selected'][i]],p['tokens'][plant]),z['distance']);
   mass=sum((F(p['weights'][j]) for j in p['balls'][p['seed_selected'][i]]),F(0))/F(p['total']);num('seed_ball_'+str(i),float(mass),z['pooled_ball_mass'])
 else:
  ck('empty_options',len(o['options']),0)
  for i,z in enumerate(c):ck('seed_empty_'+str(i),o['seed_hashes'][i],z['center_sha256']);ck('seed_draw_'+str(i),o['draws'][i],z['draws'])
 report.append({'tag':tag,'exact_checked':len(exact),'exact_failures':[name for name,ok in exact if not ok],'float_fields':len(diff),'max_abs_difference':max(diff.values(),default=0),'float_failures':{k:v for k,v in diff.items() if v>1e-12},'bootstrap_endpoint_abs_diff':[diff.get('interval_0'),diff.get('interval_1')],'shared_original_reversal':s.get('reversal_of_original_choice'),'shared_plant_metadata':True})
dump(G/'comparison.json',report);print(json.dumps(report,indent=2)); assert all(not x['exact_failures'] and not x['float_failures'] for x in report)
