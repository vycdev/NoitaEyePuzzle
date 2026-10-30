#!/usr/bin/env python3
"""Post-exposure second H reducer and reproducible numerical prose."""
import collections,json,pathlib,statistics,sys
from recount import ARMS,FLOORS,SRC,digest,dump,maps
D=pathlib.Path(sys.argv[1]);rows=json.loads((D/'selected.json').read_text());metrics=json.loads((D/'metrics_256.json').read_text());ag=json.loads((D/'aggregate.json').read_text());candidate=json.loads((D/'candidate.json').read_text());intervals=json.loads((D/'paired_bootstrap.json').read_text())
# Independently group occurrence pairs; both sides must define one-to-one maps.
for q in rows:
 second=[]
 for h in q['H']:
  a=q['S'][h['i']][h['start']:h['end']];b=q['S'][h['j']][h['other_start']:h['other_end']];assert len(a)==len(b)==h['length'];pairs=set(zip(a,b));assert len({x for x,y in pairs})==len(pairs)==len({y for x,y in pairs});second.append(dict(pairs))
 assert second==maps(q['S'],q['H'])
manifest=json.loads((SRC/'GENERATED_MANIFEST.json').read_text())
for name in ('generated/main_bootstrap.json','generated/main_final.json'):
 x=next(v for v in manifest['files'] if v['path']==name);assert digest(SRC/name)=={k:x[k] for k in ('bytes','sha256')}
old=json.loads((SRC/'generated/main_final.json').read_text());dis=[]
for a in ('TC5','TC6','TC7'):
 if a!='TC7' and candidate['gates'][a]!=old['gates'][a]:dis.append([a,'gates'])
 for k in FLOORS:
  x=candidate['floor_tests'][a+':'+k];y=old['comparisons'][a]['floor_tests'][k]
  for n in ('positive','negative','ties','p','Holm_p'):
   if abs(x[n]-y[n])>1e-9:dis.append([a,k,n,x[n],y[n]])
 x=candidate['S2_tests'][a];y=old['comparisons'][a]['S2_lift']
 for n in ('positive','negative','ties','p','Holm_p'):
  if abs(x[n]-y[n])>1e-9:dis.append([a,'S2',n,x[n],y[n]])
assert not dis
# The frozen gate renderer lacked an explicit missing-value veto: check it separately.
missing={a:sum(r['E8'] is None for r in metrics if r['id']==a) for a in ARMS};assert not any(missing.values())
by={(r['id'],r['trial']):r for r in metrics};trials=list(dict.fromkeys(r['trial'] for r in metrics));lines=['# Numerical recount','', 'Floor order: passages / extras / signed offsets / closure / noncommutation / triangle. Counts are hits, not exact closure sizes.','','| Arm | Control | Language | Six floor hits | Joint | Median S2 | Median E8 |','|---|---|---|---|---:|---:|---:|']
for a in ARMS:
 for ctrl in ('','_NULL'):
  for language in ('all','en','fi'):
   z=ag[a+ctrl][language]; vals='/'.join(str(z['six'][k]) for k in FLOORS);e=z['E8_median'];lines.append(f"| {a} | {'null' if ctrl else 'original'} | {language} | {vals} | {z['joint']} | {z['S2_median']:.1f} | {e:.6f} |")
lines+=['','Paired original-minus-own-null differences: median S2 and E8 difference are differences of medians; floor and joint differences are paired hit-rate differences. 95% intervals use saved whole-group draws.','','| Arm | S2 Δ [95% interval] | E8 Δ [95% interval] | Six hit-rate Δ | Joint Δ [95% interval] |','|---|---:|---:|---|---:|']
for a in ARMS:
 x=ag[a]['all'];y=ag[a+'_NULL']['all'];i=intervals[a];floors='/'.join(f"{(x['six'][k]-y['six'][k])/32:+.3f}" for k in FLOORS);s=x['S2_median']-y['S2_median'];e=x['E8_median']-y['E8_median'];j=(x['joint']-y['joint'])/32
 lines.append(f"| {a} | {s:+.3f} [{i['S2'][0]:+.3f}, {i['S2'][1]:+.3f}] | {e:+.4f} [{i['E8'][0]:+.4f}, {i['E8'][1]:+.4f}] | {floors} | {j:+.3f} [{i['joint'][0]:+.3f}, {i['joint'][1]:+.3f}] |")
lines+=['','The full floor-specific paired intervals and test inputs are in paired_bootstrap.json and candidate.json.','','The 18 floor Holm-adjusted p-values all equal 1. The three S2 Holm-adjusted p-values are TC5 0.000000369502, TC6 0.0000193012 and TC7 0.0120598. TC5 and TC6 pass each reconstructed candidate gate in this finite saved cohort.']
(D/'numerical.md').write_text('\n'.join(lines)+'\n');dump(D/'supplement.json',{'second_H_maps':len(rows),'missing_E8_originals':missing,'historical_gate_and_Holm_discrepancies':dis,'draws_authenticated':True,'status':'PASS','phase':'post-exposure'})
