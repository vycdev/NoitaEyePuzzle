"""Frozen blind row-pool recombination and equal-budget practice controls."""
from rp1348_run import *
import re, urllib.request
ABC='abcdefghijklmnopqrstuvwxyz '
def own_checkpoint(label):
    clock('checkpoint_'+label)
    paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('rp1348_*')]
    paths += ['results/rowpool_1348_20261117']
    for p in ('notes/ROWPOOL_20261117.md','notes/pending/step1348_IDEAS_ROWS.md'):
        if (ROOT/p).exists():paths.append(p)
    subprocess.run(['git','add','--',*paths],check=True)
    subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    if subprocess.run(['git','diff','--cached','--quiet']).returncode:
        subprocess.run(['git','-c','pack.threads=1','commit','-m','ROWPOOL1348: '+label],check=True)
    for _ in range(12):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=60)
    raise RuntimeError('PUSH_FAILED')
def select(packet,paths):
    choices=[]
    for path in paths:
        o=read(path)
        assert legal(o['key'],29)
        c=certificate(packet,o['key'],o['plaintext'])
        choices.append((c,o['objective'],str(path),o))
    return max(choices,key=lambda v:(v[0],v[1],v[2]))
def setup():
    priority();clock('stage2_setup_before',True)
    assert read(R/'STAGE1.json')['status']=='GO'
    for v in read(R/'STAGE0.json')['checked_pins']:assert pin(ROOT/v['path'])==v
    assert pin(G/'search')==read(R/'STAGE0.json')['binary']
    timed(['clang++','-O3','-std=c++17',ROOT/'scripts/rp1348_names.cpp','-o',G/'names_v2'],'names_refactor')
    timed(['clang++','-O3','-std=c++17',ROOT/'scripts/rp1348_recombine.cpp','-o',G/'recombine'],'build_recombine')
    # The helper refactor only exposes its existing naming function to search.
    checks=[]
    for tag in TAGS:
        p=read(G/'inputs'/(tag+'.json'));a=read(G/'answers'/(tag+'.json'))
        o=names_from_rows(p,a['key']['T'],'refactor_true_'+tag,binary='names_v2');g=grade(p,a,o)
        old=read(G/'outputs'/('true_rows_'+tag+'.json'))
        for field in ('key','plaintext','objective','lm','reader_hits','crib_hits'):
            assert o[field]==old[field],('NAMING_REFACTOR',tag,field)
        checks.append(dict(plant=tag,**g))
    pools={}
    for tag in TAGS+['null']:
        paths=([G/'saved'/f'{tag}_s{i}.json' for i in range(3)]+[G/'outputs'/f'{tag}_extra{i}.json' for i in range(3)]) if tag!='null' else [G/'outputs'/f'null_extra{i}.json' for i in range(2)]
        keys=[read(p)['key'] for p in paths]
        path=G/'inputs'/(tag+'.pool')
        path.write_text(' '.join(map(str,[len(keys)]+[v for k in keys for row in k['T'] for v in row]))+'\n')
        pools[tag]=dict(rows=pin(path),sources=[pin(p) for p in paths])
    rules=dict(
        candidate_rows='Each pooled row plus all conjugations by one transposition of positions, retaining legal L1249 rows; deduplicate lexicographically. Identity row0 fixed.',
        naming='Stage0 exact prefix assignment, then best unchanged1298 objective among it and four inherited fitnames/project proposals when incomplete/conflicting.',
        search='180s inclusive, 15s per restart; start each pooled move table once, then draw each letter independently from its original pooled rows. Coordinate ascent in descending supplied-prefix frequency, letter-index ties; scan lexicographic candidates. Keep two distinct keys, certificate priority then unchanged score.',
        polish='Two300s inclusive calls of byte-identical1298, warm-started from the retained keys; no soft preparation for warm starts.',
        control='One780s inclusive cold call per plant, unchanged1298 prefix preparation included. Common pooled outputs available equally to both arms; report new-only and common-baseline-inclusive certificates.',
        selection='Independently certified key first; otherwise unchanged1298 score. No answer data in candidate creation, naming, search or selection.',
        certificate='Legal L1249 key, all nine independently re-encrypt and decode exactly, supplied prefixes agree; >=1007/1027 correct; any residual certified equivalent by both planted and recovered legal keys producing identical full ciphertext.',
        null='Two shuffled-suffix pool restarts; same180+2*300 recombination. English frozenA27v3 full nine-message readability check on best output, with independent scalar replay.',
        go='Requested primary rule: new recombination calls certify at least2/4 plants, new equal-compute cold calls certify fewer, shuffled null uncertified and unreadable. Also report common-baseline-inclusive comparison to expose reproduction of the oldFI1 certificate.',
        nominal_additional_seconds_per_plant=780,workers=2,numerical_threads=1)
    specs=[]
    for i,tag in enumerate(TAGS+['null']):
        specs.append(dict(kind='recombine',plant=tag,tag='recombine_'+tag,seed=134801000+i*100,cap=810))
    for i,tag in enumerate(TAGS):
        specs.append(dict(kind='control',plant=tag,tag='control_'+tag,seed=134802000+i*100,cap=780))
    dump('STAGE2_PROTOCOL',dict(frozen_utc=utc(),binary=pin(G/'search'),naming_binary=pin(G/'names_v2'),recombination_binary=pin(G/'recombine'),source_pins=[pin(p) for p in (ROOT/'scripts').glob('rp1348_*')],pools=pools,rules=rules,jobs=specs,naming_refactor_checks=checks))
    clock('stage2_setup_after');own_checkpoint('Stage 2 blind recombination freeze')
