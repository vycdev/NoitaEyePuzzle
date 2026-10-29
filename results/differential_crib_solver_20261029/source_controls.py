from model import *
from solver import solve
clock('before_source_encoding_controls')
truth=json.loads(ROOT.joinpath('generated/control_answers.json').read_text());rows=[]
for name,packetname,key,pt in [
 ('same_source_wrong_key','same_source_wrong_key',truth['wrong_key'],truth['base']['plaintext']),
 ('no_edit','no_edit',truth['no_edit']['key'],truth['no_edit']['plaintext'])]:
 packet=json.loads(ROOT.joinpath('generated/control_'+packetname+'.json').read_text());packet['plaintext']=pt
 out=solve(packet,15,known_actions=key);assert out.get('physical_reencrypt'),out
 assert structure(out['key'])==structure(key)
 rows.append({'control':name,'status':out['status'],'solve_seconds':out['solve_seconds'],'supplied_text_and_actions':True,'exact_source_structure_feasible':True})
save('SOURCE_ENCODING_CONTROLS.json',{'verdict':'PASS','rows':rows,'note':'Both are positive feasibility witnesses. No null rejection can be inferred from them.'})
z=json.loads(ROOT.joinpath('CONTROLS_PASS.json').read_text());z['source_encoding_controls']=rows;save('CONTROLS_PASS.json',z)
clock('stage2_source_encoding_checkpoint');print(json.dumps(rows))
