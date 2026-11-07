"""One frozen Eye import; TC2 free-naming legality and paired controls only."""
from tp1168_campaign import *
from tp1168_readability import score
from tp1168_runner import child
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
RAW_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'

def take(ct,h):
    if h=='full':return ct
    remaining=int(h);out=[]
    for row in ct:
        k=min(remaining,len(row));out.append(row[:k]);remaining-=k
    assert sum(map(len,out))==int(h);return out

def freeze():
    clock('stage4_freeze_before');check_freeze();gate=read(R/'OWNER_GATE1168.json');gated=gate['status']=='PASS' and gate.get('rung')=='R'
    if gate['status']=='PASS' and not gated:
        write(R/'CRIB_MENU_DRAFT_1168_READY.json',dict(status='READY_FOR_LANE3',rung=gate['rung'],cap_seconds=600,gate=pin(R/'OWNER_GATE1168.json'),grading=read(R/'DECODER_FREEZE1168.json')['owner_rule'],menu=None,submission='Lane3 owns submission. No menu generated here.'))
    f=dict(status='FROZEN_BEFORE_ONE_EYE_IMPORT',utc=dt.datetime.now(dt.timezone.utc).isoformat(),decoder=pin(R/'DECODER_FREEZE1168.json'),ladder=pin(R/'LADDER1168.json'),gate=pin(R/'OWNER_GATE1168.json'),model='Exact TC2 radius2 fixed frame, free naming; no language or source constraints.',mode='GATED_CIPHERTEXT_ONLY_TC2_DECODE' if gated else 'UNGATED_EXACT_TC2_FREE_NAMING_LEGALITY',engine=gate.get('engine','TCPATH') if gated else 'TCPATH',source='Exactly one original data/derived/messages.json read, authenticated raw SHA; drop c0; fixed933/959order; cache framed packet with SHA92163ee3.',raw_sha256=RAW_SHA,packet_sha256=PACKET_SHA,horizons=['full'] if gated else [49,98,255,'full'],horizon_definition='TOTAL row-major cells:49 and98 are E1 prefixes;255 reaches E2. Full is1027 cells across9reset bodies. Empty later bodies unconstrained.',Eye_cap_seconds=600,comparison_cap_seconds=60,workers=2,child_memory_GiB=6,iid_seeds=list(range(1168220000,1168220008)),conditioned_seeds=list(range(1168230000,1168230008)),Eye_parent_null_seeds=list(range(1168300000,1168300004)),random_laws='Eight iid83 packets; eight uniform no-double shared-opening trie packets with distinct siblings; nested prefixes of identical full packets across horizons.',null_law='Unchanged strict904/759 Eye-parent copy-preserving nulls, generated once then truncated.',comparison_schedule='All4Eye horizons first; all iid comparisons; parent nulls by replicate across horizons; conditioned comparisons by replicate across horizons. Every unrun call explicit; fixed before import.',selection='First complete exact legal key; physical reencryption before report; no tuning after import.',readability='A27v3 report only. Every selected Eye text printed for direct semantic review; coherent uncribbed continuation is reported immediately and stops new work. Short-prefix score is uncalibrated.',prior='All-nine public ranges, no-double, opening tree, copies, earlier counting and generic-solver caps known; no new holdout claim.',unexamined_prediction='Existence of an exact TC2 free-naming key at each frozen horizon. UNSAT only excludes this precise key set; compare iid/conditioned/parent nulls. Caps UNKNOWN. Exact first death requires certified SAT predecessor and next UNSAT.',authorization='Explicit1168 freeze-then-access permission for ungated exact legality after pushed FREEZE1168; recovery gate preserved.',stage_wall_cap_seconds=2700,absolute_stage_deadline_awake_seconds=11400,implementation=[pin(ROOT/'scripts'/p) for p in ('tp1168_eye.py','tp1168_readability.py','kc1152_eye.py','m74g_1014_v3.py','fs1076_readability.py')])
    write(R/'FREEZE1168.json',f);clock('stage4_freeze_checkpoint',mode=f['mode'])

