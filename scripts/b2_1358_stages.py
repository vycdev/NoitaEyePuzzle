"""Frozen BANK2 practice-deck stages; search never receives planted answers."""
from b2_1358_common import *
def build_bank(tag,depth,degenerate=0,label=None):
    label=label or f'{tag}_d{depth}'+('_deg' if degenerate else '')
    out=G/f'banks/{label}.bank';rec=G/f'banks/{label}.json'
    run([G/'banks_tool','build',G/f'inputs/{tag}.in',G/f'lm_{read(G/f"inputs/{tag}.json")["language"]}.bin',G/f'inputs/{tag}.pool',out,depth,degenerate,rec,'-'],'bank_'+label,timeout=180)
    v=read(rec);v.update(bank=pin(out))
    v['random_exact_expected_rows']=sum(k/N for k,N in zip(v['counts'][1:],v['legal_counts'][1:]))
    return v
def answer_input(tag):
    ip,ap,_=paths(tag);p=read(ip);a=read(ap)
    nums=[29,27,9,*p['readers'],*a['key']['q'],*sum(a['key']['T'],[])]
    for pt,ct in zip(a['plaintext'],p['ciphertext']):nums += [len(pt),*pt,*ct]
    path=G/f'outputs/{tag}_answer_diagnostic.in';path.write_text(' '.join(map(str,nums))+'\n');return path
def coverage(tag,bank,label):
    op=G/f'outputs/{label}_coverage.json'
    run([G/'banks_tool','grade',answer_input(tag),bank,op],'coverage_'+label,timeout=240)
    v=read(op);v['random_expected_equivalent_coverage']=sum(x['random_equivalent_probability'] for x in v['rows'])
    return v
def payload(o):
    return {k:o[k] for k in ('key','plaintext','objective','lm','reader_hits','crib_hits')}
