"""Freeze and meter the sequential CP-SAT practice panel."""
from datetime import datetime, timezone
from hashlib import file_digest
from importlib.metadata import version
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

from fm1577_common import GIB, PYTHON, ROOT, awake, read, replay, utc, write
from np1671_model import SEED
from pf1474_select import GUARDS
from wd1579_run import resident


OUT = ROOT/'results/nativeperm31_1671_20261123'
WORK = ROOT/'generated/nativeperm31_1671'
ASSETS = ROOT.parent/'NoitaEyePuzzle/generated/sf1593/assets'
DATE = '2026-11-23'
FIRST_UTC = '2026-11-23T06:36:48+00:00'
CAPS = dict(setup=600, exactness=2400, fi29=900, en31=1800, fi31=4800,
            fi31_second_key=300, fi31_shuffle=1800)
HARD_CAP = 14400
LIMIT = 6*GIB
CUTS = [86, 89, 103, 88, 119, 108, 103, 104, 99]
OLD_1649 = ROOT/'results/lengthstaged31_1649_20261123'
OLD_1654 = ROOT/'results/cubefinish31_1654_20261123'
OLD_EN_SHUFFLE = ROOT/'results/eagerfinish31_1662_20261123/EN_SHUFFLE.json'
FI29_ANSWER = ROOT.parent/'NoitaEyePuzzle/generated/fg1605/sealed/W4-29-FI1-floor.answer.json'
FI29 = ROOT/'generated/lengthstaged1649/inputs/W4-29-FI1-floor'
EN31 = ROOT/'generated/lengthstaged1649/inputs/W4-31-EN1649-floor'
FI31 = ROOT/'generated/cube1654/inputs/W4-31-FI1654-floor'
SOURCES = (
    'np1671_model', 'np1671_worker', 'np1671_run', 'cb1654_generate', 'gp1581_pack',
    'fm1577_common', 'cu1651_checks', 'ef1662_checks', 'jf1667_checks', 'sm1645_checks',
    'ef1662_ending', 'lg1603_worker', 'pf1474_select', 'lr1434_score', 'gp1581_grade',
)


def pin(path):
    path = Path(path)
    with path.open('rb') as stream:
        size = os.fstat(stream.fileno()).st_size
        digest = file_digest(stream, 'sha256').hexdigest()
    return dict(path=str(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path),
                bytes=size, sha256=digest)


def paths(stem):
    return {name: stem.with_name(stem.name+suffix+'.json') for name, suffix in
            (('full', ''), ('crop', '-prefix'), ('public', '-public'),
             ('shuffle_full', '-shuffle'), ('shuffle_crop', '-shuffle-prefix'),
             ('shuffle_public', '-shuffle-public'))}


def checkpoint(stage, status, **fields):
    now = awake()
    start = read(OUT/'START.json')['start_awake']
    row = dict(utc=utc(), status=status, elapsed_awake_seconds=now-start,
               remaining_awake_seconds=start+HARD_CAP-now, **fields)
    write(OUT/(stage+'.json'), row)
    print(stage, status, f'{now-start:.2f} s', flush=True)
    return row


def begin(stage, cap, *, starting_at=None):
    now = awake()
    start = read(OUT/'START.json')['start_awake']
    deadline = min((now if starting_at is None else starting_at)+CAPS[cap], start+HARD_CAP-90)
    if now >= deadline:
        raise TimeoutError(f'Awake limit before {stage}')
    checkpoint(stage+'_START', 'RUNNING', deadline_awake=deadline,
               budget_seconds=CAPS[cap], free_disk_bytes=shutil.disk_usage(WORK).free)
    return deadline


