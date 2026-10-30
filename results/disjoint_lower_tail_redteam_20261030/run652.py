import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import sys
sys.dont_write_bytecode=True
import collections as C,datetime as DT,hashlib,importlib.util,itertools as I,json,pathlib as P,shutil,subprocess,time
from core652 import *
D=P.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated';PY='/Users/vycdev/eyeloop/venv/bin/python';START=DT.datetime.fromisoformat('2026-10-30T11:14:23+00:00')
try:os.nice(10)
except OSError:pass
STUDIES={
 '598':dict(root='/Users/vycdev/code/NoitaEyePuzzle-lane12',folder='lf4_k0_corner_rate_precision_20261030',n=256,arms=['K0','LF4_TC6'],stage='main'),
 '582':dict(root='/Users/vycdev/code/NoitaEyePuzzle',folder='queued_reader_tape_grid_20261030',n=64,arms=['K0','LF4_TC6','QT_K0_2','QT_TC6_2','QT_TC6_3'],stage='main'),
 '597':dict(root='/Users/vycdev/code/NoitaEyePuzzle-lane7',folder='qt_locked_cells_independent_replication_20261030',n=64,arms=['K0','LF4_TC6','QT_K0_2','QT_TC6_2','QT_TC6_3'],stage='main'),
 '632':dict(root='/Users/vycdev/code/NoitaEyePuzzle',folder='action_strength_dose_v2_20261030',n=512,arms=['R_6_3','R_6_3_NULL'],stage='confirmation')}
def read(p):return json.loads(P.Path(p).read_text())
def lines(p):
    with P.Path(p).open() as f:
        for x in f:
            if x.strip():yield json.loads(x)
def save(n,o,base=D):
    p=base/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+'\n')
def pin(p):
    p=P.Path(p);h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return dict(path=str(p),bytes=p.stat().st_size,sha256=h.hexdigest())
def clock(stage,delivery=False):
    used=(DT.datetime.now(DT.timezone.utc)-START).total_seconds();r=dict(stage=stage,utc=DT.datetime.now(DT.timezone.utc).isoformat(),awake_seconds=used,remaining_seconds=10800-used)
    with (D/'CLOCK.jsonl').open('a') as f:f.write(canon(r)+'\n')
    print(canon(r),flush=True)
    assert used<10800-(0 if delivery else 1200),'HARD_CAP_DELIVERY_RESERVE'
    return 10800-used
def base(s):return P.Path(STUDIES[s]['root'])/'results'/STUDIES[s]['folder']
def path(s,name):return base(s)/'generated'/STUDIES[s]['stage']/name
def selected(s):return [q for q in lines(path(s,'packets.jsonl')) if q['id'] in STUDIES[s]['arms']]
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def node(script,*args,env=None):
    e=os.environ.copy();e.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),NOITA_DATA_ROOT=str(ROOT))
    if env:e.update(env)
    subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(script),*map(str,args)],cwd=ROOT,env=e,check=True,timeout=min(1800,max(1,clock('node_before')-1200)),stdout=subprocess.DEVNULL,stderr=(G/'node.log').open('a'))
def verify_original(q):
    # Independent inverse-location physical implementation, copied and pinned.
    return module('physical652',D/'physical652.py').verify(q)
def verify_null(q,p):
    r=q['null_receipt'];perm=r['P'];assert sorted(perm)==list(range(83)) and r['proposals']==2048 and len(r['attempts'])==9 and all(1<=x<=100000 for x in r['attempts'])
    for i,(a,b) in enumerate(zip(p['S'],q['S'])):
        assert C.Counter(a)==C.Counter(b) and all(x!=y for x,y in zip(b,b[1:]))
        opening=max(lcp(a,s) for j,s in enumerate(p['S']) if i!=j);assert a[:opening+1]==b[:opening+1]
    for h in p['H']:
        for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):assert q['S'][i][start:start+h['length']]==[perm[x] for x in p['S'][i][start:start+h['length']]]
