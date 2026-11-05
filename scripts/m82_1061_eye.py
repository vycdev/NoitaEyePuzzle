"""Single-use frozen Eye puzzle stage: all matched nulls before both parents."""
from m82_1061_source import *
from m82_1061_nulls import null
from m82_1061_check import check_call
from m82_1061_readability import features
RAW_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
def published(path):
    rel=str(Path(path).relative_to(ROOT));local=subprocess.check_output(['git','hash-object',str(path)],text=True).strip()
    remote=subprocess.check_output(['git','rev-parse','origin/main:'+rel],text=True).strip()
    assert remote==local,('NOT_PUSHED',rel)
def prepare():
    clock('stage5_eye_freeze_start');gate=read(R/'GATE1061.json')
    models=[g['model'] for g in gate['models'] if g['status']=='GATE_PASS']
    assert models and read(R/'INDEPENDENT_GATE1061.json')['status']=='PASS'
    f=read(R/'GATE_FREEZE1061.json')
    for p in f['code']:assert sha(ROOT/p['path'])==p['sha256']
    prices={p['model']:p for p in read(R/'CONTROLS1061.json')['prices']}
    assert all(prices[m]['forecast_parent_plus4nulls_seconds']<1500 for m in models)
    write(R/'EYE_FREEZE1061.json',dict(models=models,gate=pin(R/'GATE1061.json'),gate_freeze=pin(R/'GATE_FREEZE1061.json'),
       independent_gate=pin(R/'INDEPENDENT_GATE1061.json'),controller=pin(Path(__file__)),code=f['code'],
       binary=pin(G/'engine'),independent_binary=pin(G/'independent'),null_binary=pin(G/'null947.dylib'),
       null_sources=f['null_sources'],readability_card=pin(R/'READABILITY_CARD1061.json'),
       packet_sha256=PACKET_SHA,raw_sha256=RAW_SHA,framing=L,alphabet=ALPH,
       input_order=['east1','west1','east2','west2','east3','west3','east4','west4','east5'],drop_c0=True,
       primary_cap_seconds=60,independent_cap_seconds=60,per_model_cap_seconds=1500,workers=1,
       canonical_domains={m:canonical_domain(m) for m in models},nulls_per_model=4,null_seeds='1061900000+100*m+i',
       source_order=['lane2 canonical959 generated/EYE_INPUT.json','lane1 canonical959 generated/EYE_INPUT.json','exact authenticated public data/derived/messages.json fallback'],
       null_law='Unchanged validated1054/959 adapter: every detected full span under one common permutation,exact histograms,openings/forks,no doubles,fixed first49 E1/W1 cells,>=30 total and>=10% free changes. Declared synthetic copy coordinates protected only if actually isomorphic in this parent,never asserted as Eye plaintext copies.',
       output='Report every legal key,all nine-body decryptions,exact independent re-encryption and frozen A27v3 verdict. Selection stays lexicographic legal key,no score pruning.',
       single_use='Four matched actual-parent nulls/model all searched and sealed first. Then exactly one primary full-domain Eye census/model plus one independent verification in the same frozen run. No retries or parameter changes. Stop remaining parents upon any legal witness for direct inspection.',
       acceptance='Raw null legal emissions block that model. Any readable Eye text stops immediately and is quoted exactly. Eye0/null0 supplies no contrast or SIGNAL.',
       forecasts=prices))
    clock('stage5_eye_frozen',models=models)
    checkpoint('freeze single-use exhaustive Eye runs after both fresh gates')
