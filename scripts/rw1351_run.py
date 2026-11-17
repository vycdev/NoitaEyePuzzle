"""Two-worker execution and post-seal evaluation of the frozen row-pool gate."""
from rw1351_common import *
def readability_setup():
    old=read(ROOT/'results/tcladder_1283_20261110/READABILITY.json')
    assert pin(ROOT/old['rule_source']['path'])==old['rule_source']
    copied=[]
    for row in old['training']:
        src=ROOT/'generated/rp1348/books'/Path(row['path']).name
        assert pin(src)['sha256']==row['sha256']
        dest=G/'books'/src.name;shutil.copyfile(src,dest);copied.append(pin(dest))
    ns=dict(globals());ns['_MODEL']=None
    defs(ROOT/'scripts/fs1076_readability.py',{'model'},ns)
    defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},ns)
    ns['model']();assert pin(G/'lm27.npy')['sha256']==old['table']['sha256']
    dump('READABILITY',dict(status='FROZEN_EN_A27V3',rule=old['rule_source'],table=pin(G/'lm27.npy'),training=copied))
    return ns
def grade_null(tag='null'):
    clock('null_grade_before');seal=read(R/'SEALED_null.json')
    for row in [seal['final'],*seal['components'],seal['pool']]:assert pin(ROOT/row['path'])==row
    p=read(G/'inputs/null.json');o=read(G/'outputs/null_FINAL.json');ns=readability_setup()
    f=ns['features'](o['plaintext']);ind=ns['independent_features'](o['plaintext'])
    assert all(abs(f[k]-ind[k])<1e-7 for k in f)
    c=certificate(p,o['key'],o['plaintext'])
    if c:assert physical(o['plaintext'],o['key'],29)==p['ciphertext']
    result=dict(tag='null',graded_utc=utc(),certified=c,readable=f['accepted_v3'],features=f,independent=ind,output=seal['final'])
    dump('GRADE_null',result);clock('null_grade_after');return result
def worker():
    priority();tag=sys.argv[2];index=TAGS.index(tag) if tag!='null' else 4
    clock('worker_before',True,tag=tag)
    for field,name in (('binary','search'),('recombination_binary','recombine')):
        assert pin(G/name)['sha256']==FREEZE[field]['sha256']
    solve=solver_functions();paths=[];started=time.monotonic()
    for j,cap in enumerate(FREEZE['pool_caps']):
        seed=FREEZE['fresh_seed_namespace']['pool'][index][j]
        op=G/f'outputs/{tag}_pool{j}.json';assert not op.exists()
        clock('pool_before',True,tag=tag,restart=j,cap=cap,seed=seed)
        repair=R/f'REPAIR_{tag}.json'
        if j==0 and repair.exists():
            # Infrastructure continuation: the original prefix preparation is
            # preserved; all repair/idle time remains inside its original cap.
            receipt=read(repair);os.environ['TT1298_STARTED_MONO']=str(receipt['original_started_monotonic'])
            stem=op.with_suffix('');warm=Path(str(stem)+'.warm')
            timed([G/'search','--round',str(stem)+'.soft.txt',warm],'repaired_round_'+tag,timeout=30)
            vals=list(map(int,warm.read_text().split()));key=dict(q=vals[:29],T=[vals[29+k*29:29+(k+1)*29] for k in range(27)])
            assert legal(key,29);wp=Path(str(stem)+'.prepared_key.json');write(wp,dict(key=key))
            solve(G/f'inputs/{tag}.json',op,cap,seed,wp)
        else:
            os.environ['TT1298_STARTED_MONO']=str(time.monotonic())
            solve(G/f'inputs/{tag}.json',op,cap,seed)
        event('OUTPUT_SEALS',dict(tag=tag,component='pool',restart=j,output=pin(op)))
        event('JOBS',dict(tag=tag,component='pool',restart=j,seed=seed,cap=cap,seconds=read(op)['seconds']))
        paths.append(op)
    keys=[read(p)['key'] for p in paths]
    pool=G/f'inputs/{tag}.pool';pool.write_text(' '.join(map(str,[len(keys)]+[v for k in keys for row in k['T'] for v in row]))+'\n')
    event('OUTPUT_SEALS',dict(tag=tag,component='row_pool',output=pin(pool)))
    oldargs=sys.argv[:];sys.argv=[oldargs[0],'recombine_child',tag,str(FREEZE['fresh_seed_namespace']['recombine'][index])]
    try:recombine_child()
    finally:sys.argv=oldargs
    paths.append(G/f'outputs/recombine_{tag}.json')
    p=read(G/f'inputs/{tag}.json');best=select(p,paths)
    out=dict(best[3]);out.update(selected_from=best[2],full_pipeline_seconds=time.monotonic()-started)
    final=G/f'outputs/{tag}_FINAL.json';write(final,out)
    components=paths+[G/f'outputs/recombine_{tag}_{s}.json' for s in ('top0','top1','polish0','polish1')]
    dump('SEALED_'+tag,dict(tag=tag,sealed_utc=utc(),final=pin(final),components=[pin(p) for p in components],pool=pin(pool),full_pipeline_seconds=out['full_pipeline_seconds'],nominal_worker_seconds=6180))
    clock('worker_after',tag=tag)
