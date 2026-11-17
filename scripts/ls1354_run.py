"""LANGSWAP: unchanged 1298 practice-puzzle solver, transferred synthetic keys."""
from ls1354_common import *
import signal

EXPECTED = 'a90c465737f9954d8e80fa9544ddbcf3a50cc87503edd792f35f6e9814540fba'
ORIG = ['en0','en1','fi0','fi1']
PARTNER = dict(en0='fi0', en1='fi1', fi0='en0', fi1='en1')

def child():
    from scipy.optimize import linear_sum_assignment
    ns=globals();ns.update(linear_sum_assignment=linear_sum_assignment,signal=signal)
    defs(ROOT/'scripts/rx1254_soft.py',{'sinkhorn','evidence','initialise'},ns)
    defs(ROOT/'scripts/nh1266_soft.py',{'hard','anchors','model_banks','bootstrap','joint_step','joint_relax'},ns)
    defs(ROOT/'scripts/tt1298_child.py',{'prepare','solve'},ns)
    ns['solve'](sys.argv[2],sys.argv[3],float(sys.argv[4]),int(sys.argv[5]))

def stage0():
    clock('stage0_before',solver=True)
    dump('START',dict(start_utc=START.isoformat(),limit_seconds=14400,workers=1,numerical_threads=1,synthetic_only=True,clock='UTC elapsed; Mac never sleeps'))
    prev=read(ROOT/'results/rung716_1346_20261117/STAGE0.json')
    for p in prev['pins']:assert pin(ROOT/p['path'])==p,p['path']
    dependency_path=ROOT/'results/rung716_1346_20261117/DEPENDENCIES.json'
    deps=read(dependency_path)['pins']
    for p in deps:assert pin(ROOT/p['path'])==p,p['path']
    dump('PREPARATION_PINS',dict(status='PASS',source_receipt=str(dependency_path.relative_to(ROOT)),receipt_sha256=pin(dependency_path)['sha256'],pins=deps,verified_utc=utc()))
    subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/tt1298_search.cpp'),'-o',str(G/'search')],check=True,timeout=120)
    assert pin(G/'search')['sha256']==EXPECTED,'REBUILT_BINARY_MISMATCH_STOP'
    copies=[]
    for old in prev['copied']:
        src=Path(old['source'])
        if src.name.startswith('lm_') or (src.parent.name in ('inputs','answers') and src.stem in [x+'_r38' for x in ORIG]):
            raw=src.read_bytes(); expected=old['receipt']
            assert len(raw)==expected['bytes'] and hashlib.sha256(raw).hexdigest()==expected['sha256'],str(src)
            dest=G/(src.parent.name if src.parent.name in ('inputs','answers') else '')/src.name
            dest.write_bytes(raw);copies.append(dict(source=str(src),expected=expected,local=pin(dest)))
    trips=[];inputs=[];specs=[]
    for label in ORIG:
        p=read(G/f'inputs/{label}_r38.json');ans=read(G/f'answers/{label}_r38.json')
        assert p['n']==29 and p['a']==27
        # mr1338 source maps normalized EN and FI characters through this ABC.
        assert "ABC = 'abcdefghijklmnopqrstuvwxyz '" in (ROOT/'scripts/mr1338_common.py').read_text()
        assert all(0<=x<27 for row in ans['plaintext'] for x in row)
        for swapped in (False,True):
            tag=label+('_swap' if swapped else '_orig')
            donor=PARTNER[label] if swapped else label
            key=read(G/f'answers/{donor}_r38.json')['key']
            pt=ans['plaintext'];ct=encrypt(pt,key,29)
            assert legal(key,29) and physical(pt,key,29)==ct and decrypt(ct,key,29)==pt
            assert all(x!=y for row in ct for x,y in zip(row,row[1:]))
            packet=dict(p,ciphertext=ct,crib=crib(pt,7,16),tag=tag)
            answer=dict(ans,key=key,key_donor=donor,text_donor=label)
            assert certificate(packet,key,pt)
            write(G/f'inputs/{tag}.json',packet);write(G/f'answers/{tag}.json',answer)
            inputs.append(dict(tag=tag,text_donor=label,key_donor=donor,language=p['language'],input=pin(G/f'inputs/{tag}.json'),answer=pin(G/f'answers/{tag}.json')))
            trips.append(dict(tag=tag,characters=1027,messages=9,roundtrip=True,physical=True,no_doubles=True))
    # Alternate directions, then repeat the balanced quartet with the second seeds.
    for j in range(2):
        for label in ['en0','fi0','en1','fi1']:
            seed=133800100+100*label.startswith('fi')+10*int(label[-1])+j
            specs.append(dict(tag=f'{label}_swap_s{j}',input=label+'_swap',seed=seed,language=label[:2],text_donor=label,key_donor=PARTNER[label],kind='swap'))
    for label in ('en0','fi0'):
        specs.append(dict(tag=label+'_control_s0',input=label+'_orig',seed=133800100+100*label.startswith('fi'),language=label[:2],text_donor=label,key_donor=label,kind='load_control'))
    dump('PROTOCOL',dict(binary=pin(G/'search'),inputs=inputs,runs=specs,prefix_counts=fraction_counts(7,16),known=449,rounding='Hamilton largest remainder; nearest total; message-index ties',cap_seconds=1200,workers=1,numerical_threads=1,stop='First independently detected legal key, inverse decode consistent with supplied prefix, exact physical re-encryption of all nine messages',certificate_poll_seconds=5,transfer='Identical ABC: letter index for letter index; same supplied readers',verdict='Frozen in PREDICTIONS.json before receipt feature table; FI load control must certify or Stage 2 unclear'))
    dump('INPUT_SCOPE',dict(owned=['scripts/ls1354_common.py','scripts/ls1354_run.py','scripts/ls1354_receipts.py','generated/ls1354/','results/langswap_1354_20261117/','notes/LANGSWAP_20261117.md','notes/pending/step1354_IDEAS_ROWS.md'],read_allowlist=['AGENTS.md','notes/RUNG716_20261117.md','notes/IDEAS.md (targeted overlap search)','data/research-map.json (targeted overlap search)','scripts/tt1298*.py and tt1298_search.cpp (excluding resume paths)','scripts/tq1283_common.py','scripts/tq1283_child.py','scripts/tq1283_model.py','scripts/tq1283_replay.py','scripts/rx1254_soft.py','scripts/nh1266_soft.py','scripts/rg1346_common.py','scripts/rg1346_run.py','scripts/mr1338_common.py','generated/mr1338/inputs and answers (four r38 plants only)','generated/mr1338/lm_en.bin, lm_fi.bin, lm_en.npz, lm_fi.npz','committed receipts for steps 1298,1324,1326,1338,1346,1348 (no resume paths)'],Eye_access=False,other_clone_writes=False,forbidden_task_access=False,private_fixture_access=False))
    dump('STAGE0',dict(status='PASS',binary=pin(G/'search'),source=pin(ROOT/'scripts/tt1298_search.cpp'),pins=prev['pins'],copies=copies,alphabet=ABC,transfer_by_index=True,roundtrips=trips,characters=8216,awake_seconds=clock('stage0_after')))
    print('Stage 0 PASS: exact binary; 8 round trips / 8216 characters',flush=True)
    checkpoint('Stage 0 binary and original/transferred-key controls')

