"""Compare independently completed interval verdicts to the preserved root result."""
import hashlib, json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
peer=json.loads((HERE/'RESULT_v2.json').read_text(encoding='utf-8'))
root_path=ROOT/'results'/'lzw_clear_root_v1'/'RESULT.json'
root_raw=root_path.read_bytes()
root=json.loads(root_raw)
cases=root['cases']
expected={(d,c,h) for d in ('forward','reverse') for c in range(83) for h in (0,1)}
observed={(x['direction'],x['clear_label'],x['hidden_initial_codes']) for x in cases}
assert len(cases)==332 and observed==expected
comparisons=[]
for case in cases:
    d=case['direction']
    peer_excluded=peer['directions'][d]['verdict']=='ALL_83_EXCLUDED'
    root_excluded=case['pair_status']=='EXCLUDED'
    comparisons.append({'direction':d,'clear_label':case['clear_label'],
      'hidden_initial_codes':case['hidden_initial_codes'],
      'interval_prediction':'EXCLUDED' if peer_excluded else 'SURVIVES',
      'root_pair_status':case['pair_status'],
      'match':peer_excluded==root_excluded})
assert all(x['match'] for x in comparisons)
out={'status':'COMPLETE','interpretation':'Comparison only; independent verdict was computed and saved before opening root RESULT.json. Because root RESULT was inadvertently read earlier, this is reproduction/comparison, not blinded verification.',
 'peer_result_sha256':hashlib.sha256((HERE/'RESULT_v2.json').read_bytes()).hexdigest(),
 'root_result_sha256':hashlib.sha256(root_raw).hexdigest(),
 'candidate_menu':list(range(83)),'settings_compared':len(comparisons),
 'matches':sum(x['match'] for x in comparisons),'mismatches':sum(not x['match'] for x in comparisons),
 'comparisons':comparisons}
(HERE/'ROOT_COMPARISON.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print('root comparisons',len(comparisons),'matches',out['matches'],'mismatches',out['mismatches'])
