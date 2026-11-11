"""Rebuild/replay, fixed three-seed 43-card pilot, and frozen decision rule."""
from tt1315_common import *
import numpy as np

defs(ROOT/'scripts/tq1283_model.py',{'lm_score'},globals())
defs(ROOT/'scripts/tq1283_child.py',{'native_input','parse'},globals())
defs(ROOT/'scripts/tq1283_replay.py',{'physical','projection'},globals())
BASE=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')
OLD=ROOT/'results/tcdeck_1292_20261111'

def selected(a,b):
    if a is None:return b
    if a['certificate']!=b['certificate']:return b if b['certificate'] else a
    k='lm' if a['certificate'] else 'objective'
    return b if b[k]>a[k] else a

def grade(p,ans,out):
    n=p['n'];pr=projection(p,out['key']);cert=certificate(p,out['key'],out['plaintext'])
    assert legal(out['key'],n) and cert==out['certificate']
    assert pr['text']==out['plaintext'] and abs(pr['objective']-out['objective'])<1e-7
    lm=lm_score(out['plaintext'],p['language']);true_lm=lm_score(ans['plaintext'],p['language']);known=sum(x is not None for rr in p['crib'] for x in rr)
    assert abs(lm-out['lm'])<1e-7
    if cert:assert physical(out['plaintext'],out['key'],n)==p['ciphertext']
    correct=sum(x==y for rr,tt in zip(ans['plaintext'],out['plaintext']) for x,y in zip(rr,tt))
    return dict(correct=correct,names=sum(x==y for x,y in zip(ans['key']['q'],out['key']['q'])),objective=out['objective'],true_objective=true_lm+20*known,objective_gap=true_lm+20*known-out['objective'],LM=lm,LM_gap=true_lm-lm,certificate=cert,success=correct>=1007 and cert,reader_hits=out['reader_hits'],crib_hits=out['crib_hits'],residual_equivalence=cert,move_rows_exact=sum(x==y for x,y in zip(ans['key']['T'],out['key']['T'])),identity_moves=sum(t==list(range(n)) for t in out['key']['T']))

def launch(tag,ip,seed,cap=1200,segment=1):
    elapsed=clock('launch',solver=True,tag=tag,segment=segment)
    assert LIMIT-elapsed>cap+120,'CLOSEOUT_RESERVE'
    op=G/'outputs'/f'{tag}_seg{segment}.json';assert not op.exists()
    fd=op.with_suffix('.log').open('w');start=time.monotonic();env=os.environ.copy();env['TT1298_STARTED_MONO']=str(start)
    args=[PY,'-B','scripts/tt1315_child.py',str(G/'inputs'/(ip+'.json')),str(op),str(cap),str(seed+100000*(segment-1))]
    child=subprocess.Popen(args,stdout=fd,stderr=subprocess.STDOUT,env=env)
    event('CHILDREN',dict(event='launch',tag=tag,segment=segment,pid=child.pid,seed=seed+100000*(segment-1),cap=cap))
    try:
        while child.poll() is None:
            if time.monotonic()-start>cap:child.terminate()
            time.sleep(1)
        rc=child.wait();assert rc==0 and op.exists(),('CHILD_FAILED',tag,str(op.with_suffix('.log')))
    finally:
        if child.poll() is None:
            child.terminate()
            try:child.wait(timeout=5)
            except subprocess.TimeoutExpired:child.terminate();child.wait(timeout=20)
        fd.close()
        event('CHILDREN',dict(event='reap',tag=tag,segment=segment,pid=child.pid,returncode=child.returncode,seconds=time.monotonic()-start))
    dump(f'SEAL_{tag}_{segment}',dict(sealed_utc=utc(),output=pin(op)))
    p=read(G/'inputs'/(ip+'.json'));ans=read(G/'answers'/(ip+'.json'));out=read(op)
    bp=G/'outputs'/(tag+'_best.json');best=read(bp) if bp.exists() else None
    tr=R/(tag+'_TRAJECTORY.json');rows=read(tr)['rows'] if tr.exists() else []
    native=Path(str(op.with_suffix(''))+'.native_output')
    for t in range(150,int(cap),150):
        sample=Path(str(native)+'.at'+str(t))
        if sample.exists():
            v=parse(sample);v['certificate']=certificate(p,v['key'],v['plaintext']);v=selected(best,v)
            rows.append(dict(t=(segment-1)*1200+t,**grade(p,ans,v)))
    best=selected(best,out);write(bp,best)
    raw=grade(p,ans,out);row=dict(t=(segment-1)*1200+cap,**grade(p,ans,best));rows.append(row)
    dump(tag+'_TRAJECTORY',dict(tag=tag,input=ip,seed=seed,rows=rows,last_raw_segment=raw,selected=pin(bp)))
    checkpoint(f'{tag}_segment{segment}')
    print(json.dumps(dict(tag=tag,segment=segment,selected=row,raw=raw)),flush=True)
    return row

