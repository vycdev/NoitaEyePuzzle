print('773_RANDOM_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from native773 import *
from source773 import tree,probability
from independent773 import replay
from reducers773 import summarize
import statistics
clock('stage0_random_before')
assert read('CONTROL_STATE.json')['pass_all']
state=read('CONTROL_STATE.json');state['first_cohort_started']=True;save('CONTROL_STATE.json',state)
tags=[749200000,749200001,749200100,749200101]+list(range(753500000,753500006))+list(range(753100000,753100004))
summaries=[]
for ti,tag in enumerate(tags):
 pk=packet(tag);p=pk['params'];e=Eval(pk);start=time.process_time();rows=[];fullD=0;fullDL=0;treecount=0;sourcecount=0;dlclasses=0;dlunique={};unique={};examples=[]
 with (ROOT/f'generated/random{tag}.jsonl').open('w') as f:
  for i in range(100000):
   seed=773100000+ti*100000+i;k=randkey(p,seed);x=e.run(k,cap=20000) if i<10000 else e.run(k,cap=1)
   # For draws beyond 10000 only historical D is evaluated. cap=1 is deliberately ungraded DL.
   fullD+=x['D']==e.L
   row=dict(seed=seed,D=x['D'],DL=x['DL'] if i<10000 else None,nodes=x['nodes'] if i<10000 else None,capped=x['capped'] if i<10000 else None,exact=x['exact'] if i<10000 else None)
   if i<10000:
    rows.append(row);fullDL+=x['DL']==e.L
    if x['DL']==e.L:
     text0=split(x['text'],p['lengths']);kk=complete_key(k,x['binding']);assert replay(kk,text0)==pk['ciphertext']
     code=tuple(canon(flatten(text0)))
     if code not in dlunique:dlunique[code]=bool(tree(text0)==p['prefix'] and probability(p,text0)>0)
     dlclasses+=dlunique[code]
   if x['D']==e.L:
    text=[]
    for ct in pk['ciphertext']:
     d=k['deck'].copy();pt=[]
     for label in ct:
      bank=[d[r] for r in k['read']];j=bank.index(label);pt.append(j);d=[d[z] for z in k['actions'][j]]
     text.append(pt)
    keytext=tuple(canon(flatten(text)));is_tree=tree(text)==p['prefix'];treecount+=is_tree
    if keytext not in unique:unique[keytext]=(str(probability(p,text)) if is_tree else '0')
    positive=unique[keytext]!='0';sourcecount+=positive
    assert replay(k,text)==pk['ciphertext']
    if len(examples)<3:examples.append(dict(seed=seed,text=text,tree=is_tree,source=unique[keytext],physical=True))
   f.write(json.dumps(row,separators=(',',':'))+'\n')
 summary=dict(tag=tag,draws=100000,D_full=fullD,D_full_rate=fullD/100000,D_tree=treecount,D_source=sourcecount,D_unique_full_texts=len(unique),examples=examples,DL_draws=10000,DL_full=fullDL,DL_classes=dlclasses,DL_unique_classes=sum(dlunique.values()),cpu=time.process_time()-start,DL_summary=summarize(rows))
 summaries.append(summary);save('RANDOM_FRESH.json',summaries);print('RANDOM',tag,fullD,fullDL,round(summary['cpu'],2),flush=True)
clock('stage0_random_checkpoint')
