"""Actual180s interrupt/resume test on dev packets, not fresh job answers."""
from tt1298_common import *
def run():
    clock('stage3_restart_test_before',solver=True);tg=G/'job_restart_test';tg.mkdir(parents=True,exist_ok=True)
    for d in ('tmp','cache','inputs','outputs','state','books'):(tg/d).mkdir(exist_ok=True)
    for name in ('search','lm_en.bin','lm_fi.bin'):shutil.copyfile(G/name,tg/name)
    (tg/'search').chmod(0o755);cases=[]
    for tag,ip,seed in [('finished_dev50','p29_en_known50',1298001),('interrupted_dev0','p29_en',1298001)]:
        path=tg/'inputs'/(tag+'.json');shutil.copyfile(G/'inputs'/(ip+'.json'),path)
        cases.append(dict(tag=tag,kind='plant',language='en',input=str(path.relative_to(tg)),input_sha256=pin(path)['sha256'],search_seed=seed))
    pins=[pin(ROOT/'scripts'/n) for n in ('tt1298_longjob.py','tt1298_job_common.py','tt1298_job_child.py','tt1298_child.py','tt1298_common.py','tq1283_common.py','tq1283_child.py','rx1254_soft.py','nh1266_soft.py')]
    write(tg/'JOB_PLAN.json',dict(cases=cases,pins=pins,segment_seconds=1200,case_worker_seconds=50400,answers_in_plan=False,test_only=True))
    # Reuse the two already sealed dev0 segments as genuinely finished work.
    # The next segment must take the real odd-segment warm-start branch.
    best=read(G/'outputs/en0_seed1_best.json');bp=tg/'state/interrupted_dev0_best.json';write(bp,best)
    for seg in (1,2):shutil.copyfile(G/'outputs'/f'en0_seed1_seg{seg}.json',tg/'outputs'/f'interrupted_dev0_seg{seg}.json')
    write(tg/'state/interrupted_dev0.json',dict(tag='interrupted_dev0',plan_sha256=pin(tg/'JOB_PLAN.json')['sha256'],completed_segments=2,charged_seconds=2400,status='PENDING',best=dict(path=str(bp.relative_to(tg)),sha256=pin(bp)['sha256'])))
    env=os.environ.copy();env.update(TT1298_JOB_STORAGE=str(tg),LONGJOB_WORKERS='1');c=None
    def launch(name):
        fd=(tg/name).open('w');child=subprocess.Popen([PY,'-B','scripts/tt1298_longjob.py'],stdout=fd,stderr=subprocess.STDOUT,env=env);return child,fd
    try:
        c,fd=launch('first.log');start=time.monotonic()
        while time.monotonic()-start<180:time.sleep(max(0,min(10,180-(time.monotonic()-start))))
        assert c.poll() is None,'TEST_NEEDS_LIVE_INTERRUPTED_CASE';c.terminate();assert c.wait(timeout=40)==0;fd.close()
        before=read(tg/'state/finished_dev50.json');assert before['status']=='CERTIFIED' and before['completed_segments']==1,('FINISHED_SEGMENT_REQUIRED',before)
        firstwarm=tg/'outputs/interrupted_dev0_seg3.warm';assert list(map(int,firstwarm.read_text().split()))==best['key']['q']+sum(best['key']['T'],[])
        partial=read(tg/'state/interrupted_dev0.json');assert partial['completed_segments']==2;partialbest=read(tg/partial['best']['path'])
        statepin=pin(tg/'state/finished_dev50.json');kid1=[json.loads(x) for x in (tg/'CHILDREN.jsonl').read_text().splitlines()]
        c,fd=launch('resumed.log');time.sleep(15);assert c.poll() is None;c.terminate();assert c.wait(timeout=40)==0;fd.close()
        assert pin(tg/'state/finished_dev50.json')==statepin
        assert list(map(int,firstwarm.read_text().split()))==partialbest['key']['q']+sum(partialbest['key']['T'],[])
        kids=[json.loads(x) for x in (tg/'CHILDREN.jsonl').read_text().splitlines()]
        assert sum(k['event']=='launch' and k['tag']=='finished_dev50' for k in kids)==1
        assert sorted(k['pid'] for k in kids if k['event']=='launch')==sorted(k['pid'] for k in kids if k['event']=='reap')
        repeated=[k for k in kids[len(kid1):] if k['event']=='launch'];assert repeated and all(k['tag']=='interrupted_dev0' and k['segment']==3 for k in repeated)
        assert not any(k['event']=='launch' and k['tag']=='interrupted_dev0' and k['segment']<=2 for k in kids)
        dump('JOB_RESTART_TEST',dict(status='PASS',first_run_seconds=180,restart_seconds=15,workers=1,segment_seconds=1200,case_worker_seconds=50400,finished_state_before=before,finished_state_hash_unchanged=True,finished_case_launches=1,two_previously_sealed_dev_segments_skipped=True,odd_segment_warm_start_verified_twice=True,resumed_only_unfinished_segment=True,all_children_reaped=True,test_plan=pin(tg/'JOB_PLAN.json'),children=kids,formal_blinding=False,limit='Separate dev-only fixture. Fresh job cases and answers were not used by the test.'))
    finally:
        if c is not None and c.poll() is None:c.terminate();c.wait(timeout=40)
    clock('stage3_restart_test_after');checkpoint('actual three minute long job interrupt resume test')
if __name__=='__main__':run()
