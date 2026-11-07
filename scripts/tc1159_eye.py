"""One pushed-freeze Eye import, exact puzzle legality and matched comparisons."""
from tc1159_campaign import *
from tc1159_readability import score

def freeze():
    clock('stage4_freeze_before');memory('stage4');check_freeze()
    library=read(R/'BUILD_E1_1159.json')['z3_library']
    assert hashlib.sha256(Path(library['path']).read_bytes()).hexdigest()==library['sha256'],'FROZEN_SOLVER_LIBRARY_CHANGED'
    gate=read(R/'OWNER_GATE1159.json')
    assert gate['status']!='PASS','Prepare the pinned opening-template menu before a gated freeze.'
    assert read(R/'CONTROLS_E1_1159.json')['status']=='PASS'
    assert read(R/'READABILITY1159.json')['status']=='PASS'
    f=dict(status='FROZEN_BEFORE_ONE_EYE_IMPORT',utc=dt.datetime.now(dt.timezone.utc).isoformat(),decoder=pin(R/'DECODER_FREEZE1159.json'),ladder=pin(R/'LADDER1159.json'),gate=pin(R/'OWNER_GATE1159.json'),mode='UNGATED_EXACT_TC4_LEGALITY',implementation=[pin(ROOT/'scripts/tc1159_eye.py'),pin(ROOT/'scripts/tc1159_readability.py')],source='data/derived/messages.json: one original read, order east1,west1,east2,west2,east3,west3,east4,west4,east5; dropc0; reset clock0 per body; all1027cells.',raw_sha256='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08',prior='All-nine openings/copies/no-double/range and prior TC4 counting/legality caps are known. No fresh holdout or recovery credit claimed.',unexamined_prediction='Existence of a legal free-naming TC4 key on all1027Eye cells under this independently controlled finite-site formulation. UNSAT covers every key of precisely this model. CAP is UNKNOWN.',permission='Explicit owner/orchestrator direction in step1159 permits one ungated exact legality call following a passing encoding and pushed freeze, independently of the recovery gate.',eye_cap_seconds=900,comparison_cap_seconds=60,parent_grace_seconds=5,memory=dict(child_budget_MiB=6144,managed_limit_MiB=5000,rss_guard_MiB=5632,sample_seconds=.5,workers=1),opening_conditioned_random_seeds=list(range(1159230000,1159230008)),Eye_parent_null_seeds=list(range(1159300000,1159300004)),random_law='Uniform no-double paths on declared shared-opening trie with distinct sibling forks; no fixed numeric Eye cells and no imposed copied passages. Eight seeds, full1027cells.',strict_null_law='Unchanged904/759: histograms, opening/forks, no doubles, detected parent isomorphs and borders preserved; nonidentity required; bounded30s generation child.',selection='First exact complete legal witness only, no language score or source hints. Seal before unchanged report-only A27v3 and independent physical re-encryption.',stop='Stop on substantive readable Eye text and emit ALERT with all9bodies. No second Eye call, template tuning or substitute run. No null cap is UNSAT.',stage_deadline_awake_seconds=195*60)
    f['runtime_library']=library
    f['implementation'] += [pin(ROOT/'scripts'/p) for p in ('kc1152_eye.py','fs1076_readability.py','m74g_1014_v3.py')]
    write(R/'FREEZE1159.json',f);clock('stage4_freeze_checkpoint',mode=f['mode'])