def predictions():
    clock('stage1_predictions_before')
    assert not (R/'PREDICTIONS.json').exists()
    dump('PREDICTIONS',dict(frozen_utc=utc(),prior_exposure='Task prompt and published 1346 EN0/6 FI6/6; no feature table built yet',hypothesis='Text-driven: low-use or unobserved letters make complete English move inference harder; key row-type counts are secondary',feature_count=8,features=[dict(name=n,direction=d) for n,d in [('distinct_letters','higher predicts success'),('letters_le5','higher predicts failure'),('letters_le10','higher predicts failure'),('absent_from_prefix','higher predicts failure'),('true_LM_cost_per_letter','higher predicts failure'),('identity_rows','higher predicts success'),('three_cycle_rows','higher predicts success'),('two_swap_rows','higher predicts failure')]],rare_counts='Includes zero-use alphabet letters in <=5 and <=10; 27 indices including space; distinct counts positive uses',LM='Negative unchanged language-specific log probability /1027, per-message resets; between-language scales are descriptive',analysis='Within-step label permutation for each of 8 features; two-sided absolute sum of within-step centered feature times certificate; exact if <=200000 joint assignments, otherwise 99999 seeded permutations with plus-one p. Runs reused by receipts are dependent; no causal conclusion.',verdict=dict(text_driven='FI texts certify >=3/4 and EN texts <=1/4',key_driven='FI-key runs certify >=3/4 and EN-key runs <=1/4',otherwise='mixed or unclear',load_control='If unswapped FI control does not certify, machine load changed the budget: Stage 2 unclear'),schedule=read(R/'PROTOCOL.json')['runs'],no_solver_change=True))
    checkpoint('commit predictions before receipt feature table')

