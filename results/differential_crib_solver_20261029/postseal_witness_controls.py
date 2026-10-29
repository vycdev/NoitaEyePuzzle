"""After sealed pilot failure only: check its revealed complete witnesses."""
from model import *
from solver import solve
assert ROOT.joinpath('N11_RESULT.json').exists()
clock('before_postseal_supplied_witness_controls')
answers=json.loads(ROOT.joinpath('generated/N11_answers.json').read_text());rows=[]
for i in range(4):
 packet=json.loads(ROOT.joinpath(f'generated/N11_{i}_plant_input.json').read_text());truth=answers[packet['id']]
 packet['plaintext']=truth['plaintext'];out=solve(packet,15,known_actions=truth['key'])
 assert out.get('physical_reencrypt'),out
 assert structure(out['key'])==structure(truth['key'])
 rows.append({'plant':packet['id'],'status':out['status'],'seconds':out['solve_seconds'],'supplied_text_and_actions':True,'same_frozen_encoding_feasible':True})
save('POSTSEAL_WITNESS_CONTROLS.json',{'verdict':'PASS','rows':rows,'recovery_credit':0,'note':'Diagnostic after every unknown output was sealed; no rerun, hint, solver change or regrading of failed pilot.'})
clock('postseal_supplied_witness_checkpoint');print(json.dumps(rows))