def lm_score(text,lang):
    with np.load(G/f'lm_{lang}.npz') as z:tables={k:z[k] for k in z}
    return sum(float(tables[f'lp{min(i+1,4)}'][tuple(row[max(0,i-3):i+1])]) for row in text for i in range(len(row)))
def grade_one(p,a,path):
    o=read(path);assert legal(o['key'],29)
    c=certificate(p,o['key'],o['plaintext'])
    if c:assert physical(o['plaintext'],o['key'],29)==p['ciphertext']
    correct=sum(x==y for rr,ss in zip(a['plaintext'],o['plaintext']) for x,y in zip(rr,ss))
    equivalence=c and encrypt(a['plaintext'],a['key'],29)==p['ciphertext']
    assert abs(lm_score(o['plaintext'],p['language'])-o['lm'])<1e-7
    return dict(correct=correct,physical_certificate=c,certified=bool(c and correct>=1007 and equivalence),residual=1027-correct,equivalence_certified=equivalence,objective=o['objective'],output=pin(path))
def expanded_coverage(p,a,tag,expected_union):
    binary=G/'coverage_oracle'
    if not binary.exists():timed(['clang++','-O3','-std=c++17',ROOT/'scripts/rw1351_coverage.cpp','-o',binary],'build_postseal_coverage',timeout=120)
    numbers=[29,27,9,*p['readers'],*a['key']['q'],*sum(a['key']['T'],[])]
    for pt,ct in zip(a['plaintext'],p['ciphertext']):numbers += [len(pt),*pt,*ct]
    numbers += [6]
    for j in range(6):numbers+=sum(read(G/f'outputs/{tag}_pool{j}.json')['key']['T'],[])
    ip=G/f'outputs/{tag}_coverage_oracle.in';ip.write_text(' '.join(map(str,numbers))+'\n')
    op=G/f'outputs/{tag}_coverage_oracle.json'
    with op.open('w') as fd:timed([binary,ip],'postseal_coverage_'+tag,timeout=120,stdout=fd)
    v=read(op);assert v['original_equivalent_rows']==sorted(expected_union),('INDEPENDENT_POOL_COVERAGE_MISMATCH',tag)
    v.update(oracle_only=True,seconds_cap=120,source=pin(ROOT/'scripts/rw1351_coverage.cpp'),definition='Every original pooled row and legal one-position-transposition conjugate, deduplicated exactly as frozen. A row counts iff it encrypts every planted message identically when substituted into the otherwise planted key. No solver feedback.')
    return v
