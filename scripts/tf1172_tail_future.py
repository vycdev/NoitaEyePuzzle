"""Unsubmitted tail range driver; unchanged1059Runner, at most two future workers.

This file never writes a scheduler REQUEST.json. --run is exclusively for a
later owner-directed free-slot submission; this task uses --preflight only.
"""
from tf1172_common import *
import ast,ctypes
TAIL=ROOT/"results/m69run_1059_20261105"
import argparse, importlib, signal
stopping=False
active_runner=None
def stop(signum,frame):
    global stopping
    stopping=True
    if active_runner is not None:active_runner.on_signal(signum,frame)
def packet_jobs(m,entries,phase,shard,packets,done):
    out=[];skipped=[]
    for i,e in enumerate(entries):
        key=f'{phase}:{e["kind"]}:{e["rank"]}'
        raw=m.packet(27,packets[phase]['ciphertext'],[[ABC.index(c)for c in b]for b in e['prefixes']])
        if key in done:
            assert hashlib.sha256(raw.encode()).hexdigest()==done[key]['input_sha256'];skipped.append(key);continue
        out.append(dict(name=f'{phase}_s{shard:04d}_{i:05d}_{e["kind"]}',A=27,arm='A4_A27_R0',kind='null'if phase!='parent'else e['kind'],rank=e['rank'],entry_id=e['id'],raw_input=raw))
    return out,skipped
def menus(request):
    manifest=read(TAIL/'generated/tail_package/SHARDS.json');lo,hi=request['real_rank_range_inclusive'];count=0
    for i,z in enumerate(manifest['shards']):
        if z['ranks'][1]<lo or z['ranks'][0]>hi:continue
        path=ROOT/z['path'];assert sha(path)==z['sha256'];es=read(path);real=[e for e in es if e['kind']=='real'and lo<=e['rank']<=hi];ranks={e['rank']for e in real}
        # Requests split only on existing500-real shard boundaries, preserving
        # the exact1059 D2 menu and avoiding a new decoy allocation rule.
        assert len(real)==z['real']
        selected=[e for e in es if e['kind']=='D2'or e['rank']in ranks];count+=len(real);yield i,selected
    assert count==hi-lo+1
def preflight(request):
    assert request['status']=='READY'and request['unsubmitted']and request['workers']==2
    for p,h in request['hashes'].items():assert sha(ROOT/p)==h,p
    assert request['no_scheduler_request_written']
    m=importlib.import_module('m69r1059_tail_runner');install_owned_supervisor(m);m.preflight();done=read(ROOT/request['completed_index']['path']);assert not any(r['hits']for r in done.values())
    packets=read(TAIL/'generated/tail_package/PACKETS.json');counts=collections.Counter();skips=collections.Counter()
    for i,es in menus(request):
        for phase in ['null0','null1','null2','null3','parent']:
            already=[e for e in es if f'{phase}:{e["kind"]}:{e["rank"]}'in done]
            jobs,ss=packet_jobs(m,already,phase,i,packets,done);assert not jobs
            counts[phase]+=len(es)-len(ss);skips[phase]+=len(ss)
    return m,done,packets,request,dict(pending=dict(counts),pilot_completed_skips=dict(skips),pending_calls=sum(counts.values()),rank_range=request['real_rank_range_inclusive'])
