"""Conditional fresh gate or one frozen legality-only Eye comparison."""
from m106_1204_models import *
from m106_1204_engine import call
from m106_1204_selector import select
from m106_1204_sources import source_packet
from m106_1204_parent import parent_null,build as build_parent,selftest as parent_selftest
from m106_1204_readability import prepare as prepare_readability,score
from m106_1204_request import draft
FALLBACK_CAP=600
CORE=['models.py','sources.py','solver.cpp','afhost.cpp','engine.py','supervisor.py','selector.py','parent.py','nullnative.cpp','readability.py','stage5.py']

def remaining():return(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()
def cfg():return next(d for d in designs(2)if d['name']=='PFXCOUNT7')
def sealed_result(tag):
 s=read(R/f'SEAL_{tag}.json')
 return read(ROOT/s['output']['path'])if s['output']and s['resource']['reason']=='EXIT'else dict(status='CAPPED',seconds=s['resource']['seconds'],external_reason=s['resource']['reason'])
def prepare():
 clock('stage5_auxiliary_before');worker_policy('stage5_auxiliary')
 if not(G/'independent.dylib').exists():build_parent()
 if not(R/'PARENT_PREFLIGHT1204.json').exists():parent_selftest()
 if not(R/'READABILITY1204.json').exists():prepare_readability()

def pins():return[pin(ROOT/'scripts'/('m106_1204_'+p))for p in CORE]+[pin(G/'m106_1204_solver'),pin(G/'independent.dylib'),pin(G/'lm27.npy')]+[pin(G/f'selector_{l}.npy')for l in('EN','FI')]

def freeze_gate():
 clock('stage5_gate_freeze_before');assert read(R/'PILOT1204.json')['powered']==['PFXCOUNT7'];prepare();c=cfg()
 f=dict(utc=utc(),model=c,pins=pins(),selector=pin(R/'SELECTOR1204.json'),readability=pin(R/'READABILITY1204.json'),reservations=pin(R/'RESERVATIONS1204.json'),rung='R',cap=1800,plants=8,languages=['EN']*4+['FI']*4,books=[25344,2097]*2+[62953,38979]*2,seeds=list(range(1204400000,1204400008)),null_seeds=list(range(1204450000,1204450008)),null_law='1199structuralparents,all9first49locked,detectedisomorphs/borders/openings/histogramsanddoubleboundretained',success='>=3/4ENand>=3/4FIwith>=1007/1027correct, allresiduals jointlycertifiedequivalentbytwocompletelegalallbodyreencryptionkeys. NullanyfulllegalSATfails, cappedwithoutoutput reportedseparately; all16outputssealbeforeanyanswer.',separation='Separate inputs/answers/outputs; procedural oneexecutor, notindependent orOSenforcedblinding.',Eye_bytes_read=False)
 dump('DECODER_FREEZE1204',f);dump('GATE_FREEZE1204',f);checkpoint('DECODER_FREEZE1204 GATE_FREEZE1204 before fresh owner plants');write(G/'GATE_COMMIT1204.json',dict(commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),freeze=pin(R/'GATE_FREEZE1204.json')))

def verify(name,marker):
 f=read(R/name);p=read(G/marker);assert pin(R/name)==p['freeze'];assert hashlib.sha256(subprocess.check_output(['git','show',p['commit']+':'+str((R/name).relative_to(ROOT))])).hexdigest()==p['freeze']['sha256'];subprocess.run(['git','fetch','origin','main'],check=True);assert subprocess.run(['git','merge-base','--is-ancestor',p['commit'],'origin/main']).returncode==0
 for z in f['pins']:assert pin(ROOT/z['path'])==z,('FREEZE_DRIFT',z['path'])
 return f,p

