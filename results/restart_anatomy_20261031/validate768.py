print('768_VALIDATION_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from io768 import *
from kernel768 import *
import cohort768 as W
def slow_recount(S):
 # Independent connected components of overlap, then pairwise consecutive tests.
 hs=[h for h in detect(S) if h['i'] in TRIO and h['j'] in TRIO];unseen=set(range(len(hs)));groups=[]
 while unseen:
  root=min(unseen);unseen.remove(root);todo=[root];component=[root]
  while todo:
   a=todo.pop();h=hs[a]
   for b in list(unseen):
    z=hs[b]
    if (h['i'],h['j'],h['offset'])==(z['i'],z['j'],z['offset']) and max(h['start'],z['start'])<min(h['end'],z['end']):unseen.remove(b);todo.append(b);component.append(b)
  groups.append(component)
 X=sum(len(g)-1 for g in groups);K=CN=E=0;all_events=[]
 for g in groups:
  if len(g)<2:continue
  hs0=[hs[x] for x in g];h=hs0[0];s=min(z['start'] for z in hs0);t=max(z['end'] for z in hs0);a=S[h['i']];b=S[h['j']];d=h['offset'];bad=[]
  for p,q in itertools.combinations(range(s,t),2):
   left=a[p]==a[q] and all(a[x]!=a[p] for x in range(p+1,q));right=b[p+d]==b[q+d] and all(b[x+d]!=b[p+d] for x in range(p+1,q))
   if left or right:
    if left and right:CN+=1
    else:K+=1;bad.append((p,q))
    all_events.append(dict(i=h['i'],j=h['j'],offset=d,p=p,q=q,consistent=left and right))
  # Exact minimum hitting set for intervals via independent rightmost greedy.
  last=-1
  for p,q in sorted(bad,key=lambda z:(z[1],z[0])):
   if not p<last<=q:last=q;E+=1
 return dict(X=X,k=K,c=CN,e_min=E),all_events
def validate(stage):
 clock('validation_'+stage+'_start');n=128 if stage=='pilot' else read(D/'MAIN_TIMING.json')['n'];keys={q['trial']:q for q in rows(G/stage/'keys.jsonl')};saved=list(rows(G/stage/'rows.jsonl'));packets=list(rows(G/stage/'packets.jsonl'));assert len(saved)==len(packets)==n*22
 expected={(r['index'],r['machine'],r['hypothesis']):r for r in saved};pmap={(r['index'],r['machine'],r['hypothesis']):r for r in packets};assert len(expected)==len(pmap)==len(saved)
 counts=collections.Counter();recount_counts=collections.Counter();chars=0;recounts=[];objects=[]
 for index in range(min(64,n)):
  trial=min(keys)+index;s=W.source(trial,index)
  for h in HYP:
   pt,acts,fresh,ed=W.edited(s,h)
   for m in MACHINES:
    key=keys[trial]['keys'][m];ct=W.encode(key,pt,acts,fresh);cell=(index,m,h);q=pmap[cell];assert q['cipher_hash']==digest(ct);chars+=W.physical_control(key,pt,acts,fresh,ct);counts[m,h,s['language']]+=1
    if index<16:
     slow,ev=slow_recount(ct);r=expected[cell];assert all(slow[k]==r[k] for k in slow),(cell,slow,{k:r[k] for k in slow});recount_counts[m,h,s['language']]+=1;recounts.append(dict(index=index,machine=m,hypothesis=h,stats=slow,event_hash=digest(ev)))
    if index<8:
     ob=digest([s,key,pt,acts,[[b,p,v] for (b,p),v in fresh.items()],ed,ct]);assert ob==q['object_hash'];objects.append(dict(index=index,machine=m,hypothesis=h,object_hash=ob))
  if (index+1)%8==0:clock('validation_'+stage+'_checkpoint',blocks=index+1,physical_characters=chars)
 assert set(counts.values())=={32};assert set(recount_counts.values())=={8}
 save(stage.upper()+'_VALIDATION.json',dict(all_pass=True,physical_blocks_per_cell=64,balanced_per_language=32,physical_characters=chars,separate759_physical=True,NS_FM_one_step_physical=True,recount_blocks_per_cell=16,recounts=recounts,object_replay_trials=8,objects=objects,counts={'/'.join(k):v for k,v in counts.items()}))
 # Constructor regeneration as well as source/channel objects.
 replaykeys=W.make_keys('replay_'+stage,8,min(keys))
 assert all(canon(replaykeys[t])==canon(keys[t]) for t in replaykeys)
 empty=G/('empty_'+stage);empty.mkdir(exist_ok=False);tab=tables(saved,n,stage);assert canon(tab)==canon(read(D/(stage.upper()+'_TABLES.json')));(empty/'tables.json').write_text(canon(tab))
 save(stage.upper()+'_EMPTY_REBUILD.json',dict(all_pass=True,input_row_count=len(saved),asserted_cells=22,table_sha256=digest(tab),constructor_replayed=8,canonical_json_equal=True))
 clock('validation_'+stage+'_complete',characters=chars)
def eye_recount():
 # Reuses only the already sealed restricted fragment, never the source file.
 fragment=read(G/'EYE_ALLOWED_FRAGMENT.json');maps=read(ROOT/'results/passage_map_group_structure_20261029/MAPS.json');S=[[None]*n for n in L]
 for i,obj in fragment.items():
  for p,x in obj['positions']:S[int(i)][p]=x
 hs=[h for h in maps if 8<=h['id']<=16];fast=read(D/'RESTART_EVENTS.json');out=[];k=c=e=0
 for w in merge(hs):
  i,j,d,s,t=(w[x] for x in ['i','j','offset','start','end']);bad=[]
  for p,q in itertools.combinations(range(s,t),2):
   left=S[i][p]==S[i][q] and all(S[i][z]!=S[i][p] for z in range(p+1,q));right=S[j][p+d]==S[j][q+d] and all(S[j][z+d]!=S[j][p+d] for z in range(p+1,q))
   if left or right:
    is_c=left and right;c+=is_c;k+=not is_c;out.append(dict(i=i,j=j,offset=d,p=p,q=q,consistent=is_c))
    if not is_c:bad.append((p,q))
  prev=-1
  for p,q in sorted(bad,key=lambda z:z[1]):
   if not p<prev<=q:prev=q;e+=1
 assert (k,c,e)==(fast['k'],fast['c'],fast['e_min']);fast_events=[{x:v[x] for x in ['i','j','offset','p','q','consistent']} for w in fast['merged_windows'] for v in w['events']];assert sorted(out,key=canon)==sorted(fast_events,key=canon)
 save('EYE_INDEPENDENT_RECOUNT.json',dict(all_pass=True,X=len(hs)-len(merge(hs)),k=k,c=c,e_min=e,event_hash=digest(out),no_source_reread=True))
def frozen():
 pin=read(D/'PRE_COHORT_SEAL.json');checks={n:sha(D/n)==h for n,h in pin['code'].items()};assert all(checks.values()),checks;save('FROZEN_CODE_AUDIT.json',dict(all_pass=True,checks=checks))
if __name__=='__main__':
 if sys.argv[1]=='frozen':frozen()
 elif sys.argv[1]=='eye':eye_recount()
 else:validate(sys.argv[1]);frozen()
