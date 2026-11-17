"""BANK25: frozen synthetic practice-deck workers and compact audit receipts.

Run with the repository venv Python and -B. No original worker module is imported:
only its named definitions are compiled, so its historical directories stay read-only.
"""
import os, sys
sys.dont_write_bytecode = True
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[v] = '1'
import ast, collections, datetime as dt, hashlib, json, math, random, shutil, signal, subprocess, time, resource, types
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
G = ROOT/'generated/b25_1363'
R = ROOT/'results/bank25_1363_20261117'
PY = '/Users/vycdev/eyeloop/venv/bin/python'
START = dt.datetime.fromisoformat('2026-11-17T08:30:01+00:00')
TAGS = ['EN_a','FI_a','EN1','FI0']
for d in ('tmp','cache','inputs','outputs','banks','books'):
    (G/d).mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def defs(path,names,ns):
    nodes=[v for v in ast.parse(Path(path).read_text()).body if isinstance(v,(ast.FunctionDef,ast.ClassDef)) and v.name in names]
    assert {v.name for v in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
defs(ROOT/'scripts/tq1283_common.py',{'utc','read','write','dump','pin','event','readers','inverse','defect','legal','encrypt','decrypt','certificate'},globals())
defs(ROOT/'scripts/tq1283_child.py',{'native_input','parse'},globals())
defs(ROOT/'scripts/tq1283_replay.py',{'physical','projection'},globals())
defs(ROOT/'scripts/rp1348_run.py',{'priority'},globals())
defs(ROOT/'scripts/b2_1358_common.py',{'paths','select'},globals())
defs(ROOT/'scripts/b2_1358_run.py',{'solver_functions'},globals())
def clock(stage,solver=False,**kw):
    elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
    free=shutil.disk_usage(ROOT).free
    event('CLOCK',dict(stage=stage,awake_seconds=elapsed,free_bytes=free,**kw))
    assert elapsed<14400,'FOUR_HOUR_LIMIT'
    if solver: assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    return elapsed
def run(cmd,label,timeout=120,**kw):
    elapsed=clock('launch_'+label,True)
    if (R/'POOL_COMPLETE.json').exists() and not (R/'STAGE1.json').exists() and (R/'STAGE1_FREEZE.json').exists():
        remaining=read(R/'STAGE1_FREEZE.json')['ceiling_awake_seconds']-elapsed
        assert remaining>20,'STAGE1_TIME_LIMIT'
        timeout=min(timeout,remaining-20)
    started=time.monotonic()
    p=subprocess.Popen(list(map(str,cmd)),**kw)
    event('CHILDREN',dict(event='launch',label=label,pid=p.pid,argv=list(map(str,cmd)),timeout=timeout))
    try: rc=p.wait(timeout=timeout)
    finally:
        if p.poll() is None:p.kill();p.wait()
        event('CHILDREN',dict(event='reap',label=label,pid=p.pid,returncode=p.returncode,seconds=time.monotonic()-started))
    assert rc==0,(label,rc)
def checkpoint(label):
    dump('CHECKPOINT',dict(stage=label,utc=utc(),awake_seconds=clock('checkpoint_'+label)))
    # Git bookkeeping must not append to tracked receipts after staging them.
    def command(cmd,check=True):
        assert shutil.disk_usage(ROOT).free>=6*1024**3,'DISK_BELOW_6_GIB'
        return subprocess.run(cmd,check=check,timeout=60)
    owned=['results/bank25_1363_20261117','notes/BANK25_20261117.md','notes/pending/step1363_IDEAS_ROWS.md']
    for cmd in (['git','add','--',*owned],[PY,'scripts/check_artifact_budget.py'],['git','diff','--cached','--check']):
        command(cmd)
    if subprocess.run(['git','diff','--cached','--quiet']).returncode:
        command(['git','-c','pack.threads=1','commit','-m','BANK25 1363: '+label])
    for _ in range(20):
        p=command(['git','-c','pack.threads=1','push','origin','main'],False)
        if p.returncode==0:return
        command(['git','-c','pack.threads=1','pull','--rebase','origin','main'])
    raise RuntimeError('PUSH_FAILED')
def canonical(o):return json.dumps(o,sort_keys=True,separators=(',',':')).encode()
def stage0():
    priority();start=clock('stage0_before',True)
    assert not (R/'START.json').exists(),'NO_CLOCK_RESTART'
    dump('START',dict(start_utc=START.isoformat(),initial_free_bytes=shutil.disk_usage(ROOT).free,hard_awake_seconds=14400,workers=2,threads=1,scope='Only four named development plants; no Eye or sealed fresh input/answer access',owned=['generated/b25_1363','results/bank25_1363_20261117','notes/BANK25_20261117.md','notes/pending/step1363_IDEAS_ROWS.md']))
    checked=[]
    for fn,key in [('results/rowpool_1348_20261117/STAGE0.json','checked_pins'),('results/rowpool_1348_20261117/STAGE2_PROTOCOL.json','source_pins'),('results/bank2_1358_20261117/STAGE0.json','checked_source_pins'),('results/bank2_1358_20261117/RUN_FREEZE.json','source_pins')]:
        for v in read(ROOT/fn)[key]:
            assert pin(ROOT/v['path'])==v,('PIN_FAIL',v['path']);checked.append(v)
    f=read(ROOT/'results/bank2_1358_20261117/RUN_FREEZE.json');bins=[]
    for field,name in [('search_binary','search'),('recombine_binary','recombine'),('banks_binary','banks_tool')]:
        v=f[field];assert pin(ROOT/v['path'])==v;bins.append(v)
        shutil.copyfile(ROOT/v['path'],G/name);(G/name).chmod(0o755)
    old=read(ROOT/'results/rowpool_1348_20261117/FREEZE.json')
    for field,name in [('binary','search'),('recombination_binary','recombine')]:
        for base in ('generated/rp1348','generated/rw1351'):
            v=pin(ROOT/base/name);assert v['sha256']==old[field]['sha256'];bins.append(v)
    for lang in ('en','fi'):
        for ext in ('bin','npz'):
            src=ROOT/f'generated/b2_1358/lm_{lang}.{ext}'
            ref=next(v for v in read(ROOT/'results/rowpool_1348_20261117/STAGE0.json')['lm'] if Path(v['path']).name==src.name)
            assert pin(src)['sha256']==ref['sha256'];shutil.copyfile(src,G/src.name);checked.append(pin(src))
    shutil.copyfile(ROOT/'generated/b2_1358/names',G/'names');(G/'names').chmod(0o755)
    rt=[];inputs=[];seedmap={}
    for tag in TAGS:
        ip,ap,ps=paths(tag);oldp=read(ip);p=read(ip);a=read(ap)
        prefixes=[len(ct)//4 for ct in p['ciphertext']]
        for row,k in zip(p['crib'],prefixes):
            assert all(x is not None for x in row[:k])
            row[k:]=[None]*(len(row)-k)
        assert {k:v for k,v in p.items() if k!='crib'}=={k:v for k,v in oldp.items() if k!='crib'}
        assert sum(prefixes)==253
        write(G/f'inputs/{tag}.json',p);native_input(p,G/f'inputs/{tag}.in')
        assert legal(a['key'],29) and certificate(p,a['key'],a['plaintext'])
        assert physical(a['plaintext'],a['key'],29)==p['ciphertext'] and decrypt(p['ciphertext'],a['key'],29)==a['plaintext']
        rt.append(dict(tag=tag,messages=9,characters=1027,status='PASS',answer=pin(ap)))
        inputs.append(dict(tag=tag,old=pin(ip),new=pin(G/f'inputs/{tag}.json'),native=pin(G/f'inputs/{tag}.in'),prefixes=prefixes,known=253,only_changed_field='crib',ciphertext_unchanged=True))
        seedmap[tag]=[read(x)['seed'] for x in ps]
    seal=read(ROOT/'results/bank2_1358_20261117/SEALED_EN_a_two.json')
    for v in [seal['output'],*seal['components'],seal['receipt'],seal['bank']]:assert pin(ROOT/v['path'])==v
    o=read(ROOT/seal['output']['path']);p=read(paths('EN_a')[0])
    assert certificate(p,o['key'],o['plaintext']) and physical(o['plaintext'],o['key'],29)==p['ciphertext']
    # Replay the saved certificate, not a new timed stochastic search.
    native_input(p,G/'inputs/EN_a_replay38.in')
    rows=G/'outputs/replay_EN_a.rows';rows.write_text(' '.join(map(str,sum(o['key']['T'],[])))+'\n')
    run([G/'names',G/'inputs/EN_a_replay38.in',G/'lm_en.bin',rows,G/'outputs/replay_EN_a.native'],'EN_a_saved_certificate',120)
    replay=parse(G/'outputs/replay_EN_a.native');fields=('key','plaintext','objective','lm','reader_hits','crib_hits')
    assert canonical({k:replay[k] for k in fields})==canonical({k:o[k] for k in fields}),'REPLAY_MISMATCH'
    assert certificate(p,replay['key'],replay['plaintext'])
    dump('STAGE0',dict(status='PASS',source_pins=checked,binaries=bins,local_binaries=[pin(G/x) for x in ('search','recombine','banks_tool','names')],roundtrips=rt,inputs=inputs,pool_seeds=seedmap,rounding='floor(length/4) independently for each message, matching prior 25% rung',known_total=253,replay=dict(saved=seal['output'],canonical_payload_sha256=hashlib.sha256(canonical({k:replay[k] for k in fields})).hexdigest(),fields=list(fields),exact=True),stage0_seconds=clock('stage0_after')-start))
    assert clock('stage0_cap')<1200
    report('Stage 0 PASS; pilot pending')
    checkpoint('Stage 0 pins, 25 percent round trips and exact certificate replay')
def pool_child():
    priority();tag=sys.argv[2];j=int(sys.argv[3]);cap=[1200]*3+[600]*3
    seed=read(R/'STAGE0.json')['pool_seeds'][tag][j]
    op=G/f'outputs/{tag}_pool{j}.json';assert not op.exists()
    os.environ['TT1298_STARTED_MONO']=str(time.monotonic())
    solver_functions()(G/f'inputs/{tag}.json',op,cap[j],seed)
    event('POOL_SEALS',dict(tag=tag,restart=j,cap=cap[j],seed=seed,output=pin(op)))
def jobs(specs,label,ceiling):
    queue=specs[:];live=[];clock(label+'_before',True)
    try:
        while queue or live:
            while queue and len(live)<2:
                s=queue.pop(0);elapsed=clock(label+'_launch',True,tag=s['tag'])
                assert elapsed+s['cap']+30<ceiling,'STAGE_TIME_CEILING'
                fd=(G/f'outputs/{s["tag"]}.worker.log').open('w');started=time.monotonic()
                cmd=[PY,'-B',str(Path(__file__).resolve()),*s['args']]
                p=subprocess.Popen(cmd,stdout=fd,stderr=fd,start_new_session=True)
                event('WORKERS',dict(event='launch',label=label,tag=s['tag'],pid=p.pid,argv=cmd,cap=s['cap']))
                live.append(dict(p=p,s=s,fd=fd,start=started))
            for x in live[:]:
                p=x['p'];s=x['s']
                if time.monotonic()-x['start']>s['cap']+20 and p.poll() is None:os.killpg(p.pid,signal.SIGTERM)
                if p.poll() is None:continue
                p.wait();x['fd'].close();live.remove(x)
                event('WORKERS',dict(event='reap',label=label,tag=s['tag'],pid=p.pid,returncode=p.returncode,seconds=time.monotonic()-x['start']))
                assert p.returncode==0,(s,p.returncode)
            if live:time.sleep(2)
    finally:
        for x in live:
            if x['p'].poll() is None:os.killpg(x['p'].pid,signal.SIGTERM)
        for x in live:
            try:x['p'].wait(timeout=10)
            except subprocess.TimeoutExpired:os.killpg(x['p'].pid,signal.SIGKILL);x['p'].wait()
            event('WORKERS',dict(event='reap',label=label,tag=x['s']['tag'],pid=x['p'].pid,returncode=x['p'].returncode,terminated=True));x['fd'].close()
    clock(label+'_after')
def stage1_pool():
    priority();assert read(R/'STAGE0.json')['status']=='PASS'
    start=clock('stage1_before',True)
    specs=[dict(tag=f'{tag}_pool{j}',args=['pool_child',tag,str(j)],cap=c) for j,c in enumerate([1200]*3+[600]*3) for tag in ('EN_a','FI0')]
    dump('STAGE1_FREEZE',dict(frozen_utc=utc(),stage1_start_awake=start,ceiling_awake_seconds=start+6000,jobs=specs,workers=2,threads=1,pool_seconds_per_plant=5400,seeds='Reuse the same six per-plant seeds as each 3/8 counterpart, in restart order',go='Two-step frozen bank covers >=24/26 and exceeds hypergeometric same-size expected equivalent coverage by >=4 rows on at least one pilot',answer_use='Diagnostics/grading only; no answer data in search, bank generation or selection',one='1348 pooled rows plus every legal one-transposition conjugate',two='1358 two legal conjugation steps plus frozen small-bank fallback',three='Three conjugation steps; count and grade only, never recombine'))
    jobs(specs,'stage1_pools',start+5700)
    dump('POOL_COMPLETE',dict(utc=utc(),outputs=[pin(G/f'outputs/{tag}_pool{j}.json') for tag in ('EN_a','FI0') for j in range(6)]))
defs(ROOT/'scripts/b2_1358_stages.py',{'build_bank','answer_input','coverage'},globals())
def grade(tag,path):
    p=read(G/f'inputs/{tag}.json');a=read(paths(tag)[1]);o=read(path)
    assert legal(o['key'],29)
    c=certificate(p,o['key'],o['plaintext'])
    correct=sum(x==y for r,s in zip(a['plaintext'],o['plaintext']) for x,y in zip(r,s))
    pr=projection(p,o['key'])
    assert pr['text']==o['plaintext'] and abs(pr['objective']-o['objective'])<1e-7
    assert pr['reader_hits']==o['reader_hits'] and pr['crib_hits']==o['crib_hits']
    eq=bool(c and encrypt(a['plaintext'],a['key'],29)==physical(o['plaintext'],o['key'],29)==p['ciphertext'])
    if c:assert eq
    return dict(correct=correct,certified=bool(c and correct>=1007 and eq),physical_certificate=c,equivalence_certified=eq,objective=o['objective'],output=pin(path))
def readability_functions():
    import numpy as np
    old=read(ROOT/'results/tcladder_1283_20261110/READABILITY.json')
    assert pin(ROOT/old['rule_source']['path'])==old['rule_source']
    for v in old['training']:
        src=ROOT/'generated/rp1348/books'/Path(v['path']).name
        assert pin(src)['sha256']==v['sha256'];shutil.copyfile(src,G/'books'/src.name)
    ns=dict(globals());ns.update(np=np,ABC='abcdefghijklmnopqrstuvwxyz ',_MODEL=None)
    defs(ROOT/'scripts/fs1076_readability.py',{'model'},ns)
    defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},ns)
    ns['model']();assert pin(G/'lm27.npy')['sha256']==old['table']['sha256']
    def evaluate(text):
        f=ns['features'](text);g=ns['independent_features'](text)
        assert all(abs(f[k]-g[k])<1e-7 for k in f)
        return f
    return evaluate
