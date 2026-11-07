"""Serial bounded own-child calls; timeout is CAPPED and every child is reaped."""
from tc1154_common import *

def engine_source(engine):
    return ROOT/'scripts'/('tc1154_native.cpp' if engine=='tc1154_native' else engine)

def child(script,args,cap,out,tag):
    out=Path(out);assert not out.exists(),('OUTPUT_EXISTS',str(out))
    log=G/'tmp'/f'{tag}.log';started=time.monotonic()
    if script=='tc1154_native':
        build=read(R/'NATIVE_BUILD1154.json')
        assert pin(G/'native1154')==build['binary'] and pin(engine_source(script))==build['source']
        if 'z3_library' in build:
            lib=build['z3_library'];assert hashlib.sha256(Path(lib['path']).read_bytes()).hexdigest()==lib['sha256']
        command=[str(G/'native1154'),*map(str,args)]
    else:command=[sys.executable,str(ROOT/'scripts'/script),*map(str,args)]
    with log.open('wb') as f:
        proc=subprocess.Popen(command,cwd=ROOT,env=os.environ.copy(),stdout=f,stderr=subprocess.STDOUT)
        killed=False
        try:rc=proc.wait(timeout=cap)
        except subprocess.TimeoutExpired:
            proc.kill();rc=proc.wait();killed=True
    assert proc.poll() is not None
    if killed:
        progress=read(str(out)+'.progress.json') if Path(str(out)+'.progress.json').exists() else {}
        if not (progress.get('phase')=='check_returned' and progress.get('nodes_available')):
            progress['nodes_at_last_checkpoint']=progress.get('nodes')
            progress['nodes']=None
            progress['node_count_status']='UNAVAILABLE: native check did not return before outer kill; initial checkpoint zero is not a measured total.'
        write(out,dict(status='CAPPED',reason='FOREGROUND_CHILD_DEADLINE',progress=progress,keys=[],seconds=time.monotonic()-started))
    elif rc:
        write(out,dict(status='ERROR',returncode=rc,log=pin(log),keys=[],seconds=time.monotonic()-started))
        print(log.read_text()[-6000:],flush=True)
    result=read(out)
    row=dict(tag=tag,command=command,cap_seconds=cap,seconds=time.monotonic()-started,child_pid=proc.pid,returncode=rc,killed=killed,reaped=True,status=result['status'],log=pin(log))
    with (R/'CHILDREN1154.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
    return result,row
