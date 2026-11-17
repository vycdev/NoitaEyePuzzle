"""ROWPOOL1348: owned synthetic practice-puzzle row pools; no Eye access."""
import os, sys
sys.dont_write_bytecode = True
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_v] = '1'
import ast, collections, datetime as dt, hashlib, json, math, random, shutil, subprocess, time, signal
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/rp1348'
R = ROOT/'results/rowpool_1348_20261117'
OTHER = Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')
START = dt.datetime.fromisoformat('2026-11-17T00:25:36+00:00')
PY = '/Users/vycdev/eyeloop/venv/bin/python'
TAGS = ['en0_r38','en1_r38','fi0_r38','fi1_r38']
for _d in ('tmp','cache','inputs','answers','outputs','saved'):
    (G/_d).mkdir(parents=True,exist_ok=True)
R.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def defs(path,names,ns):
    nodes=[v for v in ast.parse(Path(path).read_text()).body if isinstance(v,(ast.FunctionDef,ast.ClassDef)) and v.name in names]
    assert {v.name for v in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
defs(ROOT/'scripts/tq1283_common.py',{'utc','read','write','dump','pin','event','readers','inverse','defect','legal','encrypt','decrypt','certificate'},globals())
defs(ROOT/'scripts/tq1283_child.py',{'native_input','parse'},globals())
defs(ROOT/'scripts/tq1283_replay.py',{'physical','projection'},globals())
import numpy as np
def clock(stage,solver=False,**kw):
    elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
    free=shutil.disk_usage(ROOT).free
    event('CLOCK',dict(stage=stage,awake_seconds=elapsed,free_bytes=free,**kw))
    assert elapsed<14400,'FOUR_HOUR_LIMIT'
    if solver: assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    return elapsed
def priority():
    import ctypes
    try: os.nice(10)
    except PermissionError: pass
    qos=getattr(ctypes.CDLL(None),'pthread_set_qos_class_self_np',None)
    if qos is not None:qos(9,0)
def timed(cmd,label,timeout=120,**kw):
    clock('launch_'+label,solver=True)
    start=time.monotonic()
    p=subprocess.Popen(list(map(str,cmd)),**kw)
    event('CHILDREN',dict(event='launch',label=label,pid=p.pid,argv=list(map(str,cmd))))
    try:
        rc=p.wait(timeout=timeout)
    finally:
        if p.poll() is None:p.kill();p.wait()
        event('CHILDREN',dict(event='reap',label=label,pid=p.pid,returncode=p.returncode,seconds=time.monotonic()-start))
    assert rc==0,(label,rc)
def checkpoint(label):
    clock('checkpoint_'+label)
    owned=['scripts/rp1348_run.py','scripts/rp1348_names.cpp','results/rowpool_1348_20261117']
    for p in ('notes/ROWPOOL_20261117.md','notes/pending/step1348_IDEAS_ROWS.md'):
        if (ROOT/p).exists():owned.append(p)
    subprocess.run(['git','add','--',*owned],check=True)
    subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    if subprocess.run(['git','diff','--cached','--quiet']).returncode:
        subprocess.run(['git','-c','pack.threads=1','commit','-m','ROWPOOL1348: '+label],check=True)
    for _ in range(12):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=60)
    raise RuntimeError('PUSH_FAILED')
def lm_score(text,lang):
    with np.load(G/f'lm_{lang}.npz') as z:
        tables={k:z[k] for k in z}
    return sum(float(tables[f'lp{min(i+1,4)}'][tuple(row[max(0,i-3):i+1])]) for row in text for i in range(len(row)))
def grade(p,a,o):
    c=certificate(p,o['key'],o['plaintext'])
    assert legal(o['key'],29)
    return dict(correct=sum(x==y for rr,ss in zip(a['plaintext'],o['plaintext']) for x,y in zip(rr,ss)),
                names_right=sum(x==y for x,y in zip(a['key']['q'],o['key']['q'])),
                moves_right=sum(x==y for x,y in zip(a['key']['T'],o['key']['T'])),
                certified=c)
