"""Two-worker resumable synthetic puzzle job; this program never reads answers.

Each finished segment is atomically committed before another is launched.
Interrupted segments may restart; finished segments and cases are skipped.
"""
from tt1298_job_common import *
import signal
defs(ROOT/'scripts/tq1283_child.py',{'parse'},globals())
def selected(a,b):
    if a is None:return b
    if a['certificate']!=b['certificate']:return b if b['certificate'] else a
    k='lm' if a['certificate'] else 'objective'
    return b if b[k]>a[k] else a
def run():
    plan=read(G/'JOB_PLAN.json');workers=min(2,max(1,int(os.environ.get('LONGJOB_WORKERS','2'))));stopping=False;fatal=None;active={};states={}
    for p in plan['pins']:assert pin(ROOT/p['path'])==p,('JOB_PIN_MISMATCH',p['path'])
    planhash=pin(G/'JOB_PLAN.json')['sha256']
    for case in plan['cases']:
        assert pin(G/case['input'])['sha256']==case['input_sha256']
        path=G/'state'/(case['tag']+'.json')
        states[case['tag']]=read(path) if path.exists() else dict(tag=case['tag'],plan_sha256=planhash,completed_segments=0,charged_seconds=0,status='PENDING',best=None)
        assert states[case['tag']]['plan_sha256']==planhash
        st=states[case['tag']]
        if st['best']:assert pin(G/st['best']['path'])['sha256']==st['best']['sha256']
        if st.get('inflight'):
            op=G/'outputs'/f'{case["tag"]}_seg{st["inflight"]["segment"]}.json'
            if not op.exists():
                # An unclean interruption has no trustworthy elapsed receipt.
                # Charge its whole reservation so restarts cannot extend14h.
                st['charged_seconds']+=st['inflight']['cap'];st.pop('inflight')
                if st['charged_seconds']>=plan['case_worker_seconds']:st['status']='CAPPED'
                write(path,st)
    def interrupted(*_):
        nonlocal stopping
        stopping=True
    for sig in (signal.SIGTERM,signal.SIGINT):signal.signal(sig,interrupted)
    def progress(reason):
        dump('PROGRESS',dict(utc=utc(),reason=reason,workers=workers,plan_sha256=planhash,cases=list(states.values()),active=[dict(tag=k,segment=v['seg'],pid=v['child'].pid) for k,v in active.items()],fatal=fatal))
    def finish(case,out,seg,charged,reason):
        nonlocal fatal
        tag=case['tag'];p=read(G/case['input']);out['certificate']=certificate(p,out['key'],out['plaintext']);assert legal(out['key'],p['n'],p['a'])
        st=states[tag];assert seg==st['completed_segments']+1
        old=read(G/st['best']['path']) if st['best'] else None;best=selected(old,out)
        bp=G/'state'/f'{tag}_best_after_{seg}.json';write(bp,best)
        st.update(completed_segments=seg,charged_seconds=st['charged_seconds']+charged,best=dict(path=str(bp.relative_to(G)),sha256=pin(bp)['sha256']),last_segment_reason=reason)
        st.pop('inflight',None)
        st['status']='CERTIFIED' if best['certificate'] else 'CAPPED' if st['charged_seconds']>=plan['case_worker_seconds'] else 'PENDING'
        if case['kind']!='plant' and best['certificate']:fatal='NULL_CERTIFICATE_STOP';st['status']='NULL_CERTIFICATE_STOP'
        write(G/'state'/(tag+'.json'),st);progress('segment_finished_'+tag)
    def candidate(x):
        native=Path(str(x['op'].with_suffix(''))+'.native_output')
        paths=[native]+sorted(native.parent.glob(native.name+'.at*'))
        for path in paths:
            if not path.exists():continue
            stamp=path.stat().st_mtime_ns
            if x['checked'].get(str(path))==stamp:continue
            x['checked'][str(path)]=stamp
            v=parse(path)
            if certificate(x['packet'],v['key'],v['plaintext']):
                v.update(certificate=True,seconds=time.monotonic()-x['start'],seed=x['seed']);return v
        return None
    progress('startup_resume')
    try:
        while True:
            if not stopping and not fatal:
                for case in plan['cases']:
                    if len(active)>=workers:break
                    tag=case['tag'];st=states[tag]
                    if tag in active or st['status']!='PENDING':continue
                    seg=st['completed_segments']+1;op=G/'outputs'/f'{tag}_seg{seg}.json'
                    # A crash after output release but before state commit must
                    # not cause a finished segment to be repeated.
                    if op.exists():
                        out=read(op);finish(case,out,seg,min(plan['segment_seconds'],plan['case_worker_seconds']-st['charged_seconds']),'recovered_released_output');continue
                    clock('job_launch',solver=True,tag=tag,segment=seg)
                    cap=min(plan['segment_seconds'],plan['case_worker_seconds']-st['charged_seconds']);seed=case['search_seed']+100000*(seg-1)
                    stem=op.with_suffix('')
                    for path in op.parent.glob(stem.name+'.native_output*'):path.unlink()
                    fd=op.with_suffix('.log').open('w');started=time.monotonic();env=os.environ.copy();env.update(TT1298_JOB_STORAGE=str(G),TT1298_STARTED_MONO=str(started))
                    args=[PY,'-B','scripts/tt1298_job_child.py',str(G/case['input']),str(op),str(cap),str(seed)]
                    if seg>1 and seg%2:args.append(str(G/st['best']['path']))
                    st['inflight']=dict(segment=seg,cap=cap,launched_utc=utc());write(G/'state'/(tag+'.json'),st)
                    c=subprocess.Popen(args,stdout=fd,stderr=subprocess.STDOUT,env=env)
                    active[tag]=dict(child=c,fd=fd,start=started,op=op,case=case,seg=seg,cap=cap,seed=seed,packet=read(G/case['input']),checked={})
                    event('CHILDREN',dict(event='launch',tag=tag,segment=seg,pid=c.pid,seed=seed,cap=cap));progress('launched_'+tag)
            for tag,x in list(active.items()):
                c=x['child'];early=None
                if c.poll() is None and not stopping and not fatal:early=candidate(x)
                if early is not None:
                    c.terminate();c.wait(timeout=20);write(x['op'],early)
                elif c.poll() is None and (stopping or fatal or time.monotonic()-x['start']>x['cap']):c.terminate();c.wait(timeout=20)
                if c.poll() is not None:
                    rc=c.wait();x['fd'].close();del active[tag]
                    event('CHILDREN',dict(event='reap',tag=tag,segment=x['seg'],pid=c.pid,returncode=rc,seconds=time.monotonic()-x['start'],early_certificate=early is not None))
                    if x['op'].exists():finish(x['case'],read(x['op']),x['seg'],min(x['cap'],time.monotonic()-x['start']) if early is not None else x['cap'],'early_certificate' if early is not None else 'released_output')
                    else:
                        st=states[tag];st['charged_seconds']+=min(x['cap'],time.monotonic()-x['start']);st.pop('inflight',None)
                        native=Path(str(x['op'].with_suffix(''))+'.native_output')
                        if native.exists():
                            v=parse(native);v['certificate']=certificate(x['packet'],v['key'],v['plaintext'])
                            v.update(seconds=min(x['cap'],time.monotonic()-x['start']),seed=x['seed'],partial=True)
                            prior=read(G/st['best']['path']) if st['best'] else None;v=selected(prior,v);bp=G/'state'/f'{tag}_partial_{x["seg"]}_{time.time_ns()}.json';write(bp,v);st['best']=dict(path=str(bp.relative_to(G)),sha256=pin(bp)['sha256'])
                            if v['certificate']:
                                st['status']='CERTIFIED'
                                if x['case']['kind']!='plant':fatal='NULL_CERTIFICATE_STOP';st['status']='NULL_CERTIFICATE_STOP'
                        if st['charged_seconds']>=plan['case_worker_seconds'] and st['status']=='PENDING':st['status']='CAPPED'
                        st['last_segment_reason']='interrupted_partial';write(G/'state'/(tag+'.json'),st)
                        if not stopping and not fatal:fatal='CHILD_ERROR_'+tag
            if (stopping or fatal) and not active:break
            if not active and all(s['status']!='PENDING' for s in states.values()):break
            time.sleep(5)
        progress('interrupted' if stopping else 'finished')
        if not stopping:dump('RESULT',dict(utc=utc(),plan_sha256=planhash,cases=list(states.values()),fatal=fatal,answers_opened=False,worker_limit=workers))
    finally:
        for x in active.values():
            if x['child'].poll() is None:x['child'].terminate()
            x['child'].wait(timeout=20);x['fd'].close()
    return 2 if fatal else 0
if __name__=='__main__':sys.exit(run())
