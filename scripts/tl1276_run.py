"""Foreground timed/reaped TCLONG children, sealing, and seed-replay grading."""
from tl1276_common import *

def prepare():
    clock('stage0_pins')
    assert not (R/'FREEZE.json').exists(), 'IMMUTABLE_FREEZE'
    freeze=json.loads(blob('results/tchorizon_1266_20261110/FREEZE1266.json'))
    inherited=read(OLD/'PINS1266.json')['pins']
    paths={x['path']:PIN for x in freeze['code']}
    for x in inherited:
        if x['path'].startswith('scripts/'):
            paths[x['path']]=x.get('commit',PIN)
    paths['scripts/rx1254_pilot.py']=PIN
    files=[]
    for path,rev in sorted(paths.items()):
        b=blob(path,rev);dest=G/'frozen'/Path(path).name
        dest.write_bytes(b)
        # AST-imported model helpers are read from their original exact paths.
        if path in ('scripts/kc1152_models.py','scripts/tc2_1165_models.py',
                    'scripts/rj1224_models.py','scripts/rx1254_soft.py'):
            assert (ROOT/path).read_bytes()==b
        files.append(dict(source=path,commit=rev,snapshot=pin(dest)))
    dump('PINS',dict(commit=PIN,files=files,old_freeze=pin(OLD/'FREEZE1266.json')))
    cases=[]
    for group,tags,cap in [('qualification',['qual1_EN'],600),
                           ('pilot',['pilot26_plant0_EN','pilot26_plant1_FI'],3600)]:
        meta=read(OLD/('INPUTS_qualification1.json' if group=='qualification' else 'INPUTS_pilot26.json'))['cases']
        for tag in tags:
            old=next(x for x in meta if x['tag']==tag);assert pin(ROOT/old['input']['path'])==old['input']
            p=read(ROOT/old['input']['path']);p['cap']=cap
            ip=G/'inputs'/(tag+'.json');write(ip,p)
            cases.append(dict(tag=tag,group=group,language=old['language'],k=old['k'],
                              seed=old['seed'],role=old.get('role','pilot'),type='plant',
                              original_input=old['input'],input=pin(ip)))
    dump('INPUTS',dict(cases=cases,already_graded_development_only=True))
    dump('FREEZE',dict(utc=utc(),commit=PIN,start_utc=START,deadline_utc='2026-11-11T00:23:10+00:00',
        code=[pin(ROOT/'scripts'/n) for n in ('tl1276_common.py','tl1276_solver.py','tl1276_run.py')],
        budget_rule='s=B/600; multiply every absolute solver time target by s; retain dimensionless cap fractions, iterations, seeds, model, constraints and search order.',
        targets_at_3600=dict(opening=180,soft_unknown_names=1440,soft_fixed_names=720,
                             search_deadline=3510,output_reserve=90,progress_interval=18,
                             timer_floor=.006,outer_strict_inclusive_cap=3600),
        qualification_budget=600,workers=2,threads_per_numerical_child=1,
        states='Parent copies existing completed layers and saved soft arrays at 600/1200/1800/final; no new solver instrumentation or hidden in-progress states.',
        stage1_gate='at least 1/2 certificates OR final names top1 improves by >=15/83 against original600s on BOTH plants',
        stage2='Only if Stage1 passes: fresh EN/FI k26 + one matched shuffle + one free-move,3600s each,sealed before grading',
        stage3='Only if Stage2>=1/2 and >=75min remain: two fresh plants; report3/4',
        success='Legal key, exact physical/pull/decode re-encryption of all nine messages, >=98% characters; whole text supplied so successful fits are exact and earn no owner unknown-text gate credit.',
        fresh_seeds=[1276000030000,1276000030001,1276000040000,1276000040001],
        synthetic_only=True,no_eye_run=True,no_longjob_request=True))
    print('FROZEN',utc(),flush=True)