def setup():
    observed = datetime.now(timezone.utc)
    raw = awake()
    start = raw-(observed-datetime.fromisoformat(FIRST_UTC)).total_seconds()
    en, fi, fi29 = paths(EN31), paths(FI31), paths(FI29)
    known = dict(fi29_crop=fi29['crop'], fi29_full=fi29['full'], fi29_opened_answer=FI29_ANSWER,
                 english_generation=OLD_1649/'GENERATION.json', finnish_generation=OLD_1654/'FI_GENERATION.json',
                 stock_fi29=OLD_1649/'FI29_EAGER.json', stock_en31=OLD_1649/'EN31_EAGER.json',
                 recursive_en31=OLD_1654/'EN31.json', prior_en_shuffle=OLD_EN_SHUFFLE,
                 c1_guards=Path(GUARDS))
    known.update({f'{label}_{name}': path for label, panel in (('en31', en), ('fi31', fi))
                  for name, path in panel.items()})
    known.update({f'{kind}_{lang}': ASSETS/f'{kind}_{lang}.bin'
                  for lang in ('en', 'fi') for kind in ('lm', 'S')})
    known.update({f'source_{name}': ROOT/'scripts'/f'{name}.py' for name in SOURCES})
    inputs = {name: pin(path) for name, path in known.items()}
    records = [read(known[field])['details'] for field in ('english_generation', 'finnish_generation')]
    answers = {}
    for label, panel, recorded in zip(('en31', 'fi31'), (en, fi), records, strict=True):
        commits = {p['path']: p for p in recorded['worker_inputs']+recorded['public_packets']}
        for name, path in panel.items():
            assert inputs[f'{label}_{name}'] == commits[str(path.relative_to(ROOT))]
        answers[label] = recorded['answer_commitment']
        assert inputs[f'{label}_crop']['sha256'] == inputs[f'{label}_shuffle_crop']['sha256']
    write(OUT/'START.json', dict(utc=FIRST_UTC, start_awake=start, first_clock_utc=observed.isoformat(),
                               hard_awake_seconds=HARD_CAP, free_disk_bytes=shutil.disk_usage(WORK).free,
                               python=str(PYTHON), ortools=version('ortools'), inputs=inputs,
                               answer_commitments_from_generation=answers))
    begin('STAGE0', 'setup', starting_at=start)
    for size, panel in ((29, fi29), (31, en), (31, fi)):
        crop, full = read(panel['crop']), read(panel['full'])
        assert crop['n'] == full['n'] == size and crop['a'] == 27
        assert crop['sites'] == [size*x//27 for x in range(27)]
        assert list(map(len, crop['crib'])) == CUTS
        for field in ('ciphertext', 'crib'):
            assert crop[field] == [body[:cut] for body, cut in zip(full[field], CUTS, strict=True)]
    assert awake() < start+CAPS['setup']
    checkpoint(
        'FREEZE', 'FROZEN', caps_awake_seconds=CAPS, hard_awake_seconds=HARD_CAP,
        inputs=pin(OUT/'START.json'), worker_limit=1, memory_ceiling_bytes=LIMIT, disk_floor_bytes=LIMIT,
        cards=[29, 31], reader_rule='floor(n*x/27)', width=4, supplied_letters=sum(CUTS), cuts=CUTS,
        model=('CP-SAT integer card and inverse position vectors at each emission, with AllDifferent and '
               'Inverse on every deck and shared reset. Element constraints channel both the read and its '
               'inverse. First rotate by one, then apply canonical sorted support and a derangement of '
               'zero to four support slots. Up to four native Element patch reads and writes plus reified '
               'stationary equalities transport the deck. No transition after the final emission is needed. '
               'Tiny historical masked inputs also use Element for latent letters and row selection.'),
        search=dict(engine='OR-Tools CP-SAT', random_seed=SEED, num_workers=1, branching='FIXED_SEARCH',
                    variable_order='Each used move row in first-use order, then reset, then unused rows.',
                    value_order='SELECT_MIN_VALUE; row width, four ordered support sites, four pull indices.',
                    cp_model_probing_level=0, assignment_hints=0),
        native_model_files=[inputs[f'source_{name}'] for name in SOURCES[:3]],
        exactness=('All 11 cases from step 1667 (including the six shared with step 1662) and three new '
                   'cases. Enumerate every key and compare with literal sets, with at least one impossible '
                   'matched shuffle. Pin the actual opened FI1 key and a single legal wrong used row in '
                   'separate checks. Any mismatch stops before the power pilot.'),
        sequencing=('Setup and each stage use an inclusive awake cap. A verified FI1 prefix advances to '
                    'the English stage. An English C1 pick matching the opened plant advances to Finnish. '
                    'Any prefix cap stops dependent stages. Prefix and ending share the plant cap. '
                    'Run the named ending script in stock mode for plants and eager mode for the Finnish '
                    'shuffle, as in the prior successful English shuffle. Seal before answer reads. '
                    'After a Finnish prefix, use a separate native solve for a different used move row, '
                    'with no dependence on the revealed answer. Run the shuffle only after a qualifying Finnish read.'),
        pass_rule=('Finnish C1 pick with at least 1007/1027 correct, exact legal encryption and decryption of '
                   'all nine messages, and every difference certified. Advance the 899-letter practice '
                   'frontier to 31 only if its matched shuffle exhausts without a C1 pick. An exhausted '
                   'search with rejected legal endings is recorded separately. Any cap remains unresolved. '
                   'The historical English read and silent shuffle are credited to their prior steps.'),
        scope='Synthetic practice and opened FI1 control only. No Eye input and no owner recovery-gate credit.',
    )
    checkpoint('STAGE0', 'PASS', freeze=pin(OUT/'FREEZE.json'))
    return en, fi, fi29, answers


def environment():
    env = os.environ.copy()
    for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
                 'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'):
        env[name] = '1'
    for name in ('TMPDIR', 'TMP', 'TEMP'):
        env[name] = str(WORK/'tmp')
    env.update(PYTHONDONTWRITEBYTECODE='1', XDG_CACHE_HOME=str(WORK/'cache'),
               PYTHONPYCACHEPREFIX=str(WORK/'cache/pyc'), MallocSpaceEfficient='1')
    return env


