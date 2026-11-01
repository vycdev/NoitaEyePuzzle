import os,sys,signal,faulthandler
print('ENTRY work814 '+sys.argv[1],flush=True); signal.alarm(0); faulthandler.enable()
from pathlib import Path
D=Path(__file__).resolve().parent; ROOT=D.parents[1]; G=D/'generated'
for k in ('TMPDIR','TMP','TEMP'): os.environ[k]=str(G/'tmp')
os.environ['XDG_CACHE_HOME']=str(G/'cache'); sys.path.insert(0,str(D))
import time,json,hashlib,datetime,copy,collections
stage=sys.argv[1]
if stage=='lifecycle':
    signal.signal(signal.SIGTERM,lambda *_:sys.exit(0)); print('READY',flush=True); signal.pause(); sys.exit(1)
import primary as P,independent as Q,fixtures as F
BOOT_CPU=time.process_time()
G.mkdir(exist_ok=True); (G/('entry_'+stage)).write_text('ready\n')
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def canon(x): return json.dumps(x,sort_keys=True,separators=(',',':'))
def write(name,x): (D/name).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def pins(): return {n:digest(D/n) for n in ('primary.py','independent.py','fixtures.py','work.py','runner.py','CONTRACT.md','PROOF.md')}
def read(n): return json.loads((D/n).read_text())
def checkpoint(name,**kw):
    with (D/'CLOCK.jsonl').open('a') as f: f.write(canon(dict(stage=name,utc=now(),worker_cpu=time.process_time(),**kw))+'\n')
def render(packet,label):
    fields={'label':label,'status':packet.get('status','MISSING'),'object_sha256':hashlib.sha256(canon(packet).encode()).hexdigest(),
      'maximal':len(packet.get('ordered_maximal',[])),'raw':len(packet.get('windows',[])),
      'raw_closures':len(packet.get('raw_closures',[])),'merged_closures':len(packet.get('merged_closures',[]))}
    return '\n'.join(k+'\t'+str(v) for k,v in sorted(fields.items()))+'\n'
def route(b,L,R,a=None,p=None,n=None,tamper=False):
    a=P.annotate(b) if a is None else a; p=P.observe(a,L,R) if p is None else p; n=P.named(b,p) if n is None else n
    # Actual serialization before checker, then actual report/parser path.
    a,p,n=json.loads(canon([a,p,n])); label=Q.check(b,L,R,a,p,n)
    text=render(p,label)
    if tamper: text=text.replace('raw\t','raw\t999',1)
    final=Q.check(b,L,R,a,p,n,text)
    if final!=label: text=render(p,final)
    assert Q.report(p,final)==text
    return dict(label=final,annotation=a,object=p,labels=n,report=text)
def central(p): return [w for w in p['windows'] if w[2]==0]
def mutated_annotation(b,kind):
    a=P.annotate(b)
    if kind in ('forward','inverse'):
        for z in a['records']: z['conflicts']=[c for c in z['conflicts'] if c[2]!=('F' if kind=='forward' else 'I')]
    elif kind=='spurious':
        z=next(z for z in a['records'] if z['pair']==[0,1] and z['d']==0); z['conflicts'].append([0,2,'F'])
    elif kind=='prefix':
        a['cuts']=[0]*len(b)
        for z in a['records']: z['domain']=z['raw'].copy()
    return a

