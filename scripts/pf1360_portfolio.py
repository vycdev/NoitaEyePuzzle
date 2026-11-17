"""Frozen input-only wave scheduler, output seals and separate evaluator."""
from pf1360_common import *
import signal

def finalize_freeze():
    assert not read(R/'STATE.json')['runs'],'NO_FREEZE_CHANGES_AFTER_FRESH_START'
    f=read(R/'FREEZE.json');dump('FREEZE_INITIAL',f)
    f.update(frozen_utc=utc(),accept_rule_source=pin(ROOT/'scripts/pf1360_common.py'),driver_source=pin(ROOT/'scripts/pf1360_run.py'),portfolio_source=pin(Path(__file__)),clarification='Final execution wrapper pinned before any fresh call. Initial development candidate and premature STOP label preserved with correction; final threshold -2.46 separates every75dev endpoint. Null waves1,3,5. At undecided close leave all unresolved answers sealed; accepted plants only are evaluated. No actual Eye-input authorization claimed from this practice deck.',budget_max_restarts=30)
    f['rule']='legal full physical certificate, exact all-nine re-encryption, suffix conditional frozen4gram LM mean >= -2.46 in packet language'
    dev=read(R/'DEV_SEPARATION.json');dev['rule']=f['rule'];dump('DEV_SEPARATION',dev);f['dev_separation']=pin(R/'DEV_SEPARATION.json')
    # Fully enumerate each finite seed before any fresh restart.
    assert len({s for row in f['seeds'].values() for s in row})==150
    dump('FREEZE',f)
    tsv='label\tcharacters_correct\tlegal\tcertificate\texact_reencrypt\tsuffix_mean\taccepted\tstate\n'
    for r in dev['rows']:
        tsv+='\t'.join(map(str,[r['label'],r['correct'],r['legal'],r['certified'],r['exact_reencrypt'],r['suffix_mean'],r['accepted'],r['state']]))+'\n'
    (R/'DEV_STATES.tsv').write_text(tsv)
    dump('STAGE1_FINAL',dict(status='GO',utc=utc(),dev_states=75,good=dev['good'],bad=dev['bad'],null_states=dev['null_states'],margin=dev['margin'],stage1_total_seconds=clock('stage1_final_after')-read(R/'STAGE1.json')['awake_seconds'],fresh_runs=0,fresh_answer_content_opened=False))
    checkpoint('final execution freeze and full development score table',extras=['scripts/pf1360_portfolio.py'])

def verify_freeze(f):
    for p in f['pins']+[f['accept_rule_source'],f['driver_source'],f['portfolio_source'],f['dev_separation']]:
        assert pin(ROOT/p['path'])==p,('FROZEN_PIN_MISMATCH',p['path'])
    for row in f['cases']:
        assert pin(ROOT/row['input']['path'])==row['input']
        local=G/'inputs'/Path(row['input']['path']).name
        assert pin(local)['sha256']==row['input']['sha256']

def select_jobs(f,state):
    wave=state['wave']+1;jobs=[]
    null=next(row['tag'] for row in f['cases'] if 'answer' not in row)
    if wave in f['null_waves']:jobs.append(null)
    chosen=set()
    while state['queue'] and len(jobs)<2:
        tag=state['queue'].pop(0)
        if tag in state['accepted']:continue
        state['queue'].append(tag)
        if tag in chosen and len(state['queue'])>1:continue
        chosen.add(tag);jobs.insert(0,tag)
    return wave,jobs

