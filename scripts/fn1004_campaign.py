"""Serial exact natural-crib puzzle campaigns, frozen ladder and sealed grading."""
from fn1004_common import *
from fn1004_counts import d1
from fn1004_plants import menu_plant,keyed,PAIRS
from fn1004_extract import normalized_map
from fn1004_search import call,hits
from fn1004_physical import encrypt,decode
from fn1004_nulls import generate,independent_blocks,native_blocks

def cribs(e,A):return [[ALPH[A].index(c)for c in s]for s in e['prefixes']]
def entries(m):return [(k,i,e)for k in ['real','D1','D2']for i,e in enumerate(m[k])]
def loadcalls():return {x['name']:x for x in (json.loads(s)for s in (G/'calls1004.jsonl').read_text().splitlines())}if(G/'calls1004.jsonl').exists()else{}
SAVED=loadcalls()
def rawcall(name,a,ct,e,cap):
 if name in SAVED:
  s=SAVED[name];assert sha(G/'inputs'/(name+'.in'))==s['input_sha256']and sha(G/'outputs'/(name+'.jsonl'))==s['output_sha256'];return s
 s=call(name,a['model'],ct,cribs(e,a['A']),cap=cap,A=a['A']);SAVED[name]=s;return s

def ladder(name,a,ct,e,stop_on_hit=False,eye_remaining=None):
 r=[rawcall(name+'_r1',a,ct,e,60)]
 if not r[-1]['exhaustive']and r[-1]['status']=='UNKNOWN'and not(stop_on_hit and r[-1]['hits']):
  if elapsed()+902<12000 and(eye_remaining is None or eye_remaining-r[0]['wall_seconds']>=602):r.append(rawcall(name+'_r2',a,ct,e,600))
  else:write(R/'TIME_LIMIT1004.json',dict(stage=name,blocker='The600second rung2 plus closeout orperarm30minuteEye budget doesnotfit remainingtime; callstaysUNKNOWN, noabsence/gatecredit',elapsed=elapsed()))
 hh={digest([h['w'],h['q']]):h for s in r for h in hits(s['name'])}
 return dict(name=name,rungs=[s['name']for s in r],exhaustive=r[-1]['exhaustive'],hits=len(hh),witnesses=list(hh.values()),seconds=sum(s['seconds']for s in r),wall_seconds=sum(s['wall_seconds']for s in r),nodes=sum(s['nodes']for s in r),rung1_cap=not r[0]['exhaustive'],cap=not r[-1]['exhaustive'])

def real_slots(pool,n,rng):
 if len(pool)>=n:return rng.sample(pool,n)
 assert pool
 out=[]
 while len(out)<n:
  block=pool[:];rng.shuffle(block)
  for e in block:
   out.append(dict(e,id=e['id']+f'#slot{len(out)}'))
   if len(out)==n:break
 return out

def submenu(a,truth,seed):
 base=read(G/f'menu_{a["arm"]}.json');rng=random.Random(seed);real=real_slots(base['real'],999,rng);hidden=rng.randrange(1000);real.insert(hidden,truth);D1=d1(real,a['A'],1004100000);D2=rng.sample(base['D2'],100)if base['D2']else[]
 if not D2:D1+=d1(real[:100],a['A'],1004600000)
 return dict(real=real,D1=D1,D2=D2),hidden

def sweep(phase,a,i,ct,m,hidden=None,stop_bad=True,eye=False):
 rows=[];started=time.monotonic()
 for kind,k,e in entries(m):
  if eye and phase=='EYE'and time.monotonic()-started+62>1800:break
  if elapsed()+362>=12000:
   write(R/'TIME_LIMIT1004.json',dict(stage=phase,arm=a['arm'],plant=i,completed=len(rows),planned=len(entries(m)),elapsed=elapsed(),blocker='200minute conservative machine budget cannot admit another60second rung1 plus300second closeout'));break
  name=f'{phase}_{a["arm"]}_p{i}_{kind}_{k:05d}';s=ladder(name,a,ct,e,stop_on_hit=eye,eye_remaining=1800-(time.monotonic()-started)if eye and phase=='EYE'else None);s.update(phase=phase,arm=a['arm'],plant=i,kind=kind,index=k,entry=e['id']);rows.append(s)
  # Persist complete witnesses under ignored bulk, receipts retain hashes/counts.
  append(G/'logical_calls.jsonl',s)
  positive=hidden is not None and kind=='real'and k==hidden
  if s['hits']and(eye or not positive):
   if eye:
    h=s['witnesses'][0];text=[''.join(ALPH[a['A']][c]for c in b)for b in h['text']];write(R/'EYE_HIT1004.json',dict(label='EYE_CANDIDATE'if phase=='EYE'and kind=='real'else'EYE_LOOSE',arm=a['arm'],phase=phase,kind=kind,entry=e['id'],witness=h,decoded_text=text,independent_reencryption=encrypt(a['model'],h['w'],h['q'],h['text'],a['A'])==ct,solved=False));print('IMMEDIATE_EYE_HIT',canon(text),flush=True)
   if stop_bad:break
  if s['cap']and not positive and stop_bad:break
  if eye and phase=='EYE'and time.monotonic()-started>=1800:break
  if len(rows)%200==0:
   write(G/f'progress_{phase}_{a["arm"]}_{i}.json',dict(calls=len(rows),planned=len(entries(m)),caps=sum(s['cap']for s in rows)));print(phase,a['arm'],i,len(rows),'/',len(entries(m)),flush=True)
 return rows

