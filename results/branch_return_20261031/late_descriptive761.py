print('LATE_DESCRIPTIVE761',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common761 import *
clock('late_descriptive_before',delivery=True)
rows=list(stream(G/'saved_rows.jsonl'));blind=load(P/'MACHINE_BLIND.json');extra={}
for arm in('K0','K0_LOW','R_6_3'):
 v=[r for r in rows if r['arm']==arm];z={}
 for tag in('all','24-27','28-35','36+'):
  rates={}
  for rel in('same','cross'):
   hits=sum(r['windows'][rel][tag]['detected']for r in v);n=sum(r['windows'][rel][tag]['total']for r in v);rates[rel]=hits/n if n else None
  z[tag]=dict(pooled_detection_rates=rates,pooled_same_minus_cross=rates['same']-rates['cross']if all(x is not None for x in rates.values())else None,paired_trial_median_gap=blind['arms'][arm]['by_length'][tag]['same_minus_cross'])
 extra[arm]=z
save('MACHINE_BLIND_POOLED_LATE_DESCRIPTIVE.json',dict(status='LATE_DESCRIPTIVE',arms=extra,qualification='Pooled window ratios complement the frozen whole-trial median-gap definition. No label, gate or cohort setting changes. Windows within a trial are dependent.'))
# Rebuild this late table from saved rows in another empty destination, canonically.
d=G/'late_empty';d.mkdir(exist_ok=True);save('MACHINE_BLIND_POOLED_LATE_DESCRIPTIVE.json',dict(status='LATE_DESCRIPTIVE',arms=extra,qualification='Pooled window ratios complement the frozen whole-trial median-gap definition. No label, gate or cohort setting changes. Windows within a trial are dependent.'),d);assert objsha(load(d/'MACHINE_BLIND_POOLED_LATE_DESCRIPTIVE.json'))==objsha(load(P/'MACHINE_BLIND_POOLED_LATE_DESCRIPTIVE.json'))
clock('late_descriptive_checkpoint',delivery=True)