def child(tag, script, deadline, *args):
    output, log = WORK/f'{tag}.json', WORK/f'{tag}.log'
    disk, began = shutil.disk_usage(WORK).free, awake()
    if disk < LIMIT or began >= deadline:
        status = 'DISK_FLOOR' if disk < LIMIT else 'TIME_CAP'
        return checkpoint('RUN_'+tag, status, launched=False, awake_seconds=0, cpu_seconds=0,
                          free_disk_bytes=disk), {}, output
    command = [PYTHON, '-B', ROOT/'scripts'/script, output, deadline, *args]
    stamp = utc()
    print('Launching', tag, stamp, flush=True)
    with log.open('xb') as stream:
        proc = subprocess.Popen(list(map(str, command)), cwd=ROOT, env=environment(),
                                stdout=stream, stderr=subprocess.STDOUT)
    peak, usage, watchdog = 0, None, None
    try:
        while True:
            pid, state, usage = os.wait4(proc.pid, os.WNOHANG)
            if pid:
                break
            peak = max(peak, resident(proc.pid))
            now = awake()
            if now >= deadline or peak >= LIMIT:
                watchdog = 'MEMORY_CAP' if peak >= LIMIT else 'TIME_CAP'
                proc.kill()
                _, state, usage = os.wait4(proc.pid, 0)
                break
            time.sleep(min(.25, max(.01, deadline-now)))
    finally:
        if usage is None:
            proc.kill()
            _, state, usage = os.wait4(proc.pid, 0)
        proc.returncode = os.waitstatus_to_exitcode(state)
    duration = awake()-began
    result = read(output) if output.exists() else {}
    peak = max(peak, usage.ru_maxrss)
    status = ('MEMORY_CAP' if peak >= LIMIT else watchdog
              or ('ERROR' if proc.returncode else result.get('status', 'ERROR')))
    if status == 'ERROR':
        with log.open('rb') as stream:
            stream.seek(max(0, log.stat().st_size-4000))
            print(stream.read().decode(errors='replace'), flush=True)
    receipt = checkpoint('RUN_'+tag, status, launched=True, reaped=True, exit=proc.returncode,
                         script=script, started_utc=stamp, deadline_awake=deadline,
                         awake_seconds=duration, cpu_seconds=usage.ru_utime+usage.ru_stime,
                         peak_rss_bytes=peak, free_disk_bytes=disk,
                         output=pin(output) if output.exists() else None, log=pin(log),
                         worker_progress={k: result[k] for k in
                                          ('branches', 'conflicts', 'cp_status', 'build_seconds',
                                           'verified_seconds', 'model', 'endings_found') if k in result})
    return receipt, result, output


def run_prefix(tag, stop, crop, prior=None):
    args = (crop,) if prior is None else (crop, prior)
    run, row, output = child(tag, 'np1671_worker.py', stop, 'recover', *args)
    if run['status'] == 'SAT':
        assert replay(read(crop), row['certificate'], 'W4') == 9
    return run, row, output


