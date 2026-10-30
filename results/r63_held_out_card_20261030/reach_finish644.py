from study644 import *
from second599 import codec
from scipy.optimize import linear_sum_assignment
import numpy as np

def run():
 clock('stage5_constructive_DFS_before');start=time.monotonic();previous=load(D/'CONSTRUCTIVE_REACH.json');save('CONSTRUCTIVE_REACH_FIXED_SOURCE.json',previous)
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'reach_dfs644.cjs'),str(G/'reach_dfs.json'),str(min(START.timestamp()+2700,time.time()+600))],check=True,cwd=ROOT,env=env(),timeout=650)
 q=load(G/'reach_dfs.json');w=q['found'];ok=False
 if w:
  lk=w['left_key'];rk=w['right_key'];cost=np.zeros((83,83),dtype=int)
  for y,x in w['forbidden']:cost[y,lk['deck'][x]]=1
  for y,x in w['mapping']:cost[y,:]=1;cost[y,lk['deck'][x]]=0
  rr,faces=linear_sum_assignment(cost);assert int(cost[rr,faces].sum())==0;rk['deck']=faces.tolist();rk['output_class_F']=[rk['deck'][p] for p in rk['rail']]
  l=codec(lk,w['left_plain'])['out'];r=codec(rk,w['right_plain'])['out'];want=[True]*24+[not(t<4 or 8<=t<12) for t in range(25)]
  assert [x==y for x,y in zip(l,r)]==want and codec(lk,l,True)['out']==w['left_plain'] and codec(rk,r,True)['out']==w['right_plain']
  assert all(x!=y for s in (l,r) for x,y in zip(s,s[1:]))
  for key in (lk,rk):
   assert sorted(key['deck'])==list(range(83)) and key['d']==3 and key['guard']==False
   for ps,U in zip(key['tapes'],key['actions']):
    assert len(ps)==6 and len(set(x for p in ps for x in p))==12 and sum(x in key['rail'] for x,y in ps)==3 and all((x in key['rail'])==(y in key['rail']) for x,y in ps)
    v=list(range(83))
    for x,y in ps:v[x],v[y]=v[y],v[x]
    assert U==[key['S'][p] for p in v]
  w.update(left_cipher=l,right_cipher=r,equality_mask=want);save('reach_witness.json',w,G)
  js="const fs=require('fs'),W=require(process.argv[1]),q=JSON.parse(fs.readFileSync(process.argv[2]));for(const s of ['left','right']){if(!W.same(W.M.codec(q[s+'_key'],q[s+'_plain']).out,q[s+'_cipher'])||!W.same(W.M.codec(q[s+'_key'],q[s+'_cipher'],true).out,q[s+'_plain']))throw Error('witness replay');}"
  subprocess.run(['node','--single-threaded','--v8-pool-size=1','-e',js,str(D/'worker621.cjs'),str(G/'reach_witness.json')],check=True,cwd=ROOT,env=env(),timeout=30);ok=True
 result={'found':ok,'all25_T1_ticks':ok,'common24_ciphertext_opening_enforced':ok,'seconds':time.monotonic()-start,'total_DFS_nodes':q['nodes'],'attempts':q['attempts'],'source':w['source_definition'] if w else 'No witness within bounded constructive search.','key_pair':'Shared legal R6d3 action tables, with different legal deck labelings. No independent-prior or same-key claim.','independent_JS_and_Python_encode_decode':ok,'prior_fixed_source_attempts_receipt':'CONSTRUCTIVE_REACH_FIXED_SOURCE.json','qualification':'Constructed source and right deck prove legal reachability only; no event-rate, calibrated prose-source support, same-key, or Eye-key claim.','witness':pin(G/'reach_witness.json') if ok else None}
 save('CONSTRUCTIVE_REACH.json',result);clock('stage5_constructive_DFS_checkpoint');print('found',ok,'nodes',q['nodes'],flush=True)
if __name__=='__main__':run()
