"""One frozen Eye import; TC2 free-naming legality and paired controls only."""
from tc2_1165_campaign import *
from tc2_1165_readability import score
from tc2_1165_dispatch import child
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
RAW_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'

def take(ct,h):
    if h=='full':return ct
    remaining=int(h);out=[]
    for row in ct:
        k=min(remaining,len(row));out.append(row[:k]);remaining-=k
    assert sum(map(len,out))==int(h);return out

def freeze():
    clock('stage4_freeze_before');check_freeze();gate=read(R/'OWNER_GATE1165.json')
    gated=gate['status']=='PASS' and gate.get('rung')=='R'
    library=read(R/'BUILD_E1_1165.json')['z3_library'];assert hashlib.sha256(Path(library['path']).read_bytes()).hexdigest()==library['sha256'],'FROZEN_Z3_LIBRARY_CHANGED'
    f=dict(runtime_z3_library=library,status='FROZEN_BEFORE_ONE_EYE_IMPORT',utc=dt.datetime.now(dt.timezone.utc).isoformat(),decoder=pin(R/'DECODER_FREEZE1165.json'),ladder=pin(R/'LADDER1165.json'),gate=pin(R/'OWNER_GATE1165.json'),model='TC2 exact radius2fixedframefree83labelnaming; no source or language constraints',mode='GATED_CIPHERTEXT_ONLY_TC2_DECODE' if gated else 'UNGATED_EXACT_TC2_FREE_NAMING_LEGALITY',engine=gate.get('engine','E1') if gated else 'E1',source='One read ofdata/derived/messages.json, authenticate raw SHA, dropc0, fixed933/959order, serializeframedpacket and authenticate92163ee3. Cache owned packet only; no later original reread.',raw_sha256=RAW_SHA,packet_sha256=PACKET_SHA,horizons=['full'] if gated else [49,98,'full'],horizon_definition='Total observed cells in row-major body order:49and98are prefixes ofE1; fullisall1027cells across9resetbodies. Empty later bodies contribute no constraints. This matches total-cell E49counting, rather than441/882cell per-body truncations.',Eye_cap_seconds=600,comparison_cap_seconds=60,workers=2,threads_per_solver=1,memory=dict(child_GiB=6,guard_MiB=5632,z3_managed_MiB=5000),iid_seeds=list(range(1165220000,1165220008)),conditioned_seeds=list(range(1165230000,1165230008)),Eye_parent_null_seeds=list(range(1165300000,1165300004)),random_laws='Eight iid83fullpackets; eight uniform no-double shared-opening-trie packets with distinct fork siblings, no numeric Eye values fixed. Same full packet is nested across horizons; horizons are paired, not independent samples.',null_law='Unchanged904/759strictcopy-preservingEye-parentnulls, fullpacketgeneratedonce then truncated identically. Histograms/openings/forks/no-double/detectedisomorphs/borders preserved.',selection='First legal complete key at the requested horizon only; independent physical reencryption before report. No source hints, crib guesses, language search or post-import solver tuning.',readability='UnchangedA27v3reportonly; short-horizon thresholds are uncalibrated and cannot alone establish readable prose. Print every selected Eye prefix/fulltext for semantic review. A substantive coherent uncribbed continuation triggers immediate notice and stops new work.',prior='All-nine published range/no-double/openings/copies and earlier solver caps/counts are known; no fresh holdout claim. Firstdeath is reported only if earlierprefixesarecertifiedSATandthenextUNSAT; a cap isnotdeath.',unexamined_prediction='Existence of any exactTC2legalkey at each frozen horizon with free naming. UNSAT excludes precisely this keyset; compare all random/null outcomes before calling anything Eye-specific. SAT witnesses may be unreadable alternatives; caps remainUNKNOWN.',authorization='Explicit1165owner/orchestratorungatedexactlegalityauthorizationaftercontrolsandpushedfreeze; no recovery credit fromungatedfitting.',stage_wall_cap_seconds=2700,absolute_stage_deadline_awake_seconds=11400,implementation=[pin(ROOT/'scripts'/p) for p in ('tc2_1165_eye.py','tc2_1165_dispatch.py','tc2_1165_readability.py','kc1152_eye.py','m74g_1014_v3.py','fs1076_readability.py')])
    write(R/'FREEZE1165.json',f);clock('stage4_freeze_checkpoint',mode=f['mode'])