def seal(phase,rows):
 p=G/f'{phase}_logical.json';write(p,rows);write(R/f'{phase}_OUTPUT_SEAL1004.json',dict(calls=len(rows),sha256=sha(p),before_answer_grading=True,procedural_same_executor=True))
def grade(a,i,phase,rows,ans,ct,hidden):
 rr=[s for s in rows if s['arm']==a['arm']and s['plant']==i and s['phase']==phase];hh=[h for s in rr if s['kind']=='real'for h in s['witnesses']];h=min(hh,key=lambda h:(h['w'],h['q']))if hh else None
 correct=0;valid=False
 if h:
  assert decode(a['model'],h['w'],h['q'],ct,a['A'])==h['text'];assert encrypt(a['model'],h['w'],h['q'],h['text'],a['A'])==ct;assert encrypt(a['model'],ans['w'],ans['q'],ans['text'],a['A'])==ct;correct=sum(x==y for a,b in zip(h['text'],ans['text'])for x,y in zip(a,b));valid=True
 controls=[s for s in rr if s['kind']!='real'or s['index']!=hidden];bad=sum(s['hits']for s in controls);caps=sum(s['cap']for s in controls)
 return dict(arm=a['arm'],plant=i,correct=correct,residual=1027-correct,exact=correct==1027,valid=valid,equivalence_certificate=valid,control_keys=bad,control_caps=caps,truth_keys=sum(s['hits']for s in rr if s['kind']=='real'and s['index']==hidden),calls=len(rr),complete=len(rr)==2100,passed=correct>=1007 and valid and bad==caps==0 and len(rr)==2100)

def power_arm(a,j):
 plans=[];seals=[]
 for i,e in enumerate(read(G/f'reserved_{a["arm"]}.json')):
  seed=1004200000+10000*j+i;m,hidden=submenu(a,e,seed);spec=next(s for s in read(G/'source_specs.json')if s['id']==a['source']);source=normalized_map((ROOT/spec['path']).read_text(),a['A'],'R1')[1];ans,ct=menu_plant(e,source,a['A'],seed,a['model']);ans['hidden']=hidden
  ip=G/'inputs'/f'POWER_{a["arm"]}_{i}.json';ap=G/'answers'/f'POWER_{a["arm"]}_{i}.json';mp=G/f'POWER_menu_{a["arm"]}_{i}.json';write(ip,dict(ct=ct));write(ap,ans);write(mp,m);seals.append(dict(arm=a['arm'],plant=i,seed=seed,input_sha256=sha(ip),answer_sha256=sha(ap),menu_sha256=sha(mp),forks=36,copied_passages=18));plans.append((i,ct,m,hidden))
 write(R/f'POWER_INPUT_{a["arm"]}_1004.json',dict(plants=seals,before_solver=True));rows=[]
 for i,ct,m,hid in plans:
  rows+=sweep('POWER',a,i,ct,m,hid)
  if any(s['cap']or s['hits']for s in rows if s['plant']==i and(s['kind']!='real'or s['index']!=hid)):break
 seal('POWER_'+a['arm'],rows);gs=[]
 for i,ct,m,hid in plans:
  ans=read(G/'answers'/f'POWER_{a["arm"]}_{i}.json');gs.append(grade(a,i,'POWER',rows,ans,ct,hid))
 return dict(arm=a['arm'],eligible=all(g['passed']and g['exact']for g in gs)and len(gs)==2,rows=gs,calls=len(rows),caps=sum(s['cap']for s in rows),keys=sum(s['hits']for s in rows),rung1_caps=sum(s['rung1_cap']for s in rows),reason='PASS'if all(g['passed']and g['exact']for g in gs)else'UNRESOLVED_CAP_OR_RECOVERY_OR_CONTROL',seconds=sum(s['wall_seconds']for s in rows))

