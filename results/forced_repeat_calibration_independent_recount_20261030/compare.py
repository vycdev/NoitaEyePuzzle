import csv,hashlib,json,pathlib,sys
root=pathlib.Path(__file__).resolve().parent
bulk=root/'generated'
hist=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/forced_plaintext_skeleton_20261030')
s=json.loads((bulk/'census_summary.json').read_text()); rows=json.loads((bulk/'census_rows.json').read_text())
load=lambda n:json.loads((hist/n).read_text())
c=load('CALIBRATION.json'); p1=load('PILOT1.json'); p2=load('PILOT2.json'); diag=load('VALIDITY_DIAGNOSTICS.json'); final=load('FINAL.json')
checks={}
checks['calibration']=(s['n']==c['n'] and s['rank']==c['order_maximum'] and c['order_rank']==1980 and s['threshold']==c['threshold'] and s['exceed']==c['calibration_exceedances'] and s['hist']==c['maxima_histogram'])
ls={}
for r in rows['calibration']:
 for h in r['H']:
  key=(h['length'],h['strength']);ls[key]=ls.get(key,0)+1
checks['length_strength']=ls=={(v['length'],v['strength']):v['count'] for v in c['length_strength_counts']}
for stage,p in [('pilot1',p1),('pilot2',p2)]:
 a=s[stage];checks[stage+'_summary']=a['verdict']==p['verdict'] and all(g['valid']==p['levels'][str(g['level'])]['valid'] and g['median']==p['levels'][str(g['level'])]['median_all'] and g['post_median']==p['levels'][str(g['level'])]['median_post'] and g['max']==p['levels'][str(g['level'])]['max_all'] for g in a['groups']) and (a['power10'] and a['power20'])==p['power_pass']
lookup={(stage,r['trial']):r for stage in ['pilot1','pilot2'] for r in rows[stage]}
with (hist/'PILOT_GROUPS.csv').open() as f: groups=list(csv.DictReader(f))
compared=0; group_errors=[]
for q in groups:
 stage=q['stage'].lower();r=lookup[(stage,int(q['trial']))];m=r['at97' if stage=='pilot1' else 'at421'];truth=r['repeat'] if r['level']==0 else {'all':m['plant'],'post':m['plant_post']}
 values={'level':r['level'],'all':m['all'],'post':m['post'],'truth_all':truth['all'],'truth_post':truth['post'],'accepted':len(m['passages']),'actual_repeat_all':r['repeat']['all'],'actual_repeat_post':r['repeat']['post'],'physical_characters':r['chars'],'doubles':0}
 if any(int(q[k])!=v for k,v in values.items()):group_errors.append(q['trial'])
 compared+=1
checks['pilot_raw_80']=compared==80 and not group_errors
errors=[]
for d in diag['rows']:
 r=lookup[(d['stage'],d['trial'])];m=r['at97' if d['stage']=='pilot1' else 'at421'];v={'accepted_spans':len(m['passages']),'actual_repeat_ge4_coverage':r['repeat']['all'],'aligned_positions':m['equal']+m['unequal'],'bound':m['all'],'comparator':m['plant'],'false_aligned_endpoints':m['false_endpoints'],'planted_endpoint_overlap':m['true_plant_overlap'],'true_aligned_endpoints':m['true_endpoints'],'true_aligned_positions':m['equal']}
 if any(d[k]!=val for k,val in v.items()):errors.append(d['trial'])
checks['diagnostic_rows']=not errors
checks['repair']=s['repair']==load('REPAIR_FREEZE.json')['threshold']==421
checks['final']=s['pilot2']['verdict']==final['verdict']=='ESTIMATOR_INVALID' and final['stages3_4'].startswith('NOT_RUN')
rebuild=root/'generated/rebuild-work/generated';checks['empty_rebuild']=(bulk/'census_summary.json').read_bytes()==(rebuild/'rebuild_summary.json').read_bytes() and (bulk/'census_rows.json').read_bytes()==(rebuild/'rebuild_rows.json').read_bytes()
pins=[]
for n in ['CALIBRATION.json','PILOT1.json','PILOT2.json','PILOT_GROUPS.csv','VALIDITY_DIAGNOSTICS.json','FINAL.json']:
 b=(hist/n).read_bytes();pins.append({'file':n,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
out={'checks':checks,'pilot_rows_compared':compared,'diagnostic_rows_compared':len(diag['rows']),'group_errors':group_errors,'diagnostic_errors':errors,'historical_pins':pins,'overlap_interpretation':{'trial':489012036,'historical_field':56,'true_endpoint_intersection':56,'all_asserted_endpoint_intersection':59,'qualification':'Historical field lacks an explicit definition; 56 matches true endpoints, not all asserted endpoints.'},'comparison_scope':'CSV positional pair and closure counts are outside independent endpoint-union scope and were not compared.'}
(root/'COMPARISON.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2));sys.exit(0 if all(checks.values()) else 1)
