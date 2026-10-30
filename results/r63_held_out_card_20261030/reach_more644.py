"""Continuation of the bounded mechanical existence search; never a rate estimate.
Share action tables (or opening-letter tables) to preserve the literal opening.
"""
from study644 import *
from second599 import codec
from scipy.optimize import linear_sum_assignment
import numpy as np,copy

def solve(q,mode):
 lk=copy.deepcopy(q['left_key']);rk=copy.deepcopy(q['right_key']);ident=list(range(83))
 use=range(len(lk['read'])) if mode=='shared_actions' else sorted(set(q['left'][:24]))
 for a in use:rk['tapes'][a]=lk['tapes'][a];rk['actions'][a]=lk['actions'][a];rk['pair_orders'][a]=lk['pair_orders'][a]
 lp=codec({**lk,'deck':ident},q['left'])['out'];rp=codec({**rk,'deck':ident},q['right'])['out'];want=[True]*24+[not(t<4 or 8<=t<12) for t in range(25)];fixed={};rev={}
 for x,y,e in zip(lp,rp,want):
  if e:
   face=lk['deck'][x]
   if (y in fixed and fixed[y]!=face) or(face in rev and rev[face]!=y):return None,'equality_bijection_conflict'
   fixed[y]=face;rev[face]=y
 cost=np.zeros((83,83),dtype=int)
 for x,y,e in zip(lp,rp,want):
  if not e:cost[y,lk['deck'][x]]=1
 for y,face in fixed.items():cost[y,:]=1;cost[y,face]=0
 rr,faces=linear_sum_assignment(cost)
 if cost[rr,faces].sum():return None,'inequality_conflict'
 rk['deck']=faces.tolist();rk['output_class_F']=[rk['deck'][p] for p in rk['rail']]
 l=codec(lk,q['left'])['out'];r=codec(rk,q['right'])['out'];actual=[x==y for x,y in zip(l,r)]
 assert actual==want and codec(lk,l,True)['out']==q['left'] and codec(rk,r,True)['out']==q['right']
 for key in (lk,rk):
  assert sorted(key['deck'])==ident and key['d']==3 and not key['guard']
  for pairs,U in zip(key['tapes'],key['actions']):
   assert len(pairs)==6 and len(set(x for pair in pairs for x in pair))==12 and sum(a in key['rail'] for a,b in pairs)==3 and all((a in key['rail'])==(b in key['rail']) for a,b in pairs)
   T0=ident[:]
   for a,b in pairs:T0[a],T0[b]=T0[b],T0[a]
   assert U==[key['S'][p] for p in T0]
 assert all(x!=y for seq in (l,r) for x,y in zip(seq,seq[1:]))
 return {'left_key':lk,'right_key':rk,'left_plain':q['left'],'right_plain':q['right'],'left_cipher':l,'right_cipher':r,'book':q['book'],'trial':q['trial'],'changes':q['changes'],'equality_mask':actual,'alphabet_size':q['alphabet_size'],'construction_mode':mode},'constructed'

def run():
 clock('stage5_reach_continuation_before');initial=load(D/'CONSTRUCTIVE_REACH.json');save('CONSTRUCTIVE_REACH_FIRST128.json',initial);attempts=[];found=None;start=time.monotonic()
 for mode in ('shared_actions','shared_opening_actions'):
  for q in load(G/'reach_candidates.json'):
   found,status=solve(q,mode);attempts.append({'trial':q['trial'],'mode':mode,'status':status})
   if found:break
  if found:break
 if found:
  save('reach_witness.json',found,G)
  # Independent deck-array encoder and inverse-location decoder agree both ways.
  js="const fs=require('fs'),W=require(process.argv[1]),q=JSON.parse(fs.readFileSync(process.argv[2]));for(const s of ['left','right']){if(!W.same(W.M.codec(q[s+'_key'],q[s+'_plain']).out,q[s+'_cipher'])||!W.same(W.M.codec(q[s+'_key'],q[s+'_cipher'],true).out,q[s+'_plain']))throw Error('witness physical mismatch');}"
  subprocess.run(['node','--single-threaded','--v8-pool-size=1','-e',js,str(D/'worker621.cjs'),str(G/'reach_witness.json')],check=True,cwd=ROOT,env=env(),timeout=30)
 result={**initial,'found':found is not None,'all25_T1_ticks':found is not None,'common24_ciphertext_opening_enforced':True,'common24_opening_enforced':True,'additional_attempts':attempts,'continuation_seconds':time.monotonic()-start,'key_pair':'Legal R6d3 key pair with shared action tables or shared opening-letter tables; right deck assigned. No independent-prior or same-key claim.','independent_JS_and_Python_encode_decode':found is not None,'witness':pin(G/'reach_witness.json') if found else None}
 save('CONSTRUCTIVE_REACH.json',result);clock('stage5_reach_continuation_checkpoint');print('found',found is not None,'additional_attempts',len(attempts),flush=True)
if __name__=='__main__':run()