def preflight():
    rows=[]; full=[]; fixtures={x['id']:x for x in F.hand()}
    def run(fid,mut=None,ann=None,packet=None,named=None,tamper=False,expect='ANNOTATION_SUFFICIENT'):
        f=fixtures[fid]; b=f['bodies']; L=f['L']; R=f['R']; a=P.annotate(b) if ann is None else ann
        p=P.observe(a,L,R,mut) if packet is None else packet
        r=route(b,L,R,a,p,named,tamper); full.append(dict(id=fid,mutation=mut,result=r))
        rows.append(dict(id=fid,mutation=mut or ('report' if tamper else 'supplied' if any(x is not None for x in (ann,packet,named)) else 'legal'),label=r['label'],expected=expect))
        assert r['label']==expect, rows[-1]
        return r
    packets={}
    for fid in fixtures: packets[fid]=run(fid)['object']
    # Exact native threshold companions, checking the actual zero-offset decision.
    for fid,yes in [('length23',False),('length24',True),('richness2',False),('richness3',True),('literal6',True),('literal7',False)]:
        assert bool(central(packets[fid]))==yes, fid
        p=copy.deepcopy(packets[fid]); n=len(fixtures[fid]['bodies'][0]); w=[0,1,0,0,n]
        if yes: p['windows'].remove(w)
        else: p['windows'].append(w)
        run(fid,packet=p,expect='FAILED_CONTROL')
    for fid in ('forward','inverse'): run(fid,ann=mutated_annotation(fixtures[fid]['bodies'],fid),expect='FAILED_CONTROL')
    run('bijection',ann=mutated_annotation(fixtures['bijection']['bodies'],'spurious'),expect='FAILED_CONTROL')
    for fid,mut in [('pair_count','pair_count'),('predecessor_outside','predecessor_outside'),('filter_order','filter_first')]:
        r=run(fid,mut=mut,expect='FAILED_CONTROL'); assert r['object']!=packets[fid]
    run('prefix_trim',ann=mutated_annotation(fixtures['prefix_trim']['bodies'],'prefix'),expect='FAILED_CONTROL')
    # Prefix cut supplied correctly, but its independent authentication mask is corrupted.
    a=P.annotate(fixtures['prefix_trim']['bodies']); a['prefix'][0][2][0]=0
    run('prefix_trim',ann=a,expect='FAILED_CONTROL')
    assert packets['terminal_cut']['G']['cuts']==[0,2] and not packets['terminal_cut']['windows']
    assert packets['three_prefix']['G']['cuts']==[0,2,3]
    assert not packets['empty']['ordered_maximal'] and not packets['one_empty']['ordered_maximal']
    # Adjacent-double general-string fixture makes truly touching maximal intervals.
    assert central(packets['touching_general'])==[[0,1,0,0,1],[0,1,0,1,2]]
    assert [0,1,0,0,1] in packets['touching_general']['G']['unions']
    assert [0,1,0,1,2] in packets['touching_general']['G']['unions']
    p=copy.deepcopy(packets['touching_general']); p['G']['unions']=[w for w in p['G']['unions'] if w[2]!=0]+[[0,1,0,0,2]]
    run('touching_general',packet=p,expect='FAILED_CONTROL')
    assert packets['forward']['raw_closures']
    p=copy.deepcopy(packets['forward']); p['raw_closures']=[]; run('forward',packet=p,expect='FAILED_CONTROL')
    for field in ('ordered_maximal','ordered_filtered','windows'):
        p=copy.deepcopy(packets['bijection']); p[field]=[]; run('bijection',packet=p,expect='FAILED_CONTROL')
    for field in ('edges','components'):
        p=copy.deepcopy(packets['bijection']); p['G'][field]=[]; run('bijection',packet=p,expect='FAILED_CONTROL')
    b=fixtures['bijection']['bodies']; p=packets['bijection']; n=P.named(b,p); n['maps'][0][1][0][1]+=1
    run('bijection',named=n,expect='FAILED_CONTROL')
    n=P.named(b,p); n['dictionaries'][0][0][1]+=1; run('bijection',named=n,expect='FAILED_CONTROL')
    for status in ('UNKNOWN','AT_LEAST'):
        p=copy.deepcopy(packets['bijection']); p['status']=status; run('bijection',packet=p,expect='INPUT_LIMITED')
    p=copy.deepcopy(packets['bijection']); del p['raw_closures']; run('bijection',packet=p,expect='INPUT_LIMITED')
    run('bijection',tamper=True,expect='FAILED_CONTROL')
    # Redundant conflict(0,4) is not binding; deletion must NOT claim interval sensitivity.
    b=fixtures['redundant']['bodies']; a=P.annotate(b)
    z=next(z for z in a['records'] if z['pair']==[0,1] and z['d']==0); z['conflicts'].remove([0,4,'F'])
    p=P.observe(a,1,0); assert p==packets['redundant']
    run('redundant',ann=a,expect='FAILED_CONTROL')
    rows.append(dict(id='redundant_semantics',label='NO_CHANGE',expected='NO_CHANGE',sensitivity_credit=False))
    # Whole-annotation counterexample after omission of just previous pointers.
    x=fixtures['no_repeat']['bodies']; y=fixtures['bijection']['bodies']
    ax=P.annotate(x); ay=P.annotate(y); del ax['previous']; del ay['previous']
    assert ax==ay and packets['no_repeat']!=packets['bijection']
    b2=fixtures['renaming']['bodies']; assert P.annotate(b2)==P.annotate(y)
    assert packets['renaming']==packets['bijection'] and P.named(b2,packets['renaming'])!=P.named(y,packets['bijection'])
    a=[0,1,2,0,1,0]; b=[0,1,2,0,2,0]
    bits=lambda s:[int(x in s[:p]) for p,x in enumerate(s)]
    assert bits(a)==bits(b) and 4-len(set(a[2:6]))==1 and 4-len(set(b[2:6]))==2
    write('COUNTEREXAMPLES.json',dict(omit_previous=dict(pairs=[x,y],shared_annotation=ax,outputs=[packets['no_repeat'],packets['bijection']]),
       ever_repeated=dict(strings=[a,b],shared_bits=bits(a),interval=[2,6],richness=[1,2]),
       names=dict(pairs=[y,b2],annotation_equal=True,positional_equal=True,numerical_maps_equal=False)))
    # All declared result labels use the actual renderer/parser schema; not scientific wins.
    labels=['ANNOTATION_SUFFICIENT','SCOPED_SUFFICIENCY','ANNOTATION_COUNTEREXAMPLE','PROOF_PARTIAL','INPUT_LIMITED','FAILED_CONTROL','CONTROL_ORDER_MISSED','INSTRUMENT_WEAK','PILOT_TOO_SLOW']
    for label in labels: assert render(packets['bijection'],label)==Q.report(packets['bijection'],label)
    attempt=1+len(list(G.glob('controls_attempt_*.json')))
    (G/f'controls_attempt_{attempt}.json').write_text(canon(full)+'\n')
    write('CONTROLS.json',dict(utc=now(),attempt=attempt,pass_=True,rows=rows,legal=len(fixtures),
        rejection_rows=sum(r['label'] in ('FAILED_CONTROL','INPUT_LIMITED') for r in rows),
        required_late_controls=0,algebraic69_claim=False,labels_rendered=labels,cold_worker_import_cpu=BOOT_CPU))
    write('PREFLIGHT_SEAL.json',dict(utc=now(),pins=pins(),controls_sha256=digest(D/'CONTROLS.json'),attempt=attempt))