def single(tag,cap):
    p=read(G/f'inputs/{tag}_request.json');ct=p['ciphertext'];kind=p['kind'];h=p['horizon'];engine=read(R/'FREEZE1165.json')['engine'];got,rec=child(engine,dict(ciphertext=ct,radius=2,cap=cap),tag,cap)
    row=dict(tag=tag,kind=kind,horizon=h,changed_cells_vs_Eye=p.get('changed_cells_vs_Eye'),status=got['status'],reason=got['reason'],seconds=rec['seconds'],peak_rss_bytes=max(rec['peak_rss_bytes'],rec.get('wait4_ru_maxrss_bytes') or 0),witnesses=len(got.get('keys',[])),input=rec['input'],output=rec['output'],seal=pin(G/f'outputs/{tag}_seal.json'),progress=got.get('progress',{}),A27_v3=None,readable=False)
    if got.get('keys'):
        k=got['keys'][0];assert legal(k['T'],radius=2) and physical(k['plaintext'],k['T'],k['q'])==ct
        row['A27_v3']=score(k['plaintext']);row['exact_reencryption']=True
        row['A27_threshold_calibrated_for_horizon']=h=='full'
        if kind=='Eye':
            texts=[''.join(ABC[x] for x in r) for r in k['plaintext']];write(G/f'outputs/{tag}_text.json',dict(text=texts,score=row['A27_v3'],semantic_review='Required before any readable claim.'))
            print('EYE_WITNESS_TEXT',tag,json.dumps(texts),json.dumps(row['A27_v3']),flush=True)
    write(R/f'EYE_CALL_{tag}.json',row)


