"""Run the bounded, paired DECKLINK29 practice comparison on macOS."""
from dataclasses import replace
from pathlib import Path
from random import Random
from types import SimpleNamespace
from unittest.mock import patch
import os
import shutil
import subprocess
import sys

WORK = Path('generated/dl1548')
OUT = Path('results/decklink29_1548_20261121')
PYTHON = Path.home() / 'eyeloop/venv/bin/python'
WORKER = Path('scripts/dl1548_worker.py')
SELF = Path('scripts/dl1548_run.py')
PLANTS = ('en0', 'en1', 'fi0', 'fi1')
HARD_CASES = ('en1', 'fi0')
NULL = 'shuffle-360'
LANE1 = Path.cwd().with_name('NoitaEyePuzzle')
HARD, CLOSEOUT = 14400, 300
GIB = 1 << 30


def configure():
    for name in ('inputs', 'answers', 'assets', 'certificates', 'outputs', 'tmp', 'cache'):
        (WORK / name).mkdir(parents=True, exist_ok=True)
    (WORK / '.gitignore').write_text('*\n')
    for key in ('TMPDIR', 'TMP', 'TEMP'):
        os.environ[key] = str((WORK / 'tmp').resolve())
    for key in ('PYTHONPYCACHEPREFIX', 'XDG_CACHE_HOME', 'CLANG_MODULE_CACHE_PATH'):
        os.environ[key] = str((WORK / 'cache').resolve())
    for key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'MKL_NUM_THREADS',
                'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS', 'RAYON_NUM_THREADS'):
        os.environ[key] = '1'
    os.environ['PYTHONDONTWRITEBYTECODE'] = '1'


configure()

import ag1539_grade as grading
import ag1539_run as harness
from cl1466_engine import load_case
from dl1548_worker import PRIOR, THIN_SEED, case_files, derive, groups, matches, physical_links, read_links, thin
from sc1409_replay_io import pin, read, text_hash, verify, write
from sc1409_sat import SEED

harness.WORK = grading.WORK = WORK
harness.OUT = grading.OUT = OUT
grading.SHUFFLE = NULL
grading.answer = lambda label: WORK / 'answers' / f'{label.rsplit("-", 1)[0]}.json'


def deadline():
    return read(OUT / 'START.json')['awake_clock'] + HARD - CLOSEOUT


def checkpoint(name, status, **fields):
    now = harness.awake()
    entry = dict(utc=harness.utc(), awake_seconds=round(now - deadline() + HARD - CLOSEOUT, 3),
                 remaining_seconds=round(deadline() + CLOSEOUT - now, 3),
                 free_bytes=shutil.disk_usage(WORK).free, status=status, **fields)
    write(OUT / f'{name}.json', entry)
    print(name, status, entry['awake_seconds'], flush=True)


def begin(stage, required):
    assert harness.awake() + required < deadline(), f'stage {stage}: awake budget exhausted'
    checkpoint(f'STAGE{stage}_START', 'RUNNING', required_seconds=required, awake_cutoff=deadline())


def archive_copy(item, dest, source=None):
    source = LANE1 / item['path'] if source is None else source
    verify(dict(item, path=str(source)))
    shutil.copyfile(source, dest)
    return verify(dict(item, path=str(dest)))