def freeze():
    assert not (D/'FREEZE.json').exists(), 'never overwrite initial freeze'
    ns=[1,3,6,12,24,48]; assert len(F.domain())==sum(ns)==94
    source_paths=[
      'notes/HISTOGRAM_SEGMENTATION_WITNESS_20261101.md','notes/NATIVE_SEGMENTATION_REDTEAM_20261101.md',
      'results/histogram_segmentation_witness_20261101/CONTRACT.md','results/histogram_segmentation_witness_20261101/FREEZE.json',
      'results/histogram_segmentation_witness_20261101/PROOF.md','results/histogram_segmentation_witness_20261101/REPRODUCE.md',
      'results/histogram_segmentation_witness_20261101/WITNESSES.json','results/key_selected_return_20261031/boot754.py']
    write('ACCESS.json',dict(utc=now(),pins={n:digest(ROOT/n) for n in source_paths},
       exposure='805/810 outcomes,notes,proofs,committed exact recipes;805 observer read for context but no code reused. Implementation separation only; no outcome blinding. IDEAS/map consulted, never modified. No811/813 dependency.',
       forbidden_access=False,ignored_historical_inputs=False))
    write('FREEZE.json',dict(step=814,start='2026-11-01T09:08:03Z',utc=now(),deadline='2026-11-01T12:08:03Z',reserve='2026-11-01T11:38:03Z',
       cpu600=True,workers=1,thread_libraries=1,length_counts=ns,strings=94,ordered_pairs=8836,
       domain='all no-double alphabet3 strings, lengths0..5, all ordered pairs; no quotient',
       tiny_thresholds=[3,1,4],native_thresholds=[24,3,4],native_recipes='fixtures.native(k), k=55..59, BOTH sides;10 cases/6distinct',
       hand=F.hand(),pilot='complete8836,omit-forward-rule sensitivity through final renderer/checker; empty independent tiny rebuild; native88 timing companion',
       labels=['ANNOTATION_SUFFICIENT','SCOPED_SUFFICIENCY','ANNOTATION_COUNTEREXAMPLE','PROOF_PARTIAL','INPUT_LIMITED','FAILED_CONTROL','CONTROL_ORDER_MISSED','INSTRUMENT_WEAK','PILOT_TOO_SLOW'],
       pins=pins(),analytic_counts='length0:1,lengthn>0:3*2^(n-1);total94;94^2=8836',
       no_new_search=True,readiness882='NOT_READY'))
    archive=G/'freeze_source'; archive.mkdir()
    for n in pins(): (archive/n).write_bytes((D/n).read_bytes())
    checkpoint('sufficiency_proof',quantified=True); checkpoint('algorithm_freeze',comparative_outcomes_run=False)