def auth():
    clock('stage1_auth_before');G.mkdir(exist_ok=True)
    for name in ('tmp','cache'): (G/name).mkdir(exist_ok=True)
    receipts={};design={}
    for s,d in STUDIES.items():
        b=base(s);manifest=read(b/'GENERATED_MANIFEST.json')['files'];receipt=[]
        # Authenticate committed compact receipts against each archive's HEAD.
        compact=['GENERATED_MANIFEST.json','REPRODUCE.md','MAIN_CHECKPOINT.json' if s!='632' else 'CONFIRMATION_CHECKPOINT.json']
        compact+=['INPUT_AUDIT.json'] if s=='597' else ['INPUTS.json'] if s!='632' else ['DELIVERY_INPUT_AUDIT.json','AUTHENTICATION_621.json']
        for n in compact:
            p=b/n;raw=subprocess.check_output(['git','show','HEAD:'+str(p.relative_to(P.Path(d['root'])))],cwd=d['root']);assert raw==p.read_bytes(),('uncommitted receipt',s,n);receipt.append(pin(p))
        for n in ('jobs.json','packets.jsonl','scores.json' if s=='597' else 'scores.jsonl'):
            p=path(s,n);rel=str(p.relative_to(b)) if s=='597' else str(p.relative_to(P.Path(d['root'])))
            entries=[x for x in manifest if x['path']==rel];assert len(entries)==1,(s,rel)
            x=entries[0];a=pin(p);assert a['bytes']==x['bytes'] and a['sha256']==x['sha256'],(s,n);receipt.append(a)
        qs=selected(s);jobs=read(path(s,'jobs.json'));ts=jobs['trials'] if s=='597' else list(dict.fromkeys(j['trial'] for j in jobs if j['id'] in d['arms'] or (s=='632' and j['id']=='R_6_3')))
        assert len(ts)==d['n'] and len(set(ts))==len(ts)
        by={(q['trial'],q['id']):q for q in qs};assert len(by)==len(qs)
        expected=[(t,a) for t in ts for a in d['arms']];missing=[x for x in expected if x not in by];assert not missing,missing
        scores=read(path(s,'scores.json')) if s=='597' else list(lines(path(s,'scores.jsonl')));scoreby={(q['trial'],q['id']):q for q in scores}
        for t in ts:
            pairs=[by[t,a] for a in d['arms']];assert len({q['source_hash'] for q in pairs})==1 and len({canon(q['book']) for q in pairs})==1
            assert all(q['language']==('en' if t%9<3 else 'fi') and q['stage']==d['stage'] and q['book']['language']==q['language'] for q in pairs)
            for q in pairs:
                assert bool(q['control'])==(q['id'].endswith('_NULL'))
                if q['control']:assert q['parent_id']=='R_6_3'
                old=scoreby[t,q['id']]
                for k in ('language','book'):assert q[k]==old[k]
        design[s]=dict(arms=d['arms'],trials=ts,books=sorted({q['book']['id'] for q in qs}),expected_carriers=len(expected),languages=dict(C.Counter(q['language'] for q in qs)),book_allocations={a:dict(C.Counter(str(q['book']['id']) for q in qs if q['id']==a)) for a in d['arms']},missing=missing,FAIL=[(q['trial'],q['id']) for q in qs if q.get('FAIL')])
        receipts[s]=dict(files=receipt,archive_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=d['root'],text=True).strip(),status='PASS',identities=len(qs),excluded='all pilot/selection and nonincluded arms; 621 never opened')
    # Exact pinned593 definition closure; no historical Eye packet is read.
    p638=ROOT/'results/disjoint_component_eye_reading_20261030';p593=ROOT/'results/disjoint_filter_independent_replication_20261030'
    pin638=read(p638/'INPUTS.json')['files'];f593=read(p593/'FREEZE.json');defs=[]
    for n in ('PROTOCOL.json','FREEZE.json','MAIN_ROWS.json','EXPECTED_FIXTURES.json'):
        p=p593/n;x=next(x for x in pin638 if x['path']==str(p.relative_to(ROOT)));a=pin(p);assert a['sha256']==x['sha256'];defs.append(a)
    for x in f593['files']:
        p=ROOT/x['path'];a=pin(p);expected=x['sha256']
        if p.name=='worker593.cjs':expected=f593.get('post_run_whitespace_only',{}).get('sha256',expected)
        assert a['sha256']==expected,(p,expected,a['sha256']);defs.append(a)
    save('INPUTS.json',dict(studies=receipts,definitions=defs,total_expected=2176,no_eye_access=True,duplicate_check='IDEAS/map targeted lower-tail/disjoint queries: prior638/593 definitions and component work; no exact four-archive lower-tail census found'))
    save('DESIGN.json',design)
    shutil.copyfile(P.Path(STUDIES['632']['root'])/'results/action_strength_dose_v2_20261030/reused611/second599.py',D/'physical652.py')
    save('PROTOCOL.json',dict(start_utc=START.isoformat(),cap_seconds=10800,delivery_reserve_seconds=1200,design=design,posthoc=True,pilot='first four balanced blocks per study, all included arms, included in census',runtime='twice entire census including all verification/replay/report costs plus reserve must be <=5400 seconds and remaining hard cap',definitions='A every unordered arrow; B >=2 distinct canonical windows; F disjoint half-open intervals in EVERY shared body; all83 labels, loops, isolates',joint='18/13/69/119/25, known closure, zero triangle conflicts; offset report only',inference='descriptive; no family prevalence/separation gate, weights, bits, card change, causal interpretation or Eye p value',bootstrap=dict(seed=652000001,reps=2000,unit='whole paired block within fixed language/book allocation'),validation='every graph/array recount; slow discovery and alternative floor path at least16 distinct balanced blocks/study/all arms; full seed regeneration8 balanced blocks/study in owned mirror'))
    clock('stage1_auth_checkpoint')