def run(request):
    global active_runner
    m,done,packets,_,counts=preflight(request);out=ROOT/request['production_directory'];assert out.resolve().is_relative_to(G.resolve());out.mkdir(parents=True,exist_ok=True);caps=0
    signal.signal(signal.SIGTERM,stop);signal.signal(signal.SIGINT,stop)
    for phase in ['null0','null1','null2','null3','parent']:
        for i,es in menus(request):
            if stopping:return
            jobs,ss=packet_jobs(m,es,phase,i,packets,done)
            if not jobs:continue
            work=out/phase/str(i);result=work/'RESULT.json'
            if result.exists():
                z=read(result)
                if z['emitted_keys_and_texts']or z['failed_control']:raise RuntimeError('STOP_KEY_OR_CONTROL')
                if z['status']in ['EYE_EMPTY','MENU_FINISHED_WITH_UNKNOWN_CAPS']:
                    if phase!='parent':assert z['status']=='EYE_EMPTY'
                    caps+=z['caps'];continue
            runner=m.Runner(jobs,work,int(os.environ.get("LONGJOB_WORKERS","2")),False)
            active_runner=runner;signal.signal(signal.SIGTERM,stop);signal.signal(signal.SIGINT,stop)
            try:z=runner.run()
            finally:runner.cleanup();active_runner=None
            if z['status']not in ['EYE_EMPTY','MENU_FINISHED_WITH_UNKNOWN_CAPS']:return
            if phase!='parent'and z['status']!='EYE_EMPTY':raise RuntimeError('NULL_NOT_EXHAUSTIVE_EMPTY')
            caps+=z['caps'];write(out/'CHECKPOINT.json',dict(phase=phase,shard=i,result=pin(result),utc=dt.datetime.now(dt.timezone.utc).isoformat()))
    write(out/'FINISH.json',dict(status='EYE_PARTIAL'if caps else'EYE_EMPTY',caps=caps,**counts,resume_next_rank=request['resume_next_rank'],legal_keys=0))
def load_request(path):
    x=read(path)
    if 'base_request' not in x:return x
    base=ROOT/x['base_request']['path'];assert pin(base)==x['base_request'];r=load_request(base)
    r.update(x['overrides']);r['hashes'].update(x['added_hashes']);r['required_ignored_inputs']+=x['required_ignored_inputs'];return r


def install_owned_supervisor(m):
    lib=ctypes.CDLL('/usr/lib/libproc.dylib',use_errno=True)
    lib.proc_pidinfo.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_uint64,ctypes.c_void_p,ctypes.c_int];lib.proc_pidinfo.restype=ctypes.c_int
    buf=ctypes.create_string_buffer(96);peaks={};faults={}
    def owned_rss(pid):
        got=lib.proc_pidinfo(pid,4,0,buf,96)
        if got!=96:
            faults[pid]=faults.get(pid,0)+1
            if faults[pid]>=3:raise RuntimeError('OWN_CHILD_MONITOR_FAULT errno='+str(ctypes.get_errno()))
            return 0
        faults[pid]=0;v=(ctypes.c_uint64*2).from_buffer(buf)[1];peaks[pid]=max(peaks.get(pid,0),v);return v
    def owned_wait(proc):
        try:
            _,status,usage=os.wait4(proc.pid,0);proc.returncode=os.waitstatus_to_exitcode(status)
            peaks[proc.pid]=max(peaks.get(proc.pid,0),int(usage.ru_maxrss))
            write(G/'tail/RESOURCES.json',dict(peak_native_rss_bytes=max(peaks.values()),children=len(peaks),own_children_only=True))
            return proc.returncode
        except ChildProcessError:return proc.wait()
    m.owned_rss=owned_rss;m.owned_wait=owned_wait
    node=next(n for n in ast.parse((ROOT/'scripts/m69r1059_tail_runner.py').read_text()).body if isinstance(n,ast.ClassDef)and n.name=='Runner')
    source=ast.unparse(node).replace('self.selector.select(timeout=30)','self.selector.select(timeout=0.25)')
    source=source.replace("rc = a['proc'].wait()","rc = owned_wait(a['proc'])")
    old="if time.monotonic() - a['started'] > 75 and a['proc'].poll() is None:"
    assert old in source
    source=source.replace(old,"if a['proc'].poll() is None and (owned_rss(a['proc'].pid) > 6 * 1024**3 or time.monotonic() - a['started'] > 75):")
    exec(compile(source,'tf1172_owned_tail_runner','exec'),m.__dict__)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--request',type=Path,required=True);ap.add_argument('--preflight',action='store_true');ap.add_argument('--run',action='store_true');a=ap.parse_args();request=load_request(a.request)
    assert a.preflight!=a.run
    if a.preflight:print(canon(preflight(request)[-1]),flush=True)
    else:
        if os.environ.get('TF1172_TEST_SECONDS'):
            signal.signal(signal.SIGALRM,lambda s,f:stop(signal.SIGTERM,f));signal.setitimer(signal.ITIMER_REAL,float(os.environ['TF1172_TEST_SECONDS']))
        run(request)
if __name__=='__main__':main()
