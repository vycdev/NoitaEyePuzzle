print('774_GENERATE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common774 import *
from consumers774 import seal_state,ledger_load
clock('cohort_before')
model=load('plant774',OLD/'generated/code/model518.py')
state=ledger_load(D/'CONTROL_LEDGER.json');state['first_cohort_started']=True;seal_state(state)
rows=[];draws=[]
for A in [4,3]:
 need={'OPEN':8,'CLOSED':8};pilotneed=2 if A==4 else 0;idx=0
 while any(need.values()) or pilotneed:
  tag=774100000+(4-A)*100000+idx;idx+=1;p=model.params(11,a=A);pk,ans=model.plant(p,tag);pk={'tag':tag,'params':p,'ciphertext':pk['ciphertext']};sh=shape(pk)['shape'];role='pilot' if A==4 and sh=='OPEN' and pilotneed else 'fresh' if need[sh]>0 else 'discard'
  if role=='pilot':pilotneed-=1
  elif role=='fresh':need[sh]-=1
  draws.append(dict(tag=tag,a=A,shape=sh,role=role,object_sha=objsha(pk)))
  if role=='discard':continue
  save(f'generated/solver/packet{tag}.input.json',pk)
  # Evaluator answers live separate from search; raw packet has no F/read/actions/text.
  save(f'generated/evaluator/{tag}.json',ans)
  rows.append(dict(tag=tag,cell=sh+f'_A{A}',fresh=role=='fresh',role=role,input_sha=objsha(pk),**shape(pk)))
  if role=='pilot':
   # Supplied-action oracle is isolated from unknown search.
   labels=list(dict.fromkeys(flatten(pk['ciphertext'])));labels+=sorted(set(range(11))-set(labels));h={v:i for i,v in enumerate(labels)};key=ans['key'];order=list(dict.fromkeys(flatten(ans['plaintext'])));order+=sorted(set(range(A))-set(order),key=lambda j:h[key['read'][j]])
   U=[[h[key['actions'][j][x]] for x in labels] for j in order];assign=[(f'U{j}_{x}',U[j][x]) for j in range(2) for x in range(11)];save(f'generated/oracle/{tag}.json',dict(assign=assign,oracle_only=True))
 save('COHORT.json',rows);save('DRAW_LEDGER.json',draws)
clock('cohort_checkpoint')
