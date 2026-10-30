#!/usr/bin/env python3
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import json,csv,hashlib
from pathlib import Path
r=Path(__file__).resolve().parent;g=r/'generated';b=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon25_two_sided_returns_20261030');ref=Path('/Users/vycdev/code/NoitaEyePuzzle-lane7/results/saved_cohort_pilot_window_table_20261030')
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads((b/'GENERATED_MANIFEST.json').read_text());p=b/'generated/pilot_scores.jsonl';matches=[x for x in m['files'] if x['path']==str(p)];assert len(matches)==1 and h(p)==matches[0]['sha256'] and p.stat().st_size==matches[0]['bytes']
cs=json.loads((g/'counts/426_counts.json').read_text());ids={c['trial'] for c in cs};scores={}
for line in p.open():
 x=json.loads(line)
 if x.get('id')=='K0' and x.get('stage')=='pilot' and x.get('control') is False:
  assert x['trial'] in ids and x['trial'] not in scores;scores[x['trial']]=x
assert set(scores)==ids
cases={int(x['trial']):x for x in csv.DictReader((b/'PILOT_CASES.csv').open()) if x['id']=='K0' and x['control']=='False'};assert set(cases)==ids
for c in cs:
 x=scores[c['trial']];q=cases[c['trial']];assert x['language']==c['language']==q['language'];assert x['S2']==c['S2']==int(q['S2']);assert abs(x['E8']-c['E8'])<1e-9 and abs(float(q['E8'])-c['E8'])<1e-9;assert x['lag_counts']==c['lag_counts'] and x['opportunities']==c['opportunities']
for left,right in [('counts','rebuild_counts'),('report','rebuild_report')]:
 a={p.name:h(p) for p in (g/left).iterdir()};d={p.name:h(p) for p in (g/right).iterdir()};assert a==d
items=json.loads((ref/'GENERATED_MANIFEST.json').read_text())['files'];want=[ref/'generated/sealed'/f'{s}_{l}_draws.jsonl' for s in (370,393,381) for l in ('construction','validation')]
for p in want:
 matches=[x for x in items if x['path']==str(p.relative_to(ref))];assert len(matches)==1 and matches[0]['sha256']==h(p) and matches[0]['bytes']==p.stat().st_size
result={'pilot_score_and_csv_agreement':len(cs),'integers_and_opportunities':'exact','E8_tolerance':1e-9,'rebuild_counts_files':len(list((g/'counts').iterdir())),'rebuild_report_files':len(list((g/'report').iterdir())),'byte_equal':True,'426_score_sha256':h(b/'generated/pilot_scores.jsonl'),'422_draw_pins':{str(p):h(p) for p in want}}
(r/'VERIFICATION.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
