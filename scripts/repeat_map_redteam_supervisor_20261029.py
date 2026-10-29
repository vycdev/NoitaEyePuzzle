"""Bounded task-owned recovery monitor. No endpoint-dependent sampling or Git actions."""
import datetime as dt
import hashlib
import json
import os
import pathlib
import subprocess
import sys
import time
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'results/repeat_map_redteam_20261029';GEN=OUT/'generated'
START=dt.datetime.fromisoformat(json.loads((OUT/'CLOCK_BASE.json').read_text())['start_utc']).timestamp()
DEADLINE=START+10800-300
NODE=['node','--single-threaded','--no-concurrent-recompilation','--no-concurrent-marking','--no-concurrent-sweeping','--v8-pool-size=1']
def put(p,q):p.write_text(json.dumps(q,indent=2)+'\n')
def alive(pid):
    # Read only owners of the exact task trace; the sandbox denies signal0 to a sibling.
    names=[GEN/'main_trace_recovered_2.jsonl']+list(GEN.glob('main_trace_autorecovery_*.jsonl'))
    existing=[str(p) for p in names if p.exists()]
    check=subprocess.run(['lsof','-t',*existing],capture_output=True,text=True,timeout=10)
    if check.returncode not in (0,1):raise RuntimeError('owned-file liveness query failed: '+check.stderr)
    return str(pid) in check.stdout.split()

def recover(number):
    candidates=[GEN/'main_trace.jsonl',GEN/'main_trace_recovered.jsonl',GEN/'main_trace_recovered_2.jsonl']+list(GEN.glob('main_trace_autorecovery_*.jsonl'))
    packets=[]
    for path in candidates:
        if not path.exists():continue
        data=path.read_bytes();lines=[]
        for line in data.splitlines(keepends=True):
            try:json.loads(line);lines.append(line)
            except json.JSONDecodeError:break
        packets.append((len(lines),path,b''.join(lines),data))
    n,path,valid,data=max(packets,key=lambda x:x[0]);rows=[json.loads(s) for s in valid.splitlines()]
    assert [(q['chain'],q['draw']) for q in rows]==[(c,d) for c in range(8) for d in range(4096)][:n]
    prefix=f'main_trace_auto_prefix_{number}.jsonl';(GEN/prefix).write_bytes(valid)
    receipt=f'AUTO_RECOVERY_{number}.json'
    record={'utc':dt.datetime.now(dt.timezone.utc).isoformat(),'valid_rows':n,'source':str(path.relative_to(ROOT)),'source_sha256':hashlib.sha256(data).hexdigest(),'preserved_prefix':prefix,'prefix_sha256':hashlib.sha256(valid).hexdigest(),'recovery_deadline_utc':dt.datetime.fromtimestamp(DEADLINE,dt.timezone.utc).isoformat(),'reason':'Exact task-owned worker PID no longer exists before completion; no unrelated process or system-log audit','rule':'identical fixed seeds,starts,burn,thin,draws and endpoints; metadata-only prefix selection; no endpoint summary or tail-dependent stopping; original task deadline enforced; internal stage-allocation departure already disclosed'}
    put(OUT/receipt,record)
    source=(ROOT/'scripts/repeat_map_redteam_null_resume2_20261029.cjs').read_text().replace('main_trace_interrupted_2.jsonl',prefix).replace('INTERRUPTION_RECOVERY_2.json',receipt).replace('main_trace_recovered_2.jsonl',f'main_trace_autorecovery_{number}.jsonl').replace('2_main_resume2_',f'2_auto_resume{number}_')
    script=GEN/f'auto_resume_{number}.cjs'
    # CommonJS relative imports must resolve from the historical scripts directory.
    source=source.replace("require('./", "require('"+str(ROOT/'scripts')+"/")
    source=source.replace("path.resolve(__dirname,'../results/repeat_map_redteam_20261029')", repr(str(OUT)))
    script.write_text(source)
    log=(GEN/f'auto_resume_{number}.log').open('w')
    child=subprocess.Popen(NODE+[str(script)],cwd=ROOT,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,env={**os.environ,'UV_THREADPOOL_SIZE':'1'},start_new_session=True)
    # Generated __dirname is different: all task paths are made explicit before launch.
    return child,log

def run():
    worker=int(sys.argv[1]);child=None;logs=[];attempts=0
    put(GEN/'SUPERVISOR_STATE.json',{'pid':os.getpid(),'monitored_task_worker_pid':worker,'deadline_utc':dt.datetime.fromtimestamp(DEADLINE,dt.timezone.utc).isoformat(),'scope':'only exact owned PID, task trace/checkpoint paths and numerical postprocessing; no Git or external actions'})
    try:
        while time.time()<DEADLINE:
            if (OUT/'NULL_MAIN_COMPLETION.json').exists():
                for script,args in [('repeat_map_redteam_null_analysis_20261029.py',['main']),('repeat_map_redteam_null_audit_20261029.py',['main'])]:
                    subprocess.run([sys.executable,'-B',str(ROOT/'scripts'/script),*args],cwd=ROOT,check=True,timeout=max(1,DEADLINE-time.time()))
                put(GEN/'SUPERVISOR_DONE.json',{'status':'NUMERICAL_CHECKS_READY','utc':dt.datetime.now(dt.timezone.utc).isoformat(),'automatic_recoveries':attempts,'all_owned_children_exited':True});return
            if child is not None:running=child.poll() is None
            else:running=alive(worker)
            if not running:
                attempts+=1
                if attempts>3:raise RuntimeError('bounded recovery retry limit')
                child,log=recover(attempts);logs.append(log);worker=child.pid
                put(GEN/'SUPERVISOR_STATE.json',{'pid':os.getpid(),'monitored_task_worker_pid':worker,'automatic_recoveries':attempts,'deadline_utc':dt.datetime.fromtimestamp(DEADLINE,dt.timezone.utc).isoformat()})
            time.sleep(15)
        raise TimeoutError('original task deadline minus delivery reserve')
    finally:
        if child is not None and child.poll() is None:
            child.terminate()
            try:child.wait(timeout=5)
            except subprocess.TimeoutExpired:child.kill();child.wait(timeout=5)
        for log in logs:log.close()
if __name__=='__main__':
    try:run()
    except BaseException as e:
        put(GEN/'SUPERVISOR_DONE.json',{'status':'BLOCKED','error':repr(e),'utc':dt.datetime.now(dt.timezone.utc).isoformat()});raise
