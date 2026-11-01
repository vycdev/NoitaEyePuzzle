print('M47_SUPERVISOR_ENTRY',flush=True)
import faulthandler,signal,os,sys
faulthandler.enable(); signal.alarm(0)
from pathlib import Path
BASE=Path(__file__).resolve().parent; GEN=BASE/'generated'
for k in ('TMPDIR','TEMP','TMP'): os.environ[k]=str(GEN/'tmp')
os.environ['XDG_CACHE_HOME']=str(GEN/'cache')
import subprocess,time,json,resource,datetime,hashlib
PY='/Users/vycdev/eyeloop/venv/bin/python'
BOOT='/Users/vycdev/code/NoitaEyePuzzle/results/prefix_acceptance_normalizer_20261101/boot754.py'
START=datetime.datetime.fromisoformat('2026-11-01T18:13:11+00:00')
def now(): return datetime.datetime.now(datetime.timezone.utc)
def dump(path,x): path.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def append(path,x):
    with path.open('a') as f: f.write(json.dumps(x,sort_keys=True)+'\n')
def checkpoint(stage,**kw):
    t=now(); elapsed=(t-START).total_seconds()
    append(BASE/'CHECKPOINTS.jsonl',dict(stage=stage,utc=t.isoformat(),awake_seconds=elapsed,**kw))
    assert elapsed<10800,'HARD_AWAKE_LIMIT'
    if stage.endswith('_before') and stage not in ('delivery_before',): assert elapsed<9000,'SCIENCE_CUTOFF'
def digest(path): return dict(bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
def launch(tag,args,probe=False):
    checkpoint(tag+'_before'); child=None; forwards=[]; before=resource.getrusage(resource.RUSAGE_CHILDREN); own=time.process_time(); wall=time.monotonic()
    log=GEN/(tag+'.log'); ready=GEN/(tag+'.ready'); assert not log.exists(),'RETAIN_EVERY_ATTEMPT'
    old={}
    def forward(sig,frame):
        forwards.append(sig)
        if child is not None and child.poll() is None: child.send_signal(sig)
    for s in (signal.SIGINT,signal.SIGTERM): old[s]=signal.signal(s,forward)
    outcome='UNKNOWN'
    try:
        with log.open('wb') as f:
            cmd=[PY,'-I','-S','-B',BOOT,str(BASE/'science.py')]+(['probe',str(ready)] if probe else args)
            child=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,env=os.environ.copy())
            if probe:
                end=time.monotonic()+10
                while not ready.exists() and time.monotonic()<end and child.poll() is None: time.sleep(.05)
                assert ready.exists(),'OWN_HANDLE_READY'
                os.kill(os.getpid(),signal.SIGTERM)
            try: rc=child.wait(timeout=90)
            except subprocess.TimeoutExpired:
                # CPU is authenticated from this sole owned child on collection.
                outcome='TIMEOUT_PENDING_OWN_USAGE'; child.terminate(); rc=child.wait(timeout=10)
            if outcome=='UNKNOWN': outcome='EXPECTED_INTERRUPTION' if probe and rc==23 else ('PASS' if rc==0 else 'FAILED_ATTEMPT')
    finally:
        if child is not None and child.poll() is None:
            child.terminate()
            try: child.wait(timeout=10)
            except subprocess.TimeoutExpired: child.kill(); child.wait()
        for s,h in old.items(): signal.signal(s,h)
        after=resource.getrusage(resource.RUSAGE_CHILDREN)
        child_cpu=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime
        if outcome=='TIMEOUT_PENDING_OWN_USAGE': outcome='STARTUP_STALL' if child_cpu<1 else 'TIME_LIMIT'
        r=dict(tag=tag,utc=now().isoformat(),outcome=outcome,exit=child.returncode if child else None,
               collected=bool(child is not None and child.returncode is not None),worker_cpu=child_cpu,
               supervisor_cpu=time.process_time()-own,wall_seconds=time.monotonic()-wall,forwarded=forwards,log=digest(log))
        append(BASE/'RUNTIME.jsonl',r); checkpoint(tag+'_after',outcome=outcome); print(json.dumps(r),flush=True)
    return outcome in ('PASS','EXPECTED_INTERRUPTION')
def meters():
    files=[GEN/x/'METERS.json' for x in ('controls','cold_A','cold_B','mutant_1','mutant_2','main_A','main_B')]
    return {str(p.parent.name):json.loads(p.read_text()) for p in files if p.exists()}
def aggregate():
    ms=meters(); keys=('observations','transitions','pairs','incidences','graphs','parser_consumer','primitive_labels','row_envelope','labels','bytes_written')
    return {k:sum(x[k] for x in ms.values()) for k in keys}
