"""One post-freeze Eye import; simultaneous per-message clock horizons."""
from pc1166_campaign import *
RAW_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'

def clock_prefix(ct,H):
    assert H in [49,98,1027]
    return [row[:H] for row in ct]

def freeze():
    clock('stage4_freeze_before');gate=read(R/'GATE1166.json') if (R/'GATE1166.json').exists() else dict(rows=[],status='NOT_RUN_NO_POWER');gr=[r for r in gate['rows'] if r['verdict']=='GATE_PASS'];masks=[r for r in gr if r['rung'].startswith('M')]
    assert not masks,'Mask menu must be constructed/frozen from public books before import; use build_menu stage if a mask actually gates.'
    controls=read(R/'CONTROLS1166.json');assert controls['status']=='PASS' and pin(ROOT/'scripts/pc1166_solver.cpp')==controls['native_source'] and pin(G/'solver')==controls['native_binary']
    for ep in read(R/'PINS1166.json')['files']:assert pin(ROOT/ep['path'])==ep
    for ep in read(R/'PROTOCOL1166.json')['files']:assert pin(ROOT/ep['path'])==ep,ep
    write(R/'FREEZE1166.json',dict(status='FROZEN_BEFORE_SINGLE_EYE_IMPORT',route='UNGATED_R2_LEGALITY',historical_C49_gate='1160passesbothhosts4/4; no literal menu is inferred from an oracle C49 gate',new_gate=gate,hosts=DESIGNS,horizons=[49,98,1027],horizon_rule='First49or98clocks of EACH of the9messages:441or882cells; full1027contains every message. All9messages remain present for chronological matching.',stage_deadline_seconds=11400,Eye_cap_seconds=120,parent_null_cap_seconds=60,random_cap_seconds=30,parent_null_seeds=list(range(1166300000,1166300004)),iid_seeds=list(range(1166600000,1166600008)),conditioned_seeds=list(range(1166600100,1166600108)),random_law='Unchanged1147random_packet; conditioned first49fork/mask only; separate iid/conditioned seed ranges.',mask_rule=read(R/'PROTOCOL1166.json')['mask_rule'],literal_menu=[],decoy_menu=[],menu_reason='No new mask gate; authorized branch(b) legality only. No opening guess supplied.',decoy_seeds=list(range(1166500000,1166500040)),raw_sha256=RAW_SHA,framed_sha256=PACKET_SHA,lengths=L,Eye_source='data/derived/messages.json once, drop first glyph in east1 west1 east2 west2 east3 west3 east4 west4 east5',ordering='AllEyeparentsbothhostsandallhorizons;then4parentnullsperhorizonandhost;then8iidand8conditionedperhorizonandhostinterleaved. Each call budget may be truncated only by11400stage deadline. No adaptive menus or exclusions.',legality='Every SAT gets both encoders; full-length only A27v3 and independent feature check. Short strings are not judged readable by the full1027calibrated threshold. Any full readable Eye witness writes exacttext/rule/freezecommit and stops forTier2. CAPPED=UNKNOWN; random-sharedUNSAT excludes only declared keyset.',all_nine_prior_facts='Known933/959framing,opening49/reset,publiccharts,forks/mask/copies and prior1160allEyecaps disclosed; no fresh held-out-message prediction.',solver_files=[pin(p) for p in sorted((ROOT/'scripts').glob('pc1166_*')) if p.suffix in ['.py','.cpp']],runtime_pins=[pin(G/p) for p in ['solver','independent.dylib','calibration_lm.npy','lm27.npy']],original_imports=0))
    checkpoint('stage4 FREEZE1166 before the single original Eye import')

