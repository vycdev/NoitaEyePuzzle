import sys;sys.dont_write_bytecode=True
from cl1031_calls import *
import numpy as np

def main():
 clock('postseal_anatomy_start');f=read(R/'LADDER1031.json');assert f['status']!='RUNNING';model=np.fromfile(H13/'generated/models/A27_order5.bin',dtype='<f4');powers=[27**j for j in range(6)];off=[0]*6
 for n in range(2,6):off[n]=off[n-1]+powers[n-1]
 def score(p,w,q):
  if sorted(q)!=list(range(83)):return None
  actions=physical_actions(83,27,w);depth=correct=0;lp=0.;perbody=[]
  for b,ct in enumerate(p['ct']):
   pos=list(q);ctx=h=0;decoded=[]
   for t,label in enumerate(ct):
    site=pos[label]
    if site>=81 or site%3:break
    a=site//3
    if t<len(p['cr'][b])and a!=p['cr'][b][t]:break
    decoded.append(a);n=min(h+1,5);lp+=float(model[off[n]+ctx*27+a]);ctx=(ctx*27+a)%powers[4];h=min(4,h+1);pos=[actions[a][v]for v in pos]
   depth+=len(decoded);perbody.append(len(decoded))
  return dict(depth=depth,logp=lp,fitness=6*depth+lp,per_body_depth=perbody)
 rows=[]
 for rung in f['rungs']:
  for g in rung['grades']:
   if g['passed']:continue
   p=read(g['packet']['path']);ans=read(g['answer']);truthw=ans['w'];truthq=ans['q'];s=g['summary'];best=[]
   for root in s['root_stats']:
    v=root['id'];w=[0]*4
    for j in range(3,-1,-1):w[j]=v%27;v//=27
    best.append(dict(keyword=root['id'],w=w,slices=root['slices'],evaluations=root['evaluations'],score=score(p,w,s['best_q'])))
   rows.append(dict(rung=rung['rung'],plant=g['plant'],status=s['status'],surviving_roots=s['survivor_count'],all_survivors_received_slices=all(r['slices']>0 for r in s['root_stats']),reported_best_depth=s['best_depth'],reported_best_fitness=s['best_fitness'],reported_best_logp=s['best_logp'],best_q_replays=best,truth_score=score(p,truthw,truthq),cap=s['cap'],seconds=s['seconds'],emissions=g['emissions'],retuned=False))
 write(R/'ANATOMY1031.json',dict(status='POST_SEAL_DIAGNOSTIC_ONLY',failed_calls=rows,no_retuning_or_regrading=True,no_gate_credit=True,no_eye_access=True,partial_decodes_not_qualifying_plaintext=True));clock('postseal_anatomy_complete',failed_calls=len(rows))
if __name__=='__main__':main()
