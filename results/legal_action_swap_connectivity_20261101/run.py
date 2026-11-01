"""Single-worker controller; each child is held, awaited and collected.

All route allowances are charged in full at entry, also on an exception.
Reserved equivalents are never cashed back using observed costs.
"""
import os,sys,signal,faulthandler,time,json,hashlib,resource,subprocess,selectors
from pathlib import Path
from datetime import datetime,timezone

ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[1]
G=ROOT/'generated'
PY='/Users/vycdev/eyeloop/venv/bin/python'
START='2026-11-01T22:27:00Z'
BEGIN=datetime.fromisoformat(START.replace('Z','+00:00')).timestamp()
SCIENCE_END=BEGIN+9000
HARD_END=BEGIN+10800
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS',
            'MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:
    os.environ[key]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),
                  XDG_CACHE_HOME=str(G/'cache'),UV_THREADPOOL_SIZE='1')
signal.alarm(0)
for timer in [signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF]:
    signal.setitimer(timer,0)
faulthandler.enable()
print('ENTRY862 '+str(os.getpid())+' '+(sys.argv[1] if len(sys.argv)>1 else ''),flush=True)
from schema import FULL,SMALL,STREAMS,LIMITS,FULL_ALLOWANCE,FIXED,CATALOGUES,recipe_copy


def utc():
    return datetime.now(timezone.utc).isoformat().replace('+00:00','Z')


def save(path,obj):
    path.write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')


def append(name,obj):
    with (ROOT/name).open('a') as handle:
        handle.write(json.dumps(obj,sort_keys=True)+'\n')


def clock(stage,phase,science=False,**extra):
    now=time.time()
    append('CHECKPOINTS.jsonl',dict(stage=stage,phase=phase,utc=utc(),
           elapsed_awake_seconds=now-BEGIN,**extra))
    if now>=HARD_END or science and now>=SCIENCE_END:
        raise RuntimeError('TIME_LIMIT_DELIVERY_RESERVED')


def frozen():
    freeze=json.loads((ROOT/'FREEZE.json').read_text())
    for pin in freeze['sources']:
        raw=(REPO/pin['path']).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=pin['sha256']:
            raise RuntimeError('FROZEN_SOURCE_CHANGED '+pin['path'])
    if not (ROOT/'FREEZE_REF.json').exists():
        raise RuntimeError('MISSING_COMMITTED_FREEZE')


def cpu(kind):
    usage=resource.getrusage(kind)
    return usage.ru_utime+usage.ru_stime


def owned(stage):
    old=[]
    if (ROOT/'RUNTIME.jsonl').exists():
        old=[json.loads(x) for x in (ROOT/'RUNTIME.jsonl').read_text().splitlines()]
    if any(x['stage']==stage for x in old):
        raise RuntimeError('NO_RETRY '+stage)
    if len(old)>=16:
        raise RuntimeError('CHILD_COUNT_BOUND')
    clock(stage,'before',science=not stage.startswith('static') and stage not in ['probe','delivery'])
    for path in [G,G/'tmp',G/'cache',G/'logs']:
        path.mkdir(exist_ok=True)
    initial_cpu=cpu(resource.RUSAGE_CHILDREN)
    controller_cpu=cpu(resource.RUSAGE_SELF)
    cmd=[PY,'-I','-S','-B',str(ROOT/'boot754.py'),str(__file__),'child_'+stage]
    child=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE,cwd=REPO,env=os.environ.copy())
    prefix=b''
    error=None
    try:
        if stage=='probe':
            selector=selectors.DefaultSelector()
            selector.register(child.stdout,selectors.EVENT_READ)
            until=time.monotonic()+10
            while b'READY862' not in prefix:
                left=until-time.monotonic()
                if left<=0 or not selector.select(left):
                    raise TimeoutError('OWNED_READY')
                part=os.read(child.stdout.fileno(),4096)
                if not part:
                    raise RuntimeError('OWNED_EOF')
                prefix+=part
            selector.close()
            child.terminate()
        out,err=child.communicate(timeout=55)
    except BaseException as exc:
        error=repr(exc)
        child.kill()
        out,err=child.communicate(timeout=10)
    finally:
        # No exception can erase the stage meter or lose the child handle.
        measured=cpu(resource.RUSAGE_CHILDREN)-initial_cpu
        charged=FULL_ALLOWANCE if stage in CATALOGUES else (
            FIXED['controls'] if stage=='controls' else FIXED['delivery'] if stage=='delivery' else FIXED['preparation'])
        receipt={'stage':stage,'utc':utc(),'command':cmd,'collected':True,
            'returncode':child.returncode,'exception':error,'measured_child_cpu':measured,
            'supervisor_cpu':cpu(resource.RUSAGE_SELF)-controller_cpu,
            'frozen_allowance':charged,'entire_allowance_on_failure':True,
            'expected_returncode':23 if stage=='probe' else 0}
        receipt['pass']=error is None and child.returncode==receipt['expected_returncode']
        receipt['pass']=receipt['pass'] and measured<=charged['cpu']
        (G/'logs'/(stage+'.stdout')).write_bytes(prefix+out)
        (G/'logs'/(stage+'.stderr')).write_bytes(err)
        append('RUNTIME.jsonl',receipt)
        clock(stage,'after',pass_gate=receipt['pass'])
    print(json.dumps(receipt,sort_keys=True),flush=True)
    if not receipt['pass']:
        raise RuntimeError('REQUIRED_GATE_STOP '+stage)


