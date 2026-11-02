"""Finalize documentation, local-curve recount and compact generated manifest."""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common883 import *
import statistics
clock('finalize_before')
local=read(D/'LOCAL_DRIFT.json');checks=[]
for k in (8,12,16,27):
 name='pilot0';tr=read(G/'traces'/f'{name}_k{k}_annotated.json');samples=read(G/'curves'/f'{name}_k{k}.json')['samples'];curve=read(G/'local_curves'/f'{name}_k{k}.json')['curve']
 for lag in (1,8,16,32,64,128,200):
  v=[]
  for s in samples:
   if s['no_matching_completion']:continue
   detail=read(G/'wrong'/f'{name}_k{k}_s{s["sample"]}.json')
   if len(detail['positions'])<lag:continue
   cost=sum(math.log2(len(q['values'])) for q in tr['decisions'][s['decision']:] if q['events']<=s['start']+lag)
   v.append(detail['margin'][s['start']+lag-1]-cost)
  found=next((c for c in curve if c['lag']==lag),None)
  assert bool(v)==bool(found)
  if v:assert abs(statistics.mean(v)-found['net_bits'])<1e-9 and len(v)==found['live_samples']
 checks.append(dict(id=name,k=k,knots=7,recounted=True))
write(D/'LOCAL_DRIFT_RECOUNT.json',dict(passed=True,checks=checks,gate_unchanged=True))
path=ROOT/'notes/LANGUAGE_BEAM_20261102.md';s=path.read_text()
anchor='## Independent checks and label rebuild'
insert='''The protocol also requested a paired post-decision view. `LOCAL_DRIFT_KNOTS.csv` aligns each replay by characters after its wrong decision, subtracting only the true-path branch costs from that decision onward. Across supported lags this local net stays positive in **5/8, 3/8, 1/8 and 0/8 plants at k = 8, 12, 16 and 27**, respectively. These are different from the whole-prefix curves above: earlier shared-prefix decisions carry no local cost, and support ends when the wrong machine dies. Neither view is extrapolated past legality death. The local curve is descriptive arithmetic completed after the pilot stop, as requested prospectively in `PROTOCOL.md`; it was never a gate input or a reason to relax the floor. One plant per k was independently recounted at seven lag knots in `LOCAL_DRIFT_RECOUNT.json`.

'''
s=s.replace(anchor,insert+anchor)
s=s.replace('No tested k stays positive','No tested k has a whole-prefix curve that stays positive')
s=s.replace('log2of','log2 of').replace('lower1%','lower 1%').replace('about0.96','about 0.96').replace('imply99%','imply 99%').replace('At k8','At k = 8').replace('windows32/64/128','windows 32/64/128').replace('within200characters','within 200 characters').replace('Full1028-position','Full 1,028-position').replace('all200saved','all 200 saved').replace('Stage2build','Stage 2 build').replace('stage3full-path','stage 3 full-path').replace('stage4calibration','stage 4 calibration').replace('stage5main/wrong-language','stage 5 main/wrong-language').replace('stage6rung/nulls','stage 6 rung/nulls').replace('At k8/12/16/27','At k = 8/12/16/27')
path.write_text(s)
ledger=ROOT/'notes/IDEAS.md';s=ledger.read_text();s=s.replace('The drift curves never stayed positive at any tested unknown-rule count, so the beam search, comparison arm, wrong-language tests and null rung did not start.','The complete-prefix drift curves changed sign, while the full-message floor gate kept the beam search, comparison arm, wrong-language tests and null rung from starting.');ledger.write_text(s)
p=D/'REPRODUCE.md';s=p.read_text();s=s.replace('The original absolute start/deadline is retained;', 'For the descriptive post-decision table, run `local_drift883.py` with the same launcher, then `finish883.py` only when intentionally regenerating the report and manifest. The latter updates documentation and is not a search stage.\n\nThe original absolute start/deadline is retained;');p.write_text(s)
# Reconcile owned-file hash manifests after all numerical/diagnostic output is fixed.
files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and 'manifests' not in p.relative_to(G).parts and p.name not in ('close.log','finish.log')]
groups={}
for item in files:
 group=pathlib.Path(item['path']).relative_to(G.relative_to(ROOT)).parts[0];groups.setdefault(group,[]).append(item)
compact=[]
for group,items in sorted(groups.items()):
 mp=G/'manifests'/(group+'.json');write(mp,dict(files=items));compact.append(dict(group=group,count=len(items),total_bytes=sum(x['bytes'] for x in items),manifest=pin(mp)))
write(D/'GENERATED_MANIFEST.json',dict(groups=compact,count=len(files),total_bytes=sum(x['bytes'] for x in files),excluded_live_logs=['close.log','finish.log'],regeneration='REPRODUCE.md'))
f=read(D/'FINAL.json');f.update(local_drift_positive_plants_by_k=local['stays_positive_by_k'],k8_median_lag_range=[1,27],k8_min_died_by200_fraction=.965);write(D/'FINAL.json',f)
checkpoint('finalize_complete',candidate_label='BLIND',main_started=False)
