import copy,json,datetime
from pipeline696 import block
from coordinates696 import dense
S=[list(range(83)) for _ in range(9)]
p=lambda arm:{'trial':5,'id':arm,'control':False,'null':arm=='R_6_3','pt':[[1]],'source_hash':'x','language':'en','book':{'id':1400},'key':{'id':arm,'kind':'RAIL' if arm=='R_6_3' else 'K0','deck':[1,2]},'S':S,'H':[]}
pair=[p('R_6_3'),p('K0')]
a=block(pair);assert len(a)==2

def bad(s,h):
 x=dense(s,h);x['C6_num']+=1;return x
try:block(pair,coord=bad);raise AssertionError('reducer mutant escaped')
except ValueError:pass
for mutation in ('missing','duplicate','swap','source'):
 q=copy.deepcopy(pair)
 if mutation=='missing':q.pop()
 elif mutation=='duplicate':q.append(copy.deepcopy(q[0]))
 elif mutation=='swap':q[0]['id'],q[1]['id']=q[1]['id'],q[0]['id']
 else:q[1]['pt']=[[2]]
 try:block(q);raise AssertionError('identity mutant escaped '+mutation)
 except ValueError:pass
open('results/r63_english_outlier_leverage_redteam_20261030/BLOCK_CONTROLS.json','w').write(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PARTIAL','actual_packet_pipeline_mutants':['reducer','missing','duplicate','legal_role_swap','source_pair'],'limitation':'This synthetic block has no nontrivial passage graph or physical replay; independent report/bootstrap replay remains.'},indent=2)+'\n')
print('PASS packet-path injection')
