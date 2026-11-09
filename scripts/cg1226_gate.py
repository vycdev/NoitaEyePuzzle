"""Eight powered continuing-transport puzzle gates and frozen one-shot Eye calls."""
from cg1226_controls import *
from cg1226_matched import matched
QUEUE=[(13,1),(2,3),(6,3),(13,2),(2,2),(6,2),(2,1),(13,3)]
def candidate(i,r):
 name=NAMES[i]+'__V_FREE_TRANSPORT'+str(r);p=next(x for x in read(OLD/f'PILOT1223_{r}.json')['rows']if x['name']==name);assert p['POWERED'];d=next(x for x in read(OLD/f'PILOT_FREEZE1223_{r}.json')['hosts']if x['name']==name);cap=min(3600,8*max(x['seconds']for x in p['plants']));return name,d,cap

def freeze_gate(i,r):
 clock('gate_freeze');name,d,cap=candidate(i,r);remaining=(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds();required=cap+8+3600+1500+60
 if remaining<required:
  dump('GATE_BUDGET1226_'+name,dict(utc=utc(),status='DEFERRED_TIME_LIMIT',name=name,cap=cap,remaining=remaining,required=required,reason='Nextfullgatecap+3600sEye+25mincloseout+checkpointdoesnotfit; noshortenedcap.',excluded=False));return False
 seed=1226001000000+r*10000+i*100
 dump('GATE_FREEZE1226_'+name,dict(utc=utc(),host=d,cap_seconds=cap,pilot=pin(OLD/f'PILOT1223_{r}.json'),seed_base=seed,plant_languages=['EN','FI','EN','FI'],sources=pin(R/'SOURCES1226.json'),reservations=pin(R/'RESERVATIONS1226.json'),null_rule='One1223matchedS2c-preservingstructuralnull/plant; no solver-conditioned selection; equalcaps.',success='Atleast3/4plants>=1007/1027, allbody exact independentreencryption under bothlegalkeys certifiesresidualequivalence; all4nullscompleteUNSAT. 3/4marginal. CAPPEDfailsgateandUNKNOWNforexclusion.',solver=pin(ROOT/'scripts/cg1226_transport_solver.py'),model=pin(ROOT/'scripts/cg1226_transport.py'),root=pin(ROOT/'scripts/cg1226_transport_root.py'),independent=pin(ROOT/'scripts/cg1226_transport_replay.cpp'),null=pin(ROOT/'scripts/cg1226_matched.py'),sealing='All8outputssealedbeforeanswers; input-onlysolver processes, procedural separation; noOSblindingclaim.',strict_nonidentity='Report all18per-span plaintext/ciphertext comparison outcomes perplant; diagnosticonly. Originalpacket-leveladmissionruleunchanged.',launch_cutoff=(DEADLINE-dt.timedelta(seconds=5100+60)).isoformat(),scheduling='Call-by-call at fullcap; recheckeachlaunch, nofour-wave multiplier.'))
 checkpoint('GATE_FREEZE1226 '+name);return True

def gate(name):
 clock('gate:'+name);f=read(R/('GATE_FREEZE1226_'+name+'.json'));d=f['host'];cap=f['cap_seconds'];entries=[];answers={};stricts=[]
 for j,lang in enumerate(f['plant_languages']):
  book=[x['book']for x in read(R/'SOURCES1226.json')['books']if x['language']==lang][j//2];seed=f['seed_base']+j;pt,prov=source_packet(lang,seed,book=book);key,sigma=draw(seed+900000,d);ct=encode(d,key,sigma,pt);tag='gate_'+name+'_'+str(j);ap=G/'answers'/(tag+'.json');write(ap,dict(host=d,key=key,sigma=sigma,plaintext=pt,ciphertext=ct,provenance=prov));answers[tag]=pin(ap);entries.append((tag,dict(host=d,ct=ct),cap));stricts.append(dict(case=j,language=lang,**strict(ct)));z=matched(ct,seed+50000);assert z['status']=='PASS';write(G/'answers'/(tag+'_null_cert.json'),z['certificate']);entries.append((tag+'_null',dict(host=d,ct=z['ciphertext']),cap))
 entries.sort(key=lambda e:('_null'in e[0],e[0]));dump('GATE_INPUT_SEAL1226_'+name,dict(utc=utc(),answers=answers,inputs=[dict(tag=t,sha256=hashlib.sha256(json.dumps(s,sort_keys=True).encode()).hexdigest())for t,s,c in entries]));outs=wave(entries,'gate1226_'+name,'cg1226_transport_solver.py',dt.datetime.fromisoformat(f['launch_cutoff']));dump('GATE_OUTPUT_SEAL1226_'+name,dict(utc=utc(),outputs={t:pin(G/'outputs'/(t+'.json'))for t in outs},sealed_before_answers=True));plants=[];nulls=[]
 for j in range(4):
  tag='gate_'+name+'_'+str(j);plants.append(dict(case=j,language=f['plant_languages'][j],**grade(outs[tag],d,read(ROOT/answers[tag]['path']),cap)));nulls.append(dict(case=j,status=outs[tag+'_null']['status'],seconds=outs[tag+'_null']['seconds']))
 successes=sum(x['success']for x in plants);passed=successes>=3 and all(x['status']=='UNSAT'for x in nulls);result=dict(utc=utc(),name=name,status='PASS'if passed else'FAIL',successes=successes,marginal=successes==3 and passed,plants=plants,nulls=nulls,strict_nonidentity=stricts,cap_seconds=cap);dump('GATE1226_'+name,result);from cg1226_report import report
 report();checkpoint('sealed gate '+result['status']+' '+name);return result

def freeze_eye(name):
 clock('Eye_freeze:'+name);g=read(R/('GATE1226_'+name+'.json'));assert g['status']=='PASS';d=read(R/('GATE_FREEZE1226_'+name+'.json'))['host'];remaining=(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()
 if remaining<5160:
  dump('EYE_DEFERRED1226_'+name,dict(utc=utc(),remaining=remaining,required=5160,reason='Full3600sEye+25mincloseout+checkpointcannotfit.'));return False
 old=read(OLD/'FREEZE1223_SADDLE_REFRACTION83__V_FREE_TRANSPORT1.json');dump('FREEZE1226_'+name,dict(utc=utc(),host=d,gate=pin(R/('GATE1226_'+name+'.json')),solver=pin(ROOT/'scripts/cg1226_transport_solver.py'),model=pin(ROOT/'scripts/cg1226_transport.py'),root=pin(ROOT/'scripts/cg1226_transport_root.py'),independent=pin(ROOT/'scripts/cg1226_transport_replay.cpp'),readability=pin(R/'READABILITY1226.json'),cap_seconds=3600,queue=['Eye']+['parent'+str(j)for j in range(4)]+['contrast'+str(j)for j in range(4)],Eye_input=old['Eye_input'],parents=pin(OLD/'PARENTS1223.json'),contrasts=pin(OLD/('CONTROLS1223_'+name+'.json')),rule='ExactlyoneEyeRcall,no retry; allparentsandcontrastsatequal3600scap. EverySATindependentlyreencrypted; EyeSATthroughA27v3;readableEyeSATstopsallworkforTier2verification.',prior_exposure='All9Eye rootsandparents survived1223, exactframingandadmissiontargets previouslyknown; noheldoutclaim.'))
 checkpoint('FREEZE1226 one Eye R '+name);return True

def eye(name):
 clock('Eye:'+name);f=read(R/('FREEZE1226_'+name+'.json'));d=f['host'];p=f['Eye_input'];assert pin(ROOT/p['path'])==p;entries=[('Eye_'+name,dict(host=d,ct=read(ROOT/p['path'])['ct']),3600)]
 for row in read(OLD/'PARENTS1223.json')['rows'][:4]:
  p=row['input'];assert pin(ROOT/p['path'])==p;entries.append(('Eye_'+name+'_parent'+str(row['case']),dict(host=d,ct=read(ROOT/p['path'])['ct']),3600))
 for row in read(OLD/('CONTROLS1223_'+name+'.json'))['contrasts']:
  p=row['artifact'];assert pin(ROOT/p['path'])==p;a=read(ROOT/p['path']);entries.append(('Eye_'+name+'_contrast'+str(row['case']),dict(host=d,ct=a['ciphertext']),3600))
 outs=wave(entries[:1],'Eye1226_'+name,'cg1226_transport_solver.py');first=outs[entries[0][0]];readable=False
 if first['status']=='SAT':
  assert independent(d,first['key'],first['sigma'],first['plaintext'])==entries[0][1]['ct'];from cg1226_readability import score
  result=score(first['plaintext']);readable=bool(result['accepted_v3']);dump('EYE_SAT1226_'+name,dict(utc=utc(),A27v3=result,independent_reencryption=True,plaintext=pin(G/'outputs'/(entries[0][0]+'.json')),Tier2_required=readable));checkpoint('Eye SAT independently replayed A27v3 '+name)
  if readable:
   dump('STOP_READABLE1226',dict(utc=utc(),name=name,status='READABLE_EYE_SAT_REQUIRES_TIER2'));return True
  dump('PENDING_TEXT_REVIEW1226',dict(utc=utc(),name=name,status='STOPPED_FOR_INTERNAL_TEXT_REVIEW',A27v3=result,reason='A27rejectionalonecannotruleoutreadableFinnish; executorinspectstextbeforeanyfurtherresearch.'));return True
 outs.update(wave(entries[1:],'Eye_comparisons1226_'+name,'cg1226_transport_solver.py'));rows=[]
 for tag,spec,cap in entries:
  o=outs[tag];row=dict(tag=tag,status=o['status'],seconds=o['seconds'],cap=cap)
  if o['status']=='SAT':assert independent(d,o['key'],o['sigma'],o['plaintext'])==spec['ct'];row['independent_full_reencryption']=True
  rows.append(row)
 dump('EYE1226_'+name,dict(utc=utc(),rows=rows,readable=readable));from cg1226_report import report
 report();checkpoint('Eye R and parents contrasts '+name);return False

def queue():
 clock('stage2_start');from cg1226_prefixproof import derive
 derive()
 from cg1226_report import report
 report()
 from cg1226_readability import prepare
 prepare();label=read(R/'DEATH1226.json')['label'];order=list(QUEUE)
 if label=='HOST_CORE':order=[x for x in order if x[0]!=6]+[x for x in order if x[0]==6]
 dump('QUEUE1226',dict(utc=utc(),DEATH=label,order=[candidate(i,r)[0]for i,r in order],Saddle_order_deferred=label=='HOST_CORE',reason='HOST_COREpredictssamehost-clausedeath; Saddledeferredtoend,notexcluded.'if label=='HOST_CORE'else'Originalownerorder.'));checkpoint('stage2 powered queue and A27v3 pins')
 for i,r in order:
  clock('queue_next');name,d,cap=candidate(i,r)
  if not freeze_gate(i,r):continue
  result=gate(name)
  if result['status']=='PASS'and freeze_eye(name):
   if eye(name):return
 deferred=[read(p)for p in R.glob('GATE_BUDGET1226_*.json')];dump('REQUEST_DRAFT_1226',dict(utc=utc(),status='UNSUBMITTED',owner='lane3ownsjobline',requests=deferred,no_external_submission=True));checkpoint('stage2 queue finished and unsubmitted full-cap requests')
 from cg1226_tail import tail
 tail()
if __name__=='__main__':queue()