def stage0():
    clock('stage0_before',solver=True)
    dump('ENVIRONMENT',dict(start_utc=START.isoformat(),initial_free_bytes=103600000*1024,initial_free_GiB=103600000/1024**2,worker_limit=1,task_limit_seconds=LIMIT,awake='UTC elapsed conservatively charged on nonsleeping Mac',owned=['scripts/tt1315*','generated/tt1315','results/tctime43_1315_20261111','notes/TCTIME43_20261111.md','notes/pending/step1315_IDEAS_ROWS.md'],input_allowlist=['1292 core solver/code pins, LM tables, p43_en_75 and p43_fi_75 inputs/answers/outputs/seals in lane2','1298 restart/segment source and receipts in this clone; no job clone','LONGJOB.md; reservations only for conditional source selection'],no_Eye_access=True))
    protocol=read(OLD/'PROTOCOL.json');pins=[]
    for row in protocol['inherited']['inherited']:
        if row['path'].startswith('scripts/'):
            assert pin(ROOT/row['path'])==row; pins.append(row)
    tables=[]
    for m in read(OLD/'LM.json')['models']:
        for f in ('tables','native_table'):
            v=m[f];src=BASE/v['path'];data=src.read_bytes();assert hashlib.sha256(data).hexdigest()==v['sha256']
            dst=G/Path(v['path']).name;dst.write_bytes(data);tables.append(pin(dst))
    dump('LM',dict(tables=tables,exact1292=True))
    subprocess.run(['clang++','-O3','-std=c++17','scripts/tq1283_search.cpp','-o',str(G/'search_original')],check=True,timeout=120)
    seals={r['tag']:r['output'] for r in read(OLD/'SEAL_p43_en_75_p43_fi_75.json')['rows']}
    captured={r['tag']:r for r in map(json.loads,(OLD/'INPUTS.jsonl').read_text().splitlines())}
    replays=[];roundtrips=[]
    for row in read(OLD/'GRADE_p43_en_75_p43_fi_75.json')['rows']:
        tag=row['tag']
        for role,field in (('inputs','input'),('answers','answer')):
            src=BASE/'generated/td1292'/role/(tag+'.json');data=src.read_bytes();assert hashlib.sha256(data).hexdigest()==captured[tag][field]['sha256'];(G/role/src.name).write_bytes(data)
        p=read(G/'inputs'/(tag+'.json'));ans=read(G/'answers'/(tag+'.json'));src=BASE/seals[tag]['path'];assert hashlib.sha256(src.read_bytes()).hexdigest()==seals[tag]['sha256'];out=read(src)
        (G/'outputs'/('historical_'+tag+'.json')).write_bytes(src.read_bytes())
        assert physical(ans['plaintext'],ans['key'],43)==p['ciphertext'] and decrypt(p['ciphertext'],ans['key'],43)==ans['plaintext']
        ni=G/'outputs'/(tag+'.roundtrip_input');native_input(p,ni);warm=ni.with_suffix('.warm');warm.write_text(' '.join(map(str,ans['key']['q']+sum(ans['key']['T'],[])))+'\n');no=ni.with_suffix('.output')
        subprocess.run([str(G/'search_original'),str(ni),str(G/f'lm_{p["language"]}.bin'),str(no),'0','1283',str(warm)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=10)
        native=parse(no);assert certificate(p,native['key'],native['plaintext']) and native['plaintext']==ans['plaintext']
        g=grade(p,ans,out)
        assert g['correct']==row['characters_correct'] and g['names']==row['names_correct'] and g['certificate']==row['certified'] and abs(g['objective']-row['selected_objective'])<1e-7 and abs(g['true_objective']-row['true_objective'])<1e-7
        replays.append(dict(tag=tag,**g));roundtrips.append(dict(tag=tag,characters=1027,native_and_independent=True))
    # Exactly the1298 observational native changes, copied under this task name.
    assert (ROOT/'scripts/tt1315_search.cpp').read_bytes()==(ROOT/'scripts/tt1298_search.cpp').read_bytes()
    subprocess.run(['clang++','-O3','-std=c++17','scripts/tt1315_search.cpp','-o',str(G/'search')],check=True,timeout=120)
    launch('harness43','p43_fi_75',1315999,cap=45)
    dump('STAGE0',dict(status='PASS',core_pins=pins,original_build=pin(G/'search_original'),instrumented_build=pin(G/'search'),replays=replays,roundtrips=roundtrips,harness='45s timed child, reaped, output sealed, independent projection replay and checkpoint written',live1200s_historical_rerun=False,scope='Authorized historical synthetic development receipts only; no new historical answer discovery.'))
    checkpoint('stage0_pass')

def freeze():
    clock('stage1_before');assert read(R/'STAGE0.json')['status']=='PASS'
    specs=[dict(tag=f'en_seed{i}',input='p43_en_75',seed=1315000+i,segments=2) for i in (1,2,3)]+[dict(tag='fi_control',input='p43_fi_75',seed=1315004,segments=1)]
    dump('PROTOCOL',dict(frozen_utc=utc(),n=43,names='unknown',readers='supplied standard bank',known_letters=766,total_letters=1027,known_fraction=.75,workers=1,segment_seconds=1200,pilot=specs,segment_rule='1298 schedule: first two segments are independent fresh initializations, segment2 seed=base+100000; retain certificate first then original objective, certificate ties use LM. Every segment includes original<=120s/480iteration proposal and3s release reserve.',gap='true penalized objective minus selected penalized objective; LM gap separately diagnostic',rule='FI must certify >=1007 correct, else IMPLEMENTATION_FAULT. At least1EN certificate>=1007 and FI success =>SEED_EFFECT, request fresh job. NoEN certificate and all3 gaps reduce<40% from1200to2400 =>PLATEAU, no job. Otherwise fit each seed gap against log2(t) at all150s snapshots300..2400; extrapolation permits a job only if all3 cross zero by14worker-hours (largest crossing governs).',success='>=1007/1027 and legal key, independent exact all9 re-encryption; residual differences certified by alternative plaintext/key same ciphertext',longjob_rule='Only after qualifying pilot:4 fresh43 plants2EN2FI at766 known plus matched shuffle/C0nd nulls;>=3/4owner98%+equivalence and both nulls no legal readable decode; practice only, zero83card/Eye credit.',selection_sealing='dev outputs sealed before per-segment grades; fresh cohort answers sealed before solver access, all6 final outputs sealed before any answer reveal',solver_pins=[pin(p) for p in [ROOT/'scripts/tt1315_common.py',ROOT/'scripts/tt1315_run.py',ROOT/'scripts/tt1315_child.py',ROOT/'scripts/tt1315_search.cpp',ROOT/'scripts/nh1266_soft.py',ROOT/'scripts/rx1254_soft.py']],binary=pin(G/'search'),LM=read(R/'LM.json')))
    checkpoint('stage1_frozen')

def verdict():
    protocol=read(R/'PROTOCOL.json');runs=[]
    for s in protocol['pilot']:
        tr=read(R/(s['tag']+'_TRAJECTORY.json'));d={r['t']:r for r in tr['rows']};last=d[max(d)]
        r=dict(tag=s['tag'],seed=s['seed'],**last)
        if s['segments']==2:
            g1=d[1200]['objective_gap'];g2=d[2400]['objective_gap'];ts=sorted(t for t in d if 300<=t<=2400)
            slope,intercept=np.polyfit([math.log2(t) for t in ts],[d[t]['objective_gap'] for t in ts],1)
            exponent=-intercept/slope if slope<0 else None
            crossing=0. if g2<=1e-7 else 2.**exponent if exponent is not None and exponent<1000 else None
            r.update(gap1200=g1,gap2400=g2,reduction_fraction=(g1-g2)/g1 if g1>1e-7 else 0.,extrapolated_worker_seconds=crossing,nats_per_doubling=-float(slope))
        runs.append(r)
    en=runs[:3];fi=runs[3];job=False
    if not fi['success']:v='IMPLEMENTATION_FAULT'
    elif any(r['success'] for r in en):v='SEED_EFFECT';job=True
    elif all(r['reduction_fraction']<.4 for r in en):v='PLATEAU'
    elif all(r['extrapolated_worker_seconds'] is not None and r['extrapolated_worker_seconds']<=14*3600 for r in en):v='TREND_WITHIN_14H';job=True
    else:v='PLATEAU'
    dump('VERDICT',dict(verdict=v,job_qualifies=job,runs=runs,owner_gate_credit=0,fresh_cases_graded=0))
    checkpoint('stage1_complete_'+v)
    return v

def pilot():
    clock('stage1_pilot_before')
    # Positive control first makes a fault stop before the EN budget is spent.
    specs=read(R/'PROTOCOL.json')['pilot'];ordered=[specs[-1]]+specs[:-1]
    for s in ordered:
        for seg in range(1,s['segments']+1):
            op=G/'outputs'/f'{s["tag"]}_seg{seg}.json'
            if op.exists():continue
            row=launch(s['tag'],s['input'],s['seed'],segment=seg)
            if s['tag']=='fi_control' and not row['success']:
                dump('VERDICT',dict(verdict='IMPLEMENTATION_FAULT',job_qualifies=False,FI_control=row));checkpoint('stage1_FI_fault');return
    verdict()

if __name__=='__main__':globals()[sys.argv[1]]()