def balanced_trials(s,n):
    ts=read(D/'DESIGN.json')[s]['trials'];en=[t for t in ts if t%9<3][:n//2];fi=[t for t in ts if t%9>=3][:n//2];return [t for pair in zip(en,fi) for t in pair]
def prep_replay(s):
    # Recreate the exact named dependency closure in an owned mirror, read-only originals.
    d=STUDIES[s];srcroot=P.Path(d['root']);dest=G/'replay'/s/'vendor';b=base(s);folder=P.Path('results')/d['folder'];files=set()
    if s=='597':
        for x in read(ROOT/'results/queued_reader_tape_grid_20261030/INPUTS.json')['files']:files.add(x['path'])
        for n in ('generate597.cjs','source597.cjs','encoder597.cjs'):files.add(str(folder/n))
    else:
        io=read(path(s,'packets.jsonl.IO.json'));io=io['files'] if isinstance(io,dict) else io
        for p in io:
            p=P.Path(p)
            if p.is_relative_to(srcroot) and '/generated/'+d['stage']+'/' not in str(p):files.add(str(p.relative_to(srcroot)))
        worker='worker621.cjs' if s=='632' else 'worker582.cjs'
        files.add(str(folder/worker))
        if s in ('582','598'):
            files.add(str(folder/'machines582.cjs'));files.add(str(folder/'INPUTS.json'))
    copied=[]
    for rel in sorted(files):
        p=srcroot/rel
        if not p.exists():p=ROOT/rel
        assert p.exists(),('missing named replay dependency',s,rel)
        target=dest/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target);copied.append(dict(source=str(p),relative=rel,**{k:v for k,v in pin(p).items() if k!='path'}))
    save('COPIED_CLOSURE.json',copied,G/'replay'/s);return dest,folder
def replay(s,n,tag):
    clock('seed_'+s+'_'+tag+'_before');dest,folder=prep_replay(s);out=G/'replay'/s/tag;out.mkdir(parents=True);ts=balanced_trials(s,n);jobs=read(path(s,'jobs.json'))
    if s=='597':job=dict(trials=ts,stage='main')
    else:job=[j for j in jobs if j['trial'] in ts and j['id'] in (['R_6_3'] if s=='632' else STUDIES[s]['arms'])]
    save('jobs.json',job,out);target=out/'packets.jsonl';worker=dest/folder/('generate597.cjs' if s=='597' else 'worker621.cjs' if s=='632' else 'worker582.cjs')
    e=dict(EDIT_NAMESPACE='632000000' if s=='632' else '597000000' if s=='597' else '582000000',NOITA_DATA_ROOT=str(dest/folder/'generated/public') if s=='632' else str(dest))
    # Strict historical worker read allowlists require the job inside its mirrored directory.
    mirrorjob=worker.parent/('jobs652_'+tag+'.json');shutil.copyfile(out/'jobs.json',mirrorjob)
    if s=='598':
        node('-e',"require(process.argv[1]).run(process.argv[2],process.argv[3],process.argv[4],false)",worker,mirrorjob,target,START.timestamp()+9600,env=e)
    else:node(worker,mirrorjob,target,*([] if s=='597' else [START.timestamp()+9600]),env=e)
    old={(q['trial'],q['id']):q for q in selected(s) if q['trial'] in ts};count=chars=nulls=0;packets=[];by={}
    for q in lines(target):
        if q['id'] not in STUDIES[s]['arms']:continue
        key=q['trial'],q['id'];assert canon(q)==canon(old[key]),('seed packet',s,key)
        if q['control']:verify_null(q,by[q['trial'],q['parent_id']]);nulls+=1
        else:by[key]=q;chars+=verify_original(q)
        packets.append(q);count+=1
    assert count==n*len(STUDIES[s]['arms'])
    save('RECEIPT.json',dict(status='PASS',blocks=n,trials=ts,packets=count,physical_characters=chars,null_constraints=nulls,shared_source='exact original source factory/seed/book law; deterministic reconstruction, not independently generated source'),out)
    return packets