def power():
 clock('stage2_power_before');assert read(R/'MENU_PUSHED1004.json')['pushed'];menu=read(R/'MENU1004.json');results=[];active=[]
 for j,a in enumerate(menu['arms']):
  clock('stage2_arm_before',arm=a['arm']);r=power_arm(a,j);results.append(r);active.append(a)
  if not r['eligible']and a['A']==30 and r['caps']:
   fallback=next(x for x in menu['fallbacks']if x['arm']==a['arm']+'_A1');clock('stage2_fallback_before',arm=fallback['arm'])
   if fallback['status']=='READY':results.append(power_arm(fallback,j+4));active.append(fallback)
  write(R/'POWER1004.json',dict(arms=results,owner_gate_credit=False));write(G/'active_arms.json',active);clock('stage2_arm_checkpoint',arm=a['arm'],result=r)
 clock('stage2_power_checkpoint',eligible=[x['arm']for x in results if x['eligible']])

def gate_generate():
 from fn1004_sourceplant import packet,provenance
 clock('stage3_generate_before');assert read(R/'GATE_PUSHED1004.json')['pushed'];f=read(R/'FREEZE1004.json');seals=[];plans=[]
 for j,a in enumerate(f['arms']):
  books=[b for b in f['source_books']if b['arm']==a['arm']]
  for i,b in enumerate(books):
   seed=1004300000+10000*j+i;src=packet(f'A{a["A"]}',b['book'],seed);provenance(src);ans,ct=keyed(src['plaintext'],a['A'],seed+10000,a['model']);e=dict(id=f'GATE_TRUE_{a["arm"]}_{i}',kind='real',prefixes=[''.join(ALPH[a['A']][c]for c in row[:n])for row,n in zip(ans['text'],a['shape'])]);m,hidden=submenu(a,e,1004400000+10000*j+i);ans.update(hidden=hidden,source=src,book=b['book']);ip=G/'inputs'/f'GATE_{a["arm"]}_{i}.json';ap=G/'answers'/f'GATE_{a["arm"]}_{i}.json';mp=G/f'GATE_menu_{a["arm"]}_{i}.json';write(ip,dict(ct=ct));write(ap,ans);write(mp,m)
   assert independent_blocks(ct)==native_blocks(ct,'938_943');null,cert=generate(ct,1004500000+10000*j+i,extra_pairs=PAIRS);assert cert['label']=='NULL_CERTIFIED';np=G/'inputs'/f'GATE_NULL_{a["arm"]}_{i}.json';write(np,dict(ct=null,certificate=cert));seals.append(dict(arm=a['arm'],plant=i,seed=seed,book=b['book'],input_sha256=sha(ip),answer_sha256=sha(ap),menu_sha256=sha(mp),null_sha256=sha(np),forks=36,copied_passages=18));plans.append(dict(arm=a['arm'],plant=i,hidden=hidden))
 write(R/'GATE_INPUT_SEAL1004.json',dict(plants=seals,before_solver=True));write(G/'gate_plans.json',plans);clock('stage3_generate_checkpoint',plants=len(plans))

def gate():
 clock('stage3_gate_before');f=read(R/'FREEZE1004.json');plans=read(G/'gate_plans.json');rows=[];skipped=set()
 for a in f['arms']:
  for p in [p for p in plans if p['arm']==a['arm']]:
   i=p['plant'];m=read(G/f'GATE_menu_{a["arm"]}_{i}.json');rr=sweep('GATE',a,i,read(G/'inputs'/f'GATE_{a["arm"]}_{i}.json')['ct'],m,p['hidden']);rows+=rr
   if any(s['cap']or s['hits']for s in rr if s['kind']!='real'or s['index']!=p['hidden']):skipped.add(a['arm']);break
   nn=sweep('GATE_NULL',a,i,read(G/'inputs'/f'GATE_NULL_{a["arm"]}_{i}.json')['ct'],m);rows+=nn
   if any(s['cap']or s['hits']for s in nn):skipped.add(a['arm']);break
  clock('stage3_gate_arm_checkpoint',arm=a['arm'],calls=sum(s['arm']==a['arm']for s in rows),unresolved=a['arm']in skipped)
 seal('GATE',rows);grades=[];arms=[]
 for a in f['arms']:
  for p in [p for p in plans if p['arm']==a['arm']]:
   i=p['plant'];g=grade(a,i,'GATE',rows,read(G/'answers'/f'GATE_{a["arm"]}_{i}.json'),read(G/'inputs'/f'GATE_{a["arm"]}_{i}.json')['ct'],p['hidden']);nn=[s for s in rows if s['arm']==a['arm']and s['plant']==i and s['phase']=='GATE_NULL'];g.update(null_calls=len(nn),null_keys=sum(s['hits']for s in nn),null_caps=sum(s['cap']for s in nn));g['passed']=g['passed']and len(nn)==2100 and g['null_keys']==g['null_caps']==0;grades.append(g)
  gs=[g for g in grades if g['arm']==a['arm']];arms.append(dict(arm=a['arm'],recoveries=sum(g['passed']for g in gs),total=4,passed=sum(g['passed']for g in gs)>=3 and a['arm']not in skipped and all(g['complete']and g['null_calls']==2100 and g['control_keys']==g['control_caps']==g['null_keys']==g['null_caps']==0 for g in gs)))
 write(R/'GATE1004.json',dict(arms=arms,rows=grades,calls=len(rows),keys=sum(s['hits']for s in rows),caps=sum(s['cap']for s in rows)));clock('stage3_gate_checkpoint',arms=arms)

