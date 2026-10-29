#!/usr/bin/env python3
"""Post-seal JSON-normalized witness and independent historical adapter audit."""
from pathlib import Path
import json,sys,hashlib
import study,finalize
R=Path(__file__).parent
p=R/'generated/main'; raw=study.verify(p,study.ids(study.PAIRS,[0,1,2])); assert (p/'witnesses.json').read_bytes()==study.canonical(finalize.witnesses(raw))
old=Path('results/sparse_chart_theory_independent_20261029'); oldraw=json.loads((old/'main.json').read_text()); oldcomp=json.loads((old/'comparison.json').read_text()); table=json.loads((p/'table.json').read_text()); checks=[]
for k in range(3):
 a=next(c for c in raw if study.identity(c)==(7,3,k,'physical',1)); b=next(c for c in raw if study.identity(c)==(7,3,0,'physical',1)); q=oldraw[k]; z=next(c for c in table if c['id']==[7,3,k,'physical',1]); m=oldcomp['measures'][k]
 checks.append({'k':k,'denominator_keys_words':(a['den']==q['denominator'] and a['keys']==q['keys'] and a['words']==q['short_words']), 'all_34_survival_sums': [x[0] for x in a['sums']]==q['survival_sums'], 'all_34_occupancy_difference_sums':[[a['sums'][t][j]-b['sums'][t][j]*a['den'] for j in range(1,4)] for t in range(34)]==q['occupancy_sums'], 'all_34_survival_fractions':z['survival']==m['survival_by_tick'], 'all_32_occupancy_change_fractions':z['changes']==m['delta_by_lag'], 'early_late_mean':z['early']==m['early_delta'] and z['late']==m['late_delta'] and z['mean_lengths']==m['mean_survival']})
assert all(all(v for key,v in x.items() if key!='k') for x in checks)
result={'old_files_sha256':{f:hashlib.sha256((old/f).read_bytes()).hexdigest() for f in ['main.json','comparison.json']},'checks':checks,'normalized_witnesses_pass':True,'warning':'Frozen verify_witnesses compares JSON arrays against Python tuples and fails on disk; pilot tested in-memory witnesses only. Post-seal canonical-byte audit passes.'}
(R/'HISTORICAL_COMPARISON.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps(result))
