"""Verify the wrapper's narrow stop adapter during frozen initialization."""
from tc1326_resume_test import *

def run():
    clock('stage2_stop_adapter_test_before', launch=True)
    assert read(R / 'RESUME_TEST.json')['status'] == 'PASS'
    before = manifest(COPIED)
    base = G / 'resume_test/initializer_stop_adapter'
    assert not base.exists(), 'PRESERVE_PREVIOUS_TEST'
    original = {tag:pin(COPIED / 'state' / (tag + '.json'))['sha256'] for tag in SELECTED}
    rows = [run_for(base, 10, 'stop_adapter_initializer_10s', wait_native=False)]
    validate_finished(base, original)
    initial = read(base / 'state/fresh_1_en_plant.json')
    assert initial['completed_segments'] == 39 and 'inflight' not in initial
    assert 48000 <= initial['charged_seconds'] < 48100
    log = base / 'outputs/fresh_1_en_plant_seg40.log'
    assert 'KeyboardInterrupt' in log.read_text()
    rows.append(run_for(base, 20, 'stop_adapter_native_restart'))
    validate_finished(base, original)
    assert all(x['tag'] == 'fresh_1_en_plant' and x['segment'] == 40
               for row in rows for x in row['children'] if x['event'] == 'launch')
    assert manifest(COPIED) == before
    write(R / 'STOP_ADAPTER_TEST.json', dict(status='PASS', utc=utc(), workers=1,
        wrapper=pin(ROOT / 'scripts/tc1326_resume.py'), runs=rows,
        first_saved_state=initial, certified_states_unchanged=True,
        original_segment_and_case_caps=True, seed_state_unchanged=True,
        initialization_stop_and_native_restart=True, all_new_children_reaped=True,
        adapter='Only this controller subprocess.Popen.terminate sends SIGINT to its own Python puzzle workers; KeyboardInterrupt escapes the initializer, and existing finally blocks reap native children.',
        model_solver_inputs_and_selection_unchanged=True, answers_opened=False))
    test = read(R / 'RESUME_TEST.json')
    test['initializer_stop_adapter_test'] = pin(R / 'STOP_ADAPTER_TEST.json')
    test['wrapper_final'] = pin(ROOT / 'scripts/tc1326_resume.py')
    test['limit'] = 'Scratch state only. Unfinished segments may repeat within frozen charges; completed work does not. Separate null probes hold preceding pending statuses capped. The initializer SIGTERM exception-catching defect is resolved solely by the wrapper stop adapter, tested by interruption during initialization and restart into native search; the frozen program and puzzle settings are unchanged.'
    write(R / 'RESUME_TEST.json', test)
    checkpoint('stage2_initializer_stop_and_native_restart_adapter_pass')

if __name__ == '__main__':
    run()