def gate():
 clock('stage5_gate_start');f,marker=verify('GATE_FREEZE1204.json','GATE_COMMIT1204.json');c=f['model'];jobs=[];answers=[]
 assert not(R/'GATE_INPUT_SEAL1204.json').exists(),'Fresh gate is single-use'
 for i,(l,b,seed)in enumerate(zip(f['languages'],f['books'],f['seeds'])):
  pt,prov=source_packet(l,seed,book=b);k,s=draw(seed+9000000,c);ct=encode(c,k,s,pt);assert replay(c,k,s,pt)==ct;ap=G/f'answers/gate_{i}.json';write(ap,dict(key=k,sigma=s,plaintext=pt,ciphertext=ct,language=l,book=b,provenance=prov));answers.append(pin(ap));null=parent_null(ct,f['null_seeds'][i]);assert null['status']=='PASS';np=G/f'inputs/gate_null_{i}.json';write(np,null)
  for isnull,data in[(False,ct),(True,null['ciphertext'])]:
   tag=f'gate_{i}'+('_null'if isnull else'');ip=G/f'inputs/{tag}_export.json';write(ip,dict(config=c,ct=data));jobs.append((tag,ip,isnull,i))
 dump('GATE_INPUT_SEAL1204',dict(utc=utc(),answers=answers,inputs=[dict(tag=t,input=pin(p),null=n,plant=i)for t,p,n,i in jobs],all_before_decode=True,gate_freeze=pin(R/'GATE_FREEZE1204.json')))
 for t,p,isnull,i in jobs:
  if remaining()<3030:
   dump('OWNER_GATE1204',dict(status='INCOMPLETE_TIME_LIMIT',reason='Another full frozen1800scall cannotfit remaininghardcappluscloseout. Outputssealed,answersunopened,noownercredit.',completed=sum((R/f'SEAL_{j[0]}.json').exists()for j in jobs),planned=16,Eye_bytes_read=False));draft('Fresh gate incomplete at hard task time limit; no R Eye recovery authorization.');checkpoint('fresh owner gate time-limit checkpoint without answer reveal');return False
  call(read(p),1800,t);checkpoint('fresh owner gate raw output sealed '+t+' answers unopened')
 dump('GATE_OUTPUT_SEAL1204',dict(utc=utc(),all16sealed_before_answers=True,outputs=[pin(R/f'SEAL_{t}.json')for t,p,n,i in jobs]))
 pg=[];ng=[]
 for t,p,isnull,i in jobs:
  o=sealed_result(t);spec=read(p)
  if isnull:
   if o['status']=='SAT':valid(o,c,spec['ct']);ng.append(dict(plant=i,status='SAT',success=False,readable_A27v3_report_only=score(o['plaintext'])['accepted_v3']))
   else:ng.append(dict(plant=i,status=o['status'],success=o.get('external_reason')in(None,'TIME'),no_plaintext_output=True,not_UNSAT=o['status']=='CAPPED',external_reason=o.get('external_reason')))
  else:
   assert o['status']!='UNSAT','FAILED_CONTROL: exact decoder rejects a legal planted puzzle';q,sel=select(o,c,spec['ct']);write(G/f'outputs/{t}_selected.json',q);pg.append(grade(q,c,read(ROOT/answers[i]['path']))|dict(language=f['languages'][i],selection=sel))
 ok=all(sum(g['gate_success']for g in pg if g['language']==l)>=3 for l in('EN','FI'))and all(g['success']for g in ng);dump('OWNER_GATE1204',dict(utc=utc(),status='PASS'if ok else'FAIL',plant_grades=pg,null_grades=ng,all16outputs_sealed_before_answers=True,one_R_Eye_authorized=ok));checkpoint('fresh bilingual owner gate '+('PASS'if ok else'FAIL'));return ok

def probe():
 clock('legality_probe_before');c=cfg();dump('PROBE_FREEZE1204',dict(utc=utc(),model=c,cap=FALLBACK_CAP,seed=1204049000,law='One single iid83string49cells inbody0; no resetor concatenatedpacket substitution.',new2034='Proceedonlyif49cellSATwitness independentlyphysicallyreencrypts; caps/UNSATareUNRESOLVED, no Eyeaccess.',solver=pin(G/'m106_1204_solver')))
 rng=random.Random(1204049000);ct=[[rng.randrange(83)for _ in range(49)]];o=call(dict(config=c,ct=ct),FALLBACK_CAP,'probe_iid49');ok=o['status']=='SAT'and o['seconds']<=FALLBACK_CAP
 if ok:valid(o,c,ct)
 dump('PROBE1204',dict(utc=utc(),status=o['status'],seconds=o['seconds'],certified_cells=49 if ok else 0,new2034_pass=ok,independent_physical_replay=ok,seal=pin(R/'SEAL_probe_iid49.json')));checkpoint('single iid49 measurability probe '+o['status']);return ok

def freeze_eye(mode):
 clock('FREEZE1204_before_Eye');prepare();c=cfg();passed=mode=='GATED_R'
 if passed:assert read(R/'OWNER_GATE1204.json')['status']=='PASS'
 else:assert read(R/'PROBE1204.json')['new2034_pass']
 cap=3600 if passed else FALLBACK_CAP;n=4 if passed else 2
 if remaining()<cap+180: draft('Required frozen Eye call cannot fit task hard limit.');return False
 # Only metadata is read here. The cache itself is unopened until after push.
 source=str(G.parent/'rg1199/inputs/Eye_cached.json')
 f=dict(utc=utc(),mode=mode,model=c,pins=pins(),selector=pin(R/'SELECTOR1204.json'),null_builder=pin(ROOT/'scripts/m106_1204_parent.py'),packet_source=source,framed_packet_sha256='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',packet_lengths=L,packet_order=['E1','W1','E2','W2','E3','W3','E4','W4','E5'],Eye_cap=cap,parent_nulls=n,parent_seeds=list(range(1204500000,1204500000+n)),Eye_call_count=1,null_cap=cap,prior_facts='All9openingforks/mask/isomorphs and published12featurecolumnprofile; no heldoutmessageclaim.',unexamined='Whether this frozen admitted deterministic prefixcounter clock admits any full legal Eye plaintext or an exact firstdeath, and how structurallypreservedparentsbehave.',counting=dict(total_paid_bits=c['total_paid_bits'],crossover_cells=c['counting_horizon']),readability='A27v3reportonlyplusliteralinspection ofanySAT; stoponreadable text.',Eye_bytes_read=False)
 dump('FREEZE1204',f);checkpoint('FREEZE1204 '+mode+' before any Eye byte read or hash');write(G/'FREEZE_COMMIT1204.json',dict(commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),freeze=pin(R/'FREEZE1204.json')));return True