def solver_functions():
    from scipy.optimize import linear_sum_assignment
    ns=globals();ns.update(linear_sum_assignment=linear_sum_assignment)
    defs(ROOT/'scripts/rx1254_soft.py',{'sinkhorn','evidence','initialise'},ns)
    defs(ROOT/'scripts/nh1266_soft.py',{'hard','anchors','model_banks','bootstrap','joint_step','joint_relax'},ns)
    defs(ROOT/'scripts/tt1298_child.py',{'prepare','solve'},ns)
    return ns['solve']
def recombine_child():
    priority()
    plant=sys.argv[2];seed=int(sys.argv[3]);p=read(G/'inputs'/(plant+'.json'))
    stem=G/'outputs'/('recombine_'+plant)
    ip=Path(str(stem)+'.in');native_input(p,ip)
    started=time.monotonic()
    timed([G/'recombine',ip,G/f'lm_{p["language"]}.bin',G/'inputs'/(plant+'.pool'),stem,180,seed,str(stem)+'.receipt.json'],'recombine_'+plant,timeout=190)
    rec=read(str(stem)+'.receipt.json');assert rec['top_count']==2
    solve=solver_functions();candidates=[]
    for i in range(2):
        native=Path(str(stem)+f'_top{i}.native');o=parse(native);o['certificate']=certificate(p,o['key'],o['plaintext'])
        dest=Path(str(stem)+f'_top{i}.json');write(dest,o);candidates.append(dest)
        os.environ['TT1298_STARTED_MONO']=str(time.monotonic())
        op=Path(str(stem)+f'_polish{i}.json')
        solve(G/'inputs'/(plant+'.json'),op,300,seed+i+1,dest);candidates.append(op)
    best=select(p,candidates)
    out=dict(best[3]);out.update(selected_from=best[2],pipeline_seconds=time.monotonic()-started)
    write(str(stem)+'.json',out)