def single(tag,cap):
    p=read(G/f'inputs/{tag}_request.json');ct=p['ciphertext'];kind=p['kind'];h=p['horizon'];engine=read(R/'FREEZE1168.json')['engine'];got,rec=child(engine,dict(ciphertext=ct,radius=2,cap=cap),tag,cap)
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
    clock('stage4_before');f=read(R/'FREEZE1168.json');check_freeze()
    for p in f['implementation']:assert pin(ROOT/p['path'])==p
    assert not (R/'EYE_IMPORT1168.json').exists(),'ONE_ORIGINAL_IMPORT_ONLY'
    remote=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip();committed=subprocess.check_output(['git','show',remote+':'+str((R/'FREEZE1168.json').relative_to(ROOT))]);assert committed==(R/'FREEZE1168.json').read_bytes(),'FREEZE_NOT_PUSHED'
    for p in read(R/'DECODER_FREEZE1168.json')['implementation']+f['implementation']:
        assert hashlib.sha256(subprocess.check_output(['git','show',remote+':'+p['path']])).hexdigest()==p['sha256']
    begin=time.monotonic();absolute_remaining=f['absolute_stage_deadline_awake_seconds']-(dt.datetime.now(dt.timezone.utc)-START).total_seconds();end=begin+min(f['stage_wall_cap_seconds'],absolute_remaining)
    write(R/'EYE_IMPORT1168.json',dict(status='ONE_READ_STARTING',utc=dt.datetime.now(dt.timezone.utc).isoformat(),freeze=pin(R/'FREEZE1168.json'),pushed_origin=remote))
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
    def comparison_order(j):
        h=f['horizons'].index(j['horizon']);i=j.get('index',0)
        if j['kind']=='Eye':return(0,h,0)
        if j['kind']=='iid':return(1,h,i)
        if j['kind']=='parent_null':return(2,i,h)
        return(3,i,h)
    jobs.sort(key=comparison_order)
    pending=list(jobs);active={};rows=[]
    def save():
        summary=[]
        for h in f['horizons']:
            entry=dict(horizon=h)
            for kind,N in [('Eye',1),('iid',8),('conditioned',8),('parent_null',4)]:
                chosen=[r for r in rows if r['horizon']==h and r['kind']==kind];counts=collections.Counter(r['status'] if r['status'] in ('SAT','UNSAT','CAPPED') else 'UNRUN' for r in chosen);counts['UNRUN']+=N-len(chosen);entry[kind]=dict(N=N,counts=dict(counts))
            summary.append(entry)
        write(R/'EYE_VERDICT1168.json',dict(mode=f['mode'],original_imports=1,rows=rows,counts=summary,stage_seconds=time.monotonic()-begin,readable=False,semantic_review='All complete Eye witnesses require direct text inspection; A27v3reportonly.',scope='UNSATexcludesonlythisTC2keysetatthishorizon; capped/unrun calls areUNKNOWN. Random/null comparison is descriptive, with no Eye-specific statistic selected. ExactfirstdeathunsettledunlesscertifiedSATpredecessorandnextUNSAT.'))
    while pending or active:
        while pending and len(active)<2:
            job=pending.pop(0);tag=job['tag']
            if (G/'STOP_NEW_EYE_WORK1168').exists():
                rows.append(dict(tag=tag,kind=job['kind'],horizon=job['horizon'],status='UNRUN_READABLE_STOP'));save();continue
            if job['ciphertext'] is None:rows.append(dict(tag=tag,kind=job['kind'],horizon=job['horizon'],status='UNRUN_NULL_BUILD',reason=job['parent']['status']));save();continue
            if time.monotonic()+job['cap']+2>=end:
                rows.append(dict(tag=tag,kind=job['kind'],horizon=job['horizon'],status='UNRUN_STAGE4_TIME_LIMIT',reason='Explicit45minute or190minute absolute stage cap.'));save();continue
            write(G/f'inputs/{tag}_request.json',job);stream=(G/f'tmp/eye_controller_{tag}.log').open('w');p=subprocess.Popen([sys.executable,__file__,'single',tag,str(job['cap'])],stdout=stream,stderr=subprocess.STDOUT);active[p.pid]=(p,stream,job)
        if active:
            pid,status=os.wait();p,stream,job=active.pop(pid);p.returncode=os.waitstatus_to_exitcode(status);stream.close();assert p.returncode==0,('EYE_CALL_WRAPPER_ERROR',job['tag'],(G/f'tmp/eye_controller_{job["tag"]}.log').read_text()[-1500:])
            row=read(R/f'EYE_CALL_{job["tag"]}.json');rows.append(row);save();print('EYE_STAGE_CALL',job['tag'],row['status'],row['seconds'],row['witnesses'],flush=True)
            if row['kind']=='Eye' and row['witnesses']:print((G/f'tmp/eye_controller_{job["tag"]}.log').read_text(),flush=True)
    save();clock('stage4_checkpoint',counts=read(R/'EYE_VERDICT1168.json')['counts'],stage_seconds=time.monotonic()-begin)
if __name__=='__main__':
    if sys.argv[1]=='single':single(sys.argv[2],int(sys.argv[3]))
    else:globals()[sys.argv[1]]()
