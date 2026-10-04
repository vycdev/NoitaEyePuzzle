"""Independent planted-witness check and same-solver cap reproduction, synthetic only."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

BASE=Path('scratch/variable_units_fullsize_control_v1')
SOLVER=Path('scratch/variable_units_model_gap_v1/source_csp.py')
OUT=Path('scratch/variable_units_fullsize_root_audit_v1')


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,value):
    with p.open('x',encoding='utf-8',newline='\n') as f:
        json.dump(value,f,indent=2)
        f.write('\n')


OUT.mkdir(exist_ok=False)
save(OUT/'STARTED.json',{'source_sha256':sha(Path(__file__)),
     'solver_sha256':sha(SOLVER),'synthetic_case_sha256':sha(BASE/'synthetic_case.json'),
     'scope':'Independent literal witness verification, then reproduction using the same solver, not an independent solver.',
     'max_unit_length':3,'node_cap':200000,'puzzle_input_read':False})
c=json.loads((BASE/'synthetic_case.json').read_text(encoding='utf-8'))
k=dict(c['key'])
checks={
 'all_unit_lengths_1_to_3':all(1<=len(s)<=3 for s in k.values()),
 'unit_alphabet':all(set(s)<=set(c['alphabet']) for s in k.values()),
 'all_83_labels':set(k)==set(range(83)),
 'exact_plaintexts':all(''.join(k[x] for x in body)==plain for body,plain in zip(c['cipher_bodies'],c['plaintext_bodies'])),
 'exact_offsets':all(c['source_text'][pos:pos+len(plain)]==plain for pos,plain in zip(c['known_source_offsets'],c['plaintext_bodies'])),
 'lengths':list(map(len,c['cipher_bodies']))==[98,102,117,101,136,123,118,119],
 'no_adjacent_repeat':all(a!=b for body in c['cipher_bodies'] for a,b in zip(body,body[1:])),
 'first_body_prefix_coverage':set(c['cipher_bodies'][0][:83])==set(range(83)),
 'source_length':len(c['source_text'])==2182}
if not all(checks.values()):raise ValueError('invalid plant')
sys.setrecursionlimit(5000)
spec=importlib.util.spec_from_file_location('finite_source_matcher',SOLVER)
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
got=module.solve(c['cipher_bodies'],[c['source_text']]*8,3,200000)
if got['status']!='UNKNOWN_NODE_CAP' or got['nodes']!=200000 or got['key'] is not None:
    raise ValueError('failed cap reproduction')
result={'status':'PASS','literal_witness_checks':checks,'same_solver_reproduction':got,
        'alphabet_size':len(c['alphabet']),'documentation_correction':'The literal alphabet has23 letters, not24; the frozen literal is unchanged.',
        'eye_inference':'NONE','scope':'Synthetic capability failure at specified cap; known plant remains valid.'}
save(OUT/'result.json',result)
print(json.dumps(result))
