"""One frozen cached Eye import for exact legality; paired random rates."""
from fd3b_1153_count import *
from fd3b_1153_admin import before,bounded,OLD_R,OLD_G

def arms():
    return [dict(codec=r['codec'],layer=r['layer']) for r in read(R/'FAMILY_SCREEN1153.json')['rows'] if r['admitted']]

def binary_range(ct,layer):
    if layer.startswith('ADD'):
        keys,audit=binary_keys(ct,layer)
        if audit['keys']==0:return dict(status='UNSAT',proof='Exact necessary six-bit range domains have empty product over all paid shift keys.',certificate=audit)
    elif layer=='DIFF':
        surviving=[]
        for k in range(83):
            ok=True
            for row in ct:
                prev=0
                for c in row:
                    prev=(prev+c-k)%83
                    if prev>=64:ok=False;break
                if not ok:break
            if ok:surviving.append(k)
        if not surviving:return dict(status='UNSAT',proof='All83differential offsets give at least one inverse chunk outside0..63.',certificate=dict(all_offsets_tested=83))
    return None

def worker(kind,case,ip,cap):
    ct=read(ip)['ciphertext'];range_cache={}
    for arm in arms():
        name=arm['codec'];layer=arm['layer'];out=None
        if spec(name)['q']==2:
            if layer not in range_cache:range_cache[layer]=binary_range(ct,layer)
            out=copy.deepcopy(range_cache[layer])
        if out is None:out=solve(name,ct,layer,min(float(cap),.5) if layer=='SUB' and kind in ['iid','opening_conditioned'] else float(cap))
        out['selected_codec']=name
        if out['status']=='SAT':assert independent_encode(name,out['plaintext'],layer,out['key'])==ct
        if out['status']=='UNKNOWN':out['execution_status']='CAPPED'
        write(G/f'outputs/legal_{name}_{layer}_{kind}_{case}.json',out)

def range_controls():
    rows=[]
    for p in [1,2,3]:
        for case in range(6):
            rng=random.Random(1153001000+case);ct=[[rng.randrange(83) for _ in range(6)] for _ in range(2)];layer=f'ADD{p}'
            _,audit=binary_keys(ct,layer)
            scalar=sum(all(0<=((c-k[t%p])%83)<64 for row in ct for t,c in enumerate(row)) for k in itertools.product(range(83),repeat=p))
            assert audit['keys']==scalar;rows.append(dict(layer=layer,case=case,keys=scalar,disagreements=0))
    # DIFF complete83offset comparison, independently materialized inverse.
    for case in range(6):
        rng=random.Random(1153002000+case);ct=[[rng.randrange(83) for _ in range(19)] for _ in range(2)]
        expected=any(all(x<64 for x in flat(layer_decode(ct,'DIFF',[k]))) for k in range(83))
        assert (binary_range(ct,'DIFF') is None)==expected
        rows.append(dict(layer='DIFF',case=case,disagreements=0))
    write(R/'RANGE_CONTROLS1153.json',dict(status='PASS',rows=rows,proof='Only a necessary numeric range condition is used to return UNSAT; no grammar acceptance is inferred from a nonempty range domain.'))

def freeze():
    before('stage4_freeze_before');assert read(R/'OWNER_GATE1153.json')['Eye_decodes_authorized']==0
    write(R/'FREEZE1153.json',dict(status='FROZEN_BEFORE_COMPRESSION_EYE_IMPORT',route='EXACT_LEGALITY_ONLY_UNGATED',arms=arms(),model=pin(R/'CLASSDEF1153.json'),screen=pin(R/'FAMILY_SCREEN1153.json'),count=pin(R/'COUNTGATE1153.json'),pilot=pin(R/'POWER1153.json'),owner_gate=pin(R/'OWNER_GATE1153.json'),source_packet='generated/fd3_1150/inputs/EYE1150.json',packet_sha256=PACKET_SHA,source='Framed933/959packet, c0excluded,9bodyresets. Allnine structural facts already exposed. One owned-cache import; no original messages file read.',prediction='Exact membership in each frozen canonical codec/shared-key image, allowing arbitrary decoded A27body lengths; ARITH<=4095. SAT is legality, never an authorized readable recovery.',calibration_seeds=list(range(1150260000,1150260064)),calibration='64iid+64paired opening-conditioned packets, same inputs across arms;4already exposed1150strict Eye-parent nulls reused unchanged.',stage_cap_seconds=900,per_call_seconds=dict(parent_and_null=5,random_other=2,random_SUB=.5),budget_adjustment='1153budget frozen before import. Nativecalls remain hardbounded; CPsolver caps are right-censored. Final child budget can shrink uniformly to fit remaining stage time, without retuning outcomes.',selection='Canonical first exact legal key in each literal tree arm; no language score in selection.',runtime=[pin(ROOT/'scripts'/p) for p in ['fd3b_1153_stage4.py','fd3b_1153_solver.py','fd3b_1153_models.py','fd3b_1153_huff.cpp']],ranges=pin(R/'RANGE_CONTROLS1153.json')))
    checkpoint('stage4 FREEZE1153 exact legality and15minute calibration budget before one import')

