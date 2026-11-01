"""Clock-gated own-child supervision and prospective charge persistence."""
import os,sys,json,signal,subprocess,resource,time,hashlib
from pathlib import Path
from datetime import datetime,timezone
D=Path(__file__).resolve().parent
PY='/Users/vycdev/eyeloop/venv/bin/python3.12'
BOOT=D/'boot754.py'
for timer in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF):signal.setitimer(timer,0)
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[key]='1'
os.environ.update(TMPDIR=str(D/'generated/tmp'),TMP=str(D/'generated/tmp'),TEMP=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'),PYTHONPYCACHEPREFIX=str(D/'generated/cache'))
def utc():return datetime.now(timezone.utc)
def append(name,obj):
    with (D/name).open('a') as f:f.write(json.dumps(obj,sort_keys=True)+'\n')
def checkpoint(stage,event,**kw):
    now=utc();assert now<datetime(2026,11,2,0,9,45,tzinfo=timezone.utc),'delivery reserve has begun'
    append('CHECKPOINTS.jsonl',dict(stage=stage,event=event,utc=now.isoformat(),awake_seconds=(now-datetime(2026,11,1,21,39,45,tzinfo=timezone.utc)).total_seconds(),**kw))
def load(name):return json.loads((D/(name+'.json')).read_text())
def put(name,x):
    from codec import dump
    (D/(name+'.json')).write_bytes(dump(x))
def supervise(stage):
    checkpoint(stage,'BEFORE')
    schedule=json.loads((D/'schedule.json').read_text())
    if stage in schedule['actual_catalogues']:allowance=schedule['full_bounds']
    elif stage in ['contract','controls']:allowance={'fixed_group':'controls_contract_oracles','cpu_max':180}
    else:allowance={'fixed_group':'supervision_compare_delivery','cpu_max':10}
    assert not (D/(stage+'.json')).exists(),'no stage relaunch'
    append('CHARGES.jsonl',dict(stage=stage,event='FULL_ALLOWANCE_CHARGED_BEFORE_SPAWN',utc=utc().isoformat(),allowance=allowance))
    usage=resource.getrusage(resource.RUSAGE_CHILDREN);cpu0=usage.ru_utime+usage.ru_stime;t0=time.monotonic()
    p=subprocess.Popen([PY,'-I','-S','-B',str(BOOT),str(D/'worker.py'),stage],cwd=D.parents[1],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=os.environ.copy())
    append('RUNTIME.jsonl',dict(stage=stage,event='SPAWN',pid=p.pid,utc=utc().isoformat()))
    try:
        if stage=='interrupt':
            entry=p.stdout.readline();assert entry==b'ENTRY857\n';p.terminate();out,err=p.communicate(timeout=10);out=entry+out
        else:out,err=p.communicate(timeout=240 if stage in ['contract','controls'] else 60)
    except BaseException:
        # Only the handle just created here is touched. Always collect it.
        if p.poll() is None:p.terminate()
        try:out,err=p.communicate(timeout=10)
        except subprocess.TimeoutExpired:p.kill();out,err=p.communicate()
        raise
    finally:
        usage=resource.getrusage(resource.RUSAGE_CHILDREN);cpu=usage.ru_utime+usage.ru_stime-cpu0
        record=dict(stage=stage,event='COLLECTED',pid=p.pid,returncode=p.returncode,utc=utc().isoformat(),child_cpu=cpu,wall=time.monotonic()-t0)
        append('RUNTIME.jsonl',record)
        (D/'generated'/(stage+'.stdout')).write_bytes(out if 'out' in locals() else b'')
        (D/'generated'/(stage+'.stderr')).write_bytes(err if 'err' in locals() else b'')
        checkpoint(stage,'AFTER',**{k:v for k,v in record.items() if k not in ['stage','event','utc']})
    expected=-signal.SIGTERM if stage=='interrupt' else 0
    assert p.returncode==expected,(stage,p.returncode,err.decode(errors='replace'))
    if stage=='interrupt':put(stage,dict(status='PASS',owned_handle_only=True,collected=True,returncode=p.returncode,entry=out.decode().strip()))
    return load(stage)
def budget(premain=False):
    import budget_check
    checkpoint('premain' if premain else 'precheck','BEFORE')
    s=json.loads((D/'schedule.json').read_text());r=budget_check.check(s,4 if premain else 0,premain)
    import copy
    rejected=[]
    for what in ['reserve','preparation']:
        bad=copy.deepcopy(s)
        if what=='reserve':bad['unused_reserves_per_screen']=0
        else:bad['preparation_passes']+=1
        try:budget_check.check(bad,4 if premain else 0,premain)
        except AssertionError:rejected.append(what)
    assert len(rejected)==2;r['checker_faults_rejected']=rejected
    if premain:
        for name in ['contract','controls','coldA','coldB','suppress','global12']:
            data=load(name)
            assert data.get('status','PASS')=='PASS'
        assert load('cold_compare')['status']=='PASS'
        charges=[json.loads(x) for x in (D/'CHARGES.jsonl').read_text().splitlines()]
        actual=[x['stage'] for x in charges if x['stage'] in s['actual_catalogues']]
        assert actual==['coldA','coldB','suppress','global12']
        r['actual_spent_full_allowances']=actual
        r['all_eight_reserves_unused']=True
    put('PREMAIN_AUTHORIZATION' if premain else 'PRECHECK',r)
    checkpoint('premain' if premain else 'precheck','AFTER')
    return r
def compare(left,right,name):
    checkpoint(name,'BEFORE')
    import pipeline
    r=pipeline.compare(D/'generated'/left,D/'generated'/right);put(name,r);checkpoint(name,'AFTER');return r
def main():
    command=sys.argv[1]
    if command=='budget':r=budget()
    elif command=='pilot':
        # Full scientific freeze in Git must already exist, and source hashes
        # must be unchanged. No scientific outcome is allowed before this pin.
        freeze=load('FREEZE')
        for path,pin in freeze['sources'].items():assert hashlib.sha256((D/path).read_bytes()).hexdigest()==pin['sha256']
        assert load('PRECHECK')['status']=='PASS'
        for stage in ['interrupt','contract','controls','coldA','coldB','suppress','global12']:supervise(stage)
        r=compare('coldA','coldB','cold_compare')
    elif command=='premain':r=budget(True)
    elif command=='main':
        assert load('PREMAIN_AUTHORIZATION')['status']=='PASS'
        freeze=load('FREEZE')
        for path,pin in freeze['sources'].items():assert hashlib.sha256((D/path).read_bytes()).hexdigest()==pin['sha256']
        supervise('mainA');supervise('mainB');r=compare('mainA','mainB','main_compare')
        assert load('coldA')['seals']==load('mainA')['seals']
        put('OWN_SCIENCE_SEAL',dict(status='PASS',utc=utc().isoformat(),cold=load('cold_compare'),main=load('main_compare'),cold_main_seal_objects_equal=True,historical_855_detail_read=False))
    else:raise ValueError(command)
    print(json.dumps(dict(command=command,status='PASS',result_summary={k:v for k,v in r.items() if k in ['totals','equivalents','status','total_bytes']}),sort_keys=True))
if __name__=='__main__':main()