def eye(continue_after_inspection=False):
 clock('Eye_stage_start');f,marker=verify('FREEZE1204.json','FREEZE_COMMIT1204.json');c=f['model'];ep=G/'inputs/Eye_cached.json'
 if not ep.exists():
  assert not(R/'EYE_ACCESS1204.json').exists(),'No second Eye import';raw=Path(f['packet_source']).read_bytes();assert hashlib.sha256(raw).hexdigest()==f['framed_packet_sha256'];ep.write_bytes(raw);dump('EYE_ACCESS1204',dict(utc=utc(),packet=pin(ep),freeze_commit=marker['commit'],freeze_pushed_before_access=True,one_import=True))
 ct=read(ep);ct=ct.get('ct',ct.get('ciphertext'));assert list(map(len,ct))==L
 packets=[('Eye',ct)]
 for i,seed in enumerate(f['parent_seeds']):
  p=parent_null(ct,seed);assert p['status']=='PASS';pp=G/f'inputs/Eye_parent_{i}.json';write(pp,p);dump(f'PARENT_CERT1204_{i}',dict(artifact=pin(pp),certificate=p['certificate']));packets.append((f'parent{i}',p['ciphertext']))
 dump('EYE_INPUT_SEAL1204',dict(utc=utc(),cap=f['Eye_cap'],calls=[dict(label=n,digest=hashlib.sha256(json.dumps(p).encode()).hexdigest())for n,p in packets],all_before_decode=True,one_Eye_call=True))
 rows=[]
 for n,p in packets:
  if remaining()<f['Eye_cap']+180:rows.append(dict(label=n,status='NOT_RUN_TIME_LIMIT'));continue
  spec=dict(config=c,ct=p,frontier=1 if f['mode']=='GATED_R'else 2);o=call(spec,f['Eye_cap'],'Eye_'+n);q,sel=select(o,c,p);row=dict(label=n,status=o['status'],seconds=o['seconds'],selection=sel,solved_horizon=o.get('solved_horizon',0),counting_crossover=c['counting_horizon'],readable=False)
  if 'prefix_witness'in o:
   w=o['prefix_witness'];lengths=list(map(len,w['plaintext']));prefix=[rr[:nn]for rr,nn in zip(p,lengths)];valid(w,c,prefix);row['prefix_physical_replay']=True
  fd=o.get('first_death_cell');row['first_death_bracket']=[fd,fd]if fd is not None else[o.get('solved_horizon',0)+1,1028]
  if q['status']=='SAT':
   valid(q,c,p);row['score']=score(q['plaintext']);row['readable']=row['score']['accepted_v3'];row['plaintext']=[''.join(ABC[a]for a in rr)for rr in q['plaintext']];write(G/f'outputs/Eye_{n}_selected.json',q)
  rows.append(row);dump('EYE1204',dict(utc=utc(),mode=f['mode'],rows=rows,Eye_call_count=sum(r['label']=='Eye'for r in rows),readable_Eye=any(r['label']=='Eye'and r.get('readable')for r in rows)));checkpoint('frozen '+n+' exact legality output and independent replay')
  if n=='Eye'and q['status']=='SAT'and(row['readable']or not continue_after_inspection):
   # Return every full SAT to the executor for literal readability inspection.
   # Any readable text ends research immediately; no interpretation is added.
   print(json.dumps(dict(Eye_SAT_for_literal_inspection=row)),flush=True);return 'INSPECT_SAT'
 clock('Eye_stage_complete');return 'COMPLETE'

if __name__=='__main__':
 action=sys.argv[1]
 if action=='prepare':prepare()
 elif action=='freeze_gate':freeze_gate()
 elif action=='gate':gate()
 elif action=='probe':probe()
 elif action=='freeze_eye':freeze_eye(sys.argv[2])
 elif action=='eye':eye('--continue-after-inspection'in sys.argv)