def make_pool(tag):
    ps=[G/f'outputs/{tag}_pool{j}.json' for j in range(6)]
    keys=[read(x)['key'] for x in ps]
    for k in keys:assert legal(k,29)
    dest=G/f'inputs/{tag}.pool'
    dest.write_text(' '.join(map(str,[6]+[v for k in keys for row in k['T'] for v in row]))+'\n')
    return dict(pool=pin(dest),sources=[pin(x) for x in ps])
def diagnostics(tags):
    # Called only after all numerical pool workers have exited.
    priority();clock('diagnostics_before',True)
    if not (G/'diagnostic').exists():
        run(['clang++','-O3','-std=c++17',R/'diagnostic.cpp','-o',G/'diagnostic'],'build_diagnostic',120)
    banks={}
    for tag in tags:
        pool=make_pool(tag);one=build_bank(tag,1);two=build_bank(tag,2,1)
        out=G/f'outputs/{tag}_diagnostic.json'
        run([G/'diagnostic',answer_input(tag),G/f'inputs/{tag}.pool',G/f'banks/{tag}_d1.bank',G/f'banks/{tag}_d2_deg.bank',out],'diagnostic_'+tag,240)
        diag=read(out)
        assert one['counts'][1:]==[x['one_size'] for x in diag['rows']]
        assert two['counts'][1:]==[x['two_size'] for x in diag['rows']]
        assert two['base_counts'][1:]==[x['depth_sizes'][2] for x in diag['rows']]
        # Independent replay of frozen hypergeometric coverage, same rule as1358.
        frozen=coverage(tag,G/f'banks/{tag}_d2_deg.bank',tag+'_two_frozen')
        assert frozen['coverage']==sum(x['two_covered'] for x in diag['rows'])
        for x,y in zip(frozen['rows'],diag['rows']):
            assert x['equivalent_legal_rows']==y['equivalent_legal_rows']
            assert abs(x['random_equivalent_probability']-y['random_two'])<1e-12
        banks[tag]=dict(pool=pool,one=one,two=two,diagnostic=diag,independent_frozen_grade=frozen,
            depth_coverage=[sum(x['depth_coverage'][d] for x in diag['rows']) for d in range(4)],
            depth_random_expected=[sum(x['random_depth_expected'][d] for x in diag['rows']) for d in range(4)],
            one_coverage=sum(x['one_covered'] for x in diag['rows']),two_coverage=sum(x['two_covered'] for x in diag['rows']),
            random_one=sum(x['random_one'] for x in diag['rows']),random_two=sum(x['random_two'] for x in diag['rows']),
            missing_two=[x for x in diag['rows'] if not x['two_covered']])
    return banks
