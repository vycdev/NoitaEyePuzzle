"""One frozen crib-conditioned Eye run, only after a fresh gate and pushed freeze."""
from cb1129_sources import *
from cb1129_language import score,features

def pushed(path):
 subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True)
 assert subprocess.check_output(['git','show','origin/main:'+str(path.relative_to(ROOT))])==path.read_bytes(),'Freeze must be pushed'

def freeze():
 clock('stage4_freeze_before');gate=read(R/'GATE1129.json');assert gate['passed'];price=read(R/'PRICE1129.json');assert price['PRICED']
 write(R/'FREEZE1129.json',dict(status='FROZEN_BEFORE_SOLE_EYE_READ',runner=pin(ROOT/'scripts/cb1129_native.cpp'),adapter=pin(ROOT/'scripts/cb1129_runner.py'),controller=pin(Path(__file__)),binary=pin(G/'batch'),runtime=[pin(ROOT/'scripts'/n) for n in ['cb1129_common.py','cb1129_sources.py','cb1129_language.py']],levers=pin(R/'SOUNDNESS1129.md'),rung=151,shape=SHAPE,entries=price['entries'],real_entries=price['frozen_entries_each'],decoy_entries=price['frozen_entries_each'],replay_entries_each=25,order='Replay before new entries. Within each phase: member uid ascending; parent Eye then null0..3; real then decoy; each frozen list in unchanged1089first-occurrence order. Packet circuits reused per member/parent; no learned state between cribs.',decoy_law=pin(ROOT/'results/cribdeck_1089_20261106/DECOY_PREPARATION1089.json'),models=pin(R/'MEMBERS1129.json'),gate=pin(R/'GATE1129.json'),price=pin(R/'PRICE1129.json'),raw_source='generated/kt1110/sweep/Eye.json',packet_sha256=read(R/'PINS1129.json')['packet_sha256_metadata_only'],raw_reads_allowed=1,null_seeds=list(range(1122300000,1122300004)),null_rule=pin(ROOT/'scripts/m86_1084_nulls.py'),selector=pin(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json'),scorer=pin(ROOT/'results/free_select_1076_20261105/SCORER1076.json'),caps=dict(real_Eye_seconds=60,decoy_Eye_seconds=10,null_seconds=10,nodes=10000000,total_seconds=5100,absolute_stage4_awake=11700),replay_contract=pin(R/'REPLAY_CONTRACT1129.md'),verdicts='Replay must reproduce10000EMPTY:completed disagreement stops; one capped reruns alone600srealEye/100sother,100million nodes; still capped151meansREPLAY_SLOW1129. New calls:EMPTYonlyexcludes the tried member/entry pair; capsUNKNOWN. Every key gets exact reencryption, SELECTOR1076 and A27v3. Real survival no more frequent than decoy is not a lead. No member exclusions.',prior='All-nine framing933/959,83range,no doubles,mask49,forks and40Eye-OPENmembers are exposed. This is a finite opening-guess test and a weaker crib-conditioned recovery gate; no unknown-plaintext claim.',planned_calls=price['frozen_calls']))
 checkpoint('FREEZE1129 runner levers all remaining entries decoys caps nulls verdicts')

def prepare():
 clock('stage4_import_before');f=read(R/'FREEZE1129.json');pushed(R/'FREEZE1129.json');assert read(R/'GATE1129.json')['passed']
 for k in ['runner','adapter','controller','binary','entries','models','gate','price','null_rule','selector','scorer']:
  assert sha(ROOT/f[k]['path'])==f[k]['sha256'],k
 for p in f['runtime']:assert sha(ROOT/p['path'])==p['sha256']
 assert not (R/'EYE_IMPORT_STARTED1129.json').exists(),'Only one frozen Eye packet read'
 write(R/'EYE_IMPORT_STARTED1129.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),freeze=pin(R/'FREEZE1129.json'),allowed_reads=1))
 raw=(ROOT/f['raw_source']).read_bytes();h=hashlib.sha256(raw).hexdigest();assert h==f['packet_sha256'];ct=json.loads(raw)['ciphertext'];assert list(map(len,ct))==L and all(lcp(ct[i],ct[j])==v for i,j,v in TREE);assert [a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK;assert len(set(sum(ct,[])))==83 and not any(a==b for r in ct for a,b in zip(r,r[1:]));write(G/'eye/parent.json',dict(ciphertext=ct));parents=[ct];nulls=[]
 prepare_nulls()
 for i,seed in enumerate(f['null_seeds']):
  child,cert=strict_null(ct,seed);p=G/f'eye/null{i}.json';write(p,dict(ciphertext=child,certificate=cert));parents.append(child);nulls.append(dict(case=i,seed=seed,packet=pin(p),certificate=cert))
 write(R/'EYE_INPUT_SEAL1129.json',dict(raw_reads=1,raw_hashes=1,packet_sha256=h,parent=pin(G/'eye/parent.json'),nulls=nulls));checkpoint('stage4 sole Eye read and four strict parent nulls sealed');return parents

def stats():return dict(calls=0,empty=0,complete=0,caps=0,legal_witnesses=0,complete_keys=0,found_key_lower_bound=0,readable=0)

def review(m,ct,r,label,meta):
 out=[]
 for i,k in enumerate(r['keys']):
  nn=k['inverse_naming'];deck=[nn.index(s) for s in range(m['n'])];pt=decode(m,ct,deck,k['h']);assert pt is not None and encrypt(m,pt,deck,k['h'])==ct;sc=score(pt);feat=features(pt);p=G/f'eye/review/{label}_key{i}.json';write(p,dict(key=k,plaintext=pt,selector_score=sc,features=feat,reencrypts=True,**meta));out.append(dict(result=pin(p),readable=feat['accepted_v3'],score=sc))
  if feat['accepted_v3']:
   alert=dict(**meta,text=[''.join(ABC[a] for a in row) for row in pt],artifact=pin(p));afile=R/'ALERT1129.json';a=read(afile) if afile.exists() else dict(candidates=[]);a['candidates'].append(alert);write(afile,a);print('ALERT1129',json.dumps(alert),flush=True)
 return out

def execute_phase(parents,phase,deadline):
 f=read(R/'FREEZE1129.json');menus=read(ROOT/f['entries']['path']);members=sorted(read(R/'MEMBERS1129.json'),key=lambda x:x['uid']);counts=[];receipts=[];reruns=[];total=0;stop=False;last=time.perf_counter();started=last
 for member in members:
  uid=member['uid'];m=member['model'];clock('stage4_member_before',phase=phase,uid=uid);blocks=[];lookup={}
  for pi,ct in enumerate(parents):
   jobs=[]
   for kind in ['real','decoy']:
    entries=menus[('replay_' if phase=='replay' else '')+kind]
    for ci,e in enumerate(entries):
     label=f'{phase}_u{uid}_p{pi}_{kind}{ci}';seconds=60 if pi==0 and kind=='real' else 10;job=dict(label=label,crib=e['crib'],seconds=seconds);jobs.append(job);lookup[label]=dict(parent=pi,kind=kind,crib_index=ci,source_index=e['i'],job=job)
   blocks.append((m,ct,jobs))
  if time.perf_counter()>=deadline:stop=True;break
  rows,rec=run_blocks(blocks,f'eye/{phase}_u{uid}',deadline=deadline,allow_partial=True);receipts.append(rec);one=dict(uid=uid,real=stats(),decoy=stats(),nulls=stats(),null_real=stats(),null_decoy=stats(),unrun=rec['expected_calls']-len(rows));keyreceipts=[]
  for r in rows:
   meta=lookup[r['label']];pi=meta['parent'];kind=meta['kind'];ct=parents[pi]
   if phase=='replay' and r['status']=='CAPPED':
    job=dict(meta['job'],label=r['label']+'_10x',seconds=600 if pi==0 and kind=='real' else 100,cap=100000000);rr,rc=run_blocks([(m,ct,[job])],f'eye/rerun_{r["label"]}',deadline=deadline,allow_partial=True);reruns.append(dict(label=r['label'],initial=r,receipt=rc));r=rr[0] if rr else dict(r,status='CAPPED')
   if phase=='replay' and r['status']!='EMPTY':
    reason='REPLAY_SLOW1129' if r['status']=='CAPPED' else 'FAILED_CONTROL';write(R/'EYE_REPLAY_STOP1129.json',dict(status=reason,uid=uid,meta={k:v for k,v in meta.items() if k!='job'},result=r));raise RuntimeError(reason)
   value=sum(int(k['multiplicity']) for k in r['keys']);met=dict(phase=phase,uid=uid,**{k:v for k,v in meta.items() if k!='job'});revs=review(m,ct,r,r['label'],met);rr=sum(x['readable'] for x in revs)
   targets=[one[kind]] if pi==0 else [one['nulls'],one['null_'+kind]]
   for s in targets:
    s['calls']+=1;s['empty']+=r['status']=='EMPTY';s['complete']+=r['status']=='COMPLETE';s['caps']+=r['status']=='CAPPED';s['legal_witnesses']+=len(r['keys']);s['complete_keys']+=value if r['status']!='CAPPED' else 0;s['found_key_lower_bound']+=value;s['readable']+=rr
   if revs:keyreceipts.append(dict(label=r['label'],review=revs))
  total+=len(rows);counts.append(one);write(G/f'eye/{phase}_progress.json',dict(per_member=counts,receipts=receipts,reruns=reruns,calls=total));write(R/f'EYE_{phase.upper()}_PROGRESS1129.json',dict(per_member=counts,calls=total,progress=pin(G/f'eye/{phase}_progress.json'),phase=phase))
  if keyreceipts:write(G/f'eye/{phase}_u{uid}_keyreviews.json',keyreceipts)
  print('EYE_MEMBER',phase,uid,len(rows),round(time.perf_counter()-started,3),flush=True)
  if rec['interrupted']:stop=True;break
  if time.perf_counter()-last>=900:clock('stage4_15minute_checkpoint',phase=phase,calls=total);checkpoint('stage4 fifteen-minute '+phase+' progress');last=time.perf_counter()
 planned=40*(25 if phase=='replay' else f['real_entries'])*10
 out=dict(status='COMPLETE' if total==planned and not stop else 'TIME_LIMIT_PARTIAL',phase=phase,calls=total,planned_calls=planned,unrun=planned-total,per_member=counts,receipts=receipts,reruns=reruns,wall_seconds=time.perf_counter()-started)
 write(R/('EYE_REPLAY1129.json' if phase=='replay' else 'EYE1129.json'),out);clock('stage4_phase_complete',phase=phase,calls=total,status=out['status']);checkpoint('stage4 '+phase+' frozen real decoy null results');return out

def run():
 parents=prepare();f=read(R/'FREEZE1129.json');elapsed=clock('stage4_run_before');deadline=time.perf_counter()+min(f['caps']['total_seconds'],11700-elapsed)
 replay=execute_phase(parents,'replay',deadline);assert replay['calls']==10000 and replay['status']=='COMPLETE','Replay must finish before new entries'
 execute_phase(parents,'new',deadline)
if __name__=='__main__':dict(freeze=freeze,run=run)[sys.argv[1]]()