def stage0():
    priority();start=clock('stage0_before',True);(G/'.gitignore').write_text('*\n')
    assert not (R/'START.json').exists(),'NO_CLOCK_RESTART'
    dump('START',dict(start_utc=START.isoformat(),hard_awake_seconds=14400,workers=2,threads=1,synthetic_only=True,owned=['scripts/b2_1358_*','generated/b2_1358/','results/bank2_1358_20261117/','notes/BANK2_20261117.md','notes/pending/step1358_IDEAS_ROWS.md'],scope='Named 1348/1351 development packets, keys and pools; 1348/1351/1355 receipts and pinned dependencies. No sealed1351 cases until a Stage3 GO, no Eye input or forbidden task paths. Initial filename-only discovery listed scripts broadly; no forbidden content opened.'))
    protocol=read(ROOT/'results/rowpool_1348_20261117/STAGE2_PROTOCOL.json')
    freeze=read(ROOT/'results/rowpool_1348_20261117/FREEZE.json')
    checked=[]
    for v in protocol['source_pins']+read(ROOT/'results/rowpool_1348_20261117/STAGE0.json')['checked_pins']:
        assert pin(ROOT/v['path'])==v,('PIN_FAIL',v['path']);checked.append(v)
    binaries=[]
    for field,name in (('binary','search'),('recombination_binary','recombine')):
        for base in ('generated/rp1348','generated/rw1351'):
            v=pin(ROOT/base/name);assert v['sha256']==freeze[field]['sha256'];binaries.append(v)
        dest=G/('recombine_original' if name=='recombine' else name)
        shutil.copy2(ROOT/f'generated/rp1348/{name}',dest);dest.chmod(0o755)
    for lang in ('en','fi'):
        for ext in ('bin','npz'):
            src=ROOT/f'generated/rp1348/lm_{lang}.{ext}'
            old=next(x for x in read(ROOT/'results/rowpool_1348_20261117/STAGE0.json')['lm'] if x['path']==str(src.relative_to(ROOT)))
            assert pin(src)==old;shutil.copyfile(src,G/src.name)
    for src,dest in [('b2_1358_recombine.cpp','recombine'),('b2_1358_banks.cpp','banks_tool'),('rp1348_names.cpp','names')]:
        run(['clang++','-O3','-std=c++17',ROOT/'scripts'/src,'-o',G/dest],'build_'+dest)
    rt=[];pools={};one={}
    for tag in TAGS+['FI1']:
        pools[tag]=pool_input(tag);one[tag]=build_bank(tag,1)
        if tag in TAGS:
            ip,ap,_=paths(tag);p=read(ip);a=read(ap)
            assert legal(a['key'],29) and encrypt(a['plaintext'],a['key'],29)==p['ciphertext'] and decrypt(p['ciphertext'],a['key'],29)==a['plaintext'] and physical(a['plaintext'],a['key'],29)==p['ciphertext']
            rt.append(dict(tag=tag,messages=9,characters=1027,status='PASS',input=pin(ip),answer=pin(ap)))
    # The saved successful FI1 key is replayed through the unchanged naming code.
    old=read(ROOT/'generated/rp1348/outputs/recombine_fi1_r38_top0.json')
    rows=G/'outputs/FI1_replay.rows';rows.write_text(' '.join(map(str,sum(old['key']['T'],[])))+'\n')
    dest=G/'outputs/FI1_names.native'
    run([G/'names',G/'inputs/FI1.in',G/'lm_fi.bin',rows,dest],'FI1_names_replay')
    named=parse(dest)
    assert payload(named)==payload(old),'SAVED_CERTIFICATE_REPLAY_FAILED'
    assert certificate(read(G/'inputs/FI1.json'),named['key'],named['plaintext'])
    # Full 180s original and file-bank controls, at most two one-thread workers.
    live=[]
    try:
        for kind,exe,extra in [('original','recombine_original',[]),('file','recombine',[G/'banks/FI1_d1.bank'])]:
            stem=G/f'outputs/FI1_{kind}';cmd=[G/exe,G/'inputs/FI1.in',G/'lm_fi.bin',G/'inputs/FI1.pool',stem,180,134801300,str(stem)+'.receipt.json',*extra]
            clock('stage0_replay_launch',True,arm=kind);fd=Path(str(stem)+'.log').open('w');started=time.monotonic()
            child=subprocess.Popen(list(map(str,cmd)),stdout=fd,stderr=fd)
            event('CHILDREN',dict(event='launch',label='stage0_'+kind,pid=child.pid,argv=list(map(str,cmd))))
            live.append((kind,child,fd,started))
        for kind,child,fd,started in live:
            try:rc=child.wait(timeout=max(1,200-(time.monotonic()-started)))
            finally:
                if child.poll() is None:child.kill();child.wait()
                fd.close();event('CHILDREN',dict(event='reap',label='stage0_'+kind,pid=child.pid,returncode=child.returncode,seconds=time.monotonic()-started))
            assert rc==0
    finally:
        for _,child,fd,_ in live:
            if child.poll() is None:child.kill();child.wait()
            fd.close()
    stage0_finish(dict(checked=checked,binaries=binaries,rt=rt,pools=pools,one=one,start=start))
