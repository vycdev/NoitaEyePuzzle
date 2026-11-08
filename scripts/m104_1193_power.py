"""Frozen consumer power: 4 fresh puzzles x true opening plus15matched decoys."""
from m104_1193_harness import *
from m104_1193_model import *
from m104_1193_sources import source_packet
from m104_1193_prefilter import prefilter
from m104_1193_bank import segment_shuffle,errors

def fullcrib(rows):return [[ABC.index(c)for c in row]+[-1]*(n-12)for row,n in zip(rows,L)]
def main():
 clock('stage2_before');start=time.monotonic();cfg=config(6)
 write(R/'POWER_PROTOCOL1193.json',dict(model=cfg,engine=pin(ROOT/'generated/cd1186/cd1186_solver'),prefilter=pin(ROOT/'scripts/m104_1193_prefilter.py'),seeds=list(range(1193500000,1193500004)),decoys=15,cap_initial=30,escalation='If any true entry CAPPED, raise once to60for all CAPPED survivors, provided the newly priced calls fit the35minute bound. Complete SAT/UNSAT results remain valid.',budget=2100,pass_rule='>=3of4trueSAT at>=1007/1027, exact legal alternative reencryption and planted witness certify residual equivalence; report all decoy outcomes.',source=pin(R/'SOURCES1193.json'),separation='Procedural single-executor answer/input/output files; every batch sealed before correctness grading.'))
 checkpoint('stage2 power protocol before fresh plants')
 specs=[];truth=[];packetmeta=[]
 for i,seed in enumerate(range(1193500000,1193500004)):
  pt,prov=source_packet('EN'if i%2==0 else'FI',seed);key,sig=draw(seed,cfg);ct=encode(cfg,key,sig,pt);assert replay(cfg,key,sig,pt)==ct
  ap=G/f'answers/power{i}.json';write(ap,dict(config=cfg,key=key,sigma=sig,plaintext=pt,ciphertext=ct,seed=seed,provenance=prov))
  rows=[''.join(ABC[a]for a in row[:12])for row in pt];assert not errors(rows),('true framing',i,errors(rows))
  bank=[dict(id='TRUE',letters=rows)]
  for j in range(15):
   rr,tries=segment_shuffle(rows,1193555000+100*i+j);bank.append(dict(id=f'D{j:02d}',letters=rr,seed=1193555000+100*i+j))
  random.Random(1193601000+i).shuffle(bank)
  for j,e in enumerate(bank):
   f=prefilter(ct,[[ABC.index(c)for c in s]for s in e['letters']]);specs.append(dict(plant=i,index=j,entry=e,filter=f,ct=ct));truth.append(e['id']=='TRUE')
  packetmeta.append(dict(plant=i,answer=pin(ap),true_index=next(j for j,e in enumerate(bank)if e['id']=='TRUE'),letters=rows))
 calls=sum(s['filter']['status']!='UNSAT'for s in specs);worst=calls*35
 assert worst+30<=2100,('power budget',calls,worst)
 write(G/'inputs/power_menu.json',specs);write(R/'MENU_POWER_INPUT1193.json',dict(packets=packetmeta,menu=pin(G/'inputs/power_menu.json'),entries=64,prefilter_survivors=calls,call_cap_products=worst,overhead_reserve=30,within35minutes=True))
 checkpoint('stage2 sealed fresh consumer inputs and priced calls')
 outs=[]
 for n,s in enumerate(specs):
  if s['filter']['status']=='UNSAT':o=dict(status='UNSAT',source='prefilter')
  else:o=call(dict(config=cfg,ct=s['ct'],crib=fullcrib(s['entry']['letters'])),30,f'power_{n:02d}_30')
  outs.append(o)
 write(G/'outputs/power_seal30.json',outs);write(R/'MENU_POWER_SEAL30_1193.json',dict(outputs=pin(G/'outputs/power_seal30.json'),all_before_correctness_grading=True))
 cap=30;retry=[n for n,(o,t)in enumerate(zip(outs,truth))if t and o['status']=='CAPPED'];escalation=None
 if retry:
  capped=[n for n,o in enumerate(outs)if o['status']=='CAPPED'];price=len(capped)*65
  escalation=dict(trigger_true_caps=retry,calls=len(capped),worst_seconds=price,elapsed=time.monotonic()-start,admitted=time.monotonic()-start+price+30<=2100)
  if escalation['admitted']:
   cap=60;write(R/'POWER_ESCALATION1193.json',escalation)
   for n in capped:
    s=specs[n];outs[n]=call(dict(config=cfg,ct=s['ct'],crib=fullcrib(s['entry']['letters'])),60,f'power_{n:02d}_60')
 write(G/'outputs/power_seal_final.json',outs);write(R/'MENU_POWER_SEAL1193.json',dict(outputs=pin(G/'outputs/power_seal_final.json'),all_before_correctness_grading=True))
 grades=[];dec=collections.Counter()
 for n,(s,o,t)in enumerate(zip(specs,outs,truth)):
  check(o,cfg,s['ct'])
  if not t:dec[o['status']]+=1;continue
  a=read(G/f"answers/power{s['plant']}.json");assert o['status']!='UNSAT','Legal true puzzle rejected'
  correct=sum(x==y for row,rr in zip(o['plaintext'],a['plaintext'])for x,y in zip(row,rr))if o['status']=='SAT'else None
  equivalent=o['status']=='SAT'and legal(cfg,result_key(o),o['sigma'])and replay(cfg,result_key(o),o['sigma'],o['plaintext'])==a['ciphertext']and replay(cfg,a['key'],a['sigma'],a['plaintext'])==a['ciphertext']
  grades.append(dict(plant=s['plant'],status=o['status'],correct=correct,equivalent=equivalent,success=correct is not None and correct>=1007 and equivalent,output=o.get('output'),seconds=o.get('seconds')))
 passed=sum(g['success']for g in grades)>=3
 write(R/'MENU_POWER1193.json',dict(status='PASS'if passed else'MENU_UNPOWERED',true=grades,decoys={s:dec[s]for s in('SAT','UNSAT','CAPPED','UNRUN')},cap=cap,escalation=escalation,elapsed_seconds=time.monotonic()-start,source_freshness_limit=read(R/'RESERVATIONS1193.json')['freshness_scope']))
 clock('stage2_complete',passed=passed,cap=cap);checkpoint('stage2 sealed consumer power results')
if __name__=='__main__':main()
