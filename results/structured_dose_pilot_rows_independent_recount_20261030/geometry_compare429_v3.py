#!/usr/bin/env python3
"""Compare frozen independently enumerated geometric triangles with producer projections."""
import csv,json,os,pathlib,statistics
D=pathlib.Path(__file__).resolve().parent; old=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/structured_key_dose_frontier_20261030');src=os.environ.get('RECOUNT429_INPUT','full');dst=D/('generated/v3/geometry_'+src);dst.mkdir(parents=True,exist_ok=True)
own=[json.loads(x) for x in (D/('generated/v3/'+src+'/measurements.jsonl')).read_text().splitlines()];prod=[json.loads(x) for x in (old/'generated/pilot_scores.jsonl').read_text().splitlines()];k=lambda q:(q['id'],int(q['trial']),q['language'],str(q['control']).lower()=='true');ref={k(q):q for q in prod};csvref={k(q):q for q in csv.DictReader((old/'PILOT_CASES.csv').open())};assert len(own)==len(ref)==len(csvref)==192
bad={'unordered':[],'six_orientation':[],'max_overlap_score':[],'max_overlap_csv':[],'row_max_overlap_median':[]}
for q in own:
 v=q['measurement'];h=ref[k(q)];c=csvref[k(q)]
 for label,x in [('unordered',v['geometric_triangles_unordered']),('six_orientation',v['geometric_triangles_oriented'])]:
  if x!=h['geometric_triangles']:bad[label].append([k(q),x,h['geometric_triangles']])
 if v['max_triangle_overlap']!=h['max_triangle_overlap']:bad['max_overlap_score'].append([k(q),v['max_triangle_overlap'],h['max_triangle_overlap']])
 if v['max_triangle_overlap']!=int(c['max_triangle_overlap']):bad['max_overlap_csv'].append([k(q),v['max_triangle_overlap'],c['max_triangle_overlap']])
hist=json.loads((old/'PILOT.json').read_text())['cells'];rows=json.loads((D/('generated/v3/'+src+'/rows.json')).read_text())
for arm,v in rows.items():
 if abs(v['max_triangle_overlap_median']-hist[arm]['max_triangle_overlap']['median'])>1e-9:bad['row_max_overlap_median'].append([arm,v['max_triangle_overlap_median'],hist[arm]['max_triangle_overlap']['median']])
result={'records':len(own),'rows':len(rows),'counts':{k:len(v) for k,v in bad.items()},'differences':bad,'note':'Both unordered and six-oriented counting conventions are preserved; distinguish producer convention without treating the other representation as a physical discrepancy.'}
(dst/'comparison.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps(result,indent=2)[:2500])
