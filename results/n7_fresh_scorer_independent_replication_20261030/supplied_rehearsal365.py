"""Pre-freeze exporter/evaluator rehearsal with one supplied-key fixture."""
import json
from common import ROOT,clock,save,canon,digest
from runner365 import generate,seal,assess,report,read
from physical365 import decrypt
from scorer365 import likelihood
from tc365 import coefficient
from aggregate365 import split
stage='SUPPLIED_REHEARSAL';plant=365000030;null=365000031
clock('supplied_rehearsal_before');generate([plant],[null],stage)
packet=read(f'generated/solver/{plant}.input.json');answer=read(f'generated/evaluator/{plant}.answer.json');key=answer['key']
text=decrypt(key,packet['ciphertext']);flat=canon(v for row in text for v in row);names=[]
for row in text:
 for v in row:
  if v not in names:names.append(v)
names += [i for i in range(3) if i not in names]
selected={**key,'read':[key['read'][i] for i in names],'actions':[key['actions'][i] for i in names],'pairs':[key['pairs'][i] for i in names]}
ps=[p[0] for p in key['pairs']];join=lambda x:','.join(map(str,x))
line='\t'.join(['1',''.join(map(str,flat)),join(key['S']),join(key['read']),join(key['F']),*[join(x) for x in ps]])+'\n'
(ROOT/f'generated/solver/{plant}.tsv').write_text(line)
s=key['S'];bank=set(key['read']);inv=[s.index(i) for i in range(7)];k=sum(inv[x] not in bank for x in key['read']);nf=ng=0
for i,r in enumerate(key['read']):
 if inv[r] in bank:continue
 x,y=ps[i];nf+=x in bank and y in bank;ng+=x not in bank and y not in bank
mass=coefficient(k,nf,ng);source=likelihood(packet['params'],split(flat,packet['params']['lengths']))
res={'tag':plant,'accepted':True,'selected_text':split(flat,packet['params']['lengths']),'selected_key':selected,'classes':[{'plaintext':flat,'source':str(source),'discovered_key_mass':str(mass),'weight':str(source*mass),'hits':1,'witnesses':1}],'candidate_sha256':digest(ROOT/f'generated/solver/{plant}.tsv'),'all_witnesses_independently_replayed':1,'stats':{},'seconds':0,'failure':None}
save(f'generated/solver/{plant}.output.json',res)
(ROOT/f'generated/solver/{null}.tsv').write_text('')
save(f'generated/solver/{null}.output.json',{'tag':null,'accepted':False,'selected_text':None,'selected_key':None,'classes':[],'candidate_sha256':digest(ROOT/f'generated/solver/{null}.tsv'),'all_witnesses_independently_replayed':0,'stats':{},'seconds':0,'failure':None})
seal(stage+'_OUTPUT_SEAL.json',[ROOT/f'generated/solver/{t}.{ext}' for t in (plant,null) for ext in ('output.json','tsv')])
rows=[assess(plant,False),assess(null,True)];save('generated/'+stage+'_rows.json',rows)
summary=report(stage,[plant],[null]);save(stage+'_DECISION.json',{'summary':summary,'seed_replay':True,'checkpoint':clock('supplied_rehearsal_complete')})
print(json.dumps(summary))