def run_case(ident,b,L,R,implementation='primary'):
    if implementation=='primary':
        a=P.annotate(b); p=P.observe(a,L,R); n=P.named(b,p); r=route(b,L,R,a,p,n)
    else:
        a=Q.annotation(b); p=Q.observe(b,L,R); n=Q.labels(b,p); label='ANNOTATION_SUFFICIENT'
        r=dict(annotation=a,object=p,labels=n,label=label,report=Q.report(p,label))
    assert r['label']=='ANNOTATION_SUFFICIENT', (ident,r['label'])
    return dict(id=ident,**r)

def pilot():
    assert read('CONTROLS.json')['pass_']; assert read('PREFLIGHT_SEAL.json')['pins']==pins()
    timings=collections.defaultdict(float); total=0; detected=0; affected=0; first=None
    directory=G/'pilot'; directory.mkdir(exist_ok=False)
    t=time.process_time(); primary_hash=hashlib.sha256()
    for ident,b,L,R in F.cases():
        if not ident.startswith('tiny_'): continue
        t0=time.process_time(); a=P.annotate(b); timings['annotation']+=time.process_time()-t0
        t0=time.process_time(); p=P.observe(a,L,R); timings['conflict_observer']+=time.process_time()-t0
        t0=time.process_time(); q=Q.observe(b,L,R); timings['direct_observer']+=time.process_time()-t0
        t0=time.process_time(); qa=Q.annotation(b); timings['annotation_verification']+=time.process_time()-t0
        assert a==qa and p==q
        r=route(b,L,R,a,p,P.named(b,p)); assert r['label']=='ANNOTATION_SUFFICIENT'
        primary_hash.update((canon(dict(id=ident,**r))+'\n').encode())
        bad=copy.deepcopy(a)
        for z in bad['records']: z['conflicts']=[c for c in z['conflicts'] if c[2]!='F']
        wrong=P.observe(bad,L,R)
        if wrong!=p:
            affected+=1; rr=route(b,L,R,bad,wrong,P.named(b,wrong)); assert rr['label']=='FAILED_CONTROL'; detected+=1
            if first is None: first=dict(id=ident,bodies=b,correct=p,wrong=wrong,final=rr['label'],report=rr['report'])
        total+=1
    timings['complete_tiny_with_sensitivity']=time.process_time()-t
    assert total==8836 and affected==detected and detected>0
    t=time.process_time(); rebuilt_hash=hashlib.sha256()
    for ident,b,L,R in F.cases():
        if not ident.startswith('tiny_'): continue
        r=run_case(ident,b,L,R,'independent'); rebuilt_hash.update((canon(r)+'\n').encode())
    timings['empty_independent_tiny_rebuild']=time.process_time()-t
    assert rebuilt_hash.hexdigest()==primary_hash.hexdigest()
    # One declared real native88 timing companion, not a menu or length sweep.
    t=time.process_time(); run_case('native_timing',F.native(55)[1],24,3); timings['one_native_end_to_end']=time.process_time()-t
    prior=sum(x['charged_cpu_seconds'] for x in read('RUNTIME.json'))+20
    main_est=timings['complete_tiny_with_sensitivity']+10*timings['one_native_end_to_end']
    replay_est=timings['empty_independent_tiny_rebuild']+10*timings['one_native_end_to_end']
    current=time.process_time(); forecast=prior+2*(current+main_est+replay_est+35)
    out=dict(utc=now(),pass_=forecast<600,total_pairs=total,output_affected=affected,detected_final=detected,
       first=first,timings=dict(timings),cold_worker_import_cpu=BOOT_CPU,prior_charged=prior,
       factor2_forecast_cpu=forecast,rule='prior+2*(entire current pilot CPU+estimated main+estimated empty replay+35deliveryCPU)',
       complete_domain_sha256=primary_hash.hexdigest(),empty_rebuild_sha256=rebuilt_hash.hexdigest(),pins=pins())
    write('PILOT.json',out); assert out['pass_'], 'PILOT_TOO_SLOW'

