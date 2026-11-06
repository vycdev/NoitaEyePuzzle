"""One frozen form-crib Eye run after gate pass and pushedFREEZE1132."""
from cf1132_runtime import *
from cf1132_language import score,features

def pushed(path):
    subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True)
    assert subprocess.check_output(['git','show','origin/main:'+str(path.relative_to(ROOT))])==path.read_bytes(),'Freeze must be pushed'

def freeze():
    clock('stage4_freeze_before');assert read(R/'GATE1132.json')['passed'];p=read(R/'PRICE1132.json');assert p['PRICED']
    write(R/'FREEZE1132.json',dict(status='FROZEN_BEFORE_SOLE_EYE_READ',runner=pin(ROOT/'scripts/cb1129_native.cpp'),adapter=pin(ROOT/'scripts/cb1129_runner.py'),binary=pin(G/'batch'),controller=pin(Path(__file__)),runtime=[pin(ROOT/'scripts'/n) for n in ['cf1132_common.py','cf1132_runtime.py','cf1132_language.py']],levers=pin(ROOT/'results/cribbatch2_1129_20261106/SOUNDNESS1129.md'),rung=151,shape=SHAPE,entries=p['entries'],real_entries=p['frozen_entries_each'],decoy_entries=p['frozen_entries_each'],per_source=p['per_source'],full_menu=pin(R/'MENU1132.json'),templates=pin(R/'TEMPLATES1132.json'),skeleton=pin(R/'SKELETON1132.json'),order='Memberuid ascending; parent Eye then null0..3; real then decoy; each frozen list in unchanged1132source round-robin order. Packet circuits reused per member/parent; no domains or learned state cross cribs.',models=pin(R/'MEMBERS1132.json'),gate=pin(R/'GATE1132.json'),price=pin(R/'PRICE1132.json'),raw_source='generated/kt1110/sweep/Eye.json',packet_sha256=read(R/'PINS1132.json')['packet_sha256_metadata_only'],framing='933/959 frozen nine reset bodies, exact inherited packet ordering; all-nine opening-tree/mask alreadypublic and used to design skeleton',raw_reads_allowed=1,null_seeds=list(range(1122300000,1122300004)),null_rule=pin(ROOT/'scripts/m86_1084_nulls.py'),null_detector=pin(ROOT/'scripts/rt1065_native.cpp'),selector=pin(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json'),scorer=pin(ROOT/'results/free_select_1076_20261105/SCORER1076.json'),caps=dict(real_Eye_seconds=60,decoy_Eye_seconds=10,null_seconds=10,nodes=10000000,total_seconds=4800,absolute_stage4_awake=11700),verdicts='Every emitted legal key receives literal full reencryption, SELECTOR1076 and A27v3. EMPTY excludes only that member/entry pair. CAPPED isUNKNOWN and its emitted keys are lower bounds. Complete keys require exhaustiveCOMPLETE. No result-dependent reruns, entries or nulls. Real survival no more frequent than decoys is not a lead. Any accepted readable text is written exactly asALERT1132. No member exclusion and no unknown-plaintext recovery claim.',planned_calls=p['frozen_calls'],prior_exposure='The public opening shape, mask49, all-nine framing and40EyeOPENmembers are known. No new menu entry was derived from Eye ciphertext; entries were frozen before source expansion and raw access. This is a weaker crib-conditioned gate.'))
    checkpoint('FREEZE1132 runner menu order prefix caps strict nulls and verdict rules')

def prepare():
    clock('stage4_import_before');f=read(R/'FREEZE1132.json');pushed(R/'FREEZE1132.json');assert read(R/'GATE1132.json')['passed']
    for k in ['runner','adapter','binary','controller','levers','entries','models','gate','price','null_rule','null_detector','selector','scorer','templates','skeleton','full_menu']:assert sha(ROOT/f[k]['path'])==f[k]['sha256'],k
    for p in f['runtime']:assert sha(ROOT/p['path'])==p['sha256']
    assert not (R/'EYE_IMPORT_STARTED1132.json').exists(),'Only one frozen Eye packet read'
    write(R/'EYE_IMPORT_STARTED1132.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),freeze=pin(R/'FREEZE1132.json'),allowed_reads=1))
    raw=(ROOT/f['raw_source']).read_bytes();h=hashlib.sha256(raw).hexdigest();assert h==f['packet_sha256'];ct=json.loads(raw)['ciphertext'];assert list(map(len,ct))==L and all(lcp(ct[i],ct[j])==v for i,j,v in TREE);assert [a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK;assert len(set(sum(ct,[])))==83 and not any(a==b for r in ct for a,b in zip(r,r[1:]));write(G/'eye/parent.json',dict(ciphertext=ct));parents=[ct];nulls=[]
    prepare_nulls()
    for i,seed in enumerate(f['null_seeds']):
        child,cert=strict_null(ct,seed);p=G/f'eye/null{i}.json';write(p,dict(ciphertext=child,certificate=cert));parents.append(child);nulls.append(dict(case=i,seed=seed,packet=pin(p),certificate=cert))
    write(R/'EYE_INPUT_SEAL1132.json',dict(raw_reads=1,raw_hashes=1,packet_sha256=h,parent=pin(G/'eye/parent.json'),nulls=nulls));clock('stage4_input_sealed');checkpoint('stage4 sole Eye import and four deterministic strict nulls sealed');return parents

def stats():return dict(calls=0,empty=0,complete=0,caps=0,legal_calls=0,legal_witnesses=0,complete_keys=0,found_key_lower_bound=0,readable=0)
def bucket():return {k:stats() for k in ['real','decoy','nulls','null_real','null_decoy']}
def add(a,r,review):
    value=sum(int(k['multiplicity']) for k in r['keys']);a['calls']+=1;a['empty']+=r['status']=='EMPTY';a['complete']+=r['status']=='COMPLETE';a['caps']+=r['status']=='CAPPED';a['legal_calls']+=bool(r['keys']);a['legal_witnesses']+=len(r['keys']);a['complete_keys']+=value if r['status']!='CAPPED' else 0;a['found_key_lower_bound']+=value;a['readable']+=sum(s['readable'] for s in review)

def review(m,ct,r,meta):
    out=[]
    for i,k in enumerate(r['keys']):
        deck=[k['inverse_naming'].index(s) for s in range(m['n'])];pt=decode(m,ct,deck,k['h']);assert pt is not None and encrypt(m,pt,deck,k['h'])==ct;sc=score(pt);feat=features(pt);p=G/f'eye/review/{r["label"]}_key{i}.json';write(p,dict(key=k,plaintext=pt,selector_score=sc,features=feat,reencrypts=True,**meta));out.append(dict(result=pin(p),readable=feat['accepted_v3'],score=sc))
        if feat['accepted_v3']:
            alert=dict(**meta,text=[''.join(ABC[a] for a in row) for row in pt],artifact=pin(p));ap=R/'ALERT1132.json';x=read(ap) if ap.exists() else dict(candidates=[]);x['candidates'].append(alert);write(ap,x);print('ALERT1132',json.dumps(alert),flush=True)
    return out

def run():
    parents=prepare();f=read(R/'FREEZE1132.json');elapsed=clock('stage4_run_before');deadline=time.perf_counter()+min(f['caps']['total_seconds'],11700-elapsed);menus=read(ROOT/f['entries']['path']);members=sorted(read(R/'MEMBERS1132.json'),key=lambda x:x['uid']);sources=list(f['per_source']);counts=[];receipts=[];per_source={s:bucket() for s in sources};total=0;last=started=time.perf_counter();stop=False
    for member in members:
        uid=member['uid'];m=member['model'];clock('stage4_member_before',uid=uid);blocks=[]
        for pi,ct in enumerate(parents):
            jobs=[dict(label=f'eye_u{uid}_p{pi}_{kind}{ci}',crib=e['crib'],seconds=60 if pi==0 and kind=='real' else 10) for kind in ['real','decoy'] for ci,e in enumerate(menus[kind])];blocks.append((m,ct,jobs))
        if time.perf_counter()>=deadline:stop=True;break
        rows,rec=run_blocks(blocks,f'eye/u{uid}',deadline=deadline,allow_partial=True);receipts.append(rec);one=dict(uid=uid,**bucket(),per_source={s:bucket() for s in sources},unrun=rec['expected_calls']-len(rows));keyreviews=[]
        for r in rows:
            match=re.fullmatch(r'eye_u(\d+)_p(\d+)_(real|decoy)(\d+)',r['label']);assert match and int(match[1])==uid;pi=int(match[2]);kind=match[3];ci=int(match[4]);e=menus[kind][ci];source=e['source'];meta=dict(uid=uid,parent=pi,kind=kind,crib_index=ci,source_index=e['i'],source=source);revs=review(m,parents[pi],r,meta)
            for target in [one,one['per_source'][source],per_source[source]]:
                for k in [kind] if pi==0 else ['nulls','null_'+kind]:add(target[k],r,revs)
            if revs:keyreviews.append(dict(label=r['label'],review=revs))
        total+=len(rows);counts.append(one);progress=dict(per_member=counts,per_source=per_source,receipts=receipts,calls=total,planned_calls=f['planned_calls']);write(G/'eye/progress.json',progress);write(R/'EYE_PROGRESS1132.json',dict(calls=total,planned_calls=f['planned_calls'],per_source=per_source,last_uid=uid,progress=pin(G/'eye/progress.json')))
        if keyreviews:write(G/f'eye/u{uid}_keyreviews.json',keyreviews)
        print('EYE_MEMBER',uid,len(rows),round(time.perf_counter()-started,3),flush=True)
        if rec['interrupted']:stop=True;break
        if time.perf_counter()-last>=900:clock('stage4_15minute_checkpoint',calls=total);checkpoint('stage4 fifteen-minute frozen menu progress');last=time.perf_counter()
    aggregate=bucket()
    for source in per_source.values():
        for kind in aggregate:
            for k in aggregate[kind]:aggregate[kind][k]+=source[kind][k]
    result=dict(status='COMPLETE_FROZEN_MENU' if total==f['planned_calls'] and not stop else 'TIME_LIMIT_PARTIAL',calls=total,planned_calls=f['planned_calls'],unrun=f['planned_calls']-total,per_member=counts,per_source=per_source,aggregate=aggregate,receipts=receipts,wall_seconds=time.perf_counter()-started)
    write(R/'EYE1132.json',result);clock('stage4_complete',calls=total,status=result['status'],readable=aggregate['real']['readable']+aggregate['decoy']['readable']);checkpoint('stage4 frozen form menu results per member and source')
if __name__=='__main__':dict(freeze=freeze,run=run)[sys.argv[1]]()