def controls():
    clock('stage2_controls_before');design=read(D/'DESIGN.json')
    expected=dict(tiny={'empty':[1,1,1],'overlap':[2,2,1],'endpoint':[2,2,2],'one_shared_overlap':[2,2,1],'one_shared_disjoint':[2,2,2],'different_bodies':[2,2,2],'duplicate':[2,1,1],'reversed':[2,1,1],'loop':[1,1,1]},carriers={'hand':[4,4,1],'guaranteed':[42,42,42],'cross':[48,48,48]},states=['COMPLETE','FAILED_CONTROL','UNPOWERED_RUNTIME','TIME_LIMIT','INPUT_MISSING','INPUT_FAIL'],intervention='nine-body hand carrier changes A/B/F through real discovery, writers and bootstrap; retain lowF in serialized output',harness_rows=2176)
    save('EXPECTED_CONTROLS.json',expected)
    def h(i=0,j=1,a=0,b=0,edge=(0,1)):return dict(i=i,j=j,start=a,other_start=b,length=10,arrows=[list(edge)])
    tiny=dict(empty=[],overlap=[h(),h(a=5,b=5)],endpoint=[h(),h(a=10,b=10)],one_shared_overlap=[h(),h(j=2,a=5)],one_shared_disjoint=[h(),h(j=2,a=10)],different_bodies=[h(),h(i=2,j=3)],duplicate=[h(),h()],reversed=[h(),h(i=1,j=0)],loop=[h(edge=(7,7))]);got={}
    for name,H in tiny.items():
        g=graph(H);assert g==literal(H);v=[g[t]['component'] for t in AXES];assert v==expected['tiny'][name],(name,v)
        perm=[dict(x,arrows=[[(19*a+7)%83,(19*b+7)%83] for a,b in x['arrows']]) for x in H];assert [graph(perm)[t]['component'] for t in AXES]==v
        got[name]=v
    assert graph(tiny['overlap'],'overlap')['F']['component']!=1
    assert graph(tiny['duplicate'],'duplicate')['B']['component']!=1
    assert bfs(set(),True)!=bfs(set()) and max(map(len,bfs(set(),True)),default=0)!=1
    node(ROOT/'results/disjoint_component_eye_reading_20261030/fixtures638.cjs',G/'carriers.json');carriers=read(G/'carriers.json');cg={}
    for name,q in carriers.items():
        g=graph(q['H']);assert g==literal(q['H']);assert [g[t]['component'] for t in AXES]==expected['carriers'][name]
        # Expected large connected vertex sets follow directly from register geometry.
        expected_nodes=list(range(4)) if name=='hand' else list(range(41,83)) if name=='guaranteed' else list(range(48))
        assert max(g['A']['groups'],key=len)==expected_nodes,(name,g['A']['groups'])
        if name=='hand':assert g['F']['edges']==[]
        cg[name]=g
    # Balanced published638 synthetic rows, authenticated by its generated manifest.
    b638=P.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/disjoint_component_eye_reading_20261030');p=b638/'generated/main/packets.jsonl';m=read(ROOT/'results/disjoint_component_eye_reading_20261030/GENERATED_MANIFEST.json')['files'];x=next(x for x in m if x['path'].endswith('/main/packets.jsonl'));a=pin(p);assert a['sha256']==x['sha256'] and a['bytes']==x['bytes']
    old={}
    for arm in ('DICE24','K0'):
        for r in read(ROOT/f'results/disjoint_component_eye_reading_20261030/ROWS_{arm}.json'):old[r['trial'],arm]=r
    selected_q=[];counts=C.Counter();trials=set()
    for q in lines(p):
        if q['id'] not in ('DICE24','K0'):continue
        if q['trial'] not in trials and counts[q['language']]<4:trials.add(q['trial']);counts[q['language']]+=1
        if q['trial'] in trials:selected_q.append(q)
    assert len(selected_q)==16
    for q in selected_q:
        g=graph(q['H']);assert g==literal(q['H']);r=old[q['trial'],q['id']];assert all(g[t]['component']==r[t]['component'] for t in AXES)
        f=floors(q['S'],q['H']);assert all(f[k]==r[k] for k in ('passages','extras','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','J5'))
    # Use real canonical discovery for deterministic nine-body planted effect.
    lengths=[98,102,117,101,136,123,118,119,113]
    import random
    rng=random.Random(65298)
    S=[[rng.randrange(4,83) for t in range(n)] for i,n in enumerate(lengths)]
    for i in (0,1):S[i][:36]=[2*i+t%2 for t in range(36)]
    q=dict(study='598',id='K0',trial=design['598']['trials'][0],language='en',book={'id':1400,'language':'en'},source_hash='CONTROL',control=False,S=S,H=[])
    (G/'intervention_input.jsonl').write_text(canon(q)+'\n')
    node(D/'discover652.cjs',G/'intervention_input.jsonl',G/'intervention_detected.jsonl')
    q['H']=next(lines(G/'intervention_detected.jsonl'))['H'];plant=measure(q,'598');assert plant['F']<=3 and plant['A']>=4
    # Install the same short motif in body8 and ensure its discovery is visible.
    # A changed ninth body must change discovery, through the actual IO function.
    node(D/'discover652.cjs',G/'intervention_input.jsonl',G/'intervention_changed.jsonl','sensitivity')
    changed=next(lines(G/'intervention_changed.jsonl'))['H']
    assert changed!=q['H'] and any(h['j']==8 for h in changed)
    rows=[]
    for s,d in design.items():
        for t in d['trials']:
            for arm in d['arms']:
                r=json.loads(canon(plant));r.update(study=s,trial=t,id=arm,language='en' if t%9<3 else 'fi',book={'id':d['books'][t%len(d['books'])]})
                r['floors']['J5']=False;rows.append(r)
    assert len(rows)==2176
    harness=[]
    for status in expected['states']:
        rr=json.loads(canon(rows))
        if status=='INPUT_MISSING':rr[0]['status']='MISSING'
        if status=='INPUT_FAIL':rr[1]['status']='FAIL'
        dest=G/'harness'/status;t,b=writers(rr,design,dest,status,reps=100)
        for s,d in design.items():
            for arm in d['arms']:assert t[s][arm]['J5']['valid']==0 and t[s][arm]['J5']['A']['mean'] is None
        # Serialized tables and bootstrap are canonical round-trip stable.
        assert canon(t)==canon(read(dest/'TABLES.json')) and canon(b)==canon(read(dest/'BOOTSTRAP.json'))
        assert read(dest/'STATUS.json')['status']==status and status in (dest/'TABLE.md').read_text()
        harness.append(dict(status=status,rows=len(rr),markdown_sha256=pin(dest/'TABLE.md')['sha256']))
    # Deliberate lowF survives complete actual measurement/report path; another
    # serialized full-size dataset changes F to 83, so writers must detect it.
    high=json.loads(canon(rows))
    for r in high:r['F']=83
    ht,_=writers(high,design,G/'harness/high_F',reps=100)
    low=read(G/'harness/COMPLETE/TABLES.json')
    assert low['598']['K0']['ALL']['F_le3']==256 and ht['598']['K0']['ALL']['F_le3']==0
    save('CONTROLS.json',dict(status='PASS',tiny=got,carrier_graphs=cg,archived638=dict(blocks=8,carriers=16,manifest=a,balanced=counts,all_graphs_and_floors='PASS'),actual_mutants_caught=['overlap','duplicate-as-independent','isolate-removal'],ninth_body_sensitivity='PASS',full_size_real_writers=harness,low_F_intervention=dict(A=plant['A'],B=plant['B'],F=plant['F'],passages=plant['floors']['passages'],low_count=256,high_count=0),fixes=1))
    save('FREEZE.json',dict(utc=DT.datetime.now(DT.timezone.utc).isoformat(),files=[pin(p) for p in sorted(D.iterdir()) if p.suffix in ('.py','.cjs') or p.name in ('PROTOCOL.json','DESIGN.json','EXPECTED_CONTROLS.json')]))
    clock('stage2_controls_checkpoint')
