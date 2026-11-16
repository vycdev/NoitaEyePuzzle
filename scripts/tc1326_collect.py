"""File-only stopped-job check and pre-answer sealing; no answer file reads."""
from tc1326_common import *

def observe():
    state = Path('/Users/vycdev/eyeloop/longjob/state')
    current = Path('/Users/vycdev/eyeloop/longjob/current.json')
    files = [SOURCE / n for n in ('PROGRESS.json', 'CLOCK.jsonl', 'CHILDREN.jsonl')]
    rows = []
    for path in [state, current, *files]:
        rows.append(dict(**pin(path), mtime_utc=dt.datetime.fromtimestamp(
            path.stat().st_mtime, dt.timezone.utc).isoformat()))
    return dict(utc=utc(), state=state.read_text().strip(), current=read(current),
                files=rows, progress=read(files[0]),
                last_clock=json.loads(files[1].read_text().splitlines()[-1]),
                last_child=json.loads(files[2].read_text().splitlines()[-1]),
                result_exists=(SOURCE / 'RESULT.json').exists())

def stage0():
    if not (R / 'START.json').exists():
        start = dt.datetime.fromisoformat('2026-11-16T16:08:33+00:00')
        write(R / 'START.json', dict(start_utc=start.isoformat(),
            monotonic_start=time.monotonic()-(dt.datetime.now(dt.timezone.utc)-start).total_seconds(),
            awake_limit_seconds=7200, initial_df_available_kib=49200000,
            initial_free_gib=49200000 * 1024 / 1024 ** 3, launch_floor_gib=6,
            workers=1, synthetic_only=True, clock='Mac monotonic; no sleep/event-log audit'))
    clock('stage0_before')
    first = observe()
    write(R / 'STATE_FIRST.json', first)
    originals = read(OLD / 'LONGJOB_INPUTS.json')
    restore = dict(inputs_seal=pin(OLD / 'LONGJOB_INPUTS.json'),
                   protocol=pin(OLD / 'JOB_PROTOCOL.json'),
                   original_grader=pin(ROOT / 'scripts/tt1298_run.py'),
                   answers=[dict(tag=x['tag'], sha256=x['answer_sha256'], bytes=x['answer_bytes'])
                            for x in originals['rows']], answer_files_opened=False,
                   local_answer_files_present={t:(ROOT / 'generated/tt1298/long_answers' / (t+'.json')).is_file()
                                               for t in SELECTED})
    write(R / 'RESTORED.json', restore)
    checkpoint('stage0_first_observation')

def seal():
    clock('stage1_seal_before')
    first = read(R / 'STATE_FIRST.json')
    second = observe()
    unchanged = first['files'][2:] == second['files'][2:]
    progressing = not unchanged
    write(R / 'STATE_CONFIRMED.json', dict(observation=second,
          job_files_unchanged_between_observations=unchanged, progressing=progressing,
          observation_gap_seconds=(dt.datetime.fromisoformat(second['utc'])-
                                   dt.datetime.fromisoformat(first['utc'])).total_seconds(),
          process_inspection_or_signals=False))
    states = {x['tag']:x for x in second['progress']['cases']}
    rows = []
    original = read(OLD / 'LONGJOB_INPUTS.json')
    for tag in SELECTED:
        state = states[tag]
        assert state['status'] == 'CERTIFIED'
        op = SOURCE / state['best']['path']
        assert pin(op)['sha256'] == state['best']['sha256']
        target = G / 'terminal' / (tag + '.json')
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(op, target)
        ip = SOURCE / 'inputs' / (tag + '.json')
        local_input = G / 'terminal' / (tag + '_input.json')
        shutil.copy2(ip, local_input)
        old = next(x for x in original['rows'] if x['tag'] == tag)
        assert pin(local_input)['sha256'] == old['input']['sha256']
        rows.append(dict(tag=tag, output=pin(target), input=pin(local_input),
                         source_output=pin(op), charged_seconds=state['charged_seconds'],
                         answer_sha256=old['answer_sha256'], answer_bytes=old['answer_bytes']))
    grader_paths = ['scripts/tc1326_grade.py', 'scripts/tc1326_common.py',
        'scripts/tt1298_run.py', 'scripts/tq1283_common.py',
        'scripts/tq1283_replay.py', 'scripts/tq1283_model.py']
    shutil.copy2(SOURCE / 'PROGRESS.json', R / 'PROGRESS_AT_SEAL.json')
    write(R / 'INTERIM_SEAL.json', dict(sealed_utc=utc(), rows=rows,
        progress=pin(R / 'PROGRESS_AT_SEAL.json'), source_progress=pin(SOURCE / 'PROGRESS.json'),
        graders=[pin(ROOT / p) for p in grader_paths], answers_opened=False,
        answer_allowlist=list(SELECTED), no_grade_of_unfinished_cases=True,
        claim='Terminal-case collection only; no completed null study or owner-gate credit.'))
    checkpoint('stage1_outputs_and_grader_sealed_before_answers')

def copy_state():
    clock('stage2_copy_before')
    assert not read(R / 'STATE_CONFIRMED.json')['progressing'], 'JOB_IS_PROGRESSING_SKIP_RESUME'
    before = manifest(SOURCE)
    # Existing local package is an untouched initial package; preserve any differing
    # files in task storage before overlaying the stopped job's exact state.
    existing = manifest(COPIED)
    source_map = {x['path']:x for x in before}
    extras = [x for x in existing if x['path'] not in source_map]
    assert not extras, ('UNEXPECTED_LOCAL_STATE', extras)
    for row in existing:
        assert row == source_map[row['path']], ('LOCAL_PACKAGE_DIFFERS', row['path'])
    shutil.copytree(SOURCE, COPIED, dirs_exist_ok=True)
    after_source, after_copy = manifest(SOURCE), manifest(COPIED)
    assert before == after_source == after_copy
    write(R / 'STATE_COPY_MANIFEST.json', dict(status='PASS', source=str(SOURCE),
          destination=str(COPIED.relative_to(ROOT)), files=after_copy,
          file_count=len(after_copy), total_bytes=sum(x['bytes'] for x in after_copy),
          source_unchanged_during_copy=True, every_file_hash_matches=True,
          command=[PY, '-B', 'scripts/tc1326_collect.py', 'copy_state']))
    checkpoint('stage2_exact_state_copy_verified')

if __name__ == '__main__':
    globals()[sys.argv[1]]()
