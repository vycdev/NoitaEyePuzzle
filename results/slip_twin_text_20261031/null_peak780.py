print('780_NULL_PEAK_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from runtime780 import *
clock('late_null_peak_before');native();parent=None;seen=collections.Counter();counts=collections.defaultdict(lambda:[0,0]);pair=collections.defaultdict(lambda:[0,0]);objects=[]
for q in rows(SAVED/'packets.jsonl'):
 if q['id']=='TWIN_ARC20':parent=q;continue
 if q['id']!='TWIN_ARC20_NULL'or seen[q['language']]>=128:continue
 assert parent['trial']==q['trial']and q['parent_hash']==parent['packet_hash'];seen[q['language']]+=1;mask=[[False]*n for n in L]
 for h in H.hits(parent['S']):
  for t in range(h['start'],h['end']):mask[h['i']][t]=True;mask[h['j']][t+h['offset']]=True
 for i,j,f in S.TREE:
  for g in range(1,65):
   t=f+g
   if t>=min(L[i],L[j]):continue
   tag='both'if mask[i][t]and mask[j][t]else'one'if mask[i][t]or mask[j][t]else'neither';ret=q['S'][i][t]==q['S'][j][t];counts[g,tag][0]+=1;counts[g,tag][1]+=ret
   if tag=='both':assert ret==(parent['S'][i][t]==parent['S'][j][t])
   if g in [51,52,53,54]:pair[i,j,g,tag][0]+=1;pair[i,j,g,tag][1]+=ret
 objects.append(dict(trial=q['trial'],language=q['language'],object_hash=digest(q)))
 if all(seen[l]==128 for l in ['en','fi']):break
assert all(seen[l]==128 for l in ['en','fi']);profile={str(g):{tag:dict(opportunities=counts[g,tag][0],returns=counts[g,tag][1],mean_returns=counts[g,tag][1]/256,chance_returns=counts[g,tag][0]/83/256)for tag in ['both','one','neither']}for g in range(1,65)}
out=dict(role='LATE_DESCRIPTIVE',zero_weight=True,balanced=dict(seen),by_lag=profile,peak_change_52_to53={tag:profile['53'][tag]['mean_returns']-profile['52'][tag]['mean_returns']for tag in ['both','one','neither']},pair_peak=[dict(i=i,j=j,lag=g,mask=tag,opportunities=v[0],returns=v[1])for(i,j,g,tag),v in sorted(pair.items())],every_both_protected_equality_identical_to_parent=True,objects=objects,new_ciphers=0);save('NULL_PEAK_PROTECTION.json',out);print(canon(dict(g52=profile['52'],g53=profile['53'],change=out['peak_change_52_to53'])),flush=True);checkpoint('late_null_peak',passed=True)