def names_from_rows(p,T,tag,binary='names'):
    assert legal(dict(q=list(range(29)),T=T),29)
    stem=G/'outputs'/tag
    native_input(p,str(stem)+'.in')
    Path(str(stem)+'.rows').write_text(' '.join(map(str,sum(T,[])))+'\n')
    with Path(str(stem)+'.names.log').open('w') as log:
        timed([G/binary,str(stem)+'.in',G/f'lm_{p["language"]}.bin',str(stem)+'.rows',str(stem)+'.native'],tag,stderr=log)
    o=parse(str(stem)+'.native');o['certificate']=certificate(p,o['key'],o['plaintext'])
    write(str(stem)+'.json',o)
    return o
def stage0():
    priority();clock('stage0_before',True)
    dump('ENVIRONMENT',dict(start_utc=START.isoformat(),initial_free_bytes=108400000*1024,hard_awake_seconds=14400,workers=2,numerical_threads=1,synthetic_only=True,
        owned=['scripts/rp1348_*','generated/rp1348/','results/rowpool_1348_20261117/','notes/ROWPOOL_20261117.md','notes/pending/step1348_IDEAS_ROWS.md'],
        scope='Four named 1338 practice inputs/answers and twelve final outputs; associated compact receipts and pinned solver/LM sources only. No 1346 access before Stage3 source selection.',
        discovery_note='Initial filename-only discovery accidentally enumerated results paths broadly. No unallowlisted result contents or private fixture contents/hashes were read. Later reads use exact task paths.'))
    protocol=read(ROOT/'results/tctime_1298_20261111/PROTOCOL.json')
    checked=[]
    for v in protocol['pins']:
        assert pin(ROOT/v['path'])==v;checked.append(v)
    timed(['clang++','-O3','-std=c++17',ROOT/'scripts/tt1298_search.cpp','-o',G/'search'],'build_1298')
    assert pin(G/'search')['sha256']=='a90c465737f9954d8e80fa9544ddbcf3a50cc87503edd792f35f6e9814540fba'
    timed(['clang++','-O3','-std=c++17',ROOT/'scripts/rp1348_names.cpp','-o',G/'names'],'build_names')
    lm=[]
    for v in read(ROOT/'results/tctime_1298_20261111/LM.json')['models']:
        for field,ext in (('tables','npz'),('native_table','bin')):
            src=OTHER/f'generated/mr1338/lm_{v["language"]}.{ext}'
            assert hashlib.sha256(src.read_bytes()).hexdigest()==v[field]['sha256']
            dest=G/src.name;shutil.copyfile(src,dest);lm.append(pin(dest))
    copies=[]
    for spec in read(ROOT/'results/midrung_1338_20261116/PILOT_INPUTS.json')['rows']:
        for field,folder in (('input','inputs'),('answer','answers')):
            src=OTHER/spec[field]['path']
            assert hashlib.sha256(src.read_bytes()).hexdigest()==spec[field]['sha256']
            dest=G/folder/src.name;shutil.copyfile(src,dest);copies.append(pin(dest))
    replay=[]
    for v in map(json.loads,(ROOT/'results/midrung_1338_20261116/RUNS.jsonl').read_text().splitlines()):
        if v['kind']!='development':continue
        src=OTHER/v['output']['path']
        assert hashlib.sha256(src.read_bytes()).hexdigest()==v['output']['sha256']
        dest=G/'saved'/src.name;shutil.copyfile(src,dest);o=read(dest)
        p=read(G/'inputs'/(v['input']+'.json'));a=read(G/'answers'/(v['input']+'.json'))
        g=grade(p,a,o)
        assert all(g[k]==v[k] for k in g),(v['tag'],g)
        pr=projection(p,o['key'])
        assert pr['text']==o['plaintext'] and abs(pr['objective']-o['objective'])<1e-7
        assert abs(lm_score(o['plaintext'],p['language'])-o['lm'])<1e-7
        replay.append(dict(tag=v['tag'],**g,output=pin(dest)))
    assert len(replay)==12
    rt=[];namechecks=[]
    for tag in TAGS:
        p=read(G/'inputs'/(tag+'.json'));a=read(G/'answers'/(tag+'.json'))
        assert encrypt(a['plaintext'],a['key'],29)==p['ciphertext']
        assert decrypt(p['ciphertext'],a['key'],29)==a['plaintext']
        assert physical(a['plaintext'],a['key'],29)==p['ciphertext']
        rt.append(dict(tag=tag,messages=9,characters=1027,status='PASS'))
        o=names_from_rows(p,a['key']['T'],'true_rows_'+tag);g=grade(p,a,o)
        assert g['correct']==1027 and g['names_right']==29 and g['certified']
        assert abs(projection(p,o['key'])['objective']-o['objective'])<1e-7
        namechecks.append(dict(tag=tag,**g,objective=o['objective']))
    dump('STAGE0',dict(status='PASS',binary=pin(G/'search'),naming_binary=pin(G/'names'),checked_pins=checked,lm=lm,inputs=copies,replay=replay,roundtrips=rt,names_from_true_rows=namechecks,
        naming='Prefix origin-to-glyph equations; exact inherited maximum-weight assignment. If incomplete/conflicting, select best unchanged 1298 objective among initial assignment and four inherited fitnames/project iterations. No planted text/names supplied.'))
    clock('stage0_after');checkpoint('Stage 0 exact rebuild and twelve saved-key replays')
