"""Fresh 4+4 owner gates and separately frozen qualified Eye R calls."""
from sh1223_controls import *
from sh1223_matched import matched
def freeze_gate(round_number,name):
 clock('gate_freeze:'+name);pilots=read(R/('PILOT1223_'+str(round_number)+'.json'));p=next(x for x in pilots['rows']if x['name']==name);assert p['POWERED'];d=next(d for d in read(R/('PILOT_FREEZE1223_'+str(round_number)+'.json'))['hosts']if d['name']==name);cap=min(3600,8*max(x['seconds']for x in p['plants']));remaining=(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()
 if remaining<cap+8+3600+1500+60:
  prior=R/('GATE_BUDGET1223_'+name+'.json');archive=R/('GATE_BUDGET_INITIAL1223_'+name+'.json')
  if prior.exists()and not archive.exists():write(archive,read(prior))
  rec=dict(utc=utc(),variant=name,status='UNRUN_TIME_LIMIT',gate_cap=cap,remaining=remaining,required_for_next_full_cap_plus_Eye_and_closeout=cap+5168,reason='Next full gate cap plus one3600sEye slot and25mincloseout cannot fit; cap not shortened.');dump('GATE_BUDGET1223_'+name,rec);return False
 dump('GATE_FREEZE1223_'+name,dict(utc=utc(),host=d,cap_seconds=cap,pilot=pin(R/('PILOT1223_'+str(round_number)+'.json')),seed_base=1225500000+round_number*10000+d['index']*100,plant_languages=['EN','FI','EN','FI'],source='Fresh gate-role public works/volumes; disjoint from panel/pilot volumes; sameS2c segmented source.',null_rule='One matchedstructuralnull per plant, frozenmatched kernel, equalcap.',success='At least3/4plants>=1007/1027, bothplanted/recoveredkeys independentlyreencryptall9bodies exactly; residuals therebycertifiedciphertextequivalent; all4nullscompleteUNSAT. Exactly3/4reportedmarginal. CAPPEDfailsgate/UNKNOWNexclusion.',solver=pin(ROOT/'scripts/sh1223_transport_solver.py'),model=pin(ROOT/'scripts/sh1223_transport.py'),root=pin(ROOT/'scripts/sh1223_transport_root.py'),independent=pin(ROOT/'scripts/sh1223_transport_replay.cpp'),null=pin(ROOT/'scripts/sh1223_matched.py'),sealing='All8outputssealedbeforeanswers; input-onlysolver, procedural singleexecutor separation.',reserved=dict(Eye_seconds=3600,closeout_seconds=1500),gate_budget_seconds=4*(cap+8)))
 # Launches are guarded again against a fixed cutoff reserving the full Eye
 # and closeout slots. Unlaunched gate cases fail the gate, never shrink caps.
 f=R/('GATE_FREEZE1223_'+name+'.json');record=read(f);record.update(gate_budget_seconds=cap+8,launch_cutoff=(DEADLINE-dt.timedelta(seconds=5100)).isoformat(),scheduling='Each whole call must fit before the fixedEye+closeout reserve. All8case caps and success rules remain frozen; a case that cannot launch isUNRUN_TIME_LIMIT and cannot pass.');write(f,record)
 checkpoint('fresh 4+4 owner gate freeze '+name);return True
def gate(name):
 clock('gate:'+name);freeze=read(R/('GATE_FREEZE1223_'+name+'.json'));d=freeze['host'];cap=freeze['cap_seconds'];entries=[];answers={}
 for j,lang in enumerate(freeze['plant_languages']):
  books=[x['book']for x in read(R/'SOURCES1223.json')['books']if x['language']==lang and x['role']=='gate'];seed=freeze['seed_base']+j;pt,prov=source_packet(lang,seed,book=books[j//2%len(books)]);key,sigma=draw(seed+9000000,d);ct=encode(d,key,sigma,pt);tag='gate_'+name+'_'+str(j);ap=G/'answers'/(tag+'.json');write(ap,dict(host=d,key=key,sigma=sigma,plaintext=pt,ciphertext=ct,provenance=prov));answers[tag]=pin(ap);entries.append((tag,dict(host=d,ct=ct),cap));z=matched(ct,seed+50000);assert z['status']=='PASS';np=G/'answers'/(tag+'_null_cert.json');write(np,z['certificate']);entries.append((tag+'_null',dict(host=d,ct=z['ciphertext']),cap))
 # Plants first, then all four nulls. Every budget is exactly equal.
 entries.sort(key=lambda e:('_null'in e[0],e[0]));dump('GATE_INPUT_SEAL1223_'+name,dict(utc=utc(),answers=answers,inputs=[dict(tag=t,sha256=hashlib.sha256(json.dumps(s,sort_keys=True).encode()).hexdigest())for t,s,c in entries]));cutoff=dt.datetime.fromisoformat(freeze['launch_cutoff'])if freeze.get('launch_cutoff')else None;outs=wave(entries,'gate1223_'+name,'sh1223_transport_solver.py',cutoff);dump('GATE_OUTPUT_SEAL1223_'+name,dict(utc=utc(),outputs={t:pin(G/'outputs'/(t+'.json'))for t in outs},sealed_before_answers=True));plants=[];nulls=[]
 for j in range(4):
  tag='gate_'+name+'_'+str(j);plants.append(dict(case=j,language=freeze['plant_languages'][j],**grade(outs[tag],d,read(ROOT/answers[tag]['path']),cap)));nulls.append(dict(case=j,status=outs[tag+'_null']['status'],seconds=outs[tag+'_null']['seconds']))
 successes=sum(x['success']for x in plants);passed=successes>=3 and all(x['status']=='UNSAT'for x in nulls);result=dict(utc=utc(),name=name,status='PASS'if passed else 'FAIL',successes=successes,marginal=successes==3 and passed,plants=plants,nulls=nulls,cap_seconds=cap);dump('GATE1223_'+name,result);checkpoint('sealed owner gate '+result['status']+' '+name);return result
def freeze_eye(name):
 clock('Eye_freeze:'+name);gate=read(R/('GATE1223_'+name+'.json'));assert gate['status']=='PASS';d=read(R/('GATE_FREEZE1223_'+name+'.json'))['host'];assert(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>=5100
 dump('FREEZE1223_'+name,dict(utc=utc(),host=d,gate=pin(R/('GATE1223_'+name+'.json')),solver=pin(ROOT/'scripts/sh1223_transport_solver.py'),model=pin(ROOT/'scripts/sh1223_transport.py'),root=pin(ROOT/'scripts/sh1223_transport_root.py'),independent=pin(ROOT/'scripts/sh1223_transport_replay.cpp'),cap_seconds=3600,queue=['Eye',*[f'parent{j}'for j in range(4)],*[f'contrast{j}'for j in range(4)]],Eye_input=read(ROOT/'results/pfxsplit_1209_20261108/SEAL_Eye_PFXWORD7.json')['input'],parents=pin(R/'PARENTS1223.json'),contrasts=pin(R/('CONTROLS1223_'+name+'.json')),rule='ExactlyoneEyeRcall, no retry; allparents/contrastsatequal3600cap. No launch withoutfullcap+1500closeout. EyeSATimmediatelyindependentreencryption,A27v3,Tier2report.',unexamined='Legal complete key under this continuous entrance-transport model; root survival and all9-body design exposure already known.'))
 checkpoint('qualified one-Eye FREEZE1223 '+name)
def eye(name):
 clock('Eye_calls:'+name);freeze=read(R/('FREEZE1223_'+name+'.json'));d=freeze['host'];p=freeze['Eye_input'];assert pin(ROOT/p['path'])==p;entries=[('Eye_'+name,dict(host=d,ct=read(ROOT/p['path'])['ct']),3600)]
 for j in range(4):entries.append(('Eye_'+name+'_parent'+str(j),dict(host=d,ct=read(G/'inputs'/f'parent{j}.json')['ct']),3600))
 controls=read(R/('CONTROLS1223_'+name+'.json'))
 for row in controls['contrasts']:a=read(ROOT/row['artifact']['path']);entries.append(('Eye_'+name+'_contrast'+str(row['case']),dict(host=d,ct=a['ciphertext']),3600))
 outs=wave(entries[:1],'Eye1223_'+name,'sh1223_transport_solver.py');rows=[]
 first=outs[entries[0][0]]
 if first['status']=='SAT':
  assert independent(d,first['key'],first['sigma'],first['plaintext'])==entries[0][1]['ct']
  from sh1223_readability import score
  report=dict(utc=utc(),status='Eye_SAT_INDEPENDENTLY_REENCRYPTED_PENDING_TIER2_REVIEW',A27v3=score(first['plaintext']),plaintext_artifact=pin(G/'outputs'/(entries[0][0]+'.json')),model=freeze,qualification='A legal puzzle plaintext is not automatically readable; independentTier2review and prediction checks remain required.')
  dump('TIER2_1223_'+name,report);print('EYE_SAT_INDEPENDENTLY_REENCRYPTED',name,flush=True);checkpoint('immediate Eye SAT reencryption A27v3 and Tier2 receipt '+name)
 outs.update(wave(entries[1:],'Eye_comparisons1223_'+name,'sh1223_transport_solver.py'))
 for tag,spec,cap in entries:
  o=outs[tag];row=dict(tag=tag,status=o['status'],seconds=o['seconds'],cap=cap)
  if o['status']=='SAT':
   assert independent(d,o['key'],o['sigma'],o['plaintext'])==spec['ct'];row['independent_full_reencryption']=True
   if tag=='Eye_'+name:
    from sh1223_readability import score
    row['A27v3']=score(o['plaintext']);dump('TIER2_1223_'+name,dict(utc=utc(),status='Eye_SAT_INDEPENDENTLY_REENCRYPTED',row=row,plaintext_artifact=pin(G/'outputs'/(tag+'.json')),model=freeze,qualification='A legal puzzle plaintext is not automatically readable; apply existingTier2rigor immediately.'));print('EYE_SAT_INDEPENDENTLY_REENCRYPTED',name,flush=True)
  rows.append(row)
 dump('EYE1223_'+name,dict(utc=utc(),rows=rows));checkpoint('qualified Eye R and matched comparison verdicts '+name)
if __name__=='__main__':
 command=sys.argv[1]
 if command=='freeze_gate':freeze_gate(int(sys.argv[2]),sys.argv[3])
 elif command=='gate':gate(sys.argv[2])
 elif command=='freeze_eye':freeze_eye(sys.argv[2])
 else:eye(sys.argv[2])