def discover_check(qs,tag):
    inp=G/(tag+'_input.jsonl');out=G/(tag+'_discovery.jsonl')
    inp.write_text(''.join(canon({k:q[k] for k in ('study','id','trial','S')})+'\n' for q in qs));node(D/'discover652.cjs',inp,out)
    for q,z in zip(qs,lines(out)):assert q['H']==z['H'],('literal discovery',q['study'],q['id'],q['trial'])
    assert sum(1 for _ in lines(out))==len(qs)
def check_packet(q,s,slow=False):
    assert graph(q['H'])==literal(q['H']),('graph disagreement',s,q['id'],q['trial'])
    f=floors(q['S'],q['H'])
    if slow:
        g=floors(q['S'],q['H'],True);assert f==g,('floor disagreement',s,q['id'],q['trial'],f,g)
    # Recount every raw arrow, length, opening, strength and equality from arrays.
    for h in q['H']:
        i,j,a,b,n=window(h);x=q['S'][i][a:a+n];y=q['S'][j][b:b+n]
        assert len(x)==len(y)==n>=24 and len(set(x))==len(set(y))
        assert sorted(map(list,dict(zip(x,y)).items()))==h['arrows']
        assert h['distinct']==len(set(x)) and h['strength']==n-len(set(x))>=3 and h['literal_equalities']==sum(a==b for a,b in zip(x,y))<=n/4
        assert h['end']==a+n and h['other_end']==b+n and h['offset']==b-a
    return f