def run():
    clock('stage4_before');f=read(R/'FREEZE1165.json');check_freeze()
    for p in f['implementation']:assert pin(ROOT/p['path'])==p
    library=f['runtime_z3_library'];assert hashlib.sha256(Path(library['path']).read_bytes()).hexdigest()==library['sha256'],'FROZEN_Z3_LIBRARY_CHANGED'
    assert not (R/'EYE_IMPORT1165.json').exists(),'ONE_ORIGINAL_IMPORT_ONLY'
    remote=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip();committed=subprocess.check_output(['git','show',remote+':'+str((R/'FREEZE1165.json').relative_to(ROOT))]);assert committed==(R/'FREEZE1165.json').read_bytes(),'FREEZE_NOT_PUSHED'
    for p in read(R/'DECODER_FREEZE1165.json')['implementation']+f['implementation']:
        assert hashlib.sha256(subprocess.check_output(['git','show',remote+':'+p['path']])).hexdigest()==p['sha256']
    begin=time.monotonic();absolute_remaining=f['absolute_stage_deadline_awake_seconds']-(dt.datetime.now(dt.timezone.utc)-START).total_seconds();end=begin+min(f['stage_wall_cap_seconds'],absolute_remaining)
    write(R/'EYE_IMPORT1165.json',dict(status='ONE_READ_STARTING',utc=dt.datetime.now(dt.timezone.utc).isoformat(),freeze=pin(R/'FREEZE1165.json'),pushed_origin=remote))
    raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==RAW_SHA
    data=json.loads(raw)['messages'];ct=[data[k]['values'][1:] for k in ['east1','west1','east2','west2','east3','west3','east4','west4','east5']];framing(ct)
    write(G/'inputs/canonical933.json',dict(ciphertext=ct));assert pin(G/'inputs/canonical933.json')['sha256']==PACKET_SHA
    parents=[]
    for i,seed in enumerate(f['Eye_parent_null_seeds']):
        got,rec=child('NULL',dict(parent=ct,seed=seed,cap=30),f'Eye_parent_null{i}_build',30)
        if got['status']=='PASS':parents.append(dict(seed=seed,ciphertext=got['ciphertext'],certificate=rec['output']))
        else:parents.append(dict(seed=seed,status='NOT_GENERATED_'+got['status'],certificate=rec['output']))
    randoms=dict(iid=[random_packet(seed,False) for seed in f['iid_seeds']],conditioned=[random_packet(seed,True) for seed in f['conditioned_seeds']]);jobs=[]
    for h in f['horizons']:
        jobs.append(dict(tag=f'Eye_h{h}',horizon=h,kind='Eye',ciphertext=take(ct,h),cap=f['Eye_cap_seconds']))
        for law in ('iid','conditioned'):
            for i,packet in enumerate(randoms[law]):jobs.append(dict(tag=f'{law}{i}_h{h}',horizon=h,kind=law,index=i,ciphertext=take(packet,h),cap=f['comparison_cap_seconds']))
        for i,p in enumerate(parents):
            jobs.append(dict(tag=f'parent_null{i}_h{h}',horizon=h,kind='parent_null',index=i,ciphertext=take(p['ciphertext'],h) if 'ciphertext'in p else None,cap=f['comparison_cap_seconds'],parent=p,changed_cells_vs_Eye=sum(x!=y for left,right in zip(take(ct,h),take(p['ciphertext'],h)) for x,y in zip(left,right)) if 'ciphertext' in p else None))
    # Dynamic two-child queue: blocking wait on this script's own workers only.
    pending=list(jobs);active={};rows=[]
    def save():
        summary=[]
        for h in f['horizons']:
            entry=dict(horizon=h)
            for kind,N in [('Eye',1),('iid',8),('conditioned',8),('parent_null',4)]:
                chosen=[r for r in rows if r['horizon']==h and r['kind']==kind];counts=collections.Counter(r['status'] for r in chosen);counts['UNRUN']=N-len(chosen);entry[kind]=dict(N=N,counts=dict(counts))
            summary.append(entry)
        write(R/'EYE_VERDICT1165.json',dict(mode=f['mode'],original_imports=1,rows=rows,counts=summary,stage_seconds=time.monotonic()-begin,readable=False,semantic_review='All complete Eye witnesses require direct text inspection; A27v3reportonly.',scope='UNSATexcludesonlythisTC2keysetatthishorizon; capped/unrun calls areUNKNOWN. Random/null comparison is descriptive, with no Eye-specific statistic selected. ExactfirstdeathunsettledunlesscertifiedSATpredecessorandnextUNSAT.'))
    while pending or active:
        while pending and len(active)<2:
            job=pending.pop(0);tag=job['tag']
            if (G/'STOP_NEW_EYE_WORK1165').exists():
                rows.append(dict(tag=tag,kind=job['kind'],horizon=job['horizon'],status='UNRUN_READABLE_STOP'));save();continue
            if job['ciphertext'] is None:rows.append(dict(tag=tag,kind=job['kind'],horizon=job['horizon'],status='UNRUN_NULL_BUILD',reason=job['parent']['status']));save();continue
            if time.monotonic()+job['cap']+2>=end:
                rows.append(dict(tag=tag,kind=job['kind'],horizon=job['horizon'],status='UNRUN_STAGE4_TIME_LIMIT',reason='Explicit45minute or190minute absolute stage cap.'));save();continue
            write(G/f'inputs/{tag}_request.json',job);stream=(G/f'tmp/eye_controller_{tag}.log').open('w');p=subprocess.Popen([sys.executable,__file__,'single',tag,str(job['cap'])],stdout=stream,stderr=subprocess.STDOUT);active[p.pid]=(p,stream,job)
        if active:
            pid,status=os.wait();p,stream,job=active.pop(pid);p.returncode=os.waitstatus_to_exitcode(status);stream.close();assert p.returncode==0,('EYE_CALL_WRAPPER_ERROR',job['tag'],(G/f'tmp/eye_controller_{job["tag"]}.log').read_text()[-1500:])
            row=read(R/f'EYE_CALL_{job["tag"]}.json');rows.append(row);save();print('EYE_STAGE_CALL',job['tag'],row['status'],row['seconds'],row['witnesses'],flush=True)
            if row['kind']=='Eye' and row['witnesses']:print((G/f'tmp/eye_controller_{job["tag"]}.log').read_text(),flush=True)
    save();clock('stage4_checkpoint',counts=read(R/'EYE_VERDICT1165.json')['counts'],stage_seconds=time.monotonic()-begin)
if __name__=='__main__':
    if sys.argv[1]=='single':single(sys.argv[2],int(sys.argv[3]))
    else:globals()[sys.argv[1]]()
