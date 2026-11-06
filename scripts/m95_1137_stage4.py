"""Pushed freeze, sole Eye import, complete legality census and exact cores."""
from m95_1137_power import *
from m95_1137_corecheck import minimal_core
RAW_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
def freeze():
    clock('stage4_freeze_before');assert (R/'CORE_CHECKER_CONTROLS1137.json').exists()
    admitted=read(R/'CENSUS_DESIGNS1137.json')['models'];passed=set(read(R/'CONTROLS1137.json')['passed']);models=[m for m in admitted if m in passed]
    core=read(R/'EXACT_CORESCREEN_FINAL1137.json');assert all(r['final_order']==['UNARY_F','1054','EXACT_CORESCREEN241','LITERAL_MASKSAT49'] for r in core['rows'])
    files=['scripts/m95_1137_models.py','scripts/m95_1137_literal.py','scripts/m95_1137_consumer.py','scripts/m95_1137_core.cpp','scripts/m95_1137_corecheck.py','scripts/m95_1137_power.py','scripts/m95_1137_stage4.py','results/marathon95_1137_20261106/CONTROLS1137.json','results/marathon95_1137_20261106/EXACT_CORESCREEN_FINAL1137.json','results/marathon95_1137_20261106/POWER1137.json','results/marathon95_1137_20261106/CORE_CHECKER_CONTROLS1137.json']
    write(R/'FREEZE1137.json',dict(status='FROZEN_BEFORE_SOLE_EYE_IMPORT',designs=models,full_key_space_per_design=27224,mechanical='allk0..3',naming='all82nonzerouand83v in shared affine sigma(x)=u*x+v mod83; no unrestricted83!claim',source_alphabet=ALPH,framing='933/959 nine opener-stripped independently reset bodies in E1/W1/E2/W2/E3/W3/E4/W4/E5order',packet_sha256_metadata_only=PACKET_SHA,raw_sha256_metadata_only=RAW_SHA,files=[pin(p) for p in files],core_binary=pin(G/'core_check'),null_seeds=list(range(1137300000,1137300004)),null_law=pin('scripts/m86_1084_nulls.py'),caps=dict(each_complete_census_seconds=60,each_forward_partial_core_seconds=30,independent_inverse_core_seconds=90,whole_Eye_stage_seconds=2700),success_rule='OPENiffcomplete nonempty full-domain legality; DEADiffcomplete empty, with deletion-minimal core sought and independently checked; CAPPEDisUNKNOWN. No language ranking or selected Eye decode. Every returned key reencrypts exactly.',powered=read(R/'POWER1137.json')['powered'],owner_gate='Only a POWEREDandEyeOPENdesign gets fresh1137400000-3plantsand1137450000-3nulls. At least3/4owner98%+certified ciphertext equivalence and all4completeEMPTYnulls writes REQUEST_FROZEN_EYE_DECODE_1137 for the next step; do not perform that decode.',prior_information='All-nine public framing, F,241committed physical edge facts, first49maskand1054structure were already exposed. Not held-out validation and no independent cipher SIGNAL claimed.',unexamined_prediction='Whether the complete frozen nine-body packet is a legal encoding under any of each declared small-key design full27224tuples. No raw or cached Eye content read or hashed during stages0-3.',actual_input_use='One raw import in census stage only. The cached packet supports the same census, independently checked core extraction and four parent-null replays; no Eye model fitting.'))
    checkpoint('stage4 push FREEZE1137 before sole Eye import')
    return models
def import_once():
    marker=R/'EYE_IMPORT_STARTED1137.json';assert not marker.exists(),'NO_SECOND_RAW_IMPORT'
    write(marker,dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),raw_reads=1,freeze=pin(R/'FREEZE1137.json'),freeze_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()))
    raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==RAW_SHA
    data=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[data[name]['values'][1:] for name in names]
    assert list(map(len,ct))==L and set(sum(ct,[]))==set(range(83)) and not any(x==y for row in ct for x,y in zip(row,row[1:]))
    assert all(lcp(ct[i],ct[j])==f for i,j,f in TREE) and [x==y for x,y in zip(ct[0][:49],ct[1][:49])]==MASK
    p=G/'inputs/EYE_INPUT1137.json';write(p,dict(ciphertext=ct));assert sha(p)==PACKET_SHA,(sha(p),PACKET_SHA)
    write(R/'EYE_IMPORT1137.json',dict(raw_reads=1,raw_sha256=RAW_SHA,framed=pin(p),frame_checks=dict(lengths=L,labels=83,doubles=0,forks=36,mask49=True),freeze=pin(R/'FREEZE1137.json')))
    return ct
