"""Prospective S3 continuation of the authorized puzzle decoder queue."""
from s3c1230_data import *
from s3c1230_jobs import wave
from s3c1230_verify import physical

def grade(out,answer,cap):
 if out['status']!='SAT':return dict(status=out['status'],success=False,seconds=out['seconds'])
 d=answer['host'];pt=out['plaintext'];assert physical(d,out['key'],out['sigma'],pt)==answer['ciphertext'];assert physical(d,answer['key'],answer['sigma'],answer['plaintext'])==answer['ciphertext'];correct=sum(a==b for a,b in zip(sum(pt,[]),sum(answer['plaintext'],[])));assert all(pt[c[0]][c[1]]==pt[v[0]][v[1]]for c,v in edges())
 return dict(status='SAT',success=correct>=1007 and out['seconds']<=cap,correct=correct,total=1027,residual_equivalence_certified=True,exact_independent_reencryption=True,seconds=out['seconds'])

def freeze_pilot(d,tag,stage_deadline):
 seed=1230001000000+d['index']*100000+d['transport_round']*1000+(3000000 if tag.startswith('tail_')else 0)
 dump('PILOT_FREEZE1230_'+tag,dict(utc=utc(),host=d,model='Frozen1226R plus exactly S3 plaintext equalities; host state, clock, public tables and key priors unchanged.',solver=pin(ROOT/'scripts/s3c1230_prefilter_solver.py'),source=pin(R/'SOURCES1230.json'),skeleton=pin(SKPATH),seed=seed,languages=['EN','FI'],null='One protected959-style matched null for first plant, no selection on solver result.',cap=600,POWERED='Both plants>=98%, legal residual-equivalence certificate and exact independent full-body re-encryption; null completeUNSAT. Caps failpower and remainUNKNOWN.',stage_deadline=stage_deadline.isoformat(),sealing='All3 input-only outputs sealed before opening answers; noOSblinding claim.'))
 checkpoint('pilot freeze '+tag);pushed('PILOT_FREEZE1230_'+tag)

def pilot(d,tag,stage_deadline):
 freeze_pilot(d,tag,stage_deadline);f=read(R/('PILOT_FREEZE1230_'+tag+'.json'));entries=[]
 for j,lang in enumerate(['EN','FI']):
  seed=f['seed']+j;pt,prov=source(lang,seed);k,s=draw(seed+900000,d);ct=encode(d,k,s,pt);name='pilot_'+tag+'_'+lang;write(G/'answers'/(name+'.json'),dict(host=d,key=k,sigma=s,plaintext=pt,ciphertext=ct,source=prov));entries.append((name,dict(host=d,ct=ct),600))
  if j==0:null,cert=s959(ct,seed+50000);entries.append(('pilot_'+tag+'_null',dict(host=d,ct=null),600));write(G/'answers'/('pilot_'+tag+'_nullcert.json'),cert)
 outs=wave(entries,'pilot_'+tag,solver='s3c1230_prefilter_solver.py',cutoff=stage_deadline);dump('PILOT_SEAL1230_'+tag,dict(utc=utc(),outputs={name:pin(G/'outputs'/(name+'.json'))for name in outs},sealed_before_answers=True));plants=[grade(outs['pilot_'+tag+'_'+lang],read(G/'answers'/('pilot_'+tag+'_'+lang+'.json')),600)for lang in ['EN','FI']];null=outs['pilot_'+tag+'_null'];powered=all(x['success']for x in plants)and null['status']=='UNSAT'and null['seconds']<=600;rec=dict(utc=utc(),name=tag,POWERED=powered,plants=plants,null=dict(status=null['status'],seconds=null['seconds']),gate_cap=min(1800,8*max(x['seconds']for x in plants)));dump('PILOT1230_'+tag,rec);checkpoint('S3 pilot '+('POWERED 'if powered else'UNPOWERED ')+tag);return rec

