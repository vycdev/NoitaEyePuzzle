"""Prerequisite-complete strict transport root/pilot/gate tail."""
from cg1226_strict_controls import *
from cg1226_matched import matched
import copy

def continue_strict(d,witness):
 clock('strict_root');f=read(R/'PINS1226.json');p=f['Eye_commitment'];assert pin(ROOT/p['path'])==p;packets=[('Eye',read(ROOT/p['path'])['ct'])]
 for row in read(OLD/'PARENTS1223.json')['rows']:
  p=row['input'];assert pin(ROOT/p['path'])==p;packets.append(('parent'+str(row['case']),read(ROOT/p['path'])['ct']))
 rr=[]
 for tag,ct in packets:
  z=root(d,ct,True);z['strict_all_spans']=strict(ct)['strict_all'];write(G/'outputs'/('strict_root_'+tag+'.json'),z);rr.append(dict(packet=tag,status=z['status'],seconds=z['seconds'],strict=z['strict_all_spans']))
 dump('STRICT_ROOT1226',dict(utc=utc(),rows=rr,Eye_contrast=rr[0]['status']=='SURVIVES'and sum(x['status']=='REJECTS'for x in rr[1:])>=6));checkpoint('stage3 strict transport Eye and eight parent roots')
 if rr[0]['status']=='REJECTS':return
 # The public root filter is necessary only. Its survival is not an R decode.
 remaining=(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()
 if remaining<3368:
  dump('STRICT_PILOT_DEFERRED1226',dict(utc=utc(),remaining=remaining,required=3368,reason='Full1800spilotcall+25mincloseoutcannotfit.'));checkpoint('strict powered pilot full-cap deferral');return
 for j in range(2):
  if j==0:pt=witness['plaintext'];key=witness['key'];sigma=witness['sigma'];ct=witness['ciphertext']
  else:
   from cg1226_geometry import iid_packet
   pt=iid_packet(1226003390000);key,sigma=draw(1226003391000,d);ct=encode(d,key,sigma,pt);assert independent(d,key,sigma,pt)==ct
  spec=dict(host=d,ct=ct,keys=[key],sigma=sigma);out=solve(spec,60);assert out['status']=='SAT'and out['plaintext']==pt
 dump('STRICT_PILOT_FREEZE1226',dict(utc=utc(),host=d,cap=1800,seeds=dict(EN=1226003400000,FI=1226003400001,null=1226003401000),POWERED='Bothplants>=98%withcertifiedresidualequivalenceandexactindependentreencryption,nullUNSAT.',solver=pin(ROOT/'scripts/cg1226_strict_solver.py'),answers_sealed=True));checkpoint('strict bilingual pilot freeze')
 entries=[];answers={}
 for j,lang in enumerate(['EN','FI']):
  seed=1226003400000+j;book=next(x['book']for x in read(R/'SOURCES1226.json')['books']if x['language']==lang);pt,prov=source_packet(lang,seed,book=book);key,sigma=draw(seed+100000,d);ct=encode(d,key,sigma,pt);tag='strict_pilot_'+lang;ap=G/'answers'/(tag+'.json');write(ap,dict(host=d,key=key,sigma=sigma,plaintext=pt,ciphertext=ct,provenance=prov));answers[tag]=pin(ap);entries.append((tag,dict(host=d,ct=ct),1800))
  if j==0:
   z=matched(ct,1226003401000);assert z['status']=='PASS';nt=('strict_pilot_null',dict(host=d,ct=z['ciphertext']),1800)
 entries.append(nt);outs=wave(entries,'strict_pilot','cg1226_strict_solver.py');dump('STRICT_PILOT_OUTPUT_SEAL1226',dict(utc=utc(),outputs={t:pin(G/'outputs'/(t+'.json'))for t in outs},before_answers=True));plants=[grade(outs[t],d,read(ROOT/p['path']),1800)for t,p in answers.items()];powered=all(x['success']for x in plants)and outs['strict_pilot_null']['status']=='UNSAT';dump('STRICT_PILOT1226',dict(utc=utc(),plants=plants,null_status=outs['strict_pilot_null']['status'],null_seconds=outs['strict_pilot_null']['seconds'],POWERED=powered));checkpoint('strict pilot POWERED'if powered else'strict pilot not powered')
 if not powered:return
 cap=min(3600,8*max(x['seconds']for x in plants));remaining=(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()
 if remaining<cap+5168:
  dump('STRICT_GATE_DEFERRED1226',dict(utc=utc(),status='UNSUBMITTED_REQUEST_DRAFT',gate_cap=cap,remaining=remaining,required=cap+5168,reason='Fullgatecall+3600sEye+25mincloseoutcannotfit; capnotshortened.'));checkpoint('strict powered gate full-cap request draft');return
 name=d['name'];contrasts=[]
 for j in range(4):
  pt=copy.deepcopy(witness['plaintext'])
  for delta in range(j+1,27):
   pt[8][-1]=(witness['plaintext'][8][-1]+delta)%27;ct=encode(d,witness['key'],witness['sigma'],pt);freq=collections.Counter(sum(ct,[]))
   if ct[8][-1]!=ct[8][-2]and len(freq)==83 and max(freq.values())<=35 and 83/1027*sum(x*x for x in freq.values())-1027<=180:break
  else:raise RuntimeError('STRICT_CONTRAST_LIMIT')
  assert independent(d,witness['key'],witness['sigma'],pt)==ct;p=G/'answers'/('strict_contrast'+str(j)+'.json');write(p,dict(host=d,key=witness['key'],sigma=witness['sigma'],plaintext=pt,ciphertext=ct));contrasts.append(dict(case=j,artifact=pin(p)))
 dump('STRICT_CONTRASTS1226_'+name,dict(contrasts=contrasts));dump('GATE_FREEZE1226_'+name,dict(utc=utc(),host=d,cap_seconds=cap,seed_base=1226003500000,plant_languages=['EN','FI','EN','FI'],sources=pin(R/'SOURCES1226.json'),solver=pin(ROOT/'scripts/cg1226_strict_solver.py'),success='Atleast3/4>=98%+certifiedequivalence+exactindependentallbodyreencryption;all4nullsUNSAT.',launch_cutoff=(DEADLINE-dt.timedelta(seconds=5160)).isoformat(),pilot=pin(R/'STRICT_PILOT1226.json')));checkpoint('strict owner gate freeze')
 from cg1226_strict_gate import gate,freeze_eye,eye
 if gate(name)['status']=='PASS'and freeze_eye(name):eye(name)