def main():
    models=freeze();started=time.monotonic();ct=import_once();nulls=[];null_records=[]
    for case,seed in enumerate(range(1137300000,1137300004)):
        child,cert=strict_null(ct,seed);ip=G/f'inputs/EYE_NULL{case}_1137.json';write(ip,dict(ciphertext=child));cp=R/f'EYE_NULLCERT{case}_1137.json';write(cp,cert);nulls.append(child);null_records.append(dict(case=case,seed=seed,input=pin(ip),certificate=pin(cp)))
    rows=[];needs_price=[]
    for model in models:
        clock('stage4_census_design_before',model=model)
        if time.monotonic()-started>2580:
            rows.append(dict(model=model,status='CAPPED',reason='Frozen2700second whole Eye-stage budget'));needs_price.append(model);continue
        rec,solutions=census(model,ct,f'EYE_{model}',cap=60)
        for w in solutions:assert literal(model,w['key'],w['plaintext'])==ct
        status='CAPPED' if rec['status']!='COMPLETE' else 'OPEN' if solutions else 'DEAD'
        row=dict(model=model,status=status,census=rec,readable_text_selected=False)
        if status=='DEAD':
            core=minimal_core(model,ct);row['core']=core
            if core['status']!='DELETION_MINIMAL_INDEPENDENTLY_CHECKED':needs_price.append(model)
        elif status=='CAPPED':needs_price.append(model)
        row['nulls']=[]
        for case,child in enumerate(nulls):
            nr,ns=census(model,child,f'EYE_{model}_null{case}',cap=60)
            assert all(literal(model,w['key'],w['plaintext'])==child for w in ns)
            row['nulls'].append(dict(case=case,seed=1137300000+case,status='CAPPED' if nr['status']!='COMPLETE' else 'OPEN' if ns else 'DEAD',call=nr))
        rows.append(row);write(R/'EYE_CENSUS1137.json',dict(rows=rows,raw_imports=1,per_design_full_domain=27224,null_inputs=null_records,independent_null_calibration=False,null_qualification='Four shared Eye-parent strict block nulls, not28independent packets. Prefix cores are locked literally by this null law; if the same core kills them their0OPENrate is not independent calibration.',selected_Eye_decodes=0))
        checkpoint('stage4 '+model+' complete Eye census nulls and core')
    # Replays use only the sole census-stage cache, before leaving this stage.
    replay=[]
    for case,record in enumerate(null_records):
        child,cert=strict_null(ct,record['seed']);assert child==nulls[case] and json.loads(json.dumps(cert))==read(ROOT/record['certificate']['path']);replay.append(dict(seed=record['seed'],exact_packet_and_certificate=True))
    write(R/'EYE_SEED_REPLAY1137.json',dict(rows=replay,additional_raw_reads=0))
    epins=[pin(p) for p in sorted((G/'inputs').glob('EYE*'))];write(R/'EYE_CACHE_MANIFEST1137.json',dict(files=epins,created_inside_census_stage=True))
    if needs_price:
        write(R/'REQUEST_DRAFT_1137_READY.json',dict(models=needs_price,status='UNKNOWN_REQUIRES_PRICED_COMPLETION',price='At most60seconds per unfinished full-domain call, plus30seconds per forward partial core call and90seconds for one independent inverse UNSAT check per design. Maintain the same frozen designs/keys/inputs; do not infer exclusion from caps.',remaining_stage_seconds=2700-(time.monotonic()-started)))
    opens=[r['model'] for r in rows if r['status']=='OPEN' and r['model'] in read(R/'POWER1137.json')['powered']]
    if opens:
        grades=run_phase('gate',opens);passed=[r['model'] for r in grades if r['status']=='GATE_PASS']
        if passed:write(R/'REQUEST_FROZEN_EYE_DECODE_1137.json',dict(models=passed,gate=pin(R/'GATE_GRADE1137.json'),freeze=pin(R/'FREEZE1137.json'),instruction='Next-step request only. Do not perform a selected Eye decode in1137.',domain=27224,cap_seconds=60,selection='Same frozen lexicographic complete-set rule; all residuals certify legal ciphertext equivalence.'))
    write(R/'STAGE4_DISPOSITION1137.json',dict(designs=len(models),counts=dict(collections.Counter(r['status'] for r in rows)),powered_open=opens,owner_gates_run=len(opens),selected_Eye_decodes=0,readable_Eye_text=False if not any(r['status']=='OPEN' for r in rows) else 'NOT_LANGUAGE_SELECTED',stage_seconds=time.monotonic()-started,raw_imports=1,needs_priced_completion=needs_price))
    clock('stage4_complete');checkpoint('stage4 finish complete census null seed replays and conditional gate disposition')
if __name__=='__main__':main()
