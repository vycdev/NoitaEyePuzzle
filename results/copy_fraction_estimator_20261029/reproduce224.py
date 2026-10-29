"""Reproduce in a fresh authorized checkout; refuse retained production bulk.

This file was added for delivery after the binding failure. It cannot change
the frozen scientific modules or turn a failed pilot into an Eye evaluation.
"""
from common import *
import subprocess

def command(*args,log=None):
    e=os.environ.copy();e.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',UV_THREADPOOL_SIZE='1',PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'))
    if log:
        with (GEN/log).open('x') as f:subprocess.run(args,cwd=ROOT,env=e,stdout=f,stderr=f,check=True)
    else:subprocess.run(args,cwd=ROOT,env=e,check=True)

def main():
    assert not (GEN/'pilot_packets.jsonl').exists(),'Use a fresh authorized checkout; retained production bulk must not be overwritten'
    assert not (GEN/'precheck_packets.jsonl').exists(),'Retained precheck bulk must not be overwritten'
    assert hashlib.sha256((OUT/'theory.md').read_bytes()).hexdigest()==read('THEORY_SEAL.json')['sha256']
    GEN.mkdir(exist_ok=True);(GEN/'tmp').mkdir(exist_ok=True);(GEN/'cache').mkdir(exist_ok=True)
    now=dt.datetime.now(dt.timezone.utc)
    save('START.json',dict(utc=now.isoformat(),monotonic_reference=time.monotonic(),monotonic_reference_utc=now.isoformat(),limit_seconds=12600,deadline_utc_conservative=(now+dt.timedelta(seconds=12600)).isoformat(),step=224,lane=4,one_worker=True,reproduction=True))
    command('node','--single-threaded','--v8-pool-size=1',str(OUT/'worker224.cjs'),'precheck',log='precheck.log')
    command(sys.executable,str(OUT/'validate224.py'),'precheck')
    command(sys.executable,str(OUT/'fit224.py'),'rehearse')
    io=read('PRECHECK_IO.json')['read_exact']
    expected=json.loads((ROOT/'results/tc_late_onset_20261029/protocol.json').read_text())['pins']
    pins={p['path']:p for p in expected};audits=[]
    for f in io:
        if str(f).startswith(str(OUT)+os.sep):continue
        actual=pin(f);e=pins.get(f)
        if e:assert actual==e,('historical pin',f)
        audits.append(dict(**actual,producer_pin_match=True if e else None))
    save('INPUTS.json',dict(files=audits,original_library=pin('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/generated/confirm_packets.jsonl'),source_replays=32,no_other_lane_writes=True))
    freeze('PILOT_FREEZE.json',['theory.md','THEORY_SEAL.json','ACCESS.json','worker224.cjs','detector224.cjs','common.py','fit224.py','validate224.py','SELECTION.json','INPUTS.json','PRECHECK.json','VALIDATION_PRECHECK.json','ESTIMATOR_REHEARSAL.json'],task=224,namespace=224000000,groups=32,train_groups=16,test_groups=16,c=[0,.1,.2,.3,.4,.5],mechanisms=['TC','O3','Q4'],packets=576,primary='rank=(R-J), exact rational nondecreasing PAVA',gate='13/16 within7/100 at EACH of .2,.3,.4 for TC; failure prohibits Eye evaluation')
    command('node','--single-threaded','--v8-pool-size=1',str(OUT/'worker224.cjs'),'run',log='pilot.log')
    command(sys.executable,str(OUT/'validate224.py'),'pilot')
    command(sys.executable,str(OUT/'fit224.py'),'fit',log='fit.log')
    # This reproducer deliberately ends at the binding decision. No Eye mode.
    print(read('PILOT.json')['status'])

if __name__=='__main__':main()