def wave():
    elapsed=clock('stage2_wave_before',True);f=read(R/'FREEZE.json');verify_freeze(f);state=read(R/'STATE.json')
    if state['verdict']!='UNDECIDED':print(json.dumps(dict(status='DONE',verdict=state['verdict'])));return
    if elapsed+1200>12900:
        dump('STAGE2',dict(status='UNDECIDED_TIME_LIMIT',awake_seconds=elapsed,counts=state['counts'],accepted=list(state['accepted']),unresolved=state['queue'],reason='Cannot fit a full frozen1200second wave before25minute close reserve'))
        print('TIME_CLOSE',flush=True);return
    wave,jobs=select_jobs(f,state);active=[];results=[];beg=time.monotonic()
    assert len(jobs)<=2
    try:
        for slot,tag in enumerate(jobs):
            index=state['counts'][tag]+1;assert index<=30
            seed=f['seeds'][tag][index-1];name=f'{tag}_r{index:02d}';op=G/'outputs'/(name+'.json');assert not op.exists()
            inp=G/'inputs'/(tag+'.json');base=G/'workerroots'/name;base.mkdir(parents=True,exist_ok=True)
            fd=(G/'tmp'/(name+'.log')).open('w');launch=time.monotonic();env=os.environ.copy();env['TT1298_STARTED_MONO']=str(launch)
            args=[PY,'-B',str(ROOT/'scripts/pf1360_run.py'),'child',str(inp),str(op),'1200',str(seed)]
            proc=subprocess.Popen(args,cwd=base,stdout=fd,stderr=subprocess.STDOUT,env=env)
            active.append(dict(proc=proc,fd=fd,launch=launch,tag=tag,index=index,seed=seed,name=name,op=op,input=inp,args=args))
            event('CHILDREN',dict(event='launch',wave=wave,tag=name,pid=proc.pid,cap=1200,seed=seed,free_bytes=shutil.disk_usage(ROOT).free,args=args))
        last_heartbeat=0
        while active:
            for x in active[:]:
                proc=x['proc'];duration=time.monotonic()-x['launch']
                if proc.poll() is None and duration>1200:
                    proc.send_signal(signal.SIGTERM)
                    try:proc.wait(timeout=10)
                    except subprocess.TimeoutExpired:proc.kill()
                if proc.poll() is None:continue
                proc.wait();x['fd'].close();active.remove(x)
                event('CHILDREN',dict(event='reap',wave=wave,tag=x['name'],pid=proc.pid,returncode=proc.returncode,seconds=time.monotonic()-x['launch']))
                assert proc.returncode==0 and x['op'].exists(),('FRESH_CHILD_FAILED',x['name'],(G/'tmp'/(x['name']+'.log')).read_text()[-2500:])
                p=read(x['input']);out=read(x['op']);pr=projection(p,out['key'])
                assert pr['text']==out['plaintext'] and abs(pr['objective']-out['objective'])<1e-7
                assert abs(lm_score(out['plaintext'],p['language'])-out['lm'])<1e-7
                assessment=assess(p,out,f['threshold'])
                result=dict(tag=x['tag'],restart=x['index'],seed=x['seed'],wave=wave,cap=1200,seconds=out['seconds'],output=pin(x['op']),input=pin(x['input']),**assessment)
                results.append(result);state['counts'][x['tag']]+=1
                if x['tag']!='fresh_null_en' and assessment['accepted']:
                    state['accepted'][x['tag']]=result
                if x['tag']=='fresh_null_en':state['null_results'].append(result)
                print(json.dumps(dict(event='endpoint_sealed',**result)),flush=True)
            if time.monotonic()-last_heartbeat>45:
                last_heartbeat=time.monotonic()
                print(json.dumps(dict(event='heartbeat',wave=wave,seconds=round(time.monotonic()-beg),active=[x['name'] for x in active],accepted_before_this_wave=len(state['grades']))),flush=True)
            if active:time.sleep(3)
    finally:
        for x in active:
            if x['proc'].poll() is None:x['proc'].send_signal(signal.SIGTERM)
            try:x['proc'].wait(timeout=10)
            except subprocess.TimeoutExpired:x['proc'].kill();x['proc'].wait()
            x['fd'].close();event('CHILDREN',dict(event='reap',wave=wave,tag=x['name'],pid=x['proc'].pid,returncode=x['proc'].returncode,exception=True))
    state['wave']=wave;state['runs'].extend(results);state['queue']=[tag for tag in state['queue'] if tag not in state['accepted']]
    dump(f'WAVE_{wave:02d}_SEALED',dict(utc=utc(),rows=results,seconds=time.monotonic()-beg,answers_opened=False,input_only_decisions=True))
    dump('STATE',state)
    checkpoint(f'seal wave {wave} outputs before accepted answer reveal',extras=['scripts/pf1360_portfolio.py'])
    grade_accepted()

def grade_accepted():
    clock('stage2_grade_before');f=read(R/'FREEZE.json');state=read(R/'STATE.json')
    for tag,selected in state['accepted'].items():
        if tag in state['grades']:continue
        seal=read(R/f'WAVE_{selected["wave"]:02d}_SEALED.json')
        assert any(row['output']==selected['output'] for row in seal['rows'])
        spec=next(r for r in f['cases'] if r['tag']==tag)
        assert pin(ROOT/spec['answer']['path'])==spec['answer']
        event('ANSWER_OPEN',dict(tag=tag,reason='accepted input-only frozen rule; output already committed',seal=pin(R/f'WAVE_{selected["wave"]:02d}_SEALED.json')))
        ans=read(ROOT/spec['answer']['path']);p=read(ROOT/spec['input']['path']);out=read(ROOT/selected['output']['path'])
        correct=sum(x==y for rr,ss in zip(ans['plaintext'],out['plaintext']) for x,y in zip(rr,ss))
        planted_valid=certificate(p,ans['key'],ans['plaintext']) and physical(ans['plaintext'],ans['key'],p['n'])==p['ciphertext']
        recovered_valid=certificate(p,out['key'],out['plaintext']) and physical(out['plaintext'],out['key'],p['n'])==p['ciphertext']
        equivalent=bool(planted_valid and recovered_valid)
        state['grades'][tag]=dict(graded_utc=utc(),correct=correct,total=1027,accuracy=correct/1027,pass_rule=bool(correct>=1007 and equivalent),all_residuals_ciphertext_equivalent=equivalent,residual_characters=1027-correct,planted_key_legal=legal(ans['key'],29),recovered_key_legal=legal(out['key'],29),all_nine_exact_reencrypt=recovered_valid,output=selected['output'])
    failed=any(not r['pass_rule'] for r in state['grades'].values()) or any(r['accepted'] or r['readable'] for r in state['null_results'])
    null_complete=len(state['null_results'])==3
    if null_complete and failed:state['verdict']='FAIL'
    elif null_complete and sum(r['pass_rule'] for r in state['grades'].values())>=3:state['verdict']='PASS_PRACTICE_SCOPE'
    elif not state['queue'] and null_complete:state['verdict']='FAIL'
    dump('STATE',state);dump('STAGE2',dict(status=state['verdict'],counts=state['counts'],accepted=state['grades'],null_results=state['null_results'],unresolved=state['queue'],awake_seconds=clock('stage2_grade_after')))
    checkpoint(f'grade accepted wave {state["wave"]} plants',extras=['scripts/pf1360_portfolio.py'])
    print(json.dumps(dict(event='wave_finished',wave=state['wave'],counts=state['counts'],accepted=state['grades'],null_runs=len(state['null_results']),verdict=state['verdict'])),flush=True)

if __name__=='__main__':globals()[sys.argv[1]]()
