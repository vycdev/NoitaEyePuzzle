"""Single frozen Eye stage: certified nulls first, exact legality and replay only."""
import sys;sys.dont_write_bytecode=True
from m81_1054_solver import *
from m81_1054_nulls import null
from m81_1054_check import check_call
from m81_1054_pilot import literal_decode
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
RAW_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
def pushed(p):
    rel=str(Path(p).relative_to(ROOT));remote=subprocess.check_output(['git','rev-parse','origin/main:'+rel],text=True).strip()
    assert remote==subprocess.check_output(['git','hash-object',str(p)],text=True).strip(),('UNPUBLISHED',rel)
def prepare():
    clock('stage4_eye_freeze_start')
    gate=read(R/'GATE1054.json');models=[x['model'] for x in gate['models'] if x['status']=='GATE_PASS']
    assert read(R/'INDEPENDENT_BUILD1054.json')['status']=='PASS'
    write(R/'EYE_FREEZE1054.json',dict(models=models,gate=pin(R/'GATE1054.json'),gate_freeze=pin(R/'GATE_FREEZE1054.json'),controller=pin(Path(__file__)),solver=pin(G/'engine'),checker=pin(G/'independent'),model=pin(ROOT/'scripts/m81_1054_model.py'),null=pin(ROOT/'scripts/m81_1054_nulls.py'),packet_sha256=PACKET_SHA,raw_sha256=RAW_SHA,framing='Nine c1-onward bodies, canonical numeric0..82, order east1/west1/east2/west2/east3/west3/east4/west4/east5; reset each body; lengths98,102,117,101,136,123,118,119,113.',whole_key_domain=82**3*83,primary_starts=82**3*27,primary_seconds=60,independent_seconds=90,nulls_per_model=4,null_seed='1054900000+100*m+i',per_candidate_total_cap_seconds=1200,nulls_before_all_parents=True,success='A complete legal parent witness, exact independent nine-body re-encryption, and no legal key in its four matched Eye-parent nulls. Any returned parent key stops remaining parent calls for review. No readability judge or text score. Empty Eye and empty nulls is no contrast and no SIGNAL.',budget='Same model, framing,60s primary solver and no-text-score selection as fresh gate; independent forward-chart verification is included within the20min candidate ceiling.',null_law='Unchanged task1030/947/759 adapter: histograms, exact openings, every detected isomorph under common permutation, fixed first49 E1/W1 cells,>=30 total and>=10% free changes. Synthetic declared copy coordinates are only protected if actually isomorphic, never imposed as an Eye source claim.',single_use='One parent primary call per admitted model. No parameter/menu/source tuning, reruns or broader domain. No draft needed if both fit.'))
    clock('stage4_eye_frozen',models=models)
    checkpoint('stage4 independent census validated and single-use Eye runs frozen')