def stage1_grade():
    import numpy as np
    globals()['np']=np
    assert (R/'POOL_COMPLETE.json').exists()
    for v in read(R/'POOL_COMPLETE.json')['outputs']:assert pin(ROOT/v['path'])==v
    start=clock('stage1_grade_before',True)
    banks=diagnostics(['EN_a','FI0']);rows=[];a27=readability_functions()
    old=read(ROOT/'results/bank2_1358_20261117/STAGE1.json')['banks']
    for tag in ('EN_a','FI0'):
        endpoints=[]
        for j,(ip,ap,ps) in enumerate([paths(tag)]):
            for k in range(6):
                now=grade(tag,G/f'outputs/{tag}_pool{k}.json');o=read(ps[k]);a=read(ap)
                past=sum(x==y for r,s in zip(a['plaintext'],o['plaintext']) for x,y in zip(r,s))
                current=read(G/f'outputs/{tag}_pool{k}.json')
                now.update(restart=k,seed=current['seed'],proposals=current['proposals'],native_seconds=current['native_seconds'],inclusive_seconds=current['seconds'],old38_correct=past,old38_output=pin(ps[k]),old38_proposals=o['proposals'],A27v3=a27(current['plaintext']))
                endpoints.append(now)
        b=banks[tag];go=b['two_coverage']>=24 and b['two_coverage']-b['random_two']>=4
        rows.append(dict(tag=tag,**b,endpoints=endpoints,go=go,old38=dict(one_coverage=old[tag]['one_coverage']['coverage'],two_coverage=old[tag]['two_coverage']['coverage'],random_one=old[tag]['one_coverage']['random_expected_equivalent_coverage'],random_two=old[tag]['two_coverage']['random_expected_equivalent_coverage'])))
    go=any(x['go'] for x in rows)
    assert clock('stage1_cap_check')<read(R/'STAGE1_FREEZE.json')['ceiling_awake_seconds'],'STAGE1_TIME_LIMIT'
    dump('STAGE1',dict(status='GO' if go else 'STOP',rows=rows,reason='At least one pilot passes both frozen coverage conditions' if go else 'Neither pilot passes both frozen coverage conditions',three_step='Counted/graded by full legal-conjugation BFS only; no three-step bank is used in search',diagnostic_seconds=clock('stage1_diagnostics_after')-start,awake_seconds=clock('stage1_after')))
    report_final()
    checkpoint('Stage 1 '+('GO' if go else 'STOP')+' coverage and random-bank control')
