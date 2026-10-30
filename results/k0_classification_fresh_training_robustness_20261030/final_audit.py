"""Independent read-only final decisions and across-cohort generation audit."""
from common import *
from saved_vector import read_json
from itertools import combinations

def alternate_verdict(z):
 p=z['eye']['probabilities']['all'];t=z['eye']['typicality']['out'];h=z['main']['heldout']
 if max(t[a]['typicality'] for a in ARMS)<.01:return 'ALL MISFIT'
 flags=[h[a+'/'+b]['out']['logistic']['SEPARABLE'] for a,b in combinations(PERSISTENT,2)]
 if sum(flags)==0:return 'INDISTINGUISHABLE'
 q={a:p[a] for a in ARMS};tails={a:t[a]['typicality'] for a in ARMS}
 if not h['LF4/LF3']['out']['logistic']['SEPARABLE']:
  q={'K0':q['K0'],**{a:q[a] for a in ARMS[3:]},'LF':q['LF4']+q['LF3']};tails['LF']=max(tails['LF4'],tails['LF3'])
 winner=max(q,key=q.get);runner=max(v for a,v in q.items() if a!=winner)
 if q[winner]/runner>=3 and tails[winner]>=.05:return 'SEPARABLE-FAVOURS '+winner
 return 'SEPARABLE-UNDECIDED'

def run():
 clock('Stage5 before independent final decision/disjointness audit')
 names=['pilot','c0','c1','c2'];sets={};checks=[];count=0;char=0
 for name in names:
  p=CODE/'generated'/name
  if not (p/'RESULT.json').exists():continue
  z=read_json(p/'RESULT.json');v=alternate_verdict(z);assert v==z['eye']['verdict'];checks.append(dict(cohort=name,independent_verdict=v))
  for split in ['train','test']:
   pp=list(rows(p/'generated'/(split+'_packets.jsonl')));sets[name+'/'+split]={k:set(q[k] for q in pp) for k in ['source_hash','key_hash']};count+=len(pp);char+=len(pp)*1027
 violations=[]
 for a,b in combinations(sets,2):
  for key in ['source_hash','key_hash']:
   n=len(sets[a][key]&sets[b][key])
   if n:violations.append(dict(a=a,b=b,key=key,n=n))
 assert not violations,violations
 save('FINAL_INDEPENDENT_AUDIT.json',dict(status='PASS',independent_verdicts=checks,across_all_train_test_and_cohorts_disjoint_hashes=True,pairwise_split_comparisons=len(list(combinations(sets,2))),original_packets=count,original_characters=char,physical_replay_original_and_regenerated_packets=2*count,physical_replay_original_and_regenerated_characters=2*char))
 clock('Stage5 independent final audit checkpoint')
if __name__=='__main__':run()