def grade_case(tag):
    clock('grade_before',tag=tag)
    seal=read(R/f'SEALED_{tag}.json')
    for r in [seal['final'],*seal['components'],seal['pool']]:assert pin(ROOT/r['path'])==r
    p=read(G/f'inputs/{tag}.json');a=read(G/f'answers/{tag}.json')
    pool=[];union=set();curve=[]
    for j in range(6):
        path=G/f'outputs/{tag}_pool{j}.json';o=read(path);good=correct_rows(p,a,o['key']);union.update(good);curve.append(len(union))
        pool.append(dict(restart=j,rows=good,**grade_one(p,a,path)))
    common=select(p,[G/f'outputs/{tag}_pool{j}.json' for j in range(6)])
    rec=grade_one(p,a,G/f'outputs/recombine_{tag}.json')
    components={name:grade_one(p,a,G/f'outputs/recombine_{tag}_{name}.json') for name in ('top0','top1','polish0','polish1')}
    final=grade_one(p,a,G/f'outputs/{tag}_FINAL.json')
    expanded=expanded_coverage(p,a,tag,union)
    result=dict(tag=tag,graded_utc=utc(),final=final,pool=pool,pool_only=grade_one(p,a,Path(common[2])),single_restart_certified=any(v['certified'] for v in pool),pool_union_rows=sorted(union),pool_union_coverage=len(union),pool_union_denominator=26,pool_coverage_curve=curve,recombined_with_polish=rec,components=components,
        recombination_added_certificate=any(v['certified'] for k,v in components.items() if k.startswith('top')) and not any(v['certified'] for v in pool),
        polish_added_certificate=rec['certified'] and not any(v['certified'] for k,v in components.items() if k.startswith('top')),
        expanded_bank=expanded,
        failure_component=None if final['certified'] else ('coverage_present_but_recombination_missed' if len(expanded['expanded_equivalent_rows'])==26 else 'expanded_candidate_coverage_too_low'),
        coverage_caveat='Conditional row equivalence with remaining planted key. Incomplete original-pool coverage does not prove absence from the expanded legal-neighbour bank.')
    dump('GRADE_'+tag,result);clock('grade_after',tag=tag)
    print(json.dumps(dict(tag=tag,certified=final['certified'],correct=final['correct'],coverage=len(union),pool_only=result['pool_only']['correct'])),flush=True)
    return result
def pair(tags,label):
    clock(label+'_before',True);live=[]
    if all((R/f'SEALED_{tag}.json').exists() for tag in tags):
        checkpoint(label+' retained outputs sealed; no solver recall')
        return [read(R/f'GRADE_{tag}.json') if (R/f'GRADE_{tag}.json').exists() else grade_null(tag) if tag=='null' else grade_case(tag) for tag in tags]
    try:
        for tag in tags:
            clock('launch_case',True,tag=tag)
            fd=(G/f'outputs/{tag}.log').open('a');start=time.monotonic()
            cmd=[PY,'-B',ROOT/'scripts/rw1351_run.py','worker',tag]
            p=subprocess.Popen(list(map(str,cmd)),stdout=fd,stderr=subprocess.STDOUT,start_new_session=True)
            event('CHILDREN',dict(event='launch',label=tag,pid=p.pid,argv=list(map(str,cmd))))
            live.append(dict(p=p,tag=tag,fd=fd,start=start))
        while live:
            for x in live[:]:
                if time.monotonic()-x['start']>6210 and x['p'].poll() is None:os.killpg(x['p'].pid,signal.SIGTERM)
                if x['p'].poll() is None:continue
                x['p'].wait();x['fd'].close();live.remove(x)
                event('CHILDREN',dict(event='reap',label=x['tag'],pid=x['p'].pid,returncode=x['p'].returncode,seconds=time.monotonic()-x['start']))
                assert x['p'].returncode==0,(x['tag'],x['p'].returncode)
            if live:time.sleep(3)
    finally:
        for x in live:
            if x['p'].poll() is None:os.killpg(x['p'].pid,signal.SIGTERM)
        for x in live:
            try:x['p'].wait(timeout=10)
            except subprocess.TimeoutExpired:os.killpg(x['p'].pid,signal.SIGKILL);x['p'].wait()
            event('CHILDREN',dict(event='reap',label=x['tag'],pid=x['p'].pid,returncode=x['p'].returncode,terminated=True));x['fd'].close()
    clock(label+'_sealed');checkpoint(label+' both pipeline outputs sealed before grading')
    rows=[grade_null(tag) if tag=='null' else grade_case(tag) for tag in tags]
    clock(label+'_after');checkpoint(label+' post-seal grades')
    return rows