def run():
    from pc1166_readability import features,independent_features
    clock('stage4_before_import');fz=read(R/'FREEZE1166.json');frozen(R/'FREEZE1166.json');assert not (R/'EYE_IMPORT1166.json').exists()
    commit=subprocess.check_output(['git','log','-1','--format=%H','--',str((R/'FREEZE1166.json').relative_to(ROOT))],text=True).strip();subprocess.run(['git','merge-base','--is-ancestor',commit,'origin/main'],check=True)
    for ep in fz['solver_files']+fz['runtime_pins']:assert pin(ROOT/ep['path'])==ep
    EG=G/'eye';EG.mkdir(exist_ok=True);rows=[];entries=[];readable=False;reencrypt=[]
    write(R/'EYE_IMPORT1166.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),freeze_commit=commit,original_imports=1))
    rawbytes=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(rawbytes).hexdigest()==RAW_SHA;data=json.loads(rawbytes)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[data[n]['values'][1:] for n in names];assert list(map(len,ct))==L;ip=EG/'parent.json';write(ip,dict(ciphertext=ct));assert pin(ip)['sha256']==PACKET_SHA;entries.append(dict(kind='Eye',case=0,input=pin(ip)))
    for i,seed in enumerate(fz['parent_null_seeds']):
        cy,cert=strict_null(DESIGNS[0],ct,seed);replay,rc=strict_null(DESIGNS[0],ct,seed);assert replay==cy and rc==cert;np=EG/f'null{i}.json';cp=EG/f'null{i}_cert.json';write(np,dict(ciphertext=cy));write(cp,cert);entries.append(dict(kind='parent_null',case=i,seed=seed,input=pin(np),certificate=pin(cp),changes=cert['changes'],seed_replay=True))
    for kind,seeds in [('iid',fz['iid_seeds']),('conditioned',fz['conditioned_seeds'])]:
        for i,seed in enumerate(seeds):
            cy=random_packet(seed,kind=='conditioned');assert cy==random_packet(seed,kind=='conditioned');p=EG/f'{kind}{i}.json';write(p,dict(ciphertext=cy));entries.append(dict(kind=kind,case=i,seed=seed,input=pin(p),seed_replay=True))
    write(R/'EYE_INPUT_SEAL1166.json',dict(entries=entries,freeze_commit=commit))
    tasks=[]
    for kind,count,cap in [('Eye',1,120),('parent_null',4,60),('random',8,30)]:
        for H in fz['horizons']:
            for i in range(count):
                for k in (['iid','conditioned'] if kind=='random' else [kind]):
                    for d in DESIGNS:tasks.append((d,H,k,i,cap))
    for d,H,kind,i,nominal in tasks:
        e=next(e for e in entries if e['kind']==kind and e['case']==i);remain=11400-elapsed()-15;row=dict(host=d['id'],horizon=H,characters=sum(min(H,n) for n in L),kind=kind,case=i,declared_cap_seconds=nominal)
        if remain<12:row.update(status='UNRUN_TIME_LIMIT',seconds=0,blocker='11400secondstage deadline')
        else:
            cy=clock_prefix(read(ROOT/e['input']['path'])['ciphertext'],H);cap=min(nominal,remain);c=call(d,cy,f'eye_{d["id"]}_{H}_{kind}{i}',cap,support=True);o=read(ROOT/c['output']['path']);row.update(status=o['status'],seconds=c['seconds'],call=c,stage_truncated=cap<nominal-.01,peak_rss_bytes=max([c['call']['peak_rss_bytes']]+[a.get('call',{}).get('peak_rss_bytes',0) for a in o.get('attempts',[])]))
            if o['status']=='SAT':
                verify(d,'R2',cy,o);reencrypt.append(dict(host=d['id'],kind=kind,horizon=H,case=i,characters=sum(map(len,cy)),output=c['output'],both_encoders=True))
                if H==1027:
                    f=features(o['plaintext']);ind=independent_features(o['plaintext']);assert all(abs(f[k]-ind[k])<1e-7 for k in f);row['A27v3']=f;row['accepted_v3']=f['accepted_v3']
                    if kind=='Eye' and f['accepted_v3']:
                        text='\n'.join(''.join(ABC[a] for a in r) for r in o['plaintext']);row['exact_text']=text;row['key']=o['key'];row['freeze_commit']=commit;readable=True
                        with (ROOT/'notes/PCHRON_20261107.md').open('a') as f:f.write('\nFull Eye witness passed A27v3; Tier2 review required. Freeze commit '+commit+'; host '+d['id']+'; R2 bank/dials, exact physical re-encryption.\n\n'+text+'\n')
        rows.append(row);write(R/'EYE_PROGRESS1166.json',dict(rows=rows));print('Eye',d['id'],H,kind,i,row['status'],round(row['seconds'],3),flush=True)
        if readable:break
    summary=[]
    for d in DESIGNS:
        for H in fz['horizons']:
            s=dict(host=d['id'],horizon=H)
            for kind,count in [('Eye',1),('parent_null',4),('iid',8),('conditioned',8)]:
                rr=[r for r in rows if r['host']==d['id'] and r['horizon']==H and r['kind']==kind];s[kind]=dict(counts=dict(collections.Counter(r['status'] for r in rr)),seconds=sum(r['seconds'] for r in rr),expected=count,recorded=len(rr))
            summary.append(s)
    write(R/'EYE_VERDICTS1166.json',dict(rows=rows,summary=summary,readable_Eye=readable,one_original_import=True,freeze_commit=commit));write(R/'EYE_REENCRYPTION1166.json',dict(status='PASS',witnesses=reencrypt,Eye_seed_replays=20))
    eye_files=[p for p in G.rglob('*') if p.is_file() and (p.is_relative_to(EG) or p.name.startswith('eye_'))];write(R/'EYE_GENERATED_PINS1166.json',dict(files=[pin(p) for p in sorted(eye_files)],all_hashes_within_frozen_Eye_stage=True))
    clock('stage4_complete',readable=readable);checkpoint('stage4 one frozen Eye run and matched horizon controls')
if __name__=='__main__':globals()[sys.argv[1]]()
