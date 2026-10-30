"""Pre-pilot final-domain audit; preserves initial nominal-label fixtures."""
from common742 import *
import shutil

def main():
 clock('stage2_final_domain_before');assert read(D/'controls.json')['status']=='PASS'
 archive=G/'first_attempt_controls';archive.mkdir()
 for name in ['UNSAT_CONTROLS.json','FAULT_CONTROLS.json','PIPELINE_CONTROLS.json']:
  shutil.copyfile(D/name,archive/name)
 calls=G/'calls'
 for f in calls.glob('proved_unsat_*'):shutil.copyfile(f,archive/f.name)
 oldsource=G/'controls742.first_attempt.py'
 save(D/'PRE_PILOT_DOMAIN_REPAIR.json',{'kind':'control-fixture coverage logic fix 1','timing':'before first pilot','old_source_sha256':sha(oldsource),'old_receipts':[{'path':str(p.relative_to(D)),'sha256':sha(p)} for p in sorted(archive.iterdir()) if p.is_file()],'issue':'Initial full-size negative fixtures used nominal label names outside 0..82. The relaxation depends only on equality, and values were correct, but full-size control coverage must use the physical label range. The gap-boundary faulty-consumer fixture is likewise normalized.','action':'replace eight negative fixtures with seeded uniform 83-label blocks having two specified gap3 root edges; re-run all native negatives, all seven faulty consumers and real pipeline adapters before pilot','wrong_solver_value':False,'legal_key_excluded':False})
 # Future reproduction must use the exact final legal-domain fixtures.
 p=D/'controls742.py';s=p.read_text();old="""  S=[];offset=10000*i
  for length in LENGTHS:S.append(list(range(offset,offset+length)));offset+=length
  S[0][3]=S[0][0];S[1][3]=S[1][0]
""";new="""  S=json.loads(json.dumps(read(G/'blocks.json')[16+i]['S']))
  S[0][:4]=[0,2,3,0];S[1][:4]=[1,4,5,1]
  for body in S:
   for j in range(1,len(body)):
    if body[j]==body[j-1] and j not in (3,):body[j]=(body[j]+1)%83
""";assert old in s;s=s.replace(old,new);p.write_text(s)
 rr=read(D/'REPAIRS.json');rr.append({'phase':'before pilot','kind':'control fixture domain coverage fix 1','receipt':'PRE_PILOT_DOMAIN_REPAIR.json','wrong_solver_value':False,'legal_key_excluded':False});save(D/'REPAIRS.json',rr)
 # Module is imported only after source normalization.
 from controls742 import fault_controls,pipeline_controls
 from check742 import witness_extension,check
 controls=[]
 for i in range(8):
  S=json.loads(json.dumps(read(G/'blocks.json')[16+i]['S']));S[0][:4]=[0,2,3,0];S[1][:4]=[1,4,5,1]
  for body in S:
   for j in range(1,len(body)):
    if body[j]==body[j-1] and j!=3:body[j]=(body[j]+1)%83
  assert list(map(len,S))==LENGTHS and all(0<=v<83 for body in S for v in body)
  q={'cell':CELLS[i%3],'A':41,'gap':12,'S':S};es=[call(q,'proved_unsat_'+str(i),e,10) for e in ['cp','cnf']]
  assert all(e['status']=='UNSAT' for e in es)
  controls.append({'id':i,'cell':q['cell'],'physical_label_range':True,'proof':'two distinct root edges (labels0,1), each gap3 earlier index0, violates sibling distinctness','encoders':es})
 save(D/'UNSAT_CONTROLS.json',controls);plants=read(G/'plants.json')
 for q in plants:
  assert all(0<=v<83 for body in q['S'] for v in body);assert witness_extension(q)
 bad=json.loads(json.dumps(plants[0]));bad['S'].pop();assert not check(bad)
 bad=json.loads(json.dumps(plants[0]));bad['S'][0].pop();assert not check(bad)
 fault_controls(plants)
 (G/'fixtures').rename(G/'fixtures_first_attempt');pipeline_controls()
 # Public action legality, exact crossing and A41/A42 boundary, all 40 cells.
 rows=[]
 for cell in read(G/'geometry.json'):
  us=cell['actions'];count=0
  for a,pair in enumerate(us):
   for u in pair:
    assert sorted(u)==list(range(83));t=[(x-1)%83 for x in u];assert t[82]==82
    assert all(t[x]<82 and t[x]%2==x%2 for x in range(82));assert u[82]==0
    assert all(u[2*b]!=2*a for b in range(41));count+=1
   if a>=3:assert pair[0]!=pair[1]
  assert us[0][0][82]==0
  rows.append({'cell':cell['id'],'public_actions_checked':count,'rail_crossing':True,'A41_legal':True,'A42_anchor0_illegal':True})
 save(D/'THEOREM_CONTROLS.json',{'status':'PASS','rows':rows,'actions':sum(r['public_actions_checked'] for r in rows)})
 summary=read(D/'controls.json');summary.update(final_physical_label_domain_audit=True,final_replay_receipt='PRE_PILOT_DOMAIN_REPAIR.json',rail_action_checks=3280);save(D/'controls.json',summary)
 checklist=read(D/'CONTROL_CHECKLIST.json');checklist['items'].append({'name':'all40 cell action legality/crossing/A41 embedding boundary','class':'VERDICT','status':'DONE','receipt':'THEOREM_CONTROLS.json'})
 for item in checklist['items']:
  if item['class']=='VERDICT':item['receipt_sha256']=sha(D/item['receipt'])
 save(D/'CONTROL_CHECKLIST.json',checklist);clock('stage2_final_checkpoint')
if __name__=='__main__':main()