def run():
    priority();clock('stage2_before',True)
    assert read(R/'ROUNDTRIPS.json')['status']=='PASS'
    assert read(R/'SEALED_INPUTS.json')['answers_sealed_before_any_solver']
    rows=pair(['EN_a','FI_a'],'round1')
    wins=sum(r['final']['certified'] for r in rows)
    if wins==0:
        dump('VERDICT',dict(status='FAIL',reason='FUTILITY_0_OF_2_FIRST_ROUND',completed=2,certified=0,unrun=['EN_b','FI_b','null'],best_possible=2,tracked_known='511/1027 (50%), unchanged1298/1326',owner_gate_credit=0));checkpoint('futility stop 0 of 2; frozen gate fails');return
    remaining=14400-clock('before_round2_time_check')
    if remaining<6500:
        dump('VERDICT',dict(status='INCOMPLETE_TIME_LIMIT',reason='Fewer than6500 seconds remain before round2',remaining=remaining,completed=2,certified=wins,unrun=['EN_b','FI_b','null']));return
    rows+=pair(['EN_b','FI_b'],'round2');wins=sum(r['final']['certified'] for r in rows)
    if wins<3:
        dump('VERDICT',dict(status='FAIL',completed=4,certified=wins,unrun=['null'],reason='AT_MOST_2_OF_4',tracked_known='511/1027 (50%), unchanged1298/1326',owner_gate_credit=0));checkpoint('four-case fresh gate fails');return
    remaining=14400-clock('before_null_time_check')
    # A matched null requires its own unchanged6180-second call; never truncate it.
    if remaining<6500:
        dump('VERDICT',dict(status='PENDING_NULL',completed=4,certified=wins,unrun=['null'],remaining=remaining,owner_gate_credit=0))
        dump('RESUME',dict(created_utc=utc(),sealed_inputs=read(R/'SEALED_INPUTS.json'),freeze=pin(ROOT/'results/rowpool_1348_20261117/FREEZE.json'),remaining_calls=[dict(tag='null',pool_caps=FREEZE['pool_caps'],pool_seeds=FREEZE['fresh_seed_namespace']['pool'][4],recombine_seed=FREEZE['fresh_seed_namespace']['recombine'][4],recombine_seconds=180,polish_seconds=[300,300],worker_seconds=6180)],command=f'{PY} -B scripts/rw1351_run.py worker null',remaining_worker_seconds=6180,required_after_run='Seal; physical certificate and frozenA27v3 readability with independent scalar replay; no job requested',clock_instruction='Resume in a new authorized task with a new measured clock, preserving all settings and seals.'))
        checkpoint('three-of-four condition met; sealed null resume retained');return
    null=pair(['null'],'null')[0]
    passed=not null['certified'] and not null['readable']
    dump('VERDICT',dict(status='PASS' if passed else 'FAIL_NULL',completed=4,certified=wins,null=null,tracked_known='385/1027 (3/8), L1249 p29/A27 names and moves unknown, supplied readers,6180worker-seconds/case' if passed else '511/1027 (50%), unchanged1298/1326',owner_gate_credit=0,p83_credit=0,scope='Synthetic29-card practice row only; no Eye run.'))
    checkpoint('fresh gate verdict with matched null')
if __name__=='__main__':
    try:globals()[sys.argv[1]]()
    except Exception as e:
        event('FAILURES',dict(stage=sys.argv[1],type=type(e).__name__,message=str(e)));raise