def run():
    clock('stage4_eye_before_access')
    freeze=read(R/'EYE_FREEZE1054.json');pushed(R/'EYE_FREEZE1054.json');pushed(R/'GATE1054.json');pushed(R/'RESERVATIONS1054.json')
    assert sha(G/'engine')==freeze['solver']['sha256'] and sha(G/'independent')==freeze['checker']['sha256']
    assert not (R/'EYE_ACCESS1054.json').exists(),'SINGLE_USE_EYE_STAGE_ALREADY_STARTED'
    begin=time.monotonic();write(R/'EYE_ACCESS1054.json',dict(status='STARTED',utc=dt.datetime.now(dt.timezone.utc).isoformat(),models=freeze['models'],protocol=pin(R/'EYE_FREEZE1054.json')))
    frame=ROOT/'results/eye_framing_redteam_959_20261103/generated/EYE_INPUT.json'
    if frame.exists():
        raw=frame.read_bytes();assert hashlib.sha256(raw).hexdigest()==PACKET_SHA;cipher=json.loads(raw)['ciphertext'];source=dict(path=str(frame.relative_to(ROOT)),sha256=PACKET_SHA,bytes=len(raw))
    else:
        path=ROOT/'data/derived/messages.json';raw=path.read_bytes();assert hashlib.sha256(raw).hexdigest()==RAW_SHA
        data=json.loads(raw)['messages']
        records=data if isinstance(data,dict) else {next(str(z[k]) for k in ['name','id','key'] if k in z):z for z in data}
        cipher=[records[n]['values'][1:] for n in ['east1','west1','east2','west2','east3','west3','east4','west4','east5']]
        raw=(json.dumps(dict(ciphertext=cipher),indent=2,sort_keys=True)+'\n').encode();assert hashlib.sha256(raw).hexdigest()==PACKET_SHA
        source=dict(path=str(path.relative_to(ROOT)),sha256=RAW_SHA,normalized_sha256=PACKET_SHA,bytes=len(raw))
    assert list(map(len,cipher))==L and set(sum(cipher,[]))==set(range(83))
    assert all(a!=b for row in cipher for a,b in zip(row,row[1:]))
    assert [a==b for a,b in zip(cipher[0][:49],cipher[1][:49])]==MASK
    assert all(lcp(cipher[i],cipher[j])==target_lcp(i,j) for i,j in itertools.combinations(range(9),2))
    packet=G/'inputs/eye_frozen.json';packet.write_bytes(raw)
    pending=[];negative=[];charges={model:0.0 for model in freeze['models']}
    for m,model in enumerate(freeze['models']):
        for i in range(4):
            tick=time.monotonic();child,cert=null(cipher,1054900000+100*m+i)
            name=f'eye_{model}_{i}_null';ni=G/f'inputs/{name}.json';write(ni,dict(ciphertext=child));write(R/f'EYE_NULL_{model}_{i}_1054.json',cert)
            output,call=solve(model,child,name,cap=freeze['primary_seconds']);independent=check_call(call)
            charges[model]+=time.monotonic()-tick;assert charges[model]<1200
            negative.append(dict(model=model,case=i,keys=len(output['keys']),call=call,independent=independent,certificate=pin(R/f'EYE_NULL_{model}_{i}_1054.json')))
            print(name,'keys',len(output['keys']),flush=True)
    write(R/'EYE_NULL_SEAL1054.json',dict(outputs=negative,all_before_parent_calls=True))
    checkpoint('stage4 Eye-parent null results sealed before parent searches')
    outcomes=[];stop=False
    for model in freeze['models']:
        if any(x['keys'] for x in negative if x['model']==model):outcomes.append(dict(model=model,status='BLOCKED_NULL_EMISSION',parent_calls=0));continue
        if stop:outcomes.append(dict(model=model,status='STOPPED_AFTER_OTHER_MODEL_KEY',parent_calls=0));continue
        tick=time.monotonic();assert charges[model]+150<1200
        output,call=solve(model,cipher,f'eye_{model}_parent',cap=freeze['primary_seconds']);independent=check_call(call)
        charges[model]+=time.monotonic()-tick;assert charges[model]<1200
        valid=0;reencrypted=0
        for key in output['keys']:
            text=literal_decode(model,key,cipher);assert text is not None and physical(model,key,text)==cipher;valid+=1;reencrypted+=1027
        if output['keys']:
            assert physical(model,output['selected_key'],output['plaintext'])==cipher
            stop=True
            for row in output['plaintext']:print('EYE_TEXT',''.join(ALPH[x] for x in row),flush=True)
        outcomes.append(dict(model=model,status='LEGAL_KEY_FOUND_STOP_REVIEW' if valid else 'EYE_EMPTY',parent_calls=1,keys=valid,null_keys=0,reencrypted_characters=reencrypted,primary=call,independent=independent,candidate_elapsed_seconds=charges[model],contrast='Legal parent only, pending interpretation' if valid else 'Eye0/null0; no distinction, no SIGNAL'))
        print('EYE_RESULT',model,outcomes[-1]['status'],flush=True)
    write(R/'EYE1054.json',dict(models=outcomes,nulls=len(negative),null_key_emissions=sum(x['keys'] for x in negative),source=source,packet=pin(packet),parent_primary_calls=sum(x['parent_calls'] for x in outcomes),whole_domain_per_call=82**3*83,readability_judge_used=False,elapsed_seconds=time.monotonic()-begin))
    x=read(R/'EYE_ACCESS1054.json');x.update(status='COMPLETE',source=source,packet=pin(packet),end_utc=dt.datetime.now(dt.timezone.utc).isoformat());write(R/'EYE_ACCESS1054.json',x)
    clock('stage4_complete',outcomes=[dict(model=x['model'],status=x['status']) for x in outcomes])
    checkpoint('stage4 frozen Eye runs and independent checks complete')
if __name__=='__main__':
    {'prepare':prepare,'run':run}[sys.argv[1]]()
