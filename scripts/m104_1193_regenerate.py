"""Verification-only replay of the four sealed power inputs; no new search.

The power batch preceded the later conservative source-form restriction.
Reconstruct its original pinned segment-shuffle generator, not the revised
bank generator, and verify every seed, book offset, key and menu entry.
"""
from m104_1193_common import *
from m104_1193_model import *
from m104_1193_sources import source_packet
from m104_1193_prefilter import prefilter
if __name__=='__main__':
 clock('input_regeneration_before');ns=dict(globals());defs(G/'pinned/power_bank_at_generation.py',{'errors','segment_shuffle'},ns);shuffle=ns['segment_shuffle'];original_errors=ns['errors'];cfg=config(6);specs=[];answers=[]
 for i,seed in enumerate(range(1193500000,1193500004)):
  pt,prov=source_packet('EN'if i%2==0 else'FI',seed);key,sig=draw(seed,cfg);ct=encode(cfg,key,sig,pt);assert replay(cfg,key,sig,pt)==ct
  a=read(G/f'answers/power{i}.json');assert (a['plaintext'],a['provenance'],a['key'],a['sigma'],a['ciphertext'])==(pt,prov,key,sig,ct)
  rows=[''.join(ABC[v]for v in row[:12])for row in pt];assert not original_errors(rows);bank=[dict(id='TRUE',letters=rows)]
  for j in range(15):
   rr,tries=shuffle(rows,1193555000+100*i+j);bank.append(dict(id=f'D{j:02d}',letters=rr,seed=1193555000+100*i+j))
  random.Random(1193601000+i).shuffle(bank)
  for j,e in enumerate(bank):specs.append(dict(plant=i,index=j,entry=e,filter=prefilter(ct,[[ABC.index(c)for c in s]for s in e['letters']]),ct=ct))
  answers.append(dict(seed=seed,answer=pin(G/f'answers/power{i}.json'),source_and_key_replayed=True,independent_physical_reencryption=True,cells=1027))
 assert specs==read(G/'inputs/power_menu.json')
 write(R/'INPUT_REGENERATION1193.json',dict(status='PASS',answers=answers,menu_entries=64,truth_entries=4,decoys=60,cells=4108,prefilter_survivors=sum(s['filter']['status']=='SURVIVES'for s in specs),menu=pin(G/'inputs/power_menu.json'),pinned_generator=pin(G/'pinned/power_bank_at_generation.py'),verification_only=True,new_solver_calls=0))
 clock('input_regeneration_complete')
