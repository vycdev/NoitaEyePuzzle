"""Synthetic-only lifecycle check for the1226completion alternative."""
from cr1235_common import *
import signal

def main():
    setup();clock('stage5_transport_lifecycle')
    from cr1235_transport import encode
    host=read(R/'FREEZE_TRANSPORT1235.json')['host'];rng=random.Random(612350200010);pt=read(G/'answers/plant0.json')['plaintext'];sig=rng.sample(range(83),83);key=15
    ct=encode(host,key,sig,pt)
    known=dict(host=host,ct=ct,sigma=sig,keys=[key])
    unknown=dict(host=host,ct=ct)
    calls=[dict(id='known_transport',kind='synthetic',cap_seconds=120,spec=known)]+[dict(id=f'unknown_transport{i}',kind='synthetic',cap_seconds=120,spec=unknown)for i in range(4)]
    write(G/'inputs/transport_rehearsal_plan.json',dict(calls=calls))
    state=G/'transport_rehearsal/state/CHECKPOINT.json';assert not state.exists()
    env=os.environ|{'LONGJOB_WORKERS':'1'};cmd=[PY,'-B','scripts/cr1235_transport_job.py','--synthetic','--resume'];start=time.monotonic()
    with(G/'logs/transport_rehearsal_first.log').open('w')as log:
        p=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT,cwd=ROOT,env=env)
        try:
            while time.monotonic()-start<150 and p.poll()is None:time.sleep(1)
            assert p.poll()is None,'STANDINS_FINISHED_BEFORE_KILL'
            p.send_signal(signal.SIGTERM);rc=p.wait(timeout=20);assert rc==143,rc
        finally:
            if p.poll()is None:p.kill();p.wait()
    before=read(state);done=set(before['rows']);assert done
    assert before['rows']['known_transport']['status']=='SAT'and before['rows']['known_transport']['independent_physical_reencryption']
    pins={str(p):pin(p)for p in(G/'transport_rehearsal/logs').glob('*.resource.json')if read(p)['returncode']==0}
    with(G/'logs/transport_rehearsal_resume.log').open('w')as log:
        p=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT,cwd=ROOT,env=env)
        try:
            while p.poll()is None:
                assert time.monotonic()-start<1000,'TRANSPORT_REHEARSAL_TIME_LIMIT';time.sleep(1)
            assert p.returncode==0,p.returncode
        finally:
            if p.poll()is None:p.kill();p.wait()
    after=read(state);result=read(G/'transport_rehearsal/state/RESULT.json');assert result['phase']=='FINISHED'and len(after['rows'])==5
    assert all(before['rows'][id]==after['rows'][id]and before['attempts'][id]==after['attempts'][id]for id in done)
    assert all(pin(Path(p))==v for p,v in pins.items())
    assert all(read(p)['reaped']for p in(G/'transport_rehearsal/logs').glob('*.resource.json'))
    dump('TRANSPORT_RESUME_TEST1235',dict(utc=utc(),status='PASS',synthetic_only=True,first_returncode=rc,kill_after_seconds=150,finished_before=sorted(done),finished_after=sorted(after['rows']),no_finished_work_repeated=True,finished_rows_attempts_and_resource_hashes_unchanged=True,known_control_independent_cpp_reencryption=True,all_solver_children_reaped=True,seconds=time.monotonic()-start,checkpoint=pin(state),result=pin(G/'transport_rehearsal/state/RESULT.json')))
    checkpoint('stage5 transport alternative killresume and independent synthetic replay')

if __name__=='__main__':main()