def assert_freeze():
    f=read(R/'RUN_FREEZE.json')
    for v in f['source_pins']+[f['search_binary'],f['recombine_binary'],f['banks_binary']]:
        assert pin(ROOT/v['path'])==v,('FROZEN_PIN',v['path'])
    return f
defs(ROOT/'scripts/b2_1358_run.py',{'pipeline'},globals())
def stage2_freeze():
    assert read(R/'STAGE1.json')['status']=='GO'
    clock('stage2_freeze',True)
    assert not (R/'RUN_FREEZE.json').exists()
    old=read(ROOT/'results/bank2_1358_20261117/RUN_FREEZE.json')
    bank_rule=read(ROOT/'results/bank2_1358_20261117/BANK_FREEZE.json')
    bank_rule.update(frozen_utc=utc(),inherited_rule=pin(ROOT/'results/bank2_1358_20261117/BANK_FREEZE.json'),scope='BANK25 development: 253 supplied positions; same bank rule, seeds, naming, search and fixed180s ascent; no scaled budget')
    dump('BANK_FREEZE',bank_rule)
    f=dict(frozen_utc=utc(),additional_worker_seconds_per_arm=780,ascent_seconds=180,polish_seconds=[300,300],common_pool_worker_seconds=5400,
        bank_freeze=pin(R/'BANK_FREEZE.json'),banks={},search_binary=pin(G/'search'),recombine_binary=pin(G/'recombine'),banks_binary=pin(G/'banks_tool'),
        source_pins=old['source_pins']+[pin(R/'run.py')],threads=1,workers=2,full_pipeline_worker_seconds=6180)
    for row in read(R/'STAGE1.json')['rows']:
        f['banks'][row['tag']]={arm:row[arm]['bank'] for arm in ('one','two')}
    dump('RUN_FREEZE',f)
    checkpoint('Stage 2 matched frozen recombination settings')
