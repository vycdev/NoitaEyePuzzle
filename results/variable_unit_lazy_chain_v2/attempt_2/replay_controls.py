import contextlib,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));import lazy_solver
x=json.loads(Path('results/variable_unit_bidirectional_calibration_v1/controls.json').read_text(encoding='utf-8'))
if len(x['oracle_cases'])!=180:raise SystemExit('control count mismatch')
for i,c in enumerate(x['oracle_cases']):
 with open(Path(__file__).parent/'controls_solver.log','a',encoding='utf-8') as log,contextlib.redirect_stdout(log):r=lazy_solver.solve(c['bodies'],c['texts'],c['max_unit_length'],node_cap=200000)
 exp='MATCHED_FINITE_SOURCE' if c['expected_match'] else 'EXCLUDED_FINITE_SOURCE'
 if r['status']!=exp:raise SystemExit(f'control {i}: {r["status"]} expected {exp}')
 lazy_solver.verify(c['bodies'],c['texts'],r,c['max_unit_length'])
out={'status':'PASS','count':180,'recorded_expected_statuses_matched':True,'all_returned_matches_literal_verified':True}
Path(__file__).parent.joinpath('controls_replay_summary.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(out))
