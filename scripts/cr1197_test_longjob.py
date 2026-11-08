"""Start/checkpoint/SIGTERM/resume test of the draft, one numerical worker."""
import atexit,ctypes,json,os,signal,subprocess,time
from cr1197_common import *

def main():
    clock('stage4_longjob_start_kill_resume_test')
    g=BULK/'longjob_smoke';assert not (g/'state.json').exists(),'Smoke state already exists; preserve and choose a new explicitly named test directory.'
    cmd=[PYTHON,str(ROOT/'scripts/cr1197_longjob.py'),'--protocol',str(OUT/'REQUEST_DRAFT_1197.json'),
         '--state-dir',str(g),'--mode','smoke']
    log=BULK/'logs/longjob_smoke.log'
    lib=ctypes.CDLL('/usr/lib/libproc.dylib',use_errno=True);lib.proc_pidinfo.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_uint64,ctypes.c_void_p,ctypes.c_int];lib.proc_pidinfo.restype=ctypes.c_int
    peak=0;samples=0;buf=ctypes.create_string_buffer(96)
    owners=[]
    def cleanup():
        for child in owners:
            if child.poll() is None:
                child.send_signal(signal.SIGUSR1)
                try:child.wait(timeout=70)
                except subprocess.TimeoutExpired:child.kill();child.wait()
    atexit.register(cleanup)
    def sample(child):
        nonlocal peak,samples
        got=lib.proc_pidinfo(child.pid,4,0,buf,96)
        if got==96:
            samples+=1;peak=max(peak,(ctypes.c_uint64*2).from_buffer(buf)[1]);assert peak<6*1024**3
    with log.open('w') as f:
        child=subprocess.Popen(cmd,stdout=f,stderr=subprocess.STDOUT,cwd=ROOT);owners.append(child);tick=time.monotonic()
        while time.monotonic()-tick<30:
            sample(child)
            if child.poll() is not None:raise RuntimeError('Smoke exited before checkpoint: '+log.read_text())
            if (g/'state.json').exists() and json.loads((g/'state.json').read_text()).get('active'):break
            time.sleep(.25)
        else:raise RuntimeError('No checkpoint before30s')
        time.sleep(1);child.send_signal(signal.SIGTERM);sent=time.monotonic()
        while child.poll() is None:
            sample(child);assert time.monotonic()-sent<100;time.sleep(.25)
        assert child.returncode==0,log.read_text()
        stopped=json.loads((g/'state.json').read_text());assert stopped['active'] is None and len(stopped['completed'])>=1
        before={tag:v['seal'] for tag,v in stopped['completed'].items()}
        child=subprocess.Popen(cmd,stdout=f,stderr=subprocess.STDOUT,cwd=ROOT);owners.append(child);resume=time.monotonic()
        while child.poll() is None:
            sample(child);assert time.monotonic()-resume<450;time.sleep(.25)
        assert child.returncode==0,log.read_text()
    final=json.loads((g/'state.json').read_text());assert final['phase']=='complete' and final['eye_imports']==0
    assert all(final['completed'][tag]['seal']==seal for tag,seal in before.items())
    gate=json.loads((g/'OWNER_GATE_RESULT.json').read_text());assert gate['smoke'] and gate['no_gate_credit']
    assert gate['status']=='PASS','Smoke must exercise the conditional stand-in branch as well'
    assert (g/'EYE_RESULT.json').exists() and json.loads((g/'EYE_RESULT.json').read_text())['smoke']
    resources=[json.loads((g/f'receipts/{tag}.resource.json').read_text()) for tag in final['completed']]
    assert len(final['completed'])==13 and all(x['reaped'] for x in resources)
    production=OUT/'REQUEST_DRAFT_1197.json'
    dump('LONGJOB_TEST1197',dict(utc=utc(),status='PASS',start_checkpoint_kill_resume=True,
        kill='SIGTERM to the exact owned job PID; bounded native call completed before graceful checkpoint exit',
        completed_before_stop=len(before),completed_after_resume=len(final['completed']),
        completed_seals_unchanged=True,all_native_children_reaped=True,Eye_imports=final['eye_imports'],
        smoke_gate_result=gate['status'],not_actual_owner_gate=True,
        seconds=time.monotonic()-tick,peak_controller_rss_bytes=peak,libproc_controller_samples=samples,
        protocol=pin(production),log=pin(log),state=pin(g/'state.json')))
    dump('REQUEST_DRAFT_1197_READY',dict(utc=utc(),status='READY_UNSUBMITTED',ready=True,eligible=True,
         protocol=pin(production),runner=pin(ROOT/'scripts/cr1197_longjob.py'),test=pin(OUT/'LONGJOB_TEST1197.json'),
         workers=1,max_hours=json.loads(production.read_text())['max_hours'],Eye_decode_run_in_step1197=False))
    print('REQUEST_DRAFT_1197 READY_UNSUBMITTED;13smoke calls;0Eye imports',flush=True)
if __name__=='__main__':main()