def ending(tag, stop, panel, certificate, language, shuffle=False):
    full = panel['shuffle_full' if shuffle else 'full']
    stats = WORK/f'{tag}_metrics.json'
    worker, outcome, output = child(tag, 'ef1662_ending.py', stop, full, certificate, ASSETS,
                                    language, 'eager' if shuffle else 'stock', stats)
    if outcome.get('certificate') is not None:
        assert replay(read(full), outcome['certificate'], 'W4') == 9
    return worker, outcome, output


def snapshot(row, fields):
    return {k: row[k] for k in fields if k in row}


def grade(panel, answer_commitment, seal, output):
    from gp1581_grade import grade_plant

    assert seal['status'] == 'SEALED' and pin(output) == seal['ending']
    answer = ROOT/answer_commitment['path']
    assert pin(answer) == answer_commitment
    selected = read(output)['certificate']
    return grade_plant(read(panel['public']), read(answer), selected, selected['plaintext'], 899)


def plant(tag, cap, panel, answer, language):
    stage = 'STAGE3' if tag == 'en31' else 'STAGE4'
    began = awake()
    stop = begin(stage, cap, starting_at=began)
    run, prefix, certificate = run_prefix(tag+'_prefix', stop, panel['crop'])
    evidence = dict(prefix=run, prefix_awake_seconds=run['awake_seconds'], ending=None, grade=None)
    if run['status'] == 'SAT':
        worker, outcome, output = ending(tag+'_ending', stop, panel, certificate, language)
        evidence['ending'] = dict(worker=worker, **snapshot(outcome,
                                  ('rule', 'seed_legal', 'exhausted', 'endings_found', 'first_seconds')))
        seal = checkpoint(tag.upper()+'_SEAL', 'SEALED', decision=worker['status'],
                          prefix=pin(certificate), ending=worker.get('output'), freeze=pin(OUT/'FREEZE.json'))
        result = worker['status']
        if result == 'C1_PICK' and awake() <= stop:
            evaluation = grade(panel, answer, seal, output)
            evidence['grade'] = evaluation
            exact_required = language == 'en'
            result = ('PASS' if evaluation['passed']
                      and (not exact_required or evaluation['correct'] == evaluation['characters'])
                      else 'GRADE_FAILED')
    else:
        result = run['status']
        checkpoint(tag.upper()+'_SEAL', 'SEALED', decision=result, prefix=run.get('output'), ending=None,
                   freeze=pin(OUT/'FREEZE.json'))
    evidence['awake_seconds'] = awake()-began
    if awake() > stop and result == 'PASS':
        result = 'TIME_CAP'
    return checkpoint(stage, result, **evidence), certificate


def second_key(panel, certificate):
    stop = begin('STAGE4_SECOND_KEY', 'fi31_second_key')
    run, row, _ = run_prefix('fi31_second', stop, panel['crop'], certificate)
    outcome = {'SAT': 'FOUND', 'UNSAT': 'NONE', 'TIME_CAP': 'CAPPED', 'MEMORY_CAP': 'CAPPED'}
    checkpoint('STAGE4_SECOND_KEY', outcome.get(run['status'], run['status']), worker=run,
               different_used_rows=row.get('different_used_rows'))


def shuffle(panel, certificate):
    stop = begin('STAGE5', 'fi31_shuffle')
    assert replay(read(panel['shuffle_crop']), read(certificate)['certificate'], 'W4') == 9
    worker, result, _ = ending('fi31_shuffle', stop, panel, certificate, 'fi', shuffle=True)
    if worker['status'] == 'UNSAT' and result['exhausted']:
        status = 'EXHAUSTED_C1_REJECTED_LEGAL_ENDINGS' if result['endings_found'] else 'EXHAUSTED_SILENT'
    elif worker['status'] == 'C1_PICK':
        status = 'FALSE_READ'
    else:
        status = worker['status']
    return checkpoint('STAGE5', status, worker=worker, **snapshot(result,
                      ('rule', 'seed_legal', 'exhausted', 'endings_found', 'first_seconds')))