def snapshot(tag,seconds,op):
    dest=G/'snapshots'/tag/str(seconds);dest.mkdir(parents=True,exist_ok=False)
    files=[]
    for suffix in ('','.layers.json','.progress.json','.names.npy','.marginals.npy',
                   '.soft_names.npy','.soft_marginals.npy'):
        src=Path(str(op)+suffix)
        if src.exists():
            target=dest/(op.name+suffix);shutil.copyfile(src,target);files.append(pin(target))
    row=dict(tag=tag,budget_point=seconds,utc=utc(),files=files)
    write(dest/'STATE.json',row);return row

def start_child(case):
    tag=case['tag'];p=read(ROOT/case['input']['path']);cap=p['cap']
    assert clock('before_child_'+tag,True)>cap+600, 'CLOSEOUT_RESERVE'
    op=G/'outputs'/(tag+'.json');assert not op.exists()
    log=G/'outputs'/(tag+'.log');tick=time.monotonic();env=os.environ.copy()
    env['TC1245_CASE_STARTED_MONO']=str(tick)
    fd=log.open('wb')
    try:
        child=subprocess.Popen([PY,'-B',str(ROOT/'scripts/tl1276_solver.py'),
                                str(ROOT/case['input']['path']),str(op)],
                               cwd=ROOT,env=env,stdout=fd,stderr=subprocess.STDOUT)
    finally:fd.close()
    event('CHILDREN',dict(event='launch',tag=tag,pid=child.pid,cap=cap,free_bytes=shutil.disk_usage(ROOT).free))
    return dict(case=case,child=child,cap=cap,tick=tick,op=op,log=log,states=[],
                points=[x for x in (600,1200,1800) if x<cap],reason=None)

def reap(state):
    child=state['child'];tag=state['case']['tag'];op=state['op'];log=state['log'];reason=state['reason']
    if reason and child.poll() is None:child.kill()
    rc=child.wait();elapsed=time.monotonic()-state['tick']
    event('CHILDREN',dict(event='reap',tag=tag,pid=child.pid,returncode=rc,seconds=elapsed,reason=reason))
    if reason:
        if op.exists():op.rename(Path(str(op)+'.late_uncredited'))
        write(op,dict(status='CAPPED',reason=reason,keys=[],seconds=elapsed))
    assert (rc==0 or reason) and op.exists(), (tag,rc,log.read_text()[-3000:])
    state['states'].append(snapshot(tag,state['cap'],op))
    row=dict(tag=tag,seconds=elapsed,status=read(op)['status'],reason=reason,
             input=state['case']['input'],output=pin(op),log=pin(log),states=state['states'])
    print('REAPED',tag,row['status'],round(elapsed,3),flush=True)
    return row

def batch(group):
    clock('stage_'+group)
    cases=[x for x in read(R/'INPUTS.json')['cases'] if x['group']==group]
    assert 1<=len(cases)<=2
    active=[];finished={};last=0
    try:
        for c in cases:active.append(start_child(c))
        while active:
            for s in active[:]:
                elapsed=time.monotonic()-s['tick']
                if s['points'] and elapsed>=s['points'][0]:
                    s['states'].append(snapshot(s['case']['tag'],s['points'].pop(0),s['op']))
                if s['log'].stat().st_size>1024**2:s['reason']='LOG_1_MIB_LIMIT'
                if elapsed>=s['cap']:s['reason']='STRICT_INCLUSIVE_CAP'
                if s['child'].poll() is not None or s['reason']:
                    finished[s['case']['tag']]=reap(s);active.remove(s)
            if time.monotonic()-last>=30:
                write(G/'HEARTBEAT.json',dict(utc=utc(),group=group,active=[dict(tag=s['case']['tag'],seconds=time.monotonic()-s['tick']) for s in active]))
                last=time.monotonic()
            if active:time.sleep(.25)
    finally:
        for s in active:
            if s['child'].poll() is None:s['child'].kill()
            s['child'].wait()
    rows=[finished[c['tag']] for c in cases]
    dump('CALLS_'+group,dict(rows=rows))
    dump('SEAL_'+group,dict(utc=utc(),before_grading=True,procedural_only=True,rows=rows))
    print('SEALED',group,flush=True)

