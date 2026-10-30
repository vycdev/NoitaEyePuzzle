#!/usr/bin/env python3
"""Use saved paired interval endpoints; no resampling or fresh cases."""
import json,pathlib
D=pathlib.Path(__file__).resolve().parent
old=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/structured_key_dose_frontier_20261030')
rows=json.loads((D/'generated/v2/full/rows.json').read_text());sel=json.loads((old/'SELECTION.json').read_text());power=json.loads((old/'POWER.json').read_text());checks={}
for arm,s in sel['screen'].items():
 q=rows[arm];checks[arm]={'E8':q['E8_median']<=.30,'S2':q['S2_median']<=150,'triangle':q['floor_hits']['triangle_agreements']>=3,'below_own_null':s['arm_minus_null_E8']['bootstrap95'][1]<0}
 assert checks[arm]==s['checks']
eligible=[k for k,v in checks.items() if all(v.values())];assert eligible==sel['eligible_ignoring_power']==[]
assert rows['K0']['joint']==power['K0_joint']==1 and power['checks']['K0_joint']==False and sel['selected']==[] and not sel['power_pass']
res={'eligible_ignoring_power':eligible,'selected':[],'K0_joint':1,'power_stop':True,'checks':checks,'null_contrast_source':'historically saved paired interval upper endpoints, no new bootstrap','historical_power_other_checks':'read from authenticated POWER.json; not independently rerun'}
(D/'generated/v2/comparison/selection.json').write_text(json.dumps(res,indent=2,sort_keys=True)+'\n')