def arm_grades(tags):
    import numpy as np
    globals()['np']=np
    a27=readability_functions();rows=[]
    for tag in tags:
        row=dict(tag=tag)
        for arm in ('one','two'):
            seal=read(R/f'SEALED_{tag}_{arm}.json')
            for v in [seal['output'],*seal['components'],seal['receipt'],seal['bank']]:assert pin(ROOT/v['path'])==v
            g=grade(tag,ROOT/seal['output']['path']);g['A27v3']=a27(read(ROOT/seal['output']['path'])['plaintext'])
            g.update(components={Path(v['path']).stem:dict(**grade(tag,ROOT/v['path']),A27v3=a27(read(ROOT/v['path'])['plaintext'])) for v in seal['components']},pipeline_seconds=seal['pipeline_seconds'],ascent=read(ROOT/seal['receipt']['path']))
            row[arm]=g
        rows.append(row)
    return rows
def stage2_pilot():
    clock('stage2_before',True);f=assert_freeze()
    assert read(R/'STAGE1.json')['status']=='GO'
    specs=[dict(tag=f'{tag}_{arm}',args=['pipeline',tag,arm],cap=780) for tag in ('EN_a','FI0') for arm in ('one','two')]
    jobs(specs,'stage2_pilot',min(12600,clock('stage2_time')+5400))
    checkpoint('Stage 2 pilot outputs sealed before grading')
    rows=arm_grades(['EN_a','FI0'])
    dump('STAGE2_PILOT',dict(rows=rows,certified={arm:sum(x[arm]['certified'] for x in rows) for arm in ('one','two')},remaining_awake_seconds=14400-clock('stage2_pilot_after'),all_outputs_sealed_before_grade=True))
    checkpoint('Stage 2 pilot graded')