def eye():
 clock('stage4_before');assert read(R/'FRESHNESS_CLOSE1004.json')['credited'];f=read(R/'FREEZE1004.json');passed={a['arm']for a in read(R/'GATE1004.json')['arms']if a['passed']};arms=[a for a in f['arms']if a['arm']in passed];assert arms
 pin=read(R/'PINS1004.json')['packet_metadata_only'];assert not(R/'EYE_ACCESS1004.json').exists();write(R/'EYE_ACCESS1004.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),arms=[a['arm']for a in arms],unexamined='Any legal exact key for frozen Finnish source menus; all-nine tree/copy facts are prior calibration.'))
 raw=Path(pin['path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==pin['sha256'];packet=json.loads(raw);ct=packet['ciphertext'];validate_framing(ct);write(G/'EYE_INPUT.json',packet);assert independent_blocks(ct)==native_blocks(ct,'938_943');out=[]
 for j,a in enumerate(f['arms']):
  if a['arm']not in passed:continue
  clock('stage4_arm_before',arm=a['arm']);m=read(G/f'menu_{a["arm"]}.json');rows=[];certs=[];nulls=[]
  for i in range(4):
   n,c=generate(ct,1004900000+4*j+i);assert c['label']=='NULL_CERTIFIED';nulls.append(n);certs.append(c);write(G/'inputs'/f'EYE_NULL_{a["arm"]}_{i}.json',dict(ct=n,certificate=c))
  write(R/f'EYE_NULL_CERTS_{a["arm"]}_1004.json',certs)
  for i,n in enumerate(nulls):
   # Null submenu uses a seeded natural real entry, never a plant truth.
   base=read(G/f'menu_{a["arm"]}.json');rng=random.Random(1004700000+10000*j+i);truth=rng.choice(base['real']);pool=[e for e in base['real']if e['id']!=truth['id']];real=real_slots(pool,999,rng)+[truth];D1=d1(real,a['A'],1004100000);D2=rng.sample(base['D2'],100)if base['D2']else[]
   if not D2:D1+=d1(real[:100],a['A'],1004600000)
   nm=dict(real=real,D1=D1,D2=D2);write(G/f'EYE_NULL_menu_{a["arm"]}_{i}.json',nm);rr=sweep('EYE_NULL',a,i,n,nm,eye=True);rows+=rr
   if any(s['hits']or s['cap']for s in rr):break
  if len(rows)==8400 and not any(s['hits']or s['cap']for s in rows):rows+=sweep('EYE',a,0,ct,m,eye=True)
  seal('EYE_'+a['arm'],rows);classes={k:dict(calls=len(v),physical_calls=sum(len(s['rungs'])for s in v),rung1_caps=sum(s['rung1_cap']for s in v),keys=sum(s['hits']for s in v),caps=sum(s['cap']for s in v),seconds=sum(s['wall_seconds']for s in v),native_seconds=sum(s['seconds']for s in v))for k in ['EYE_real','EYE_D1','EYE_D2','EYE_NULL_real','EYE_NULL_D1','EYE_NULL_D2']for v in [[s for s in rows if s['phase']+'_'+s['kind']==k]]};complete=len(rows)==8400+len(entries(m));label=read(R/'EYE_HIT1004.json')['label']if(R/'EYE_HIT1004.json').exists()else'EYE_EMPTY'if complete and not any(s['cap']for s in rows)else'EYE_PARTIAL';out.append(dict(arm=a['arm'],label=label,classes=classes,complete=complete,planned_eye=len(entries(m)),nulls_first=True));write(R/'EYE_RUN1004.json',dict(arms=out));clock('stage4_arm_checkpoint',arm=a['arm'],label=label)
  if(R/'EYE_HIT1004.json').exists():break
 clock('stage4_checkpoint',arms=[dict(arm=a['arm'],label=a['label'])for a in out])
if __name__=='__main__':{'power':power,'generate':gate_generate,'gate':gate,'eye':eye}[sys.argv[1]]()
