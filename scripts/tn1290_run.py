"""Timed, memory-bounded own-child puzzle experiments; all children reaped."""
from tn1290_common import *
import ctypes
def start_child(tag,p,backend):
    elapsed=clock('launch_'+tag,True);cap=p['cap'];assert 12600-elapsed>cap+180,'CLOSEOUT_RESERVE'
    ip=G/'inputs'/(tag+'.json');op=G/'outputs'/(tag+'.json');log=op.with_suffix('.log');assert not op.exists(),tag
    write(ip,p);tick=time.monotonic();env=os.environ.copy();env['TC1245_CASE_STARTED_MONO']=str(tick)
    command=[PY,'-B','scripts/tn1290_names.py',str(ip),str(op)]if backend=='names'else[PY,'-B','scripts/tn1290_backend.py',backend,str(ip),str(op)]
    with log.open('w')as f:
        child=subprocess.Popen(command,cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT)
    event('CHILDREN',dict(event='launch',tag=tag,pid=child.pid,cap=cap,free_bytes=shutil.disk_usage(ROOT).free,backend=backend))
    return dict(tag=tag,p=p,backend=backend,cap=cap,ip=ip,op=op,log=log,tick=tick,child=child,peak=0,why=None)
def finish_child(job):
    child=job['child'];op=job['op'];rc=child.wait();seconds=time.monotonic()-job['tick'];why=job['why']
    # Polling can first observe an already exited child just after its cap.
    # Conservatively reject that output too; never credit a late certificate.
    if seconds>job['cap']and not why:why='POST_CAP_COMPLETION_UNCREDITED'
    event('CHILDREN',dict(event='reap',tag=job['tag'],pid=child.pid,returncode=rc,seconds=seconds,reason=why,peak_rss_bytes=job['peak']))
    if why:
        if op.exists():op.rename(Path(str(op)+'.late_uncredited'))
        write(op,dict(status='CAPPED',reason=why,keys=[],seconds=seconds))
    if rc and not why:write(op,dict(status='ERROR',reason='CHILD_EXIT_'+str(rc),keys=[],seconds=seconds))
    out=read(op);progress=Path(str(op)+'.progress.json')
    row=dict(tag=job['tag'],backend=job['backend'],status=out['status'],reason=out.get('reason'),certified=len(out['keys']),seconds=seconds,input=pin(job['ip']),output=pin(op),log=pin(job['log']),peak_rss_bytes=job['peak'])
    if progress.exists():row['progress']=read(progress)
    event('CALLS',row);print('DONE',job['tag'],out['status'],out.get('reason'),round(seconds,3),flush=True)
    return out,row
def batch(jobs):
    # A single sleeping controller manages at most two numerical children.
    # There is no controller thread pool or numerical controller work.
    pending=collections.deque(jobs);active=[];out=[]
    lib=ctypes.CDLL('/usr/lib/libproc.dylib');buf=ctypes.create_string_buffer(96)
    try:
        while pending or active:
            while pending and len(active)<2:active.append(start_child(*pending.popleft()))
            for job in active[:]:
                child=job['child']
                if child.poll()is None:
                    got=lib.proc_pidinfo(child.pid,4,0,buf,96)
                    if got==96:
                        rss=(ctypes.c_uint64*2).from_buffer(buf)[1];job['peak']=max(job['peak'],rss)
                        if rss>4*1024**3:job['why']='OWN_RSS_4_GIB'
                    elif child.poll()is None:job['why']='OWN_MEMORY_MONITOR_UNAVAILABLE'
                    if time.monotonic()-job['tick']>=job['cap']:job['why']='STRICT_INCLUSIVE_CAP'
                    if job['why'] and child.poll()is None:child.kill()
                if child.poll()is not None:
                    out.append(finish_child(job));active.remove(job)
            if active:time.sleep(.5)
    finally:
        for job in active:
            if job['child'].poll()is None:job['child'].kill()
            job['child'].wait()
            event('CHILDREN',dict(event='emergency_reap',tag=job['tag'],pid=job['child'].pid))
    assert all(o['status']!='ERROR'for o,r in out),'CHILD_IMPLEMENTATION_ERROR'
    return out
def stage0():
    clock('stage0_roundtrips',True);model=base();jobs=[]
    for i in range(3):
        p,a=plant(model,'EN'if i<2 else'FI',1290000001000+i,60);p.update(fixed_q=a['q'],fixed_actions={str(j):v for j,v in enumerate(a['T'])})
        independent(p,a)
        for backend in ('round','core'):jobs.append((f'known{i}_{backend}',p,backend))
    out=batch(jobs);assert all(o['keys']for o,r in out),'KNOWN_KEY_ROUNDTRIP_FAIL'
    dump('STAGE0',dict(status='PASS',plants=3,backend_checks=6,independent_characters=3081,rows=[r for o,r in out]));checkpoint('STAGE0',status='PASS')
