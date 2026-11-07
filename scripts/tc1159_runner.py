"""One puzzle child: blocking wait4, own-child RSS guard, exact final peak."""
from tc1159_common import *
import signal,ctypes as C
class Usage(C.Structure):
    _fields_=[('uuid',C.c_byte*16)]+[(k,C.c_uint64) for k in ('user','system','pkg_idle','interrupt','pageins','wired','resident','physical','start','exit')]
LIB=C.CDLL('/usr/lib/libproc.dylib',use_errno=True)
LIB.proc_pid_rusage.argtypes=[C.c_int,C.c_int,C.c_void_p]

def engine_source(engine='tc1159_native'):
    return ROOT/'scripts'/('tc1159_e1.cpp' if engine=='tc1159_native' else engine)

def child(engine,args,cap,out,tag):
    out=Path(out);assert not out.exists(),('OUTPUT_EXISTS',str(out))
    if engine=='tc1159_native':
        b=read(R/'BUILD_E1_1159.json');assert pin(G/'e1_1159')==b['binary'] and pin(engine_source())==b['source']
        command=[str(G/'e1_1159'),*map(str,args)]
    else:command=[sys.executable,str(ROOT/'scripts'/engine),*map(str,args)]
    log=G/'tmp'/f'{tag}.log';assert not log.exists();start=time.monotonic();killed=False;why=None;sample_peak=0;polls=0
    def guard(signum,frame):
        nonlocal sample_peak,polls,why
        u=Usage();rc=LIB.proc_pid_rusage(proc.pid,0,C.byref(u));polls+=1
        if rc==0:sample_peak=max(sample_peak,u.resident)
        # Kill at5.5GiB to leave headroom below the explicit6GiB child budget.
        if rc==0 and u.resident>=5632*2**20:why='OWN_CHILD_RSS_GUARD_5632_MiB';raise TimeoutError(why)
        if time.monotonic()-start>=cap:why='OWN_CHILD_TIME_CAP';raise TimeoutError(why)
    previous=signal.signal(signal.SIGALRM,guard)
    with log.open('wb') as stream:
        proc=subprocess.Popen(command,cwd=ROOT,env=os.environ.copy(),stdout=stream,stderr=subprocess.STDOUT)
        write(G/'tmp'/f'{tag}_launch.json',dict(pid=proc.pid,command=command,only_this_parent_child=True,budget_MiB=6144,rss_guard_MiB=5632,managed_MiB=5000 if engine=='tc1159_native' else None))
        try:
            signal.setitimer(signal.ITIMER_REAL,.5,.5)
            try:pid,status,usage=os.wait4(proc.pid,0)
            except TimeoutError:
                proc.kill();pid,status,usage=os.wait4(proc.pid,0);killed=True
        finally:
            signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,previous)
        assert pid==proc.pid;proc.returncode=os.waitstatus_to_exitcode(status)
    rss=int(usage.ru_maxrss*(1 if sys.platform=='darwin' else 1024))
    if killed or not out.exists():
        progress=read(str(out)+'.progress.json') if Path(str(out)+'.progress.json').exists() else {}
        progress['nodes_at_last_checkpoint']=progress.get('nodes');progress['nodes']=None;progress['nodes_available']=False
        reason=why if killed else 'CHILD_PROCESS_EXIT_WITHOUT_OUTPUT'
        status='CAPPED' if killed or 'out of memory' in log.read_text().lower() else 'ERROR'
        write(out,dict(status=status,reason=reason,progress=progress,keys=[],seconds=time.monotonic()-start))
    result=read(out)
    if result['status']=='ERROR' and any(s in result.get('reason','').lower() for s in ('out of memory','memout','max. memory')):
        result['status']='CAPPED';write(out,result)
    row=dict(tag=tag,command=command,cap_seconds=cap,seconds=time.monotonic()-start,child_pid=proc.pid,returncode=proc.returncode,killed=killed,reaped=True,status=result['status'],peak_rss_bytes=rss,sampled_peak_rss_bytes=sample_peak,rss_samples=polls,rss_guard_MiB=5632,child_memory_budget_MiB=6144,solver_managed_memory_MiB=5000 if engine=='tc1159_native' else None,within_child_budget=rss<=6144*2**20,log=pin(log))
    with (R/'CHILDREN1159.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
    if result['status']=='ERROR':print(log.read_text()[-3000:],flush=True)
    return result,row