def pilot():
    clock('stage3_pilot_before');assert read(D/'CONTROLS.json')['status']=='PASS';design=read(D/'DESIGN.json');timing={};allrows=[];qsall=[];regenerated=[]
    for s,d in design.items():
        ts=balanced_trials(s,4);qs=[q|dict(study=s) for q in selected(s) if q['trial'] in ts];t=time.monotonic();rows=[];by={};chars=nulls=0
        for q in qs:
            if q['control']:verify_null(q,by[q['trial'],q['parent_id']]);nulls+=1
            else:by[q['trial'],q['id']]=q;chars+=verify_original(q)
            check_packet(q,s,True);rows.append(measure(q,s))
        measure_seconds=time.monotonic()-t;t=time.monotonic();discover_check(qs,'pilot_'+s);slow_seconds=time.monotonic()-t
        t=time.monotonic();reg=replay(s,4,'pilot');seed_seconds=time.monotonic()-t
        for a,b in zip(reg,[q for q in qs if q['id'] in d['arms']]):assert measure(a,s)==measure(b,s)
        timing[s]=dict(blocks=4,carriers=len(qs),measure_seconds=measure_seconds,slow_discovery_seconds=slow_seconds,regeneration_seconds=seed_seconds,physical_characters=chars,null_constraints=nulls,trials=ts);allrows+=rows;qsall+=qs
        clock('stage3_pilot_'+s+'_checkpoint')
    t=time.monotonic();writers(allrows,design,G/'pilot_report');report_seconds=time.monotonic()-t
    # Measurement includes both graph engines, raw checks, physical/null and slow
    # floors: use it conservatively for two complete census passes. Discovery
    # and source regeneration are budgeted separately for their full audits.
    scientific=0
    for s,d in design.items():
        z=timing[s];rate=z['measure_seconds']/z['carriers'];scientific+=rate*d['expected_carriers']*2+z['slow_discovery_seconds']*4+z['regeneration_seconds']*2
    forecast=2*(scientific+report_seconds*4)+1200
    remaining=clock('stage3_forecast');status='PASS' if forecast<=5400 and forecast<remaining else 'UNPOWERED_RUNTIME'
    save('PILOT.json',dict(status=status,exposed=True,in_final_census=True,timing=timing,report_seconds=report_seconds,doubled_entire_forecast_including_reserve_seconds=forecast,remaining_seconds=remaining,formula='2*(2 full physical+both graph/floor/raw measurement passes + 16block slow discovery + 8block seed replay + four full writer costs)+1200',tail_gate=None))
    save('pilot_rows.json',allrows,G);clock('stage3_pilot_checkpoint')