def study(implementation):
    assert read('PILOT.json')['pass_'] and read('PILOT.json')['pins']==pins()
    directory=G/('main' if implementation=='primary' else 'empty_rebuild'); directory.mkdir(exist_ok=False)
    summary=collections.Counter(); native=[]; costs=collections.Counter(); t=time.process_time()
    with (directory/'objects.jsonl').open('w') as out, (directory/'reports.txt').open('w') as reports:
        for ident,b,L,R in F.cases():
            r=run_case(ident,b,L,R,implementation); p=r['object']; a=r['annotation']
            out.write(canon(r)+'\n'); reports.write(ident+'\n'+r['report'])
            kind='tiny' if ident.startswith('tiny') else 'native'
            summary[kind+'_cases']+=1; summary[kind+'_raw']+=len(p['windows']); summary[kind+'_closures']+=len(p['raw_closures'])
            summary[kind+'_ordered_maximal']+=len(p['ordered_maximal']); summary[kind+'_nonempty']+=bool(p['windows'])
            costs['conflicts_retained']+=sum(len(z['conflicts']) for z in a['records'])
            costs['conflicts_discarded']+=sum(len(z['discarded']) for z in a['records'])
            costs['aligned_literal_bits']+=sum(len(z['literals']) for z in a['records'])
            costs['offset_records']+=len(a['records']); costs['conflict_pair_comparisons']+=sum(max(0,z['raw'][1]-z['raw'][0])*(max(0,z['raw'][1]-z['raw'][0])-1)//2 for z in a['records'])
            costs['expanded_raw_covered_positions']+=sum(w[4]-w[3] for w in p['windows'])
            if kind=='native': native.append((ident,b,r))
    seal={p.name:dict(bytes=p.stat().st_size,sha256=digest(p)) for p in directory.iterdir()}
    write('MAIN.json' if implementation=='primary' else 'REBUILD_SEAL.json',dict(utc=now(),summary=dict(summary),costs=dict(costs),cpu=time.process_time()-t,files=seal,pins=pins(),
       read_primary_before_seal=False if implementation!='primary' else None))
    if implementation!='primary':
        # The above seal is on disk before ANY primary object/report is opened here.
        equal={p.name:p.read_bytes()==(G/'main'/p.name).read_bytes() for p in directory.iterdir()}
        write('REBUILD.json',dict(utc=now(),all_equal=all(equal.values()),files=equal,empty_before=True,seal_before_primary_read=True,summary=dict(summary)))
        assert all(equal.values())
    else: contextual(native)

def contextual(native):
    historical=read('../histogram_segmentation_witness_20261101/WITNESSES.json'); rows=[]
    for h,k in zip(historical,range(55,60)):
        sides=[x for x in native if x[0].startswith(f'native_{k}_')]
        assert len(sides)==2
        for s,(ident,b,r) in enumerate(sides):
            old=h['sides'][s]; p=r['object']; assert old['bodies']==b and old['G']==p['G']
            assert [w[:5] for w in old['windows']]==p['windows']
            maps=dict((tuple(w),m) for w,m in r['labels']['maps'])
            assert [w[:5]+[maps[tuple(w[:5])]] for w in old['windows']]==old['windows']
            assert old['raw_closures']==p['raw_closures'] and old['merged_closures']==p['merged_closures']
            assert all(0<=x<83 for a in b for x in a) and all(x!=y for a in b for x,y in zip(a,a[1:]))
        before,after=[x[2]['object'] for x in sides]; b0,b1=[x[1] for x in sides]
        hist=lambda bs:[[a.count(x) for x in range(83)] for a in bs]
        assert hist(b0)==hist(b1)==h['histograms'][0]==h['histograms'][1]
        assert b0[0]==b1[0] and [a[:24] for a in b0]==[a[:24] for a in b1]
        assert before['G']==after['G'] and before['G']['cuts']==[0,0]
        assert before['windows']==[[0,1,-60,60,88],[0,1,0,0,88],[0,1,60,0,28]]
        assert after['windows']==[[0,1,-60,60,88],[0,1,0,0,54],[0,1,0,31,88],[0,1,60,0,28]]
        rows.append(dict(k=k,before=before['windows'],after=after['windows'],raw=[3,4],raw_closures=[len(before['raw_closures']),len(after['raw_closures'])],G_equal=True,labelled_histograms_equal=True,prefixes_equal=True,full_named_maps_equal_historical=True))
    write('NATIVE_CONTEXT.json',dict(utc=now(),rows=rows,all_pass=True,scope='reconstruction of known committed810 facts; no new candidate experiment'))

def closeout():
    access=read('ACCESS.json'); preserved={n:digest(ROOT/n)==s for n,s in access['pins'].items()}; assert all(preserved.values())
    write('PRESERVATION.json',dict(utc=now(),pins=preserved,shared_files_edited=False,eye_access=False))
    manifest={str(p.relative_to(D)):dict(bytes=p.stat().st_size,sha256=digest(p)) for p in sorted(G.rglob('*')) if p.is_file()}
    write('GENERATED_MANIFEST.json',dict(utc=now(),files=manifest,regeneration='REPRODUCE.md; standard library only; no historical ignored bulk'))
    runtime=read('RUNTIME.json'); measured=sum(r['inclusive_cpu_seconds_at_collection'] for r in runtime); charged=sum(r['charged_cpu_seconds'] for r in runtime)+20
    write('RESULT.json',dict(utc=now(),label='ANNOTATION_SUFFICIENT',scope='arbitrary finite-string interval geometry/G; exact two-body closures; numerical maps require authenticated added labels',
      main=read('MAIN.json')['summary'],rebuild=read('REBUILD.json')['all_equal'],pilot=read('PILOT.json')['pass_'],
      native=read('NATIVE_CONTEXT.json')['all_pass'],cold_cpu=BOOT_CPU,measured_before_closeout=measured,charged_before_closeout=charged,
      readable_eye_text=False,readiness882='NOT_READY',structural_subline='CLOSED; no independently justified family prediction supplied',required_late_controls=0))

checkpoint('before_'+stage,cold_import_cpu=BOOT_CPU)
try:
    {'freeze':freeze,'preflight':preflight,'pilot':pilot,'main':lambda:study('primary'),'rebuild':lambda:study('independent'),'closeout':closeout}[stage]()
except BaseException as exc:
    failure=G/('failure_'+stage+'_'+str(time.time_ns())+'.json')
    failure.write_text(canon(dict(stage=stage,utc=now(),error=repr(exc),cpu=time.process_time(),pins=pins()))+'\n')
    checkpoint('failed_'+stage,error=repr(exc)); raise
checkpoint('after_'+stage)
print('PASS '+stage+' cpu='+str(time.process_time()),flush=True)
