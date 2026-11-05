"""Future collection clock/terminal guards, with no protected job access."""
from m69r1064_audit import *
import ast
from unittest.mock import patch
import m69r1064_collect1009 as collector

def main():
    def forbidden_clock(*a,**k):
        raise AssertionError('OLD_TASK_CLOCK_CALLED')
    with patch.object(collector,'clock',forbidden_clock):
        collector.readiness(record_task_clock=False)
    argv=sys.argv[:]
    try:
        sys.argv=['collector','--source','never-open-this-running-job',
                  '--output',str(G/'not_created_terminal_test')]
        with patch.object(collector.subprocess,'check_output',return_value=
                          'long job: finnish_r1_a27_1009 running, fixture only'), \
             patch.object(collector,'Path',side_effect=AssertionError('SOURCE_PATH_TOUCHED')):
            try:
                collector.main()
                raise RuntimeError('RUNNING_JOB_NOT_REFUSED')
            except AssertionError as e:
                assert str(e)=='RUNNING_JOB_REFUSED_WITHOUT_OUTPUT_READ'
    finally:
        sys.argv=argv
    ready=read(R/'COLLECT1009_READY.json')
    assert ready['tests_passed']==11
    ready['tests'].extend([
        dict(test='future collection independent of expired1064 clock',passed=True),
        dict(test='running scheduler refusal before any source path operation',passed=True,
             scheduler_status_mocked=True,actual_job_reads=0)])
    ready['tests_passed']=13
    ready['collector_sha256']=sha(ROOT/'scripts/m69r1064_collect1009.py')
    ready['future_guard_tests_sha256']=sha(ROOT/'scripts/m69r1064_readycheck.py')
    ready['future_command']=(f'{sys.executable} -B scripts/m69r1064_collect1009.py '
        '--source /Users/vycdev/code/NoitaEyePuzzle-longjob-finnish_r1_a27_1009/'
        'results/finnish_wordstart_1009_20261104/generated/longjob_execution '
        '--output results/m69run_1064_20261105/generated/collected1009')
    ready['future_source_path_note']='Conventional copy path from1050 pattern; literal only, never inspected in1064. Terminal guard always precedes any source operation.'
    write(R/'COLLECT1009_READY.json',ready)
    # The enumeration function tested with the fake Engine is byte-for-byte
    # the same AST; only future hit checkpoint/destination routing changed.
    script=ROOT/'scripts/m69r1064_resume.py'
    old=subprocess.check_output(['git','show','6190fde61:scripts/m69r1064_resume.py'],text=True)
    def body(text):
        return ast.dump(next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)
                             and n.name=='enumerate_once'),include_attributes=False)
    assert body(old)==body(script.read_text())
    controls=read(R/'RESUME_CONTROLS1064.json')
    controls.update(script_sha256=sha(script),
        enumeration_ast_sha256=hashlib.sha256(body(old).encode()).hexdigest(),
        future_hit_callback_change='Uses continuation UTC checkpoints and its own HITS file instead of expired1064 task clock. Enumerate function unchanged.')
    write(R/'RESUME_CONTROLS1064.json',controls)
    supervisor=read(R/'SUPERVISOR_CONTROLS1064.json')
    supervisor['runtime_warning']='Python3.12 warns about two initially unbound locals during the deliberate trace-line jump. All exact saved outputs and first-chunk stop counts pass; no warning was suppressed.'
    write(R/'SUPERVISOR_CONTROLS1064.json',supervisor)
    clock('future_readiness_checkpoint',status='PASS',collector_tests=13,
          protected_job_reads=0,native_calls=0)

if __name__=='__main__':
    main()