def run():
    clock('stage5_before_eye_access');f=read(R/'EYE_FREEZE1061.json')
    for p in [R/'EYE_FREEZE1061.json',R/'GATE1061.json',R/'RESERVATIONS1061.json']:published(p)
    assert not (R/'EYE_ACCESS1061.json').exists(),'SINGLE_USE_EYE_STAGE_ALREADY_STARTED'
    for p in f['code']:assert sha(ROOT/p['path'])==p['sha256']
    assert sha(G/'engine')==f['binary']['sha256'] and sha(G/'independent')==f['independent_binary']['sha256']
    write(R/'EYE_ACCESS1061.json',dict(status='STARTED',utc=dt.datetime.now(dt.timezone.utc).isoformat(),freeze=pin(R/'EYE_FREEZE1061.json')))
    raw=None;source=None
    for clone in [ROOT,ROOT.with_name('NoitaEyePuzzle')]:
        path=clone/'results/eye_framing_redteam_959_20261103/generated/EYE_INPUT.json'
        if path.exists():
            raw=path.read_bytes();assert hashlib.sha256(raw).hexdigest()==PACKET_SHA
            source=dict(path=str(path),sha256=PACKET_SHA,bytes=len(raw));break
    if raw is None:
        path=ROOT/'data/derived/messages.json';original=path.read_bytes();assert hashlib.sha256(original).hexdigest()==RAW_SHA
        rows=json.loads(original)['messages'];rows=rows if isinstance(rows,dict) else {r['name']:r for r in rows}
        cipher=[rows[name]['values'][1:] for name in f['input_order']]
        raw=(json.dumps(dict(ciphertext=cipher),indent=2,sort_keys=True)+'\n').encode();assert hashlib.sha256(raw).hexdigest()==PACKET_SHA
        source=dict(path=str(path.relative_to(ROOT)),sha256=RAW_SHA,framed_sha256=PACKET_SHA,bytes=len(original))
    cipher=json.loads(raw)['ciphertext'];assert list(map(len,cipher))==L and set(sum(cipher,[]))==set(range(83))
    assert all(x!=y for row in cipher for x,y in zip(row,row[1:]))
    packet=G/'inputs/eye_frozen.json';packet.write_bytes(raw)
    nulls=[];charges={m:0.0 for m in f['models']}
    for m,model in enumerate(f['models']):
        for i in range(4):
            clock('stage5_before_null',model=model,index=i);tick=time.monotonic()
            child,cert=null(cipher,1061900000+100*m+i);cp=R/f'EYE_NULL_{model}_{i}_1061.json';write(cp,cert)
            out,call=solve(model,child,f'eye_{model}_{i}_null',cap=60);check=check_call(call)
            charges[model]+=time.monotonic()-tick;assert charges[model]<1500
            nulls.append(dict(model=model,case=i,keys=len(out['keys']),readable=sum(features(w['plaintext'])['accepted_v3'] for w in out['witnesses']),primary=call,independent=check,certificate=pin(cp)))
    write(R/'EYE_NULL_SEAL1061.json',dict(outputs=nulls,all_before_parent_calls=True,source=source,packet=pin(packet)))
    checkpoint('seal all eight Eye-parent null outputs before parent calls')
    outcomes=[];stopped=False
    for model in f['models']:
        if any(n['keys'] for n in nulls if n['model']==model):outcomes.append(dict(model=model,status='BLOCKED_NULL_EMISSION',parent_calls=0));continue
        if stopped:outcomes.append(dict(model=model,status='STOPPED_AFTER_OTHER_WITNESS',parent_calls=0));continue
        clock('stage5_before_parent',model=model);assert charges[model]+120<1500;tick=time.monotonic()
        out,call=solve(model,cipher,f'eye_{model}_parent',cap=60);check=check_call(call);witnesses=[]
        for w in out['witnesses']:
            card=features(w['plaintext']);texts=[''.join(ALPH[x] for x in row) for row in w['plaintext']]
            witnesses.append(dict(key=w['key'],plaintext=texts,card=card,exact_nine_body_reencryption=True))
            print('EYE_KEY',model,w['key'],'READABILITY',card['accepted_v3'],flush=True)
            for text in texts:print('EYE_TEXT',text,flush=True)
        if witnesses:stopped=True
        charges[model]+=time.monotonic()-tick;assert charges[model]<1500
        outcomes.append(dict(model=model,status='LEGAL_WITNESS_STOP_REVIEW' if witnesses else 'EYE_EMPTY',parent_calls=1,
           whole_domain=f['canonical_domains'][model],legal_keys=len(witnesses),readable=sum(w['card']['accepted_v3'] for w in witnesses),
           witnesses=witnesses,primary=call,independent=check,model_seconds=charges[model],
           readability_verdict='NO_LEGAL_TEXT' if not witnesses else 'PER_WITNESS_ABOVE'))
    write(R/'EYE1061.json',dict(models=outcomes,nulls=len(nulls),null_key_emissions=sum(n['keys'] for n in nulls),
       null_readable_emissions=sum(n['readable'] for n in nulls),source=source,packet=pin(packet),
       parent_calls=sum(o['parent_calls'] for o in outcomes),contrast='Empty parent and empty matched nulls give no contrast,no SIGNAL,no group-family exclusion.',request_draft=None))
    access=read(R/'EYE_ACCESS1061.json');access.update(status='COMPLETE',source=source,packet=pin(packet),end_utc=dt.datetime.now(dt.timezone.utc).isoformat())
    write(R/'EYE_ACCESS1061.json',access)
    clock('stage5_complete',outcomes=[dict(model=o['model'],status=o['status'],keys=o.get('legal_keys')) for o in outcomes])
    checkpoint('complete both single-use exhaustive Eye runs and independent checks')
if __name__=='__main__':{'prepare':prepare,'run':run}[sys.argv[1]]()