def correct_rows(p,a,key):
    # Oracle measurement only. Rows never selected for any blind search here.
    good=[]
    for j in range(1,27):
        k=dict(q=a['key']['q'],T=[key['T'][i] if i==j else a['key']['T'][i] for i in range(27)])
        if encrypt(a['plaintext'],k,29)==p['ciphertext']:good.append(j)
    return good
def coverage(tags=None,output='COVERAGE'):
    rows=[]
    for tag in tags or TAGS:
        p=read(G/'inputs'/(tag+'.json'));a=read(G/'answers'/(tag+'.json'))
        pool=[];union=set();failed=set();curve=[]
        for i in range(6):
            path=G/('saved' if i<3 else 'outputs')/(f'{tag}_s{i}.json' if i<3 else f'{tag}_extra{i-3}.json')
            if not path.exists():continue
            o=read(path);good=correct_rows(p,a,o['key'])
            union.update(good)
            if not certificate(p,o['key'],o['plaintext']):failed.update(good)
            curve.append(dict(pool_size=len(curve)+1,union=len(union),failed_only_union=len(failed)))
            pool.append(dict(tag=path.stem,correct_rows=good,correct_count=len(good),certified=certificate(p,o['key'],o['plaintext']),output=pin(path)))
        rows.append(dict(plant=tag,pool=pool,curve=curve,union=sorted(union),missing=sorted(set(range(1,27))-union),failed_only_union=sorted(failed)))
    dump(output,dict(utc=utc(),rows=rows,definition='A row j=1..26 is correct iff substitution into the planted key preserves exact re-encryption of all nine planted texts; identity row0 excluded. Oracle measurement only.'))
    return rows
def child():
    priority()
    from scipy.optimize import linear_sum_assignment
    ns=globals();ns.update(linear_sum_assignment=linear_sum_assignment)
    defs(ROOT/'scripts/rx1254_soft.py',{'sinkhorn','evidence','initialise'},ns)
    defs(ROOT/'scripts/nh1266_soft.py',{'hard','anchors','model_banks','bootstrap','joint_step','joint_relax'},ns)
    defs(ROOT/'scripts/tt1298_child.py',{'prepare','solve'},ns)
    ns['solve'](sys.argv[2],sys.argv[3],float(sys.argv[4]),int(sys.argv[5]),sys.argv[6] if len(sys.argv)>6 else None)
