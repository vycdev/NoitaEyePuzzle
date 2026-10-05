"""Cross-body inconsistency and endpoint controls for the frozen source matcher."""
import hashlib
import json
from pathlib import Path
import variable_unit_source_search as solver

OUT=Path('results/variable_unit_adversarial_controls_v1')


def save(path,obj):
    with path.open('x',encoding='utf-8',newline='\n') as f:
        json.dump(obj,f,indent=2);f.write('\n')


OUT.mkdir(exist_ok=False)
save(OUT/'STARTED.json',{'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
 'solver_sha256':hashlib.sha256(Path(solver.__file__).read_bytes()).hexdigest(),
 'tests':['three-body odd-cycle over source ABA','last legal source placement with repeated F'],
 'width_cap':3,'node_cap':200000,'synthetic_only':True})
# Each label appears first in one body and second in another. These positions
# restrict each shared unit to A or B; an adjacent pair must differ. The three
# constraints form an odd cycle, so no common key exists although domains survive.
bodies=[[0,1],[1,2],[2,0]];texts=['ABA']*3
negative=solver.solve(bodies,texts,3,200000)
if negative['status']!='EXCLUDED_FINITE_SOURCE' or any(v!=2 for v in negative['domain_sizes'].values()):
    raise ValueError('shared-key inconsistency control')
if negative['nodes']==0:raise ValueError('expected nontrivial search after local domains')
positive=solver.solve([[0,0]],['ABCDEFF'],3,200000)
solver.verify([[0,0]],['ABCDEFF'],positive)
if positive['status']!='MATCHED_FINITE_SOURCE' or positive['key']!={0:'F'} or positive['placements']!={0:(5,7)}:
    raise ValueError('final-offset control')
save(OUT/'result.json',{'status':'PASS','global_inconsistency':negative,'final_offset_positive':positive,
 'scope':'Exact shared-key consistency and last legal start/end handling; synthetic only.'})
print(json.dumps({'status':'PASS','negative_nodes':negative['nodes'],'last_offset':positive['placements']}))