def census():
    clock('stage4_census_before');assert read(D/'PILOT.json')['status']=='PASS';design=read(D/'DESIGN.json');rows=[];checks={}
    for s,d in design.items():
        clock('stage4_'+s+'_before');qs=selected(s);by={};chars=nulls=0;rr=[]
        for q in qs:
            if q.get('FAIL'):
                rr.append(measure(q,s));continue
            if q['control']:verify_null(q,by[q['trial'],q['parent_id']]);nulls+=1
            else:by[q['trial'],q['id']]=q;chars+=verify_original(q)
            check_packet(q,s);r=measure(q,s);rr.append(r)
        for t in d['trials']:
            for arm in d['arms']:
                if not any(r['trial']==t and r['id']==arm for r in rr):rr.append(dict(study=s,id=arm,trial=t,language='en' if t%9<3 else 'fi',status='MISSING'))
        save('rows_'+s+'.json',rr,G);rows+=rr;checks[s]=dict(status='PASS',carriers=len(rr),physical_characters=chars,null_constraints=nulls,every_graph_both_engines=True,every_raw_arrow_and_array=True)
        clock('stage4_'+s+'_checkpoint')
    assert len(rows)==2176
    t,b=writers(rows,design,G/'census_report');save('CENSUS.json',dict(status='MEASURED',checks=checks,rows=2176));clock('stage4_census_checkpoint')
def validation():
    clock('stage5_validation_before');design=read(D/'DESIGN.json');audit={};full=[]
    for s,d in design.items():
        clock('stage5_'+s+'_before');rows=read(G/('rows_'+s+'.json'));lookup={(r['trial'],r['id']):r for r in rows};qs=selected(s);ts=balanced_trials(s,16);slow=[]
        for q in qs:
            # Second pass starts from the saved packets; independently recount
            # every graph and every raw array, then compare complete own rows.
            if q.get('FAIL'):continue
            check_packet(q,s,q['trial'] in ts);new=measure(q,s);assert new==lookup[q['trial'],q['id']],('saved-row',s,q['id'],q['trial'])
            if q['trial'] in ts:slow.append(q|dict(study=s))
        discover_check(slow,'validation_'+s);assert len(slow)==16*len(d['arms'])
        regen=replay(s,8,'validation')
        for q in regen:assert measure(q,s)==lookup[q['trial'],q['id']]
        audit[s]=dict(status='PASS',every_saved_graph_and_raw_array=len(qs),slow_distinct_balanced_blocks=16,slow_carriers=len(slow),slow_trials=ts,seed_blocks=8,seed_packets=len(regen),complete_packets_maps_rows='exact',source_independence='shared original factory and source pins; seed regeneration, not independent source generation');full+=rows
        clock('stage5_'+s+'_checkpoint')
    # Actual writers rebuild canonically into a newly empty directory.
    writers(full,design,G/'empty_rebuild')
    rebuild={}
    for n in ('TABLES.json','BOOTSTRAP.json','TABLE.md','STATUS.json'):
        a=G/'census_report'/n;b=G/'empty_rebuild'/n;assert a.read_bytes()==b.read_bytes(),n;rebuild[n]=pin(b)
    save('VALIDATION.json',dict(status='PASS',studies=audit,empty_rebuild=rebuild,independent_source_generation=False,all_disagreements=0))
    # Compact full distributions, anatomy, coordinate ranks and contrasts remain
    # per study; retain all zero/undefined book/language/joint strata.
    t=read(G/'census_report/TABLES.json');b=read(G/'census_report/BOOTSTRAP.json')
    for s in design:
        save('TABLES_'+s+'.json',t[s]);save('CONTRASTS_'+s+'.json',b['studies'][s])
        compact=[]
        for r in full:
            if r['study']!=s:continue
            z={k:r[k] for k in ('study','id','trial','language','book','status','A','B','F','floors') if k in r}
            z['packet_row_sha256']=hashlib.sha256(canon(r).encode()).hexdigest();compact.append(z)
        save('ROWS_'+s+'.json',compact)
    shutil.copyfile(G/'census_report/TABLE.md',D/'TABLE.md');save('COMPLETION.json',dict(status='COMPLETE',carriers=2176,readable_unknown_text=False,no_eye_access=True,utc=DT.datetime.now(DT.timezone.utc).isoformat()))
    clock('stage5_validation_checkpoint')
if __name__=='__main__':globals()[sys.argv[1]]()