def run():
    clock('stage4_before');check_freeze();f=read(R/'FREEZE1159.json')
    for p in f['implementation']:assert pin(ROOT/p['path'])==p
    assert not (R/'EYE_IMPORT1159.json').exists(),'ONE_ORIGINAL_EYE_IMPORT_ONLY'
    remote=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()
    committed=subprocess.check_output(['git','show',remote+':'+str((R/'FREEZE1159.json').relative_to(ROOT))])
    assert committed==(R/'FREEZE1159.json').read_bytes(),'FREEZE_NOT_PUSHED'
    for p in read(R/'DECODER_FREEZE1159.json')['implementation']+f['implementation']:
        assert hashlib.sha256(subprocess.check_output(['git','show',remote+':'+p['path']])).hexdigest()==p['sha256']
    begin=time.monotonic()
    def call_ct(ct,name,cap):
        assert hashlib.sha256(Path(f['runtime_library']['path']).read_bytes()).hexdigest()==f['runtime_library']['sha256'],'FROZEN_SOLVER_LIBRARY_CHANGED'
        assert (dt.datetime.now(dt.timezone.utc)-START).total_seconds()+cap+10<f['stage_deadline_awake_seconds'],'EXPLICIT_STAGE4_TIME_LIMIT'
        ip=G/f'inputs/{name}.json';op=G/f'outputs/{name}.json';assert not ip.exists();write(ip,dict(ciphertext=ct,cap=cap))
        r,rec=child(ENGINE,[ip,op],cap+5,op,name)
        seal=G/f'outputs/{name}_seal.json';write(seal,dict(output=pin(op),before_readability=True))
        row=dict(name=name,status=r['status'],reason=r['reason'],seconds=r['seconds'],nodes=r.get('nodes'),peak_rss_bytes=rec['peak_rss_bytes'],witnesses=len(r['keys']),input=pin(ip),output=pin(op),seal=pin(seal),progress=r.get('progress',{}),receipt=rec,A27_v3=None,readable=False)
        if r['keys']:
            k=r['keys'][0];assert legal(k['T']) and physical(k['plaintext'],k['T'],k['q'])==ct
            row['A27_v3']=score(k['plaintext']);row['readable']=bool(row['A27_v3']['accepted_v3'])
        print('LEGAlITY',name,row['status'],row['seconds'],row['witnesses'],row['readable'],flush=True)
        return row,r
    write(R/'EYE_IMPORT1159.json',dict(status='ONE_READ_STARTING',utc=dt.datetime.now(dt.timezone.utc).isoformat(),pushed_origin=remote,freeze=pin(R/'FREEZE1159.json')))
    raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==f['raw_sha256']
    data=json.loads(raw)['messages'];ct=[data[k]['values'][1:] for k in ['east1','west1','east2','west2','east3','west3','east4','west4','east5']]
    framing(ct);assert sum(map(len,ct))==1027 and len(set(sum(ct,[])))==83
    eye,result=call_ct(ct,'Eye',f['eye_cap_seconds']);write(R/'EYE_OUTPUT_SEAL1159.json',eye)
    if eye['readable']:
        texts=[''.join(ABC[x] for x in row) for row in result['keys'][0]['plaintext']]
        write(R/'ALERT1159.json',dict(text=texts,key=result['keys'][0],A27_v3=eye['A27_v3']));print('ALERT READABLE EYE TEXT',json.dumps(texts),flush=True)
        write(R/'EYE_VERDICT1159.json',dict(mode=f['mode'],eye=eye,readable=True,text=texts,nulls=[],random=[],original_imports=1));return
    nulls=[];randoms=[]
    def save():
        write(R/'EYE_VERDICT1159.json',dict(mode=f['mode'],eye=eye,readable=False,nulls=nulls,random=randoms,original_imports=1,stage_seconds=time.monotonic()-begin,scope='CAP is UNKNOWN; no TC4 or broader family exclusion from a cap. Finite random/null comparisons are not a rarity or statistical anomaly claim.'))
    save()
    for i,seed in enumerate(f['opening_conditioned_random_seeds']):
        row,_=call_ct(random_packet(seed,True),f'conditioned_random{i}',f['comparison_cap_seconds']);row['seed']=seed;randoms.append(row);save()
        clock('stage4_comparison_checkpoint',kind='opening_conditioned_random',completed=i+1)
    for i,seed in enumerate(f['Eye_parent_null_seeds']):
        ip=G/f'inputs/Eye_null{i}_request.json';op=G/f'outputs/Eye_null{i}_build.json';write(ip,dict(parent=ct,seed=seed))
        nr,nrec=child('tc1159_source.py',['null',ip,op],30,op,f'Eye_null{i}_build')
        if nr['status']!='PASS':nulls.append(dict(seed=seed,status='NOT_GENERATED_'+nr['status'],certificate=pin(op),receipt=nrec))
        else:
            row,_=call_ct(nr['ciphertext'],f'Eye_null{i}',f['comparison_cap_seconds']);row['seed']=seed;row['certificate']=pin(op);nulls.append(row)
        save();clock('stage4_comparison_checkpoint',kind='Eye_parent_null',completed=i+1)
    write(R/'RANDOM_NULL_COUNTS1159.json',dict(opening_conditioned=dict(N=8,counts=dict(collections.Counter(r['status'] for r in randoms))),Eye_parent_nulls=dict(N=4,counts=dict(collections.Counter(r['status'] for r in nulls))),readable_nulls=sum(r.get('readable',False) for r in nulls),random_witnesses=sum(r.get('witnesses',0) for r in randoms),null_witnesses=sum(r.get('witnesses',0) for r in nulls)))
    clock('stage4_checkpoint',eye=eye['status'],readable=False,stage_seconds=time.monotonic()-begin)

if __name__=='__main__':globals()[sys.argv[1]]()
