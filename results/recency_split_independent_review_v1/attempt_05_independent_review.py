import hashlib, importlib.util, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
BASE=ROOT/'results/recency_split_solver_v1/attempt_05'
SOURCE=BASE/'recency_split_solver_v1.py'; RESULT=BASE/'result.json'; CONTROLS=BASE/'controls.json'
sha=lambda b:hashlib.sha256(b).hexdigest()
start=json.loads((OUT/'attempt_05_REVIEW_STARTED.json').read_text(encoding='utf-8-sig'))
sraw=SOURCE.read_bytes(); rraw=RESULT.read_bytes(); craw=CONTROLS.read_bytes()
assert sha(sraw)==start['source_sha256_pinned']
assert sha(rraw)==start['result_sha256_pinned']
source=sraw.decode('utf-8-sig')
assert 'not an iff between x_A and the OR of interior variables' in source
assert 'remaining=cap-nodes' in source and 'if remaining<=0:' in source and "result['status']=='UNKNOWN'" in source
spec=importlib.util.spec_from_file_location('attempt_05_readonly',SOURCE)
mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
cap_tests=[]
for cap in (0,1,2,3):
    got=mod.solve_split([[0,1,0],[2,3,2]],range(4),cap=cap)
    assert got['nodes']<=cap, (cap,got)
    cap_tests.append({'cap':cap,'status':got['status'],'nodes':got['nodes'],'within_global_cap':got['nodes']<=cap})
assert cap_tests[0]['status']=='UNKNOWN' and cap_tests[0]['nodes']==0
assert cap_tests[1]['status']=='UNKNOWN' and cap_tests[1]['nodes']==1
assert cap_tests[2]['status']=='SAT' and cap_tests[2]['nodes']==2
controls=mod.exhaustive_controls()
record=json.loads(rraw); ctl=json.loads(craw)
assert controls['cases']==record['controls']['cases']==3536
assert controls['comparison']=='pass' and controls['cap_zero_status']=='UNKNOWN'
assert controls['one_node_global_cap_status']=='UNKNOWN' and controls['one_node_global_cap_nodes']==1
assert ctl['source_sha256']==start['source_sha256_pinned']
assert record['source_sha256']==start['source_sha256_pinned']
assert record['synthetic_plant']['nodes']<=500000 and record['synthetic_plant']['status']=='SAT'
review={'status':'PASS','source':{'sha256':sha(sraw),'result_sha256':sha(rraw),'controls_sha256':sha(craw)},
 'prose_review':'PASS: attempt_05 states both clause meanings accurately and explicitly rejects the earlier iff wording.',
 'cap_review':{'verdict':'PASS','checks':'All DPLL nodes are charged to one solve_split-wide budget; when no budget remains, or a DPLL subsearch returns UNKNOWN, search stops and returns UNKNOWN.',
  'trap_cap_tests':cap_tests,'independent_rerun_controls':controls},
 'saved_record_review':{'cases':record['controls']['cases'],'comparison':record['controls']['comparison'],
   'cap_zero':record['controls']['cap_zero_status'],'one_node_global_cap':[record['controls']['one_node_global_cap_status'],record['controls']['one_node_global_cap_nodes']],
   'plant_nodes':record['synthetic_plant']['nodes'],'plant_status':record['synthetic_plant']['status']},
 'limitations':['Review concerns synthetic solver logic and saved synthetic controls only.',
  'No actual/private/raw/ninth input or natural plaintext was opened.']}
with (OUT/'attempt_05_INDEPENDENT_REVIEW.json').open('x',encoding='utf-8',newline='\n') as f: json.dump(review,f,indent=2); f.write('\n')
completion={'status':'PASS','review_sha256':sha((OUT/'attempt_05_INDEPENDENT_REVIEW.json').read_bytes()),
 'review_source_sha256':sha(Path(__file__).read_bytes()),'started_sha256':sha((OUT/'attempt_05_REVIEW_STARTED.json').read_bytes())}
with (OUT/'attempt_05_REVIEW_COMPLETION.json').open('x',encoding='utf-8',newline='\n') as f: json.dump(completion,f,indent=2); f.write('\n')
print(json.dumps({'status':'PASS','attempt_05_source_sha256':sha(sraw),'source_result_pins_pass':'PASS','cap_tests':cap_tests,'control_cases':controls['cases'],'controls_comparison':controls['comparison']},indent=2))

