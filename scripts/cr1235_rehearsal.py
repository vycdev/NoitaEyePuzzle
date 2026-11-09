"""Terminate and resume only our synthetic stand-in job, with durable receipts."""
from cr1235_common import *
from cr1235_model import config,draw,encode
import signal

def prepare():
    setup();specs=read(G/'inputs/screen_specs.json');s=specs[0];a=read(G/'answers/plant0.json')
    jobs=[dict(id='standin_known',kind='synthetic',index=0,ct=s['ct'],letters=s['letters'],supplied=a['key'],tau=a['key']['tau'],sigma=a['sigma'])]
    # Two full unknown-key stand-ins make the job long enough to exercise
    # interruption. Their reduced rehearsal cap has no scientific credit.
    capids=read(R/'CAPSCREEN1235.json')['true_caps'];assert capids,'NEED_A_CAPPED_STANDIN'
    q=next(s for s in specs if s['id']==capids[0])
    for n in(0,1):
        jobs.append(dict(id=f'standin_unknown{n}',kind='synthetic',index=n+1,ct=q['ct'],letters=q['letters']))
    write(G/'inputs/rehearsal_plan.json',dict(cap_seconds=120,internal_hours=1,calls=jobs,scientific_credit=False))

def main():
    setup();clock('stage4_rehearsal');prepare();state=G/'rehearsal/state/CHECKPOINT.json'
    assert not state.exists(),'REHEARSAL_ALREADY_EXISTS'
    env=os.environ|{'LONGJOB_WORKERS':'1'};cmd=[PY,'-B','scripts/cr1235_job.py','--synthetic','--resume'];beg=time.monotonic()
    lp=G/'logs/rehearsal_first.log'
    with lp.open('w')as log:
        p=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT,cwd=ROOT,env=env)
        try:
            while time.monotonic()-beg<150 and p.poll()is None:time.sleep(1)
            assert p.poll()is None,'STANDIN_FINISHED_BEFORE_KILL'
            p.send_signal(signal.SIGTERM);rc=p.wait(timeout=15);assert rc==143,rc
        finally:
            if p.poll()is None:p.kill();p.wait()
    before=read(state);done=set(before['rows']);assert done
    pins={str(q):pin(q)for q in (G/'rehearsal/logs').glob('*.resource.json')if read(q)['reason']=='EXIT'}
    with(G/'logs/rehearsal_resume.log').open('w')as log:
        p=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT,cwd=ROOT,env=env)
        try:
            while p.poll()is None:
                assert time.monotonic()-beg<900,'REHEARSAL_LIMIT';time.sleep(1)
            assert p.returncode==0,p.returncode
        finally:
            if p.poll()is None:p.kill();p.wait()
    after=read(state);result=read(G/'rehearsal/state/RESULT.json');assert result['phase']=='FINISHED'and len(after['rows'])==3
    assert all(before['rows'][id]==after['rows'][id]and before['attempts'][id]==after['attempts'][id]for id in done)
    assert all(pin(Path(p))==v for p,v in pins.items())
    assert all(read(p)['reaped']for p in (G/'rehearsal/logs').glob('*.resource.json'))
    dump('RESUME_TEST1235',dict(utc=utc(),status='PASS',synthetic_only=True,kill_after_seconds=150,first_returncode=rc,finished_before=sorted(done),finished_after=sorted(after['rows']),finished_rows_attempts_and_resource_hashes_unchanged=True,no_finished_work_repeated=True,all_native_children_reaped=True,seconds=time.monotonic()-beg,checkpoint=pin(state),result=pin(G/'rehearsal/state/RESULT.json')))
    checkpoint('stage4 synthetic killresume without repeated finished work')

if __name__=='__main__':main()