def stage1():
    clock('stage1_start',True);jobs=[]
    for backend in ('round','core'):
        for lang in ('EN','FI'):jobs.append((f'{backend}_{lang}83',read(G/'inputs'/(lang+'83.json')),backend))
    out=batch(jobs);dump('STAGE1_PLANTS',dict(rows=[r for o,r in out]));checkpoint('STAGE1_PLANTS')
    jobs=[]
    for lang in ('EN','FI'):
        p=read(G/'inputs'/(lang+'83.json'));order=early(p);q=p['fixed_q'][:];u,v=order[:2];q[u],q[v]=q[v],q[u]
        wrong=dict(p,fixed_q=q);shuffled=read(G/'inputs'/(lang+'83.json'));rng=random.Random(1290000002000+(lang=='FI'))
        for row in shuffled['crib']:rng.shuffle(row)
        shuffled['copies']=[]
        for backend in ('round','core'):
            jobs += [(f'{backend}_{lang}_wrong83',wrong,backend),(f'{backend}_{lang}_shuffle83',shuffled,backend)]
    controls=batch(jobs);assert all(not o['keys']for o,r in controls),'LEGAL_CONTROL_KEY'
    dump('STAGE1_CONTROLS',dict(clean=True,rows=[r for o,r in controls]));checkpoint('STAGE1_CONTROLS')
    fi=[(o,r)for o,r in out if r['tag'].endswith('FI83')]
    if not any(o['keys']for o,r in fi):
        clock('stage1_canonical_retry',True);model=base();p=read(G/'inputs/FI83.json');a=read(G/'evaluation/pilot_FI.json');T=[r[:]for r in a['T']]
        never=[2,5,16,22,23,25]
        for j in never:T[j]=list(range(83))
        # This stronger diagnostic changes no observed ciphertext. Canonical
        # choices are witnesses, not a claim every global solution uses them.
        independent(p,dict(T=T,q=a['q'],plaintext=p['crib']))
        fixed=dict(p['fixed_actions']);fixed.update({str(j):T[j]for j in never});retry=dict(p,fixed_actions=fixed)
        rr=batch([(f'{b}_FI83_canonical',retry,b)for b in ('round','core')]);out+=rr
        dump('STAGE1_CANONICAL',dict(actions=never,ciphertext_preserved=True,rows=[r for o,r in rr]));checkpoint('STAGE1_CANONICAL')
        fi += rr
    cert=[r for o,r in fi if o['keys']]
    verdict=dict(status='PASS'if cert else'STOP_PLANT_HARD_WITH_NAMES',fi_certificates=len(cert),chosen_backend=min(cert,key=lambda r:r['seconds'])['backend']if cert else None,rows=[r for o,r in out],controls_clean=True)
    dump('STAGE1',verdict);checkpoint('STAGE1',status=verdict['status']);return verdict
def stage2():
    clock('stage2_begin',True);stage1=read(R/'STAGE1.json')
    assert stage1['status']=='PASS'and stage1['controls_clean']and stage1['chosen_backend']=='round'
    assert read(R/'STAGE2_CHECKS.json')['status']=='PASS'
    dump('STAGE2_SETTINGS',dict(utc=utc(),backend='1256 exact sparse reset-name bijection',soft_pass=False,soft_assumptions=0,whole_text=True,model='narrow L1249',rungs=[62,40,20,0],cap_by_names={'62':600,'40':600,'20':600,'0':1500},anchor_order='earliest within-message occurrence, then glyph',memory_bytes=4*1024**3,code=[pin(ROOT/'scripts/tn1290_names.py'),pin(ROOT/'scripts/tn1290_run.py')],gate='at least one of two zero-name dev plants certified; all controls have no legal output'))
    rows=[]
    for m in (62,40,20,0):
        clock('stage2_rung_'+str(m),True);jobs=[]
        for lang in ('EN','FI'):
            p=read(G/'inputs'/('pilot_'+lang+'.json'));a=read(G/'evaluation'/('pilot_'+lang+'.json'))
            p=dict(p,cap=1500 if m==0 else 600,fixed_names={str(g):a['q'][g]for g in early(p)[:m]})
            jobs.append((f'names_{lang}_{m}',p,'names'))
        out=batch(jobs);r=[r for o,r in out];rows+=r;dump('LADDER_'+str(m),dict(rows=r));checkpoint('LADDER_'+str(m))
    jobs=[]
    for m in (62,0):
        for lang in ('EN','FI'):
            p=read(G/'inputs'/('pilot_'+lang+'.json'));a=read(G/'evaluation'/('pilot_'+lang+'.json'));order=early(p)
            cap=1500 if m==0 else 600;names={str(g):a['q'][g]for g in order[:m]};u,v=order[:2]
            wrong=dict(names);wrong[str(u)]=a['q'][v];wrong[str(v)]=a['q'][u]
            jobs.append((f'names_{lang}_{m}_wrong',dict(p,cap=cap,fixed_names=wrong),'names'))
            shuffled=read(G/'inputs'/('pilot_'+lang+'.json'));rng=random.Random(1290000005000+m+(lang=='FI'))
            for rr in shuffled['crib']:rng.shuffle(rr)
            jobs.append((f'names_{lang}_{m}_shuffle',dict(shuffled,cap=cap,copies=[],fixed_names=names),'names'))
    controls=batch(jobs);clean=all(not o['keys']for o,r in controls)
    dump('STAGE2_CONTROLS',dict(clean=clean,rows=[r for o,r in controls],zero_name_wrong_control='baseline zero names plus two injected false anchors; shuffle control has exactly zero names'))
    frontier={lang:min([int(r['tag'].split('_')[-1])for r in rows if r['tag'].startswith('names_'+lang+'_')and r['certified']]+([83]if any(r['tag'].endswith(lang+'83')and r['certified']for r in stage1['rows'])else[]),default=None)for lang in ('EN','FI')}
    zero=sum(r['certified']>0 for r in rows if r['tag'].endswith('_0'))
    verdict=dict(status='PASS'if zero>=1 and clean else'FAIL',zero_name_certified=zero,dev_plants=2,controls_clean=clean,frontier=frontier,rows=rows,control_rows=[r for o,r in controls])
    dump('STAGE2',verdict);checkpoint('STAGE2',status=verdict['status']);return verdict
if __name__=='__main__':
    {'stage0':stage0,'stage1':stage1,'stage2':stage2}[sys.argv[1]]()