def stage1():
    priority();clock('stage1_before',True)
    assert read(R/'STAGE0.json')['status']=='PASS'
    coverage(output='BASE_COVERAGE')
    null=read(G/'inputs'/f'{TAGS[0]}.json')
    null['ciphertext']=[v[:] for v in null['ciphertext']]
    rng=random.Random(134800900)
    for ct,crib in zip(null['ciphertext'],null['crib']):
        k=next((i for i,x in enumerate(crib) if x is None),len(crib));suffix=ct[k:];rng.shuffle(suffix);ct[k:]=suffix
    write(G/'inputs/null.json',null)
    jobs=[]
    for i,tag in enumerate(TAGS):
        for j in range(3):jobs.append(dict(tag=f'{tag}_extra{j}',plant=tag,seed=134800100+i*10+j,cap=600))
    jobs += [dict(tag=f'null_extra{j}',plant='null',seed=134800901+j,cap=600) for j in range(2)]
    dump('STAGE1_PROTOCOL',dict(frozen_utc=utc(),jobs=jobs,workers=2,unchanged_binary=pin(G/'search'),prep='Unchanged 1298 prefix relaxation+exact legal rounding, included in 600s call; new seed namespace1348.',null=pin(G/'inputs/null.json'),
        stop='After full six-restart pools, STOP if fewer than22/26 correct nonidentity rows on at least3/4 plants.',
        selection='Unchanged objective/certificate priority inside 1298. No truth read by solver child. Every job run regardless of measured coverage.'))
    live=[];queue=jobs[:]
    try:
        while queue or live:
            while queue and len(live)<2:
                spec=queue.pop(0);clock('stage1_job_before',True,tag=spec['tag'])
                op=G/'outputs'/(spec['tag']+'.json');log=(G/'outputs'/(spec['tag']+'.log')).open('w')
                cmd=[PY,'-B',ROOT/'scripts/rp1348_run.py','child',G/'inputs'/(spec['plant']+'.json'),op,str(spec['cap']),str(spec['seed'])]
                env=os.environ.copy();env['TT1298_STARTED_MONO']=str(time.monotonic())
                p=subprocess.Popen(list(map(str,cmd)),stdout=log,stderr=log,env=env,start_new_session=True)
                event('CHILDREN',dict(event='launch',label=spec['tag'],pid=p.pid,cap=spec['cap'],argv=list(map(str,cmd))))
                live.append(dict(p=p,spec=spec,start=time.monotonic(),log=log))
            for x in live[:]:
                p=x['p'];s=x['spec']
                if time.monotonic()-x['start']>s['cap']+20 and p.poll() is None:os.killpg(p.pid,signal.SIGTERM)
                if p.poll() is None:continue
                p.wait();x['log'].close();live.remove(x)
                event('CHILDREN',dict(event='reap',label=s['tag'],pid=p.pid,returncode=p.returncode,seconds=time.monotonic()-x['start']))
                assert p.returncode==0,(s,p.returncode)
                op=G/'outputs'/(s['tag']+'.json');event('SEALS',dict(tag=s['tag'],output=pin(op)))
                o=read(op);packet=read(G/'inputs'/(s['plant']+'.json'))
                row=dict(**s,seconds=o['seconds'],certified=certificate(packet,o['key'],o['plaintext']),output=pin(op))
                if s['plant']!='null':row.update(grade(packet,read(G/'answers'/(s['plant']+'.json')),o))
                event('RUNS',row);print(json.dumps(row),flush=True)
            if live:time.sleep(2)
    finally:
        for x in live:
            if x['p'].poll() is None:os.killpg(x['p'].pid,signal.SIGTERM)
        for x in live:
            try:x['p'].wait(timeout=10)
            except subprocess.TimeoutExpired:os.killpg(x['p'].pid,signal.SIGKILL);x['p'].wait()
            x['log'].close()
    rows=coverage()
    # Null chance reference is the original plant's true rows/text, compared
    # with rows learned solely on shuffled suffixes (same supplied prefixes).
    p=read(G/'inputs'/f'{TAGS[0]}.json');a=read(G/'answers'/f'{TAGS[0]}.json')
    chance=[];union=set()
    for j in range(2):
        o=read(G/'outputs'/f'null_extra{j}.json');good=correct_rows(p,a,o['key']);union.update(good)
        chance.append(dict(tag=f'null_extra{j}',correct_rows=good,union=len(union),null_certified=certificate(null,o['key'],o['plaintext'])))
    stop=sum(len(v['union'])<22 for v in rows)>=3
    dump('STAGE1',dict(status='STOP' if stop else 'GO',coverage=[dict(plant=v['plant'],union=len(v['union']),failed_only_union=len(v['failed_only_union']),curve=v['curve']) for v in rows],null_chance=chance,
        reason='Full pools cover fewer than22/26 on at least3/4 plants.' if stop else 'Oracle coverage STOP condition not met.',recombination='NOT_RUN_GATED' if stop else 'PENDING',fresh_gate='NOT_RUN_GATED'))
    clock('stage1_after');checkpoint('Stage 1 pooled-row coverage and chance control')
def main():
    try:globals()[sys.argv[1]]()
    except Exception as e:
        event('FAILURES',dict(stage=sys.argv[1],exception=type(e).__name__,message=str(e)))
        raise
if __name__=='__main__':main()