def gate(d,tag,p,stage_deadline,reserve_eye=True):
 cap=p['gate_cap'];seed=1230002000000+d['index']*100000+d['transport_round']*1000+(3000000 if tag.startswith('tail_')else 0)
 dump('GATE_FREEZE1230_'+tag,dict(utc=utc(),host=d,seed=seed,languages=['EN','FI','EN','FI'],cap=cap,source=pin(R/'SOURCES1230.json'),pilot=pin(R/('PILOT1230_'+tag+'.json')),solver=pin(ROOT/'scripts/s3c1230_prefilter_solver.py'),null='Four matched protected959-style nulls, same full cap as each plant.',success='Atleast3/4>=1007/1027; every difference certified by both legal-key full-message independent re-encryptions; all4nulls completeUNSAT. No cap shrinking. Missing calls preventPASS.',sealing='All8outputs sealed before answers.',scheduler='Each fullcap call rechecked with1500scloseout and15slaunch. Reserve3600sEye only if an actualEyeRcall remains scientifically eligible; a certified S3root death closes that call without rerunning it.',reserve_Eye=reserve_eye))
 checkpoint('GATE_FREEZE1230 '+tag);entries=[]
 for j,lang in enumerate(['EN','FI','EN','FI']):
  pt,prov=source(lang,seed+j);k,s=draw(seed+900000+j,d);ct=encode(d,k,s,pt);name='gate_'+tag+'_'+str(j);write(G/'answers'/(name+'.json'),dict(host=d,key=k,sigma=s,plaintext=pt,ciphertext=ct,source=prov));entries.append((name,dict(host=d,ct=ct),cap));null,cert=s959(ct,seed+50000+j);entries.append((name+'_null',dict(host=d,ct=null),cap));write(G/'answers'/(name+'_nullcert.json'),cert)
 entries.sort(key=lambda x:('_null'in x[0],x[0]));outs=wave(entries,'gate_'+tag,solver='s3c1230_prefilter_solver.py',reserve=5160 if reserve_eye else 1560,cutoff=stage_deadline-dt.timedelta(seconds=3660 if reserve_eye else 60));dump('GATE_SEAL1230_'+tag,dict(utc=utc(),outputs={n:pin(G/'outputs'/(n+'.json'))for n in outs},sealed_before_answers=True));plants=[];nulls=[]
 for j in range(4):
  name='gate_'+tag+'_'+str(j);plants.append(grade(outs[name],read(G/'answers'/(name+'.json')),cap));o=outs[name+'_null'];nulls.append(dict(status=o['status'],seconds=o['seconds']))
 passed=sum(x['success']for x in plants)>=3 and all(x['status']=='UNSAT'and x['seconds']<=cap for x in nulls);r=dict(utc=utc(),status='PASS'if passed else'FAIL',plants=plants,nulls=nulls,cap=cap);dump('GATE1230_'+tag,r);checkpoint('sealed S3 gate '+r['status']+' '+tag);return r

def actual(d,tag,stage_deadline):
 assert read(R/('GATE1230_'+tag+'.json'))['status']=='PASS';pins=read(R/'PINS1230.json')
 dump('EYE_FREEZE1230_'+tag,dict(utc=utc(),host=d,gate=pin(R/('GATE1230_'+tag+'.json')),Eye=pins['Eye'],parents=pins['parents'],Eye_cap=3600,comparison_cap=1800,solver=pin(ROOT/'scripts/s3c1230_prefilter_solver.py'),queue=['Eye']+['parent'+str(j)for j in range(4)]+['contrast'+str(j)for j in range(4)],prior_exposure='Calibrated allnine public framing and prior roots; S3 addition is a new fixed model. One Eye call, no retry.',readability=pin(ROOT/'scripts/s3c1230_readability.py'),stop='Any readable EyeSAT stops allresearch forTier2. EverySAT independently physically re-encrypts.'))
 checkpoint('frozen one Eye R_S3 '+tag);p=pins['Eye'];assert pin(ROOT/p['path'])==p;ct=read(ROOT/p['path'])['ct'];name='Eye_'+tag;o=wave([(name,dict(host=d,ct=ct),3600)],name,solver='s3c1230_prefilter_solver.py',cutoff=stage_deadline)[name];row=dict(packet='Eye',status=o['status'],seconds=o['seconds'],cap=3600)
 if o['status']=='SAT':
  assert physical(d,o['key'],o['sigma'],o['plaintext'])==ct;from s3c1230_readability import score
  row['A27v3']=score(o['plaintext']);row['plaintext']=pin(G/'outputs'/(name+'.json'));dump('EYE1230_'+tag,dict(utc=utc(),rows=[row],stop_for_text_review=True));checkpoint('Eye R_S3 SAT independent replay and A27v3 '+tag);return True
 entries=[]
 for r in pins['parents']['rows'][:4]:
  p=r['input'];assert pin(ROOT/p['path'])==p;entries.append((name+'_parent'+str(r['case']),dict(host=d,ct=read(ROOT/p['path'])['ct']),1800))
 for j,lang in enumerate(['EN','FI','EN','FI']):
  pt,prov=source(lang,1230002500000+d['index']*10000+d['transport_round']*100+j,tied=False);k,s=draw(1230002600000+j,d);cc=encode(d,k,s,pt);entries.append((name+'_contrast'+str(j),dict(host=d,ct=cc),1800))
 outs=wave(entries,'comparisons_'+tag,solver='s3c1230_prefilter_solver.py',cutoff=stage_deadline);rows=[row]+[dict(packet=n,status=outs[n]['status'],seconds=outs[n]['seconds'],cap=c)for n,s,c in entries]
 for n,s,c in entries:
  oo=outs[n]
  if oo['status']=='SAT':assert physical(d,oo['key'],oo['sigma'],oo['plaintext'])==s['ct']
 dump('EYE1230_'+tag,dict(utc=utc(),rows=rows,readable=False));checkpoint('Eye R_S3 and scheduled controls '+tag);return False

if __name__=='__main__':
 d=next(x for x in hosts()if x['name']==sys.argv[1]);end=min(CUTOFF,dt.datetime.now(dt.timezone.utc)+dt.timedelta(minutes=100));tag=d['name'];p=pilot(d,tag,end)
 if p['POWERED']:
  g=gate(d,tag,p,end)
  if g['status']=='PASS':actual(d,tag,end)