def stage2_remainder():
    priority();clock('stage2_remainder_before',True)
    assert (R/'STAGE2_PILOT.json').exists()
    remaining=14400-clock('stage2_remaining_check')
    if remaining<6000:
        dump('STAGE2',dict(status='INCOMPLETE_TIME_LIMIT',reason='The requested 100-minute remaining-time floor for additional pools is not met',pilot=read(R/'STAGE2_PILOT.json'),remaining_awake_seconds=remaining,unrun=['FI_a','EN1']))
        return
    specs=[dict(tag=f'{tag}_pool{j}',args=['pool_child',tag,str(j)],cap=c) for j,c in enumerate([1200]*3+[600]*3) for tag in ('FI_a','EN1')]
    # The requested extra pools alone require 90 minutes on two workers.
    # Stop launching before the hard task ceiling rather than truncate a call.
    jobs(specs,'stage2_additional_pools',14340)
    # Only input-side banks are needed here; no answer-driven extra diagnostics.
    f=read(R/'RUN_FREEZE.json')
    for tag in ('FI_a','EN1'):
        make_pool(tag);one=build_bank(tag,1);two=build_bank(tag,2,1)
        f['banks'][tag]=dict(one=one['bank'],two=two['bank'])
    dump('RUN_FREEZE',f)
    dump('MAIN_BANK_SEALS',dict(utc=utc(),banks={t:f['banks'][t] for t in ('FI_a','EN1')},settings_changed=False))
    specs=[dict(tag=f'{tag}_{arm}',args=['pipeline',tag,arm],cap=780) for tag in ('FI_a','EN1') for arm in ('one','two')]
    jobs(specs,'stage2_main_arms',14350)
    checkpoint('Stage 2 all four development arms sealed before remaining grades')
    rows=read(R/'STAGE2_PILOT.json')['rows']+arm_grades(['FI_a','EN1'])
    wins={arm:sum(x[arm]['certified'] for x in rows) for arm in ('one','two')}
    go=wins['two']>=2 and wins['one']<wins['two']
    dump('STAGE2',dict(status='GO' if go else 'STOP',rows=rows,certified=wins,all_outputs_sealed_before_grade=True,extra_pool_floor_satisfied=True,awake_seconds=clock('stage2_after')))
    checkpoint('Stage 2 development '+('GO' if go else 'STOP'))
