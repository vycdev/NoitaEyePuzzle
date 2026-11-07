"""Bounded unchanged-numerical tail rerun with durable checkpoint/resume."""
from m100_1169_common import *
import m100_1169_tail_future as future
import ast,ctypes,signal

def main():
    clock('tail_precheck_start');req=read(ROOT/'results/tail_pilot_1078_20261105/REQUEST_DRAFT_1078_READY.json')
    m,done,packets,_,counts=future.preflight(req)
    # Actual tail null calls only; no new-design Eye packet is supplied here.
    jobs=[]
    for shard,entries in future.menus(req):
        batch,_=future.packet_jobs(m,entries,'null0',shard,packets,done);jobs+=batch
        if len(jobs)>=5000:break
    jobs=jobs[:5000]
    assert jobs
    # Numerical engine stays byte-identical. Owned controller samples only its
    # direct native child; polling/drain interval is reduced for the6GiB cap.
    lib=ctypes.CDLL('/usr/lib/libproc.dylib',use_errno=True);lib.proc_pidinfo.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_uint64,ctypes.c_void_p,ctypes.c_int];lib.proc_pidinfo.restype=ctypes.c_int
    peaks={};faults={};buf=ctypes.create_string_buffer(96)
    def rss(pid):
        n=lib.proc_pidinfo(pid,4,0,buf,96)
        if n==96:
            v=(ctypes.c_uint64*2).from_buffer(buf)[1];peaks[pid]=max(peaks.get(pid,0),v);faults[pid]=0;return v
        faults[pid]=faults.get(pid,0)+1;return 0
    def owned_wait(proc):
        try:
            _,status,usage=os.wait4(proc.pid,0);proc.returncode=os.waitstatus_to_exitcode(status);peaks[proc.pid]=max(peaks.get(proc.pid,0),int(usage.ru_maxrss));return proc.returncode
        except ChildProcessError:return proc.wait()
    m.owned_rss=rss;m.owned_wait=owned_wait
    node=next(n for n in ast.parse((ROOT/'scripts/m69r1059_tail_runner.py').read_text()).body if isinstance(n,ast.ClassDef) and n.name=='Runner')
    source=ast.unparse(node).replace('self.selector.select(timeout=30)','self.selector.select(timeout=0.25)')
    old="if time.monotonic() - a['started'] > 75 and a['proc'].poll() is None:"
    assert old in source
    source=source.replace("rc = a['proc'].wait()","rc = owned_wait(a['proc'])")
    source=source.replace(old,"if (owned_rss(a['proc'].pid) > 6 * 1024**3 or time.monotonic() - a['started'] > 75) and a['proc'].poll() is None:")
    exec(compile(source,'m100_1169_owned_tail_runner','exec'),m.__dict__)
    work=G/'tail_checkpoint_test_long';runs=[];oldrows={}
    for duration in (125,35):
        runner=m.Runner(jobs,work,1,False);signal.signal(signal.SIGALRM,lambda s,f:runner.on_signal(signal.SIGTERM,f));signal.setitimer(signal.ITIMER_REAL,duration)
        try:z=runner.run()
        finally:signal.setitimer(signal.ITIMER_REAL,0);runner.cleanup()
        now={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (work/'calls').glob('*.json')}
        assert all(now[k]==v for k,v in oldrows.items()),'Completed calls repeated or changed'
        runs.append(dict(done=z['done'],remaining=z['remaining'],status=z['status'],caps=z['caps'],failed_control=z['failed_control'],retained=len(oldrows),all_active_reaped=not runner.active,seconds=z['this_controller_wall_seconds']))
        oldrows=now
    assert oldrows and not any(x['failed_control'] for x in runs),runs
    write(G/'tail_precheck_call_resources.json',dict(native_child_peaks=peaks,completed_call_hashes=oldrows))
    write(R/'TAIL_PRECHECK1169.json',dict(status='PASS',runs=runs,counts=counts,workers=1,peak_native_rss_bytes=max(peaks.values(),default=0),call_resource_manifest=pin(G/'tail_precheck_call_resources.json'),completed_calls=len(oldrows),engine_numerically_unchanged=True,scope='Existing frozen tail null packets only. Interrupt/resume uses its unchanged durable call loader; no completed or capped call repeats. No fresh recovery credit.'))
    clock('tail_precheck_complete',completed=len(oldrows))
if __name__=='__main__':main()