def grade(group):
    clock('grade_'+group)
    sealed=read(R/('SEAL_'+group+'.json'));h=setup_modules(1)
    ns=h.__dict__.copy();h.defs('scripts/rx1254_pilot.py',{'queried','accuracy'},ns)
    import numpy as np
    cases={x['tag']:x for x in read(R/'INPUTS.json')['cases']};scores=[]
    for row in sealed['rows']:
        c=cases[row['tag']];p=read(ROOT/c['input']['path'])
        original,answer=h.plant(c['language'],c['seed'],c['k'],600,'T',c['role'])
        assert hashlib.sha256((json.dumps(original,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode()).hexdigest()==c['original_input']['sha256']
        qs=ns['queried'](original,answer)
        baseline=next(x for x in read(OLD/('GRADE_qualification1.json' if group=='qualification' else 'GRADE_pilot26.json'))['rows'] if x['tag']==c['tag'])
        curve=[]
        for state in row['states']:
            files={Path(x['path']).name:x for x in state['files']}
            for x in files.values():assert pin(ROOT/x['path'])==x
            base=c['tag']+'.json';key=None;source=None
            out=files.get(base)
            if out and read(ROOT/out['path']).get('keys'):
                key=read(ROOT/out['path'])['keys'][0];source='certified key'
            lp=files.get(base+'.layers.json')
            if not key and lp:
                finished=[z for z in read(ROOT/lp['path'])['layers'] if z.get('complete')]
                if finished:key=finished[-1]['model'];source='completed exact prefix layer '+str(finished[-1]['depth'])
            if key:P=np.eye(83)[np.asarray(key['T'])];Q=np.eye(83)[key['q']]
            else:
                qf=files.get(base+'.soft_names.npy');pf=files.get(base+'.soft_marginals.npy')
                if not qf or not pf:
                    curve.append(dict(budget_point=state['budget_point'],available=False,reason='no completed layer or saved soft tables'));continue
                Q=np.load(ROOT/qf['path']);P=np.load(ROOT/pf['path']);source='saved soft tables'
            curve.append(dict(budget_point=state['budget_point'],available=True,source=source,
                              names_top1=int((Q.argmax(axis=1)==np.asarray(answer['q'])).sum()),
                              moved=ns['accuracy'](P,answer,qs)['counts']))
        assert pin(ROOT/row['output']['path'])==row['output']
        out=read(ROOT/row['output']['path']);cert=False;characters=None
        for key in out['keys']:
            h.model.verify(p,key)
            # Independent scalar emit/advance/move replay of all nine reset decks.
            ct=[]
            for text in key['plaintext']:
                deck=list(range(83));rr=[]
                for x in text:
                    rr.append(key['q'].index(deck[3*x]))
                    deck=[deck[(u+1)%83] for u in key['T'][x]]
                ct.append(rr)
            assert ct==p['ciphertext']
            characters=sum(u==v for rr,ss in zip(key['plaintext'],answer['plaintext']) for u,v in zip(rr,ss))
            cert=characters>=.98*1027
        scores.append(dict(tag=c['tag'],language=c['language'],certified=cert,characters=characters,
                           seconds=row['seconds'],status=out['status'],curve=curve,
                           baseline600=dict(names_top1=baseline['naming']['top1'],
                                            moved=baseline['moves']['counts'],seconds=baseline['seconds'])))
    passed=any(x['certified'] for x in scores) or (len(scores)==2 and all(x['curve'][-1].get('names_top1',-999)>=x['baseline600']['names_top1']+15 for x in scores))
    result=dict(utc=utc(),rows=scores,certificates=sum(x['certified'] for x in scores),cases=len(scores),
                stage1_gate_pass=passed,retained_answer_files_read=False,no_owner_gate_credit=True)
    dump('GRADE_'+group,result);print(json.dumps(result),flush=True)

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='prepare':prepare()
    elif mode=='batch':batch(sys.argv[2])
    elif mode=='grade':grade(sys.argv[2])