def run():
    before('stage4_before')
    c=bounded('fd3b_1153_stage4.py',['range_controls']);assert c['status']=='DONE',c
    freeze();started=time.monotonic()
    assert not (R/'COMPRESSION_IMPORT_STARTED1153.json').exists()
    write(R/'COMPRESSION_IMPORT_STARTED1153.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),owned_cache_imports=1,original_file_reads=0))
    old=OLD_G/'inputs/EYE1150.json';assert sha(old)==PACKET_SHA
    Eye=read(old);ip=G/'inputs/EYE1153.json';write(ip,Eye);assert sha(ip)==PACKET_SHA
    jobs=[dict(kind='Eye',case='0',input=pin(ip))]
    for i,r in enumerate(read(OLD_R/'TRIFIDALL1150.json')['nulls']):jobs.append(dict(kind='Eye_parent_null',case=str(i),input=r['input']))
    for i in range(64):
        for cond in [False,True]:
            p=G/f'inputs/random_{i}_{int(cond)}.json';write(p,dict(ciphertext=random_packet(1150260000+i,cond)))
            jobs.append(dict(kind='opening_conditioned' if cond else 'iid',case=str(i),seed=1150260000+i,input=pin(p)))
    calls=[]
    for job in jobs:
        remain=900-(time.monotonic()-started)
        if remain<12:break
        outer=min(60,remain-1);cap=min(5 if job['kind'] in ['Eye','Eye_parent_null'] else 2,(outer-10)/10)
        c=bounded('fd3b_1153_stage4.py',['worker',job['kind'],job['case'],ROOT/job['input']['path'],str(cap)],seconds=outer)
        calls.append(job|dict(execution=c))
        assert c['status']=='DONE',c
    write(R/'EYE_OUTPUT_SEAL1153.json',dict(status='SEALED_BEFORE_READOUT',jobs=jobs,executed=calls,seconds=time.monotonic()-started,pending=jobs[len(calls):],additional_original_file_reads=0,owned_cache_imports=1))
    checkpoint('stage4 seal all exact legality outputs before readout')
    before('stage4_readout_before');grade()
    before('stage4_complete');checkpoint('stage4 exact legality random rates caps and independent reencryption')

def grade():
    from fd3b_1153_readability import assess
    frozen(R/'EYE_OUTPUT_SEAL1153.json');seal=read(R/'EYE_OUTPUT_SEAL1153.json');rows=[];rates=[];alerts=[]
    for arm in arms():
        r=arm.copy()
        for kind in ['iid','opening_conditioned']:
            statuses=[]
            for i in range(64):
                p=G/f'outputs/legal_{arm["codec"]}_{arm["layer"]}_{kind}_{i}.json';statuses.append(read(p)['status'] if p.exists() else 'NOT_RUN_STAGE_CAP')
            r[kind]=dict(SAT=statuses.count('SAT'),UNSAT=statuses.count('UNSAT'),CAPPED=statuses.count('UNKNOWN'),NOT_RUN=statuses.count('NOT_RUN_STAGE_CAP'),trials=64)
        rates.append(r)
        for job in seal['jobs'][:5]:
            p=G/f'outputs/legal_{arm["codec"]}_{arm["layer"]}_{job["kind"]}_{job["case"]}.json'
            o=read(p) if p.exists() else dict(status='NOT_RUN_STAGE_CAP');rec=arm|dict(kind=job['kind'],case=job['case'],status=o['status'],output=pin(p) if p.exists() else None)
            if o['status']=='SAT':
                ct=read(ROOT/job['input']['path'])['ciphertext'];assert independent_encode(arm['codec'],o['plaintext'],arm['layer'],o['key'])==ct
                rec.update(literal_reencrypts=True,decoded_characters=sum(map(len,o['plaintext'])),A27_v3=assess(o['plaintext']),route='UNGATED_ARBITRARY_LEGALITY_WITNESS')
                if rec['A27_v3']['accepted_v3']:
                    text=[''.join(ABC[x] for x in row) for row in o['plaintext']];q=G/f'outputs/inspect_{arm["codec"]}_{arm["layer"]}_{job["kind"]}_{job["case"]}.json';write(q,dict(text=text));alerts.append(dict(result=rec,text=pin(q)))
            rows.append(rec)
    write(R/'EYE_VERDICTS1153.json',dict(status='COMPLETE' if not seal['pending'] else 'COMPLETE_SETTLED_SCOPE_WITH_STAGE_CAP',rows=rows,random_rates=rates,score_positive_witnesses=alerts,gated_decodes=0,exact_refuted_binary_SUB_arms=6,qualification='SAT certifies canonical exact reencryption only. CP/native time caps remain UNKNOWN, never refutations. Rates explicitly separate CAPPED/NOT_RUN; the128paired packets and4strict related nulls are not independent across arms. Variable-length A27v3 scores are report-only.'))

if __name__=='__main__':globals()[sys.argv[1]](*sys.argv[2:])
