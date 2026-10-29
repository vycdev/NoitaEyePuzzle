#!/usr/bin/env python3
import json
from pathlib import Path
P=Path(__file__).resolve().parent
z=json.loads((P/'FRESH_MAIN_TABLE.json').read_text());intervals=json.loads((P/'INTERVALS.json').read_text());power=json.loads((P/'POWER.json').read_text())
rows=[]
for reader in ['LF4','LF3','K0']:
 for cell in ['k0','k1','k2','k3','k4','fixed2','free_text']:
  q=[v for v in z['cells'] if v['reader']==reader and v['cell']==cell];assert sum(v['n'] for v in q)==2000
  if cell=='k0':assert all(v['any13']==v['n'] and v['mask']==v['return13']==0 and not v['spectrum'] for v in q)
  rows.append('| '+reader+' | '+cell+' | '+' | '.join(str(sum(v[f] for v in q)) for f in ['mask','any13','return13'])+' |')
i=next(x for x in intervals['events'] if x['reader']=='LF4' and x['cell']=='k2' and x['event']=='any13');mask=next(x for x in intervals['events'] if x['reader']=='LF4' and x['cell']=='k2' and x['event']=='mask')
text='''# Step 339 fresh-cohort pre-comparison report

No readable Eye text was sought or appeared. The pilot had 128 matched replicates (2,688 physical pairs), the main 2,000 (42,000 pairs), 1,000 per language. Every tick passed the exact guarded equality check and every body was independently decoded and re-emitted with an inverse-location representation. The shared source/key factory limits implementation independence; the historical producer had already been opened in the earlier phase, so this cohort is fresh but not producer-blind.

The frozen LF4–LF3 length-four contrast used whole-replicate language-stratified resampling and a two-sided paired sign-randomization test: '''+str(power['passing_draws'])+'''/1000 resamples passed, estimated power '''+str(power['power'])+''', Monte Carlo interval '''+str(power['power_95_monte_carlo_interval'])+'''. Each test used 1,999 null sign samples, plus-one p with resolution .0005 and ties counted as extreme; alpha .01. Tied observed bootstrap statistics: '''+str(power['bootstrap_ties'])+'''; equal-to-observed null statistics across all resamples: '''+str(power['null_ties'])+'''. Pilot k0 was exact. Power depends on pilot representativeness and conditional reader-label exchangeability.

| Reader | Cell | Exact mask | Any13 | Return13 |
|---|---|---:|---:|---:|
'''+ '\n'.join(rows)+'''\n
Each row has n=2,000; the 24-character opening precedes the any13 window, and return13 starts after the first output difference. k0 has any13=2000, return13=0 and no complete inequality bursts. LF4 k2 any13 is '''+str(sum(i['counts']))+'''/2000, balanced 95% conservative interval '''+str(i['balanced_95_conservative'])+'''. LF4 k2 exact mask is '''+str(sum(mask['counts']))+'''/2000, balanced 95% conservative interval '''+str(mask['balanced_95_conservative'])+'''. Per-language counts and complete burst spectra are in FRESH_MAIN_TABLE.json; pointwise whole-replicate bootstrap uncertainty and event intervals are in INTERVALS.json. Zero masks at 2,000 cannot validate the historical 20,000-sample resolution.

The initial wrong-prior records, late statistics freeze and historical-code exposure remain preserved. This fresh run supplies no Eye likelihood, classifier, cipher exclusion, recovery-gate credit or family promotion.
'''
(P/'PRECOMPARISON.md').write_text(text)
