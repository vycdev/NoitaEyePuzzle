"""One serial bounded puzzle child, blocking wait4, exact per-child peak RSS."""
from tc1157_common import *
import signal

def engine_source(engine='tc1157_native'):
    return ROOT/'scripts'/('tc1157_native.cpp' if engine=='tc1157_native' else engine)

def child(engine,args,cap,out,tag):
    out=Path(out);assert not out.exists(),('OUTPUT_EXISTS',str(out))
    if engine=='tc1157_native':
        b=read(R/'NATIVE_BUILD1157.json')
        assert pin(G/'native1157')==b['binary'] and pin(engine_source())==b['source']
        command=[str(G/'native1157'),*map(str,args)]
    else:command=[sys.executable,str(ROOT/'scripts'/engine),*map(str,args)]
    log=G/'tmp'/f'{tag}.log';start=time.monotonic();killed=False
    def deadline(signum,frame):raise TimeoutError('OWN_CHILD_DEADLINE')
    previous=signal.signal(signal.SIGALRM,deadline)
    with log.open('wb') as stream:
        proc=subprocess.Popen(command,cwd=ROOT,env=os.environ.copy(),stdout=stream,stderr=subprocess.STDOUT)
        try:
            signal.setitimer(signal.ITIMER_REAL,cap)
            try:pid,status,usage=os.wait4(proc.pid,0)
            except TimeoutError:
                proc.kill();pid,status,usage=os.wait4(proc.pid,0);killed=True
        finally:
            signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,previous)
        assert pid==proc.pid
        proc.returncode=os.waitstatus_to_exitcode(status)
    rss=int(usage.ru_maxrss*(1 if sys.platform=='darwin' else 1024))
    if killed or not out.exists():
        progress=read(str(out)+'.progress.json') if Path(str(out)+'.progress.json').exists() else {}
        progress['nodes_at_last_checkpoint']=progress.get('nodes');progress['nodes']=None
        progress['nodes_available']=False
        reason='FOREGROUND_CHILD_DEADLINE' if killed else 'CHILD_PROCESS_EXIT_WITHOUT_OUTPUT'
        status='CAPPED' if killed or 'out of memory' in log.read_text().lower() else 'ERROR'
        write(out,dict(status=status,reason=reason,progress=progress,keys=[],seconds=time.monotonic()-start))
    result=read(out)
    if result['status']=='ERROR' and any(s in result.get('reason','').lower() for s in ('out of memory','memout','max. memory')):
        result['status']='CAPPED';write(out,result)
    row=dict(tag=tag,command=command,cap_seconds=cap,seconds=time.monotonic()-start,child_pid=proc.pid,returncode=proc.returncode,killed=killed,reaped=True,status=result['status'],peak_rss_bytes=rss,solver_memory_cap_MiB=6144 if engine=='tc1157_native' else None,log=pin(log))
    with (R/'CHILDREN1157.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
    if result['status']=='ERROR':print(log.read_text()[-3000:],flush=True)
    return result,row