def stage2():
    priority();clock('stage2_before',True)
    protocol=read(R/'STAGE2_PROTOCOL.json')
    assert pin(G/'search')==protocol['binary'] and pin(G/'recombine')==protocol['recombination_binary']
    for v in protocol['source_pins']:assert pin(ROOT/v['path'])==v
    for pool in protocol['pools'].values():
        for v in [pool['rows']]+pool['sources']:assert pin(ROOT/v['path'])==v
    queue=protocol['jobs'][:];live=[]
    try:
        while queue or live:
            while queue and len(live)<2:
                s=queue.pop(0);clock('stage2_job_before',True,tag=s['tag'])
                if s['kind']=='recombine':
                    cmd=[PY,'-B',ROOT/'scripts/rp1348_pipeline.py','recombine_child',s['plant'],str(s['seed'])]
                else:
                    cmd=[PY,'-B',ROOT/'scripts/rp1348_run.py','child',G/'inputs'/(s['plant']+'.json'),G/'outputs'/(s['tag']+'.json'),str(s['cap']),str(s['seed'])]
                log=(G/'outputs'/(s['tag']+'.log')).open('w');env=os.environ.copy();env['TT1298_STARTED_MONO']=str(time.monotonic())
                p=subprocess.Popen(list(map(str,cmd)),stdout=log,stderr=log,env=env,start_new_session=True)
                event('CHILDREN',dict(event='launch',label=s['tag'],pid=p.pid,argv=list(map(str,cmd))))
                live.append(dict(p=p,s=s,start=time.monotonic(),log=log))
            for x in live[:]:
                p=x['p'];s=x['s']
                if time.monotonic()-x['start']>s['cap']+20 and p.poll() is None:os.killpg(p.pid,signal.SIGTERM)
                if p.poll() is None:continue
                p.wait();x['log'].close();live.remove(x)
                event('CHILDREN',dict(event='reap',label=s['tag'],pid=p.pid,returncode=p.returncode,seconds=time.monotonic()-x['start']))
                assert p.returncode==0,(s,p.returncode)
                op=G/'outputs'/(s['tag']+'.json')
                event('SEALS2',dict(tag=s['tag'],output=pin(op)))
                print(json.dumps(dict(tag=s['tag'],output=pin(op))),flush=True)
            if live:time.sleep(2)
    finally:
        for x in live:
            if x['p'].poll() is None:os.killpg(x['p'].pid,signal.SIGTERM)
        for x in live:
            try:x['p'].wait(timeout=10)
            except subprocess.TimeoutExpired:os.killpg(x['p'].pid,signal.SIGKILL);x['p'].wait()
            x['log'].close()
    clock('stage2_outputs_sealed')
    own_checkpoint('Stage 2 all outputs sealed before grades')
def readability_setup():
    global _MODEL
    old=read(ROOT/'results/tcladder_1283_20261110/READABILITY.json')
    (G/'books').mkdir(exist_ok=True)
    copied=[]
    for v in old['training']:
        name=Path(v['path']).name
        candidates=[base/rel for base in (ROOT,Path('/Users/vycdev/code/NoitaEyePuzzle'),OTHER)
                    for rel in (v['path'],'generated/tt1298/books/'+name)]
        source=next((p for p in candidates if p.exists() and hashlib.sha256(p.read_bytes()).hexdigest()==v['sha256']),None)
        dest=G/'books'/name
        if source is not None:shutil.copyfile(source,dest)
        else:
            bid=int(re.fullmatch(r'TRAIN(\d+)\.txt',name).group(1))
            url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
            raw=urllib.request.urlopen(url,timeout=40).read().decode('utf-8-sig')
            lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw);hi=re.search(r'\*\*\* END OF .*?\*\*\*',raw)
            assert lo and hi
            dest.write_text(' '.join(re.sub('[^a-z]+',' ',raw[lo.end():hi.start()].lower()).split()))
            event('PUBLIC_SOURCE_FETCH',dict(url=url,destination=str(dest.relative_to(ROOT))))
        assert pin(dest)['sha256']==v['sha256'],'FROZEN_READABILITY_SOURCE_CHANGED'
        copied.append(pin(dest))
    assert pin(ROOT/old['rule_source']['path'])==old['rule_source']
    ns=globals();ns['_MODEL']=None
    defs(ROOT/'scripts/fs1076_readability.py',{'model'},ns)
    defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},ns)
    ns['model']();assert pin(G/'lm27.npy')['sha256']==old['table']['sha256']
    dump('READABILITY',dict(rule=old['rule_source'],table=pin(G/'lm27.npy'),training=copied,status='FROZEN_EN_A27V3'))