def run_one(s):
    clock('launch_'+s['tag'],solver=True)
    assert clock('remaining_budget')+1230<14400,'TIME_LIMIT_NO_FULL_CALL'
    op=G/'outputs'/(s['tag']+'.json');assert not op.exists()
    p=read(G/'inputs'/(s['input']+'.json'))
    fd=op.with_suffix('.log').open('w');start=time.monotonic()
    env=os.environ.copy();env['TT1298_STARTED_MONO']=str(start)
    c=subprocess.Popen([PY,'-B','scripts/ls1354_run.py','child',str(G/'inputs'/(s['input']+'.json')),str(op),'1200',str(s['seed'])],stdout=fd,stderr=subprocess.STDOUT,env=env)
    event('CHILDREN',dict(event='launch',tag=s['tag'],pid=c.pid));seen={};early=None;detected=None
    try:
        while c.poll() is None:
            elapsed=time.monotonic()-start
            native=op.with_suffix('.native_output')
            for path in [native]+sorted(native.parent.glob(native.name+'.at*')):
                if not path.exists():continue
                stamp=path.stat().st_mtime_ns
                if seen.get(str(path))==stamp:continue
                try:out=parse(path)
                except (AssertionError,ValueError,StopIteration):continue
                seen[str(path)]=stamp
                if certificate(p,out['key'],out['plaintext']) and physical(out['plaintext'],out['key'],29)==p['ciphertext']:
                    early=out;detected=time.monotonic()-start;break
            if early is not None or elapsed>=1200:
                c.send_signal(signal.SIGINT);c.wait(timeout=30);break
            time.sleep(min(5,max(.01,1200-elapsed)))
        c.wait()
    finally:
        if c.poll() is None:c.send_signal(signal.SIGTERM);c.wait(timeout=30)
        fd.close()
    total=time.monotonic()-start
    event('CHILDREN',dict(event='reap',tag=s['tag'],pid=c.pid,returncode=c.returncode,seconds=total))
    if early is not None:
        early.update(certificate=True,seconds=detected,seed=s['seed']);write(op,early)
    if not op.exists():
        native=op.with_suffix('.native_output');out=parse(native)
        out.update(certificate=certificate(p,out['key'],out['plaintext']),seconds=min(total,1200),seed=s['seed']);write(op,out)
    seal=pin(op);event('SEALS',dict(tag=s['tag'],output=seal))
    ans=read(G/'answers'/(s['input']+'.json'));out=read(op)
    row=dict(**s,**grade(p,ans,out),charged_seconds=out['seconds'],controller_seconds=total,time_to_certificate=out['seconds'] if out['certificate'] else None,output=seal)
    assert row['certified']==out['certificate']
    event('RUNS',row);print(json.dumps(row),flush=True)
    return row

def swaps():
    clock('stage2_before')
    assert read(R/'STAGE0.json')['status']=='PASS' and (R/'FEATURES.json').exists()
    done={json.loads(s)['tag'] for s in (R/'RUNS.jsonl').read_text().splitlines()} if (R/'RUNS.jsonl').exists() else set()
    for s in read(R/'PROTOCOL.json')['runs']:
        if s['tag'] not in done:run_one(s)
    clock('stage2_after');checkpoint('Stage 2 paired swaps and load controls')

if __name__=='__main__':globals()[sys.argv[1]]()