def stage0_finish(context=None):
    # Resume bookkeeping only after a serialization-check bug; never recall search.
    if context is None:
        assert (R/'START.json').exists()
        protocol=read(ROOT/'results/rowpool_1348_20261117/STAGE2_PROTOCOL.json')
        checked=protocol['source_pins']+read(ROOT/'results/rowpool_1348_20261117/STAGE0.json')['checked_pins']
        for v in checked:assert pin(ROOT/v['path'])==v
        binaries=[pin(ROOT/base/name) for base in ('generated/rp1348','generated/rw1351') for name in ('search','recombine')]
        rt=[];pools={};one={}
        for tag in TAGS+['FI1']:
            ip,ap,ps=paths(tag)
            pools[tag]=dict(input=pin(ip),pool=pin(G/f'inputs/{tag}.pool'),sources=[pin(x) for x in ps])
            one[tag]=read(G/f'banks/{tag}_d1.json');one[tag]['bank']=pin(G/f'banks/{tag}_d1.bank')
            one[tag]['random_exact_expected_rows']=sum(k/N for k,N in zip(one[tag]['counts'][1:],one[tag]['legal_counts'][1:]))
            if tag in TAGS:
                p=read(ip);a=read(ap)
                assert legal(a['key'],29) and encrypt(a['plaintext'],a['key'],29)==p['ciphertext'] and decrypt(p['ciphertext'],a['key'],29)==a['plaintext'] and physical(a['plaintext'],a['key'],29)==p['ciphertext']
                rt.append(dict(tag=tag,messages=9,characters=1027,status='PASS',input=pin(ip),answer=pin(ap)))
        old=read(ROOT/'generated/rp1348/outputs/recombine_fi1_r38_top0.json')
        assert payload(parse(G/'outputs/FI1_names.native'))==payload(old)
        start=0
        dump('STAGE0_CHECK_REPAIR',dict(utc=utc(),cause='json.dumps without sort_keys compared insertion order of nested key dicts; semantic payload equality and both physical certificates already passed. Canonical sort_keys=True repairs only byte-comparison bookkeeping.',solver_recalls=0,settings_changed=False))
    else:
        checked=context['checked'];binaries=context['binaries'];rt=context['rt'];pools=context['pools'];one=context['one'];start=context['start']
    comparisons=[]
    expected_counts=read(ROOT/'generated/rp1348/outputs/recombine_fi1_r38.receipt.json')['candidate_counts']
    assert one['FI1']['counts']==expected_counts
    for kind in ('original','file'):
        receipt=read(G/f'outputs/FI1_{kind}.receipt.json');assert receipt['candidate_counts']==expected_counts and receipt['certificate_seen']
        found=[]
        for i in range(2):
            o=parse(G/f'outputs/FI1_{kind}_top{i}.native')
            assert certificate(read(G/'inputs/FI1.json'),o['key'],o['plaintext'])
            # Unused legal move entries can give distinct certified keys. Both
            # historical FI1 keys must appear in the repeated top-two set.
            found.append(payload(o))
        historic=[payload(read(ROOT/f'generated/rp1348/outputs/recombine_fi1_r38_top{i}.json')) for i in range(2)]
        assert sorted(json.dumps(x,sort_keys=True) for x in found)==sorted(json.dumps(x,sort_keys=True) for x in historic),('ONE_STEP_REPLAY_FAIL',kind)
        byte_payload=json.dumps(sorted(json.dumps(x,sort_keys=True) for x in found),sort_keys=True).encode()
        comparisons.append(dict(arm=kind,receipt=receipt,certificate_payload_sha256=hashlib.sha256(byte_payload).hexdigest(),stable_payload_byte_identical=True))
    assert comparisons[0]['certificate_payload_sha256']==comparisons[1]['certificate_payload_sha256']
    dump('STAGE0',dict(status='PASS',checked_source_pins=checked,frozen_binary_pins=binaries,local_binaries=[pin(G/n) for n in ('search','recombine_original','recombine','names','banks_tool')],roundtrips=rt,pools=pools,one_step_banks=one,FI1_replay=comparisons,byte_comparison_scope='Canonical key/plaintext/objective/lm/hits bytes and full candidate-count vector; clock-dependent seconds/calls/restarts are reported, not asserted identical. The original receipt includes measured runtime, so whole JSON bytes cannot be identical in a new timed run.',checkpoint_utc=utc()))
    assert clock('stage0_after')-start<1500
    checkpoint('Stage 0 pins, four roundtrips and exact one-step certificate replay')