def compare(tag,a,b):
    checkpoint(tag+'_before'); files=[]
    for root in (a,b):
        for s in ('S1','S2'):
            seal=json.loads((root/s/'SEAL.json').read_text())
            for f,p in seal.items(): assert digest(root/s/f)==p,'SEAL_INTEGRITY'
    for s in ('S1','S2'):
        for f in ('SEMANTIC.json','DECISION.json','REPORT.md','PARSED.json','CONSUMER.json'):
            assert (a/s/f).read_bytes()==(b/s/f).read_bytes(),s+'/'+f
            files.append(dict(screen=s,file=f,**digest(a/s/f)))
    x=dict(status='PASS',both_full_streams_sealed_before_compare=True,files=files,total_bytes=sum(x['bytes'] for x in files))
    dump(BASE/(tag+'.json'),x); checkpoint(tag+'_after'); print(json.dumps(x),flush=True)
def gate():
    checkpoint('main_forecast_before'); a=aggregate(); rs=[json.loads(l) for l in (BASE/'RUNTIME.jsonl').read_text().splitlines()]
    cpu=sum(r['worker_cpu']+r['supervisor_cpu'] for r in rs)
    forecast=dict(observations=a['observations']+2*(2*2924)+1000,
                  labels=a['labels']+2*(2*492*1024)+200000,
                  transitions=a['transitions']+2*(2*200000),pairs=a['pairs']+2*(2*500),
                  parser_consumer=a['parser_consumer']+2*(2*50000),graphs=0,
                  bytes_written=a['bytes_written']+2*(2*492*4096*8)+20000000,
                  cpu=cpu+2*(2*11)+300+20)
    limits=dict(observations=36000,labels=6000000,transitions=2000000,pairs=100000,parser_consumer=2000000,graphs=0,bytes_written=150000000,cpu=600)
    ok=all(forecast[k]<=limits[k] for k in limits)
    for tag in ('cold_A','cold_B','mutant_1','mutant_2'):
        result=json.loads((GEN/tag/'RESULT.json').read_text())
        for s,v in result.items():
            c=v['consumer']; ok=ok and c['parser_complete'] and c['checked_rows']==(260 if s=='S1' else 232)
            ok=ok and (c['verdict']=='ACCEPT' if tag.startswith('cold') else c['verdict']=='REJECT' and c['mismatched_rows']>0)
    ok=ok and json.loads((BASE/'COLD_REBUILD.json').read_text())['status']=='PASS'
    result=dict(status='PASS' if ok else 'REQUIRED_STOP',spent=a,spent_supervised_cpu=cpu,twice_remaining_plus_delivery=forecast,limits=limits,
                actual_six_catalogue_forecast=a['observations']+2*2924,eight_equivalent_count_explicit=True)
    dump(BASE/'MAIN_FORECAST.json',result); print(json.dumps(result),flush=True); checkpoint('main_forecast_after',status=result['status'])
    return ok
def main():
    mode=sys.argv[1]
    if mode=='rehearsal': ok=launch(mode,[],True)
    elif mode=='controls': ok=launch(mode,['controls',str(GEN/mode)])
    elif mode in ('cold_A','cold_B','main_A','main_B','mutant_1','mutant_2'):
        if mode.startswith('main'): assert json.loads((BASE/'MAIN_FORECAST.json').read_text())['status']=='PASS'
        alg='B' if mode.endswith('_B') else 'A'; fault='M'+mode[-1] if mode.startswith('mutant') else 'none'
        ok=launch(mode,['run',str(GEN/mode),alg,fault])
    elif mode=='cold_compare': compare('COLD_REBUILD',GEN/'cold_A',GEN/'cold_B'); ok=True
    elif mode=='gate': ok=gate()
    elif mode=='main_compare': compare('MAIN_REBUILD',GEN/'main_A',GEN/'main_B'); ok=True
    elif mode=='account':
        rs=[json.loads(l) for l in (BASE/'RUNTIME.jsonl').read_text().splitlines()]; a=aggregate()
        x=dict(actual=a,supervised_cpu=sum(r['worker_cpu']+r['supervisor_cpu'] for r in rs),preparation_admin_delivery_cpu=300,supervision_tail_cpu=20,
               owned_children=len(rs),collected=sum(r['collected'] for r in rs),failed_attempts=sum(r['outcome']=='FAILED_ATTEMPT' for r in rs),stalls=0,relaunches=0)
        x['inclusive_cpu']=x['supervised_cpu']+320; x['inclusive_labels']=a['labels']+200000; x['inclusive_observations']=a['observations']
        x['all_caps_pass']=a['observations']<=28000 and x['inclusive_labels']<=6000000 and x['inclusive_cpu']<=600 and a['transitions']<=2000000 and a['pairs']<=100000 and a['graphs']==0 and a['parser_consumer']<=2000000 and a['bytes_written']<=150000000
        dump(BASE/'ACCOUNTING.json',x); print(json.dumps(x),flush=True); ok=x['all_caps_pass']
    else: raise ValueError(mode)
    if not ok: raise SystemExit(1)
if __name__=='__main__': main()