def report_final():
    s=read(R/'STAGE1.json');go=s['status']=='GO'
    text=['# BANK25 — step 1363, lane 2','',f'**{s["status"]}: '+('the frozen two-step coverage condition passes.' if go else 'the frozen two-step coverage condition fails; recombination and fresh generation were not run.'),'','No new certified readable recovery appeared. The saved 1358 EN_a certificate replays readable synthetic text exactly. No Eye input was read, hashed or fitted.','','|Plant|25% pool / one / two / three, /26|Random one / two|3/8 one / two, /26|25% restart endpoints|3/8 counterparts|','|---|---|---:|---|---|---|']
    for r in s['rows']:
        c=r['depth_coverage'];old=r['old38']
        text.append(f'|{r["tag"]}|{c[0]} / {r["one_coverage"]} / {r["two_coverage"]} / {c[3]}|{r["random_one"]:.2f} / {r["random_two"]:.2f}|{old["one_coverage"]} / {old["two_coverage"]}|'+', '.join(str(x['correct']) for x in r['endpoints'])+'|'+', '.join(str(x['old38_correct']) for x in r['endpoints'])+'|')
    text += ['','Counts include 253 supplied characters. Uncertified strings are projections, not recovered messages. The frozen GO rule needs two-step coverage ≥24/26 and a lift ≥4 rows over the same-size hypergeometric random-bank expectation on at least one pilot. Row equivalence means substitution into the remaining planted key preserves all nine ciphertexts; this is an answer-side diagnostic, never search or selection. Depth three counts pure legal conjugation paths; depth two includes the unchanged small-bank fallback.','']
    for r in s['rows']:
        diag=r['diagnostic']['rows'];ranges=[]
        for d in range(4):ranges.append(f'{min(x["depth_sizes"][d] for x in diag)}–{max(x["depth_sizes"][d] for x in diag)}')
        missing=', '.join(f'{x["letter"]}: '+('disconnected cycle type' if x['minimum_equivalent_conjugations']<0 else str(x['minimum_equivalent_conjugations'])) for x in r['missing_two']) or 'none'
        text.append(f'{r["tag"]} bank-size ranges at depths 0/1/2/3: '+', '.join(ranges)+f'; frozen repaired two-step range {min(x["two_size"] for x in diag)}–{max(x["two_size"] for x in diag)}. Missing two-step letter → minimum legal conjugations to an equivalent row: {missing}. Exact planted-row distances, per-letter sizes and the complete coverage/random curve are in STAGE1.json.')
    mileage='; '.join(f'{r["tag"]} '+str(sum(x['proposals'] for x in r['endpoints']))+' versus '+str(sum(x['old38_proposals'] for x in r['endpoints'])) for r in s['rows'])
    text += ['',f'Proposal totals, 25% versus historical 3/8: {mileage}. This is a fixed worker-time comparison with paired seeds, not equal proposal counts; no causal or family-exclusion claim follows.','', 'Stage 0 PASS: frozen 1348/1358 sources and binaries match, four full known-key round trips pass (36 messages/4,108 characters), and the saved EN_a two-step key/text/objective/LM/hits replay exactly. Only the crib changes: floor(length/4) per message, prefixes 24,25,29,25,34,30,29,29,28; ciphertext, texts and keys are unchanged. Input hashes are in STAGE0.json.','', '|Cards|Law|Names / readers|Known|Scope|Budget per case|','|---|---|---|---|---|---|',f'|29|L1249|unknown / supplied|253/1,027 (25%)|development {s["status"]}|5,400 worker-s pool; 780 worker-s/arm only after GO|','','Recombination certified counts: not run under the Stage 1 STOP rule.' if not go else 'Matched recombination is pending.','Fresh handoff: none. No fresh solver was called; owner gate and tracked frontier remain unchanged.','',f'Start 2026-11-17T08:30:01Z; checkpoint {clock("report"):.1f}/14,400 awake seconds. At most two single-thread numerical workers; timed children and helpers are reaped. Disk launch floor 6 GiB. Bulk/temp/cache only generated/b25_1363; compact source and receipts in results/bank25_1363_20261117. Frozen inputs and shared lane-1 ledgers preserved.','', 'NEXT: Test supplied-name six-restart pools at 25% on fresh synthetic practice plants to isolate the move-row search bottleneck.','']
    (ROOT/'notes/BANK25_20261117.md').write_text('\n'.join(text))
    (ROOT/'notes/pending/step1363_IDEAS_ROWS.md').write_text('|Hypothesis|Falsifier|Test|Result|Evidence|\n|---|---|---|---|---|\n|Frozen1358 two-step row banks reach25% known in29-card L1249|Neither pilot covers24/26 with4-row random-bank lift|Six restarts1200×3+600×3; same seeds and frozen banks; answers only grade|'+s['status']+' — '+ '; '.join(f'{r["tag"]} {r["one_coverage"]}/{r["two_coverage"]}/{r["depth_coverage"][3]} one/two/three, random two {r["random_two"]:.3f}' for r in s['rows'])+'|results/bank25_1363_20261117/STAGE1.json|\n\nThe frozen 25% pilot '+('passes' if go else 'fails')+' its coverage GO rule on unchanged synthetic texts and keys. '+('Matched recombination is pending.' if go else 'Recombination and fresh handoff are gated off; no new readable recovery or Eye run occurred.')+'\n')