def seal(directory):
    entries=[]
    for name in STREAMS:
        path=directory/(name+'.json')
        b=path.read_bytes()
        entries.append({'stream':name,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
    bound=json.loads((ROOT/'ARITHMETIC.json').read_text())
    if sum(x['bytes'] for x in entries)>bound['stream_bytes_bound']:
        raise RuntimeError('STREAM_BYTES_COMPONENT')
    if next(x['bytes'] for x in entries if x['stream']=='report')>bound['report_bytes_bound']:
        raise RuntimeError('REPORT_BYTES_COMPONENT')
    save(directory/'SEAL.json',{'utc':utc(),'streams':entries})
    return entries


def full(stage):
    from route import catalogue,persist_route
    frozen()
    clock(stage,'begin',science=True)
    side='B' if stage.endswith('B') else 'A'
    directory=G/stage
    # mainB absent storage is checked BEFORE construction. No A output is read.
    if directory.exists():
        raise RuntimeError('ABSENT_STORAGE_REQUIRED '+stage)
    mutant={'mutant1':'M1','mutant2':'M2'}.get(stage)
    meter={'stage':stage,'allowance_charged':FULL_ALLOWANCE,'phases':[],
           'start_utc':utc(),'side':side,'mutant':mutant,'storage_absent':True}
    def tick(phase):
        clock(stage,phase,science=True)
        meter['phases'].append(phase)
    try:
        report=catalogue(side,FULL,mutant=mutant,tick=tick)
        c=persist_route(directory,report,FULL,tick=tick)
        entries=seal(directory)
        meter.update(summary=c['summary'],consumer_accept=c['accept'],
                     issues=c['issues'],seals=entries)
        if mutant is None:
            if not c['accept'] or report['decision']['status']!='PASS':
                raise RuntimeError('LAWFUL_FULL_REJECTED')
        else:
            failures=c['summary']['failures']
            expected_changed=4560 if mutant=='M1' else 6840
            expected_doubles=1140 if mutant=='M1' else 242
            if c['accept'] or failures[0]!=expected_changed or failures[4]!=expected_doubles:
                raise RuntimeError('FULL_MUTANT_PHYSICS_EFFECT')
            if failures[1]<(1140 if mutant=='M1' else 6840) or failures[2]<1140:
                raise RuntimeError('FULL_MUTANT_SOURCE_REPLAY_EFFECT')
            if c['summary']['epsilon']!=1140 or c['summary']['physical']!=7980:
                raise RuntimeError('FULL_MUTANT_DOMAIN_RETAINED')
            if set(c['issues'])-{'physical_rule','source_law','actual_replay','no_doubles'}:
                raise RuntimeError('FULL_MUTANT_UNEXPECTED_CONSUMER_FAILURE')
            if not all(c['graph']) or not all(c['paths']) or not all(c['naming']):
                raise RuntimeError('FULL_MUTANT_ORIGINAL_GRAPH_PATH_NAMING')
            unchanged=sum(not any(b==0 for b in p['word']) for p in report['physical']) if mutant=='M1' else sum(not p['word'] for p in report['physical'])
            if unchanged!=(3420 if mutant=='M1' else 1140):
                raise RuntimeError('UNUNAFFECTED_RECORDS')
        meter['pass']=True
    except BaseException as exc:
        meter.update(pass_gate=False,exception=repr(exc))
        raise
    finally:
        meter['end_utc']=utc()
        save(ROOT/(stage.upper()+'.json'),meter)
        clock(stage,'checkpoint',pass_gate=meter.get('pass',False))
    print(json.dumps({'stage':stage,'summary':meter['summary'],'pass':True}),flush=True)


def controls():
    from route import catalogue,persist_route,encode,parse_entire
    from consumer import consume
    frozen()
    clock('controls','begin',science=True)
    outcomes=[]
    specifications=[('baseline',{},None),('epsilon',{'words':[[]]},None),
        ('null_size',{'tiny':[]},None),('empty_N1',{'tiny':[[1,1]]},None),
        ('singleton_N2',{'tiny':[[2,1]]},None),('empty_AeqN',{'tiny':[[3,3]]},None),
        ('boundary_A1',{'tiny':[[3,1]]},None),('cap0',{},'cap0')]
    for name,changes,special in specifications:
        clock('controls',name,science=True)
        recipe=recipe_copy(SMALL)
        recipe.update(changes)
        report=catalogue('A',recipe,cap=0 if special=='cap0' else None)
        c=persist_route(G/'controls'/name,report,recipe)
        ok=(c['well_formed_incomplete'] and c['status']=='INCOMPLETE') if special=='cap0' else c['accept']
        outcomes.append({'control':name,'pass':ok,'semantic':True,'issues':c['issues']})
        save(ROOT/'CONTROLS.json',{'complete':False,'outcomes':outcomes})
        if not ok:
            raise RuntimeError('REQUIRED_LAWFUL_CONTROL '+name)
    faults=['illegal_edge','delete_vertex','component','endpoint','path_witness',
            'inverse','omit_row','duplicate_row','empty_row','observer','verdict',
            'summary','reset_record','copy','naming']
    for name in faults+['physical_reset','physical_action','physical_order','false_completion']:
        clock('controls',name,science=True)
        if name=='false_completion':
            report=catalogue('A',SMALL,cap=0)
            report['complete']=True
        else:
            mutant={'physical_reset':'RESET','physical_action':'M1','physical_order':'M2'}.get(name)
            report=catalogue('A',SMALL,mutant=mutant,fault=None if mutant else name)
        c=persist_route(G/'controls'/name,report,SMALL)
        ok=not c['accept'] and bool(c['issues']) and c['status']=='REJECT'
        outcomes.append({'control':name,'pass':ok,'semantic':True,'issues':c['issues']})
        save(ROOT/'CONTROLS.json',{'complete':False,'outcomes':outcomes})
        if not ok:
            raise RuntimeError('REQUIRED_SEMANTIC_CONTROL '+name)
    original=encode(catalogue('A',SMALL))
    for name,raw in [('malformed',original[:-2]),('trailing',original+b'{}'),
        ('duplicate_key',b'{"complete":true,"complete":false}')]:
        clock('controls',name,science=True)
        rejected=False
        try:
            parse_entire(raw)
        except (ValueError,UnicodeError) as exc:
            rejected=True
            (G/'controls'/(name+'.failure')).write_text(repr(exc)+'\n')
        outcomes.append({'control':name,'pass':rejected,'semantic':False,'parser_only':True})
        if not rejected:
            raise RuntimeError('REQUIRED_PARSER_CONTROL '+name)
    save(ROOT/'CONTROLS.json',{'complete':True,'outcomes':outcomes,
        'lawful':len(specifications),'semantic_faults':len(faults)+4,'parser_only':3})
    clock('controls','checkpoint',pass_gate=True)


def compare(left,right,label):
    from route import parse_entire
    # Each route was sealed before any comparison. ENTIRE bytes and full objects.
    a=json.loads((G/left/'SEAL.json').read_text())
    b=json.loads((G/right/'SEAL.json').read_text())
    result=[]
    for stream in STREAMS:
        x=(G/left/(stream+'.json')).read_bytes()
        y=(G/right/(stream+'.json')).read_bytes()
        for seals,raw in [(a,x),(b,y)]:
            entry=next(t for t in seals['streams'] if t['stream']==stream)
            if len(raw)!=entry['bytes'] or hashlib.sha256(raw).hexdigest()!=entry['sha256']:
                raise RuntimeError('SEAL_CHANGED')
        # JSON scalar/list streams use full json.loads; complete report/parsed use
        # the strict entire parser. These are explicitly paid third parsed passes.
        xx=parse_entire(x) if stream in ['report','parsed','graph','observer','decision','C'] else json.loads(x)
        yy=parse_entire(y) if stream in ['report','parsed','graph','observer','decision','C'] else json.loads(y)
        equal=x==y and xx==yy
        result.append({'stream':stream,'bytes':len(x),'whole_byte_and_semantic_equal':equal})
        if not equal:
            raise RuntimeError('FULL_STREAM_COMPARISON '+stream)
    save(ROOT/(label+'.json'),{'pass':True,'left':left,'right':right,'streams':result,'utc':utc()})
    return result


def postpilot():
    from arithmetic import check
    frozen()
    clock('postpilot','begin',science=True)
    check(ROOT,write=False)
    compare('coldA','coldB','COLD_COMPARISON')
    graph_checks=[]
    for mutant in ['mutant1','mutant2']:
        for stream in ['graph','paths']:
            original=(G/'coldA'/(stream+'.json')).read_bytes()
            actual=(G/mutant/(stream+'.json')).read_bytes()
            graph_checks.append({'mutant':mutant,'stream':stream,'identical':actual==original})
            if actual!=original:
                raise RuntimeError('MUTANT_GRAPH_NOT_ORIGINAL')
    for stage in ['coldA','coldB','mutant1','mutant2']:
        if not json.loads((ROOT/(stage.upper()+'.json')).read_text()).get('pass'):
            raise RuntimeError('MISSING_FULL_GATE '+stage)
    if not json.loads((ROOT/'CONTROLS.json').read_text())['complete']:
        raise RuntimeError('INCOMPLETE_CONTROLS')
    # Independently written arithmetic uses ACTUAL full allowances already spent,
    # twice the two mains remaining, eight still UNUSED full equivalents, and all
    # remaining fixed/delivery allowances. No observed-cost refund.
    sums={}
    for unit in LIMITS:
        actual_spent=FIXED['preparation'][unit]+FIXED['controls'][unit]+4*FULL_ALLOWANCE[unit]
        remaining=2*FULL_ALLOWANCE[unit]
        reserve=8*FULL_ALLOWANCE[unit]
        total=actual_spent+2*remaining+reserve+FIXED['delivery'][unit]
        sums[unit]={'actual_spent_charged':actual_spent,'twice_remaining':2*remaining,
                    'eight_unused':reserve,'remaining_fixed_delivery':FIXED['delivery'][unit],
                    'authorization_total':total,'ceiling':LIMITS[unit]}
        if total>LIMITS[unit]:
            raise RuntimeError('PREMAIN_COMPONENT '+unit)
    save(ROOT/'PREMAIN.json',{'pass':True,'utc':utc(),'components':sums,
        'additional_unused':8,'funded_equivalents':16,'mutant_original_graph_paths':graph_checks})
    clock('postpilot','checkpoint',pass_gate=True)


def delivery():
    from arithmetic import check
    frozen()
    clock('delivery','begin')
    check(ROOT,write=False)
    compare('mainA','mainB','MAIN_COMPARISON')
    runtime=[json.loads(x) for x in (ROOT/'RUNTIME.jsonl').read_text().splitlines()]
    # This child itself is collected by its supervisor after this snapshot.
    actual={k:sum(v[k] for v in FIXED.values())+6*FULL_ALLOWANCE[k] for k in LIMITS}
    for unit in LIMITS:
        if actual[unit]>LIMITS[unit]:
            raise RuntimeError('ACTUAL_COMPONENT '+unit)
    files=[]
    total=0
    for path in sorted(G.rglob('*')):
        if path.is_file():
            raw=path.read_bytes()
            total+=len(raw)
            files.append({'path':str(path.relative_to(REPO)),'bytes':len(raw),
                          'sha256':hashlib.sha256(raw).hexdigest()})
    save(ROOT/'GENERATED_MANIFEST.json',{'files':files,'bytes':total,
        'utc':utc(),'scope':'all generated files before delivery child stdout/stderr collection'})
    save(ROOT/'RESULTS.json',{'pass':True,'utc':utc(),'actual_conservative_charged':actual,
        'measured_children_before_delivery':sum(x['measured_child_cpu'] for x in runtime),
        'children_collected_before_delivery':len(runtime),'remaining_unused_equivalents':8,
        'final_delivery_child_collection':'see RUNTIME.jsonl',
        'readable_Eye_text':False,'Eye_access':False})
    clock('delivery','checkpoint',pass_gate=True)


def prepare():
    clock('paper_and_preparation','before',science=True)
    if time.time()-BEGIN>2700:
        raise RuntimeError('PAPER_FIRST_45_MINUTES')
    names=['boot754.py','schema.py','makers.py','consumer.py','route.py','run.py',
           'arithmetic.py','THEOREM.md','PROTOCOL.md']
    pins=[]
    for name in names:
        path=ROOT/name
        raw=path.read_bytes()
        pins.append({'path':str(path.relative_to(REPO)),'bytes':len(raw),
                     'sha256':hashlib.sha256(raw).hexdigest()})
    save(ROOT/'FREEZE.json',{'start_utc':START,'freeze_utc':utc(),
        'science_cutoff_utc':'2026-11-02T00:57:00Z','hard_end_utc':'2026-11-02T01:27:00Z',
        'paper_first_45min_pass':True,'sources':pins,
        'initial_raw_git_object':'52af8b80fa82dd2cf57cba523698bf6cc1b4f86f',
        'sole_scientific_freeze':True,'recovery_gate':'98% plus certified equivalence; unchanged and unused',
        'no_scientific_outcomes_before_freeze':True})
    save(ROOT/'PREPARATION.json',{'utc':utc(),'paper_checkpoint_awake':time.time()-BEGIN,
        'static_corrections_before_sole_freeze':[
          'Draft static1 rejected loose coordinate bound; no scientific constructor was called.',
          'Draft static2 rejected scalar/byte forecast; no scientific constructor was called.',
          'Before freeze: linear bijection verifier, compact candidate encoding, no duplicate copy/reset state arrays, and composed report serialization; ALL original graph vertices/candidates/physical rows/events retained.',
          'Before freeze: graph-fault injection moved after complete physical construction to preserve original naming pairs; union-find uses integer weighted roots.',
          'Draft errors are retained; they are not passed scientific controls or amended historical budgets.'],
        'new_whole_task_ceilings':LIMITS,'preparation_pool_charged_once':FIXED['preparation'],
        'input_scope':'exact named notes/receipts and focused IDEAS/map patterns; no860/861 files or dependencies; initial rg output was verbose and later searches narrowed',
        'scientific_data':'synthetic only; no historical ignored data, no source corpora',
        'workers':1,'subagents':0,'bootstrap':'unchanged754 copied from marathon49',
        'static_failures_retained_in':'generated/logs/static*.stderr and RUNTIME.jsonl'})
    clock('paper_and_preparation','checkpoint',pass_gate=True)


mode=sys.argv[1]
if mode.startswith('child_'):
    resource.setrlimit(resource.RLIMIT_CPU,(45 if mode not in ['child_controls','child_static','child_delivery'] else 90,)*2)
    stage=mode[6:]
    if stage=='probe':
        def stop(signum,frame):
            print('COLLECTED862_SIGTERM',flush=True)
            raise SystemExit(23)
        signal.signal(signal.SIGTERM,stop)
        print('READY862',flush=True)
        signal.pause()
    elif stage.startswith('static'):
        from arithmetic import check
        print(json.dumps(check(ROOT,write=True),sort_keys=True),flush=True)
    elif stage=='controls':
        controls()
    elif stage=='postpilot':
        postpilot()
    elif stage=='delivery':
        delivery()
    elif stage=='prepare':
        prepare()
    elif stage in CATALOGUES:
        if stage.startswith('main') and not json.loads((ROOT/'PREMAIN.json').read_text()).get('pass'):
            raise RuntimeError('PREMAIN_NOT_AUTHORIZED')
        full(stage)
    else:
        raise RuntimeError('UNKNOWN_CHILD')
else:
    owned(mode)