def finish():
    for stage, reason in (
        ('STAGE2', 'Exactness must pass.'),
        ('STAGE3', 'The FI1 power pilot must verify a crop key.'),
        ('STAGE4', 'The English plant must pass the C1 gate.'),
        ('STAGE4_SECOND_KEY', 'The Finnish plant must verify a crop key.'),
        ('STAGE5', 'The Finnish plant must produce a qualifying C1 read.'),
    ):
        if not (OUT/f'{stage}.json').exists():
            checkpoint(stage, 'UNATTEMPTED', awake_seconds=0, reason=reason)

    fi29, en, fi, null = [read(OUT/f'STAGE{stage}.json') for stage in range(2, 6)]
    prior = read(OLD_EN_SHUFFLE)
    assert prior['status'] == 'SILENT_ZERO_ENDINGS'
    new_read = fi['status'] == 'PASS'
    new_null_pass = null['status'] in ('EXHAUSTED_SILENT', 'EXHAUSTED_C1_REJECTED_LEGAL_ENDINGS')
    frontier = 31 if new_read and new_null_pass else 29
    checkpoint('TRACKED_ROW', 'RECORDED', date=DATE, step=1671, solver='Native CP-SAT permutation',
               width=4, readers='floor(n*x/27)', cards=[29, 31], supplied_letters=899,
               stage_statuses=dict(fi29=fi29['status'], en31=en['status'], fi31=fi['status'],
                                   fi31_shuffle=null['status']),
               c1_reads_this_step=sum(row['status'] == 'PASS' for row in (en, fi)),
               total_distinct_sealed_reads_at_31=int(new_read)+1, exhausted_shuffles_at_31=int(new_null_pass)+1,
               frontier_cards=frontier, caps_awake_seconds=CAPS, owner_recovery_gate_credit=0)
    runs = [read(path) for path in sorted(OUT.glob('RUN_*.json'))]
    checkpoint('RESOURCES', 'RECORDED', worker_cpu_seconds=sum(row['cpu_seconds'] for row in runs),
               worker_awake_seconds=sum(row['awake_seconds'] for row in runs),
               controller_cpu_seconds=time.process_time(),
               peak_rss_bytes=max((row.get('peak_rss_bytes', 0) for row in runs), default=0),
               launched=sum(row['launched'] for row in runs), all_reaped=all(
                   row.get('reaped', False) for row in runs if row['launched']))
    retained = [pin(path) for path in sorted(WORK.iterdir()) if path.is_file()]
    size = sum(row['bytes'] for row in retained)
    removed = 0
    if size > GIB:
        for path in WORK.glob('*.log'):
            removed += path.stat().st_size
            path.unlink()
        retained = [pin(path) for path in sorted(WORK.iterdir()) if path.is_file()]
    for folder in ('tmp', 'cache'):
        directory = WORK/folder
        removed += sum(path.stat().st_size for path in directory.rglob('*') if path.is_file())
        shutil.rmtree(directory)
    checkpoint('RETENTION', 'RECORDED', retained_files=retained,
               retained_bytes=sum(row['bytes'] for row in retained), removed_bytes=removed,
               model='scripts/np1671_model.py')


def main():
    for folder in ('tmp', 'cache'):
        (WORK/folder).mkdir(parents=True, exist_ok=True)
    en, fi, fi29, answers = setup()
    stop = begin('STAGE1', 'exactness')
    run, exact, _ = child('exactness', 'np1671_worker.py', stop, 'exactness', fi29['crop'], FI29_ANSWER)
    state = 'PASS' if run['status'] == exact.get('status') == 'PASS' else run['status']
    checkpoint('STAGE1', state, worker=run, exactness={k: v for k, v in exact.items() if k != 'status'})
    if state != 'PASS':
        return
    stop = begin('STAGE2', 'fi29')
    run, prefix, _ = run_prefix('fi29_prefix', stop, fi29['crop'])
    checkpoint('STAGE2', 'PASS' if run['status'] == 'SAT' else run['status'], worker=run,
               prefix=snapshot(prefix, ('replayed_messages', 'verified_seconds', 'model', 'first_use_order')))
    if run['status'] != 'SAT':
        return
    en_result, _ = plant('en31', 'en31', en, answers['en31'], 'en')
    if en_result['status'] != 'PASS':
        return
    fi_result, certificate = plant('fi31', 'fi31', fi, answers['fi31'], 'fi')
    if fi_result['prefix']['status'] == 'SAT':
        second_key(fi, certificate)
    if fi_result['status'] == 'PASS':
        shuffle(fi, certificate)


if __name__ == '__main__':
    try:
        main()
    finally:
        if (OUT/'START.json').exists():
            finish()