def report(status):
    text=f'''# BANK25 — step 1363, lane 2

**{status}.** Synthetic practice decks only; no Eye input read, hashed or fitted.

|Cards|Law|Names / readers|Known|Scope|Budget per case|
|---|---|---|---|---|---|
|29|L1249|unknown / supplied|253/1,027 (25%)|development|5,400 worker-s pool; 780 worker-s per recombination arm if GO|

Prefixes use floor(message length / 4): 24,25,29,25,34,30,29,29,28. Only the crib field changes from the four frozen development inputs; ciphertext, texts and keys are unchanged. Pins, round trips and saved-certificate replay are recorded in STAGE0.json. Search receives no planted answers.

Start 2026-11-17T08:30:01Z; four-hour measured awake ceiling, at most two single-thread numerical workers, every solver/helper timed and reaped, disk checked before every launch with a 6 GiB floor. New files are confined to the four task-owned destinations. Historical frozen inputs and shared lane-1 ledgers stay untouched.

NEXT: Finish the frozen 25% pilot and apply its coverage GO rule.
'''
    (ROOT/'notes/BANK25_20261117.md').write_text(text)
    (ROOT/'notes/pending/step1363_IDEAS_ROWS.md').write_text(f'''|Hypothesis|Falsifier|Test|Result|Evidence|
|---|---|---|---|---|
|Two-step pooled row banks reach 25% known on the 29-card L1249 practice puzzle|Neither pilot has >=24/26 equivalent rows and >=4-row lift over random|Frozen six-restart pool and 1358 banks|{status}|results/bank25_1363_20261117/|

The 25% development check uses 253 supplied characters and unchanged synthetic texts and keys. The frozen pilot and matched recombination are pending; no fresh or Eye run has occurred.
''')
if __name__=='__main__':
    try:globals()[sys.argv[1]]()
    except Exception as e:
        event('FAILURES',dict(stage=sys.argv[1],type=type(e).__name__,message=str(e)));raise