def verdict():
    priority();clock('stage2_grade_before')
    rows=[];new_recomb=0;new_control=0;combined_recomb=0;combined_control=0
    for tag in TAGS:
        p=read(G/'inputs'/(tag+'.json'));a=read(G/'answers'/(tag+'.json'))
        common=[G/'saved'/f'{tag}_s{i}.json' for i in range(3)]+[G/'outputs'/f'{tag}_extra{i}.json' for i in range(3)]
        ro=G/'outputs'/f'recombine_{tag}.json';co=G/'outputs'/f'control_{tag}.json'
        baseline=grade(p,a,select(p,common)[3])
        rr=grade(p,a,read(ro));cc=grade(p,a,read(co))
        cr=grade(p,a,select(p,common+[ro])[3]);ct=grade(p,a,select(p,common+[co])[3])
        for v in (baseline,rr,cc,cr,ct):
            v['pass_rule']=v['certified'] and v['correct']>=1007
            if v['certified']:
                assert v['correct']>=1007 or not v['pass_rule']
        new_recomb+=rr['pass_rule'];new_control+=cc['pass_rule']
        combined_recomb+=cr['pass_rule'];combined_control+=ct['pass_rule']
        chosen=select(p,common+[ro]);key=chosen[3]['key'];text=chosen[3]['plaintext']
        residual=[(b,i) for b,(r,s) in enumerate(zip(a['plaintext'],text)) for i,(x,y) in enumerate(zip(r,s)) if x!=y]
        equiv=bool(cr['pass_rule'] and encrypt(a['plaintext'],a['key'],29)==encrypt(text,key,29)==p['ciphertext'] and physical(text,key,29)==p['ciphertext'])
        if cr['pass_rule']:assert equiv
        rows.append(dict(plant=tag,common_baseline=baseline,recombination_only=rr,control_only=cc,recombination_with_common=cr,control_with_common=ct,residual_characters=len(residual),equivalence_certified=equiv,selected=chosen[2]))
    readability_setup()
    p=read(G/'inputs/null.json');null_path=G/'outputs/recombine_null.json'
    null=read(null_path);c=certificate(p,null['key'],null['plaintext'])
    f=features(null['plaintext']);check=independent_features(null['plaintext'])
    assert all(abs(f[k]-check[k])<1e-7 for k in f)
    go=new_recomb>=2 and new_control<new_recomb and not c and not f['accepted_v3']
    dump('STAGE2',dict(status='GO' if go else 'STOP',rows=rows,new_recombination_certificates=new_recomb,new_control_certificates=new_control,
        recombination_with_common=combined_recomb,control_with_common=combined_control,null=dict(certified=c,readable=f['accepted_v3'],features=f,independent=check,output=pin(null_path)),
        additional_nominal_seconds_per_plant=780,interpretation='Primary GO uses new-call certificate counts as requested. Prior common pools are additionally included equally in both arms as a baseline sensitivity comparison. Certification physically verifies all nine messages; differences from the planted text are certified equivalent iff both legal keys yield identical full ciphertext. No model-exclusion or Eye credit.'))
    if go:
        # Preserve heterogeneous historical restart lengths in any fresh gate.
        settings=read(R/'STAGE2_PROTOCOL.json')
        elapsed=clock('stage3_remaining_time')
        per_case=3*1200+3*600+780
        required=math.ceil(5*per_case/2)
        dump('FREEZE',dict(frozen_utc=utc(),binary=pin(G/'search'),recombination_binary=pin(G/'recombine'),settings=settings['rules'],
            family='L1249 A27 p29 readers supplied, names/moves unknown; 385known/1027 using1338 prefixes.',
            pool_size=6,pool_caps=[1200]*3+[600]*3,extra_recombination_seconds=780,per_case_budget_seconds=per_case,
            fresh_seed_namespace=dict(text=[134810000+i*1000 for i in range(4)],key=[134820000+i*1000 for i in range(4)],
                pool=[[134830000+i*1000+j for j in range(6)] for i in range(5)],
                recombine=[134840000+i*1000 for i in range(5)],null_shuffle=134850000),
            framing=dict(lengths=[98,102,117,101,136,123,118,119,113],known_prefixes=[37,38,44,38,51,46,44,45,42],readers=readers(29)),
            fresh_cases='2EN+2FI, unused public works after ID/title/provider-alias/body-hash exclusion against1283,1298,1309,1316,1322,1326,1338,1339,1343-45 and latest1346 source reservations; own1348 namespace; sealed answers. Matched shuffled-suffix null runs identical six-restart pipeline.',
            pass_rule='At least3/4 certify at>=1007/1027; all residual differences proven equivalent; null uncertified and frozen-readability rejected.',
            minimum_batched_seconds_for_five_cases=required,remaining_awake_seconds=14400-elapsed,
            fresh_started=False,reason='Five matched cases cannot finish within remaining four-hour limit; retain freeze, no fresh generation or solver call.'))
        assert required>14400-elapsed
    clock('stage2_grade_after')
    own_checkpoint('Stage 2 verdict'+(' and retained fresh gate freeze' if go else ''))
if __name__=='__main__':
    try:globals()[sys.argv[1]]()
    except Exception as e:
        event('FAILURES',dict(stage=sys.argv[1],exception=type(e).__name__,message=str(e)));raise