def prepare():
    import pysolvers

    prior = read(PRIOR / 'INPUTS.json')
    historical = read(PRIOR / 'STAGE0.json')
    verify(historical['inputs'])
    correction = read(PRIOR / 'MANIFEST_CORRECTION.json')
    verify(correction['original'])
    assert prior['labels']['en0-360'] == correction['incorrect_row']
    assert SEED == 1409 and grading.MINIMUM == 1007
    dep_pins = [verify(row) for row in prior['frozen_scripts']]
    assert any(Path(row['path']).resolve() == Path(pysolvers.__file__).resolve() for row in dep_pins)
    assert any(Path(row['path']).resolve() == PYTHON.resolve() for row in dep_pins)
    for name in ('ct1544_worker.py', 'ag1539_grade.py'):
        file = Path('scripts') / name
        established = subprocess.check_output(('git', 'show', f'bc9655da8:{file}'), timeout=10)
        assert established == file.read_bytes(), file
        dep_pins.append(pin(file))
    assets = [archive_copy(row, WORK / 'assets' / Path(row['path']).name) for row in prior['assets']]
    tie_pin = archive_copy(prior['tie_map'], WORK / 'inputs' / 'TIES.json', Path(prior['tie_map']['path']))
    tie_data = read(tie_pin['path'])
    assert len(tie_data['windows']) == 18 and len(groups()) == 153
    packets, full_maps = {}, {}
    for label, original in prior['labels'].items():
        row = correction['corrected_row'] if label == 'en0-360' else original
        packets[label] = {field: archive_copy(row[field], WORK / 'inputs' / Path(row[field]['path']).name)
                          for field in ('packet', 'root', 'prefix')}
        case, _ = case_files(label)
        assert (case.n, case.a, list(map(len, case.ciphertext))) == (29, 27, tie_data['lengths'])
        assert not case.names and case.readers == [29 * a // 27 for a in range(27)]
        assert [line.index(None) for line in case.crib] == prior['prefixes'][str(row['nominal'])]
        tag = label.split('-')[0]
        if label != NULL:
            assert text_hash(case.ciphertext) == prior['plants'][tag]['ciphertext_sha256']
        else:
            tag = label
        mapping = derive(case.ciphertext, tie_data)
        assert mapping == full_maps.setdefault(tag, mapping)
    assert full_maps[NULL] == full_maps['en0']  # The shuffle protects every copy-window cell.
    rng = Random(THIN_SEED)
    thinned = {tag: thin(full_maps[tag], rng) for tag in HARD_CASES}
    write(OUT / 'LINKS.json', dict(cards=29, rounding='nearest integer per clean segment', thin_seed=THIN_SEED,
                                  linked=full_maps, thinned=thinned))

    # The copy maps above are finalized before opening or copying the planted answers.
    answers = {tag: archive_copy(prior['plants'][tag]['answer'], WORK / 'answers' / f'{tag}.json')
               for tag in PLANTS}
    historical_inputs = {field: archive_copy(historical['controls']['archive'][field], WORK / 'inputs' / name)
                         for field, name in (('input', '1539-EN-B.txt'), ('root', '1539-EN-B.root.json'))}
    archived = read(PRIOR / 'RETAINED_REPLAY.json')['runs']['main-en0-360-tied']['pool']
    old_pool = archive_copy(archived, WORK / 'certificates' / '1544-main-en0-360-tied.jsonl')
    manifest = dict(frozen_input_manifest=historical['inputs'], correction=pin(PRIOR / 'MANIFEST_CORRECTION.json'),
                    dependencies=dep_pins, assets=assets, ties=tie_pin, packets=packets, answers=answers,
                    historical_digest_inputs=historical_inputs, archive_pool=old_pool, seed=SEED,
                    copy_maps=pin(OUT / 'LINKS.json'))
    write(OUT / 'INPUTS.json', manifest)
    return manifest


def job(name, cap, args):
    return SimpleNamespace(name=name, cap=cap, engine=None, command=lambda began: [
        str(x) for x in (PYTHON, '-B', WORKER, *args(began, began + cap))])


def control(name, cap, action, *args):
    dest = WORK / 'outputs' / f'{name}.json'
    return job(name, cap, lambda begun, stop: (action, dest, *args))


def run(jobs):
    timing = harness.run_jobs(jobs, deadline())
    assert set(timing) == {j.name for j in jobs}
    for name, row in timing.items():
        assert row['reaped'] and row['free_bytes_before'] >= 6 * GIB, (name, row)
    return timing


def stage0():
    begin(0, 900)
    manifest = prepare()
    jobs = [control('digest', 180, 'digest'), control('toys', 60, 'toys'),
            control('wrong', 150, 'wrong'), control('archive', 60, 'archive')]
    jobs += [control(f'supplied-{tag}-{known}', 120, 'supplied', f'{tag}-{known}')
             for tag in PLANTS for known in (300, 360)]
    timing = run(jobs)
    for name, row in timing.items():
        assert row['returncode'] == 0 and not row['watchdog'], (name, row, Path(row['log']['path']).read_text())
    results = {job.name: read(WORK / 'outputs' / f'{job.name}.json') for job in jobs}
    old = read(PRIOR / 'STAGE0.json')['controls']
    for name, row in results.items():
        if name.startswith('supplied-'):
            assert row['tied_cnf'] == old[name]['counts'], (name, row['tied_cnf'], old[name]['counts'])
    no_effect = all(not row['extra_root_fixed'] and not row['extra_clauses']
                    for name, row in results.items() if name.startswith('supplied-'))
    checkpoint('STAGE0', 'IMPLIED_STOP' if no_effect else 'PASS', controls=results, timings=timing,
               input_manifest=pin(OUT / 'INPUTS.json'), link_map=manifest['copy_maps'])


def local_case(path):
    case = load_case(path)
    return replace(case, lm=str(WORK / 'assets' / Path(case.lm).name),
                   source_model=str(WORK / 'assets' / Path(case.source_model).name))


def searches(stage, specs):
    manifest = read(OUT / 'INPUTS.json')
    verify(manifest['copy_maps'])
    verify(manifest['ties'])
    for spec in manifest['assets']:
        verify(spec)
    done, selected = {}, {}
    for label, arm, cap in specs:
        name = f'{stage}-{label}-{arm}'
        output = WORK / 'outputs' / f'{name}.json'
        for field in ('packet', 'root'):
            verify(manifest['packets'][label][field])
        done[name] = (job(name, cap, lambda begun, stop, label=label, arm=arm, out=output:
                          ('solve', label, arm, out, begun, stop)), label, arm, output)
    timing = run([items[0] for items in done.values()])
    with patch.object(grading, 'load_case', local_case):
        for name, (_, label, arm, output) in done.items():
            stats, entries, pick = grading.select(name, label, grading.EAGER, timing[name])
            segments = read_links(label, arm)
            for entry in entries:
                assert matches(entry['witness']['plaintext'], groups())
                assert physical_links(entry['witness'], segments)
            raw = read(output) if output.exists() else {}
            stats.update(arm=arm, initial_cnf=raw.get('initial_cnf'),
                         extra_link_clauses=raw.get('initial_families', {}).get('copy_start_links', {}),
                         native_status=raw.get('status'), copy_segments=len(segments),
                         sum_sigma_domains=sum(len(s['sigma']) for s in segments),
                         clean=timing[name]['returncode'] == 0 and timing[name]['watchdog'] is None
                         and raw.get('status') in {'CAPPED', 'EXHAUSTED', 'UNSAT', 'UNSAT_ROOT', 'TEXT_LIMIT'})
            selected[name] = (stats, entries, pick)
        grading.seal(stage, selected)
        for _, label, _, _ in done.values():
            if label != NULL:
                verify(manifest['answers'][label.split('-')[0]])
        for name, result in tuple(selected.items()):
            row = grading.grade(result)
            if result[2] is not None and row['label'] != NULL:
                witness = result[2]['witness']
                answer = read(grading.answer(row['label']))
                diffs = [[body, time] for body, (a, b) in enumerate(zip(witness['plaintext'], answer['plaintext'], strict=True))
                         for time, (x, y) in enumerate(zip(a, b, strict=True)) if x != y]
                assert len(diffs) == 1027 - row['C1_correct']
                row['equivalence_certificate'] = dict(difference_cells=diffs, exact_reencrypted_messages=9,
                                                       witness_pool_sha256=row['certificate_file']['sha256'])
            selected[name] = row
    return selected


def pair(label, cap, reverse=False):
    arms = ('linked', 'tied') if reverse else ('tied', 'linked')
    return [(label, arm, cap) for arm in arms]


def pilot():
    assert read(OUT / 'STAGE0.json')['status'] == 'PASS'
    begin(1, 630)
    rows = searches('pilot', pair('en1-300', 600))
    checkpoint('STAGE1', 'PASS' if all(row['clean'] for row in rows.values()) else 'ERROR', runs=rows)


def published_plan():
    plan_files = (OUT / 'PLAN.md', OUT / 'INPUTS.json', OUT / 'LINKS.json', SELF, WORKER)
    for path in plan_files:
        frozen = subprocess.check_output(('git', 'show', f'origin/main:{path}'), timeout=10)
        assert frozen == path.read_bytes(), path
    for spec in read(OUT / 'INPUTS.json')['dependencies']:
        verify(spec)


def main_stage():
    assert read(OUT / 'STAGE1.json')['status'] == 'PASS'
    published_plan()
    begin(2, 5800)
    results = {}
    labels = [f'{tag}-300' for tag in PLANTS]
    dropped = []
    for index, label in enumerate((*labels, 'fi0-360')):
        if label == 'fi0-360' and harness.awake() + 2150 >= deadline():
            dropped.append(label)
            continue
        rows = searches(f'main{index}', pair(label, 1200, reverse=index % 2 == 1))
        results.update(rows)
        checkpoint(f'MAIN_{label.upper()}', 'COMPLETE', runs=rows)
    null = searches('null', [(NULL, 'linked', 900)])
    results.update(null)
    grade_null = next(iter(null.values()))
    assert grade_null['label'] == NULL
    hits = {arm: sum(x['hit'] for x in results.values() if x['arm'] == arm and x['label'].endswith('-300'))
            for arm in ('tied', 'linked')}
    silent = grade_null['evaluable'] and bool(grade_null['solver_snapshot']) and grade_null['shuffle_silent']
    wrong = sum(row['wrong_pick'] for row in results.values())
    complete = all(row['clean'] for row in results.values())
    gain = hits['linked'] - hits['tied']
    success = complete and not wrong and silent and (hits['linked'] >= 3 or gain >= 1)
    checkpoint('STAGE2', 'PASS' if success else ('COMPLETE' if complete else 'ERROR'), runs=results,
               reads_at_300=hits, gain_at_300=gain, wrong_picks=wrong, silent_shuffle=bool(silent),
               dropped_for_awake_budget=dropped, success=success)


def thinned_stage():
    if harness.awake() + 1260 >= deadline():
        checkpoint('STAGE3', 'DROPPED', reason='Awake time remaining after the required closeout reserve')
        return
    begin(3, 1260)
    published_plan()
    main = read(OUT / 'STAGE2.json')['runs']
    rows = searches('thin', [(f'{tag}-300', 'thinned', 1200) for tag in HARD_CASES])
    per_arm = {arm: sum(row['hit'] for row in main.values()
                       if row['arm'] == arm and row['label'] in {f'{tag}-300' for tag in HARD_CASES})
               for arm in ('tied', 'linked')}
    per_arm['thinned'] = sum(row['hit'] for row in rows.values())
    retained = per_arm['linked'] > per_arm['tied'] and per_arm['thinned'] > per_arm['tied']
    checkpoint('STAGE3', 'COMPLETE' if all(row['clean'] for row in rows.values()) else 'ERROR', runs=rows,
               reads=per_arm, any_read_gain_survives=retained)


def cleanup():
    removed = []
    for directory in ('outputs', 'tmp', 'cache'):
        path = WORK / directory
        files = [p for p in path.rglob('*') if p.is_file()]
        removed.append(dict(directory=str(path), bytes=sum(p.stat().st_size for p in files), files=len(files)))
        shutil.rmtree(path)
    kept = {directory: [pin(path) for path in sorted((WORK / directory).iterdir()) if path.is_file()]
            for directory in ('inputs', 'answers', 'assets', 'certificates')}
    checkpoint('CLEANUP', 'COMPLETE', removed=removed, kept=kept,
               retained_bytes=sum(row['bytes'] for rows in kept.values() for row in rows))


if __name__ == '__main__':
    action = sys.argv[1]
    try:
        {'stage0': stage0, 'pilot': pilot, 'main': main_stage, 'thin': thinned_stage, 'cleanup': cleanup}[action]()
    except Exception as exc:
        checkpoint(f'{action.upper()}_ERROR', 'ERROR', error=repr(exc))
        raise