def stage1():
    priority();start=clock('stage1_before',True)
    assert read(R/'STAGE0.json')['status']=='PASS'
    assert not (R/'BANK_FREEZE.json').exists(),'NO_BANK_REFREEZE'
    dump('BANK_FREEZE',dict(frozen_utc=utc(),before_current_bank_grading=True,
        base_rule='For each letter union the six pooled rows, all legal position-transposition conjugates, and all legal conjugates of that union. Intermediate rows must be legal L1249. Deduplicate and sort lexicographically. Row0 fixed identity.',
        degenerate_rule='Only in the two-step arm: if the base two-step bank has fewer than20 rows, union its rows with the first1000 lexicographic legal L1249 rows at permutation distance defect0 or2 from any original pooled row. This is one even generator (3-cycle or disjoint pair of swaps), not another conjugation. Row0 excluded. Trigger, ordering and cap depend only on inputs.',
        one_step_control='Original1348 pooled rows plus legal one-transposition conjugates, no degenerate repair.',
        search='Unchanged1348 naming, scores, 15-second restart limit, letter order, initial pooled tables and independent per-letter starts, top2 selection; only precomputed candidate bank differs.',
        scaling='Measure a complete EN_a pass on both banks without answer data. If two-step pass exceeds60s, ascent=min(540,ceil(180*two_step_pass_seconds/60)); otherwise180. Same ascent cap for both arms. Two unchanged300s inclusive1298 polishes per arm.',
        null='New EN_a shuffled suffix seed135800901, prefixes and lengths preserved; generate six unchanged1298 restarts1200/1200/1200/600/600/600 with seeds135810000..5, then identical two-step bank and recombination. Do not use1351 null.',
        seeds=dict(dev_recombine={t:135800000+i*100 for i,t in enumerate(TAGS)},null_recombine=135800900,null_suffix=135800901,null_pool=[135810000+i for i in range(6)]),
        selection='Physical ciphertext certificate priority, then unchanged1298 objective, then output path. Correct-character diagnostics never feed search.',
        certificate='Legal key, exact all-nine forward encryption and inverse decoding, all385 supplied positions agree. Dev GO uses exact physical certificate or150-character advantage; fresh owner rule additionally requires>=1007 correct and equivalence witnesses.',
        null_readability='Frozen English A27v3 from1283, independent scalar replay. Pilot GO requires null uncertified OR frozen readability rejection.',
        pilot_go='EN_a two-step physically certifies OR its selected projection has at least150 more correct characters than matched one-step; AND null uncertified OR readability rejected.',
        main_go='Two-step physically certifies at least2/4 dev plants and one-step certifies fewer.',
        workers=2,threads=1,source_pins=[pin(p) for p in (ROOT/'scripts').glob('b2_1358_*') if p.is_file()]))
    banks={}
    for tag in TAGS:
        base=build_bank(tag,2);extended=build_bank(tag,2,1)
        banks[tag]=dict(one=read(R/'STAGE0.json')['one_step_banks'][tag],base=base,two=extended)
    run(['clang++','-O3','-std=c++17',ROOT/'scripts/b2_1358_pass.cpp','-o',G/'pass_tool'],'build_pass')
    scaling={}
    for arm,bank in [('one',G/'banks/EN_a_d1.bank'),('two',G/'banks/EN_a_d2_deg.bank')]:
        op=G/f'outputs/scaling_{arm}.json'
        run([G/'pass_tool',G/'inputs/EN_a.in',G/'lm_en.bin',G/'inputs/EN_a.pool',bank,op],'scaling_'+arm,timeout=600)
        scaling[arm]=read(op)
    seconds=scaling['two']['seconds']
    ascent=min(540,math.ceil(180*seconds/60)) if seconds>60 else 180
    dump('RUN_FREEZE',dict(frozen_utc=utc(),bank_freeze=pin(R/'BANK_FREEZE.json'),banks={t:{a:banks[t][a]['bank'] for a in ('one','two')} for t in TAGS},ascent_seconds=ascent,polish_seconds=[300,300],additional_worker_seconds_per_arm=ascent+600,common_pool_worker_seconds=5400,scaling=scaling,full_pipeline_worker_seconds=5400+ascent+600,search_binary=pin(G/'search'),recombine_binary=pin(G/'recombine'),banks_binary=pin(G/'banks_tool'),source_pins=[pin(p) for p in (ROOT/'scripts').glob('b2_1358_*') if p.is_file()]))
    expected={'EN_a':26,'FI_a':25,'EN1':25,'FI0':26}
    for tag in TAGS:
        banks[tag]['base_coverage']=coverage(tag,G/f'banks/{tag}_d2.bank',tag+'_base')
        assert banks[tag]['base_coverage']['coverage']==expected[tag],('1355_BASE_COVERAGE_MISMATCH',tag)
        banks[tag]['two_coverage']=coverage(tag,G/f'banks/{tag}_d2_deg.bank',tag+'_two')
        banks[tag]['one_coverage']=coverage(tag,G/f'banks/{tag}_d1.bank',tag+'_one')
    dump('STAGE1',dict(status='PASS',banks=banks,scaling=scaling,ascent_seconds=ascent,diagnostic_only=True,answer_feedback=False))
    elapsed=clock('stage1_after')-start
    # Earlier unused ceiling carries forward; no reservation of unused time.
    assert clock('stage1_ceiling')<3000
    checkpoint('Stage 1 frozen two-step banks, chance controls and scaling')
if __name__=='__main__':globals()[sys.argv[1]]()
