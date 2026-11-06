"""One conditional frozen actual-puzzle crib-menu run after owner-gate pass."""
from cs1122_gate import *
from cs1122_language import score, features
def pushed(path):
    subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True)
    rel=str(path.relative_to(ROOT));blob=subprocess.check_output(['git','show','origin/main:'+rel]);assert blob==path.read_bytes(),'Freeze not pushed'
def freeze():
    clock('stage4_freeze_before');gate=read(R/'GATE1122.json');assert gate['passed'];pilot=read(R/'PILOT1122.json');rung=gate['rung'];price=next(p for p in pilot['prices'] if p['rung']==rung);assert price['PRICED'];ri=RUNGS.index(rung);menus=read(R/'MENUS1122.json')['rows'][ri];count=price['largest_ranked_subset_each'];assert count>=1
    real=read(ROOT/menus['real_local']['path'])[:count];decoy=read(ROOT/menus['decoy_local']['path'])[:count];p=G/'eye/frozen_menus.json';write(p,dict(real=real,decoy=decoy))
    write(R/'FREEZE1122.json',dict(status='FROZEN_BEFORE_SOLE_EYE_IMPORT',controller=pin(Path(__file__)),rung=rung,shape=SHAPES[ri],real_entries=count,decoy_entries=count,ranked_subset='FirstNinunchanged1089projectionorder; equal firstNsource-only1089decoys. No outcome ranking.',remaining_real_entries=menus['entries']-count,remaining_decoy_entries=menus['entries']-count,menu=pin(p),model_members=pin(R/'MEMBERS1122.json'),gate=pin(R/'GATE1122.json'),pilot=pin(R/'PILOT1122.json'),solver=pin(ROOT/'scripts/cs1122_native.cpp'),binary=pin(G/'cribshare'),selector=pin(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json'),scorer=pin(ROOT/'results/free_select_1076_20261105/SCORER1076.json'),null_rule=pin(ROOT/'scripts/m86_1084_nulls.py'),raw_source='generated/kt1110/sweep/Eye.json',packet_sha256=read(R/'PINS1122.json')['packet_sha256_metadata_only'],import_reads_allowed=1,null_seeds=list(range(1122300000,1122300004)),caps=dict(real_Eye_seconds=60,decoy_Eye_seconds=10,null_seconds=10,nodes=10000000,total_run_seconds=3600,absolute_stage4_awake_seconds=11400),planned_calls=40*count*2*5,price=price,loop_order='Memberuidascending; menu real then decoy; entry inherited order; parent Eye then null0..3. Same complete key search for every tuple.',verdicts='EMPTYremovesonlythatmember/cribpair; COMPLETEhasanexactkeycount; CAPPEDisUNKNOWN. No empty finite menu excludes a member. A real entry surviving only as often as decoys is not a lead. Every key receives exact reencryption and SELECTOR1076/A27v3review; substantive readable output is ALERT with exact text. Nulls retain strict1084parent constraints; no source truth conditioning.',Eye_prior_information='40members are inherited Eye-OPEN; all-nine framing, mask, range, no doubles and earlier structural screens are exposed. This is a finite crib-conditioned actual-input test, not held-out evidence or general key-recovery gate.',gate_kind='Crib-conditioned:weakerthanunknownplaintextrecovery. Owner rule itself is unchanged.'))
    checkpoint('FREEZE1122 powered crib rung ranked menu subset caps nulls and verdicts')
def run_eye():
    clock('stage4_before');f=read(R/'FREEZE1122.json');pushed(R/'FREEZE1122.json');assert read(R/'GATE1122.json')['passed']
    for k in ['menu','model_members','gate','pilot','solver','binary','selector','scorer','null_rule','controller']:assert sha(ROOT/f[k]['path'])==f[k]['sha256']
    assert not (R/'EYE_IMPORT_STARTED1122.json').exists(),'One actual-input import only'
    write(R/'EYE_IMPORT_STARTED1122.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),freeze=pin(R/'FREEZE1122.json'),allowed_reads=1))
    raw=(ROOT/f['raw_source']).read_bytes();actual=hashlib.sha256(raw).hexdigest();assert actual==f['packet_sha256'];parent=json.loads(raw)['ciphertext'];assert list(map(len,parent))==L and all(lcp(parent[i],parent[j])==v for i,j,v in TREE) and [x==y for x,y in zip(parent[0][:49],parent[1][:49])]==MASK
    assert len(set(sum(parent,[])))==83 and not any(x==y for row in parent for x,y in zip(row,row[1:]))
    write(G/'eye/parent.json',dict(ciphertext=parent));parents=[parent];nulls=[]
    for i,seed in enumerate(f['null_seeds']):
        ct,cert=strict_null(parent,seed);p=G/f'eye/null{i}.json';write(p,dict(ciphertext=ct,certificate=cert));parents.append(ct);nulls.append(dict(i=i,seed=seed,packet=pin(p),changes=cert['changes'],certificate=cert))
    write(R/'EYE_INPUT_SEAL1122.json',dict(import_reads=1,packet_sha256=actual,parent=pin(G/'eye/parent.json'),nulls=nulls,before_calls=True));checkpoint('stage4 seal sole Eye import and four strict matched nulls')
    menus=read(ROOT/f['menu']['path']);members=read(R/'MEMBERS1122.json');rows=[];skips=[];alerts=[];start=time.perf_counter();stop=False
    for member in sorted(members,key=lambda x:x['uid']):
        uid=member['uid'];m=member['model']
        for kind in ['real','decoy']:
            for ci,entry in enumerate(menus[kind]):
                for pi,ct in enumerate(parents):
                    seconds=60 if kind=='real' and pi==0 else 10
                    if stop or time.perf_counter()-start+seconds+2>3600 or (datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()+seconds+2>11400:
                        stop=True;skips.append(dict(uid=uid,kind=kind,crib_index=ci,parent=pi,reason='TIME_LIMIT:fullcapcannotfitfrozen60minuteorStage4deadline'));continue
                    label=f'eye_u{uid}_{kind}{ci}_p{pi}';r=run(m,ct,label,seconds=seconds,cap=10000000,allkeys=True,crib=entry['crib']);count=exact_keys(m,ct,r);review=[]
                    for ki,key in enumerate(r['keys']):
                        nn=key['inverse_naming'];deck=[nn.index(s) for s in range(m['n'])];pt=decode(m,ct,deck,key['h']);assert pt is not None and encrypt(m,pt,deck,key['h'])==ct
                        sc=score(pt);feat=features(pt);kp=G/f'eye/review/{label}_k{ki}.json';write(kp,dict(uid=uid,kind=kind,crib_index=ci,parent=pi,key=key,plaintext=pt,selector_score=sc,features=feat,reencrypts=True));review.append(dict(key_index=ki,result=pin(kp),readable=feat['accepted_v3'],score=sc))
                        if feat['accepted_v3']:
                            text=[''.join(ABC[a] for a in rr) for rr in pt];alerts.append(dict(uid=uid,kind=kind,crib_index=ci,parent=pi,text=text,result=pin(kp)));write(R/'ALERT1122.json',dict(candidates=alerts));print('ALERT1122',uid,kind,ci,pi,json.dumps(text),flush=True)
                    rows.append(dict(uid=uid,kind=kind,crib_index=ci,source_menu_index=entry['i'],parent=pi,status=r['status'],complete_key_count=count if r['status'] in ['COMPLETE','EMPTY'] else None,found_key_lower_bound=count,canonical_leaves=r['canonical_leaves'],nodes=r['nodes'],wall_seconds=r['wall_seconds'],input=r['input'],output=r['output'],review=review))
                    if len(rows)%200==0:print('EYE',len(rows),uid,kind,ci,pi,r['status'],round(time.perf_counter()-start,2),flush=True)
        print('EYE_MEMBER',uid,'done',flush=True);write(G/'eye/progress.json',dict(rows=rows,skips=skips,alerts=alerts))
    full=G/'eye/output_seal.json';write(full,dict(rows=rows,skips=skips,alerts=alerts));write(R/'EYE_OUTPUT_SEAL1122.json',dict(output=pin(full),calls=len(rows),skips=len(skips),readable_candidates=len(alerts),seconds=time.perf_counter()-start,import_reads=1,Eye_readable_candidates=sum(a['parent']==0 for a in alerts)))
    summary=[]
    for member in members:
        uid=member['uid'];one=dict(uid=uid)
        for kind in ['real','decoy']:
            rr=[r for r in rows if r['uid']==uid and r['kind']==kind and r['parent']==0];one[kind]=dict(calls=len(rr),empty=sum(r['status']=='EMPTY' for r in rr),complete_with_keys=sum(r['status']=='COMPLETE' for r in rr),capped=sum(r['status']=='CAPPED' for r in rr),canonical_witnesses=sum(r['canonical_leaves'] for r in rr),complete_keys=sum(r['complete_key_count'] or 0 for r in rr),legal_key_lower_bound=sum(r['found_key_lower_bound'] for r in rr),readable=sum(s['readable'] for r in rr for s in r['review']))
        rr=[r for r in rows if r['uid']==uid and r['parent']>0];one['nulls']=dict(calls=len(rr),empty=sum(r['status']=='EMPTY' for r in rr),complete_with_keys=sum(r['status']=='COMPLETE' for r in rr),capped=sum(r['status']=='CAPPED' for r in rr),canonical_witnesses=sum(r['canonical_leaves'] for r in rr),complete_keys=sum(r['complete_key_count'] or 0 for r in rr),legal_key_lower_bound=sum(r['found_key_lower_bound'] for r in rr),readable=sum(s['readable'] for r in rr for s in r['review']));summary.append(one)
    write(R/'EYE1122.json',dict(status='COMPLETE_FROZEN_MENU' if not skips else 'TIME_LIMIT_PARTIAL_FROZEN_MENU',per_member=summary,real_entries=f['real_entries'],decoy_entries=f['decoy_entries'],null_parents=4,calls=len(rows),skips=len(skips),readable_Eye_candidates=sum(a['parent']==0 for a in alerts),readable_null_candidates=sum(a['parent']>0 for a in alerts),readable_text=alerts,scope='Onlytriedmember/cribpairs;emptyfiniteguessesdonotexcludemembers. CapsUNKNOWN. No reranking, addedcribs or secondEyeimport.'))
    clock('stage4_complete',calls=len(rows),skips=len(skips),alerts=len(alerts));checkpoint('stage4 frozen Eye real decoy and null menu verdicts')
if __name__=='__main__':dict(freeze=freeze,run=run_eye)[sys.argv[1]]()
