#!/usr/bin/env python3
"""Demonstrate underdetermined ordering without scoring or retaining any query identities."""
import json,random
from pathlib import Path
b=Path('/Users/vycdev/code/NoitaEyePuzzle-lane13/results/continuous_directional_score_capability_20261029');inputs=json.loads((b/'INPUTS.json').read_text());split=json.loads((b/'SPLITS.json').read_text());q=set(split['query']); buckets={(c,l):[] for c in ('tb3','q4','o3') for l in ('en','fi')}
for line in open(inputs['cache']['path']):
 x=json.loads(line);co=x.get('cohort');u=x.get('uid');lang=x.get('language')
 if u in q:buckets[('tb3',lang)].append(u)
 elif co=='marathon13|screen|Q4|original':buckets[('q4',lang)].append(str(x['trial']))
 elif co=='aux155|O3':buckets[('o3',lang)].append(str(x['trial']))
results={}
for k,items in buckets.items():
 a=sorted(items);forward=random.Random(215000002).sample(a,32);reverse=random.Random(215000002).sample(a[::-1],32)
 results['|'.join(k)]={'population':len(a),'each_sample':32,'intersection':len(set(forward)&set(reverse)),'identical':set(forward)==set(reverse)}
assert all(not r['identical'] for r in results.values())
p=Path(__file__).resolve().parent/'IDENTITY_AMBIGUITY.json';p.write_text(json.dumps({'explanation':'Illustrative forward/reverse population order with the same seed and sample size; neither is asserted to be the historical algorithm. No identities or scores retained.','strata':results},indent=2)+'\n');print(json.dumps(results,indent=2))
