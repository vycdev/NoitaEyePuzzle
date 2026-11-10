"""Interrupt and resume only this task's own closure-enumeration child."""
from ec1267_common import *

def run():
    clock('longjob_resume_test_before');dest=G/'resume_test';dest.mkdir(exist_ok=True)
    command=[sys.executable,'scripts/ec1267_longjob.py','--resume','--state-dir','generated/ec1267/resume_test','--session-seconds','600','--checkpoint-seconds','5']
    log=(G/'resume_test_first.log').open('w');child=subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT,cwd=ROOT)
    started=time.monotonic()
    try:
        while time.monotonic()-started<90:
            if child.poll() is not None:break
            time.sleep(5)
        child.terminate()
        try:child.wait(timeout=10)
        except subprocess.TimeoutExpired:child.kill();child.wait(timeout=10)
    finally:
        if child.poll() is None:child.kill();child.wait(timeout=10)
        log.close()
    before=read(dest/'CHECKPOINT.json');p0=read(dest/'PROGRESS.json');initial=read(R/'EYE_U.json')
    assert len(before['optimal_sets'])>len(initial['optimal_sets'])
    command[command.index('600')]='45'
    with (G/'resume_test_second.log').open('w') as f:subprocess.run(command,stdout=f,stderr=subprocess.STDOUT,check=True,cwd=ROOT,timeout=70)
    after=read(dest/'CHECKPOINT.json')
    sets=lambda state:{tuple(map(tuple,e)) for e in state['optimal_sets']}
    assert sets(initial)<=sets(before)<=sets(after)
    assert len(sets(after))==len(after['optimal_sets']) and len(sets(after))>len(sets(before))
    firstlog=(G/'resume_test_second.log').read_text().splitlines()[0];event=json.loads(firstlog)
    assert event['finished_optima']==len(before['optimal_sets'])
    dump('RESUME_TEST',dict(all_passed=True,own_child_interrupted=True,initial_completed_sets=len(initial['optimal_sets']),first_checkpoint_sets=len(before['optimal_sets']),after_resume_sets=len(after['optimal_sets']),first_checkpoint_iterations=before['iterations'],after_resume_iterations=after['iterations'],progress_exists=True,result_file_written=(dest/'RESULT.json').exists(),stored_solutions_preserved=True,duplicates=0,blocked_completed_sets_on_resume=event['finished_optima'],seconds=time.monotonic()-started))
    clock('longjob_resume_test_complete',after_resume_sets=len(after['optimal_sets']))
if __name__=='__main__':run()
