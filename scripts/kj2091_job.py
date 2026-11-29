"""Resume the frozen literal-deck power gate and conditional Eye comparison."""
import argparse
import ctypes as ct
import fcntl
from functools import cache
import os

from kj2091_intake import (OUT, PRIOR, ROOT, WORK, checked_case, history, plant_scores, previous,
                           recipes, scorer, use_workspace, verify_recipes)

PROTOCOL = OUT/'PROTOCOL.json'
JOB = ROOT/'results/keydeckjob_2091/generated'
CHECKPOINT_SECONDS = 30
BLOCK = 25_000
MAX_HOURS = 48
CAP_CLOSE_SECONDS = 60
ENGINE = ROOT/'scripts/kj2091_core.cpp'


def design(glyphs, permutation=scorer.IDENTITY):
    return scorer.design(glyphs, [permutation])


def relabel(phase, *labels):
    return scorer.renames(1, 'kj2091-v1', phase, *labels)[0]


class Pool(scorer.Pool):
    def __init__(self, work):
        self.dll = scorer.library()
        opener = self.dll.kj2091_open
        opener.argtypes = (ct.c_char_p,)*3
        opener.restype = ct.c_void_p
        self.handle = opener(os.fsencode(recipes.INPUT), os.fsencode(work/'native-replay.bin'),
                             os.fsencode(work/'pool.csv'))
        if not self.handle:
            raise RuntimeError('Could not regenerate the fixed deck pool')
        self.count = self.dll.kr2090_size(self.handle)
        try:
            expected = history.read(PRIOR/'POOL.json')
            actual = previous.tally(work/'pool.csv')
            assert self.count == scorer.TOTAL == expected['totals']['rest']
            for key in ('totals', 'shards', 'differences'):
                assert actual[key] == expected[key], f'Pool {key} changed'
        except BaseException:
            self.dll.kr2090_close(self.handle)
            raise


class Job:
    def __init__(self, directory, identity, expected, limit_hours, *, interval=CHECKPOINT_SECONDS):
        self.directory = directory
        self.checkpoint = directory/'CHECKPOINT.json'
        self.last_awake, self.last_cpu = history.awake(), history.cpu()
        self.interval = interval
        self.expected = expected
        self.limit_hours = limit_hours
        self.identity = identity
        self.state = history.read(self.checkpoint)
        if self.state is None:
            self.state = dict(identity=identity, phase='P', stage='setup',
                              started_utc=history.utc(), spent_awake_seconds=0.0,
                              cpu_seconds=0.0, scans={}, in_flight=None, plants=None,
                              power=None, eye_input=None, eye_maximum=None, top10=None,
                              null_maxima=[], k=0, ungraded_final_batch=[], result=None)
        if self.state['identity'] != identity:
            raise ValueError('Checkpoint does not match the frozen protocol and mode')
        self.limit = (self.last_awake + limit_hours*3600 - CAP_CLOSE_SECONDS
                      - self.state['spent_awake_seconds'])

    def save(self):
        now, cpu = history.awake(), history.cpu()
        self.state['spent_awake_seconds'] += now-self.last_awake
        self.state['cpu_seconds'] += cpu-self.last_cpu
        self.last_awake, self.last_cpu = now, cpu
        self.state['utc'] = history.utc()
        history.write(self.checkpoint, self.state)
        self.write_progress()

    def write_progress(self):
        s = self.state
        scans = s['scans']
        thresholds = {label: score for batch in scans.values() if batch['kind'] == 'threshold'
                      for label, score in zip(batch['labels'], batch['maxima'], strict=True)}
        controls = {label: score for batch in scans.values() if batch['kind'] == 'control'
                    for label, score in zip(batch['labels'], batch['maxima'], strict=True)}
        counts = dict(threshold=len(thresholds), control=len(controls),
                      eye=int(s['eye_maximum'] is not None), eye_nulls=len(s['null_maxima']))
        remaining = {key: self.expected[key]-count for key, count in counts.items()}
        skipped = remaining if s['result'] is not None else dict.fromkeys(remaining, 0)
        history.write(self.directory/'PROGRESS.json', dict(
            utc=s['utc'], phase=s['phase'], stage=s['stage'], done=counts, skipped=skipped,
            remaining={key: remaining[key]-skipped[key] for key in remaining},
            k=s['k'], power=s['power'], in_flight=s['in_flight'],
            best_scores=dict(threshold=thresholds, control=controls, eye=s['eye_maximum'],
                             eye_null_max=max(s['null_maxima'], default=None)),
            spent_awake_seconds=s['spent_awake_seconds'], cpu_seconds=s['cpu_seconds']))

    def finish(self, result):
        self.state.update(phase='DONE', stage=result['status'], result=result)
        self.save()
        self.write_result()

    def write_result(self):
        s = self.state
        timings = {key: dict(draws=len(row['labels']), awake_seconds=row['awake_seconds'],
                             awake_seconds_per_draw=row['awake_seconds']/len(row['labels']),
                             cpu_seconds=row['cpu_seconds']) for key, row in s['scans'].items()}
        history.write(self.directory/'RESULT.json', dict(
            s['result'], power=s['power'], eye_input=s['eye_input'],
            eye_maximum=s['eye_maximum'], top10=s['top10'], k=s['k'],
            null_maxima=s['null_maxima'], ungraded_final_batch=s['ungraded_final_batch'],
            reader_runs=0, timings=timings, spent_awake_seconds=s['spent_awake_seconds'],
            cpu_seconds=s['cpu_seconds'], protocol=self.identity['protocol'], utc=s['utc']))

    def scan(self, pool, workers, key, kind, labels, rows, *, top=False):
        """Record one exhaustive batch. Persist the per-draw maxima and top ten."""
        scans = self.state['scans']
        if key in scans:
            saved = scans[key]
            if (saved['kind'], saved['labels'], saved['decks']) != (kind, labels, pool.count):
                raise ValueError(f'Completed scan {key} disagrees with the frozen batch')
            return saved
        rows = rows()
        rows_hash = history.digest(rows)
        current = self.state['in_flight']
        if current:
            if (current['key'], current['design_sha256'], current['labels']) != (key, rows_hash, labels):
                raise ValueError('In-flight scan does not match the next frozen batch')
        else:
            current = dict(key=key, design_sha256=rows_hash, labels=labels, position=None,
                           started_utc=history.utc(), awake_seconds=0.0, cpu_seconds=0.0)
            self.state['in_flight'] = current
            self.state['stage'] = kind
            self.save()
        began, cpu = history.awake(), history.cpu()
        prior_awake, prior_cpu = current['awake_seconds'], current['cpu_seconds']

        def update(position):
            current.update(position=position, awake_seconds=prior_awake+history.awake()-began,
                           cpu_seconds=prior_cpu+history.cpu()-cpu)
            if history.awake()-self.last_awake >= self.interval:
                self.save()

        result = pool.full(rows, self.limit, workers=workers, top=top, block=BLOCK,
                           restore=current['position'], checkpoint=update)
        assert result['index'] == pool.count
        saved = dict(kind=kind, labels=labels, decks=result['index'], maxima=result['scores'],
                     top=result['top'], design_sha256=rows_hash, started_utc=current['started_utc'],
                     finished_utc=history.utc(), awake_seconds=current['awake_seconds'],
                     cpu_seconds=current['cpu_seconds'])
        scans[key] = saved
        self.state['in_flight'] = None
        self.save()
        print(f'{key}: {saved["maxima"]} in {saved["awake_seconds"]:.2f} awake s', flush=True)
        return saved


def grade_power(job, power, plants, thresholds, controls):
    """Durably grade Phase P before any Phase E access is possible."""
    bars = {}
    for lang in ('en', 'fi'):
        bars[lang] = max(thresholds[row['label']] for batch in power['threshold_batches']
                         for row in batch if row['language'] == lang)
    cells = {}
    for cell in power['cells']:
        lang = cell['language']
        name = cell['label']
        bar = bars[lang]
        plant_scores = [plants[str(i)]['own_deck_maximum'] for i in cell['plant_ordinals']]
        control_scores = [controls[f'control:{i}'] for i in cell['control_ordinals']]
        planted = sum(score > bar for score in plant_scores)
        flags = sum(score > bar for score in control_scores)
        cells[name] = dict(threshold=bar, plants=plant_scores, controls=control_scores,
                           plants_above=planted, controls_above=flags,
                           passed=planted >= power['plant_minimum'] and flags <= power['control_maximum'])
    passed = all(row['passed'] for row in cells.values())
    job.state['power'] = dict(status='PASS' if passed else 'FAIL', thresholds=bars,
                              threshold_null_maxima=thresholds, cells=cells,
                              historical_140_miss=power['historical_140_miss'],
                              recorded_utc=history.utc())
    job.save()
    if not passed:
        job.finish(dict(status='POWER_FAIL', eye_disposition='UNOPENED', literal_line='CLOSED'))
    return passed


def power_phase(job, protocol, pool, workers, case):
    power = protocol['power']
    threshold_maxima, controls = {}, {}
    for index, batch in enumerate(power['threshold_batches']):
        labels = [row['label'] for row in batch]
        saved = job.scan(pool, workers, f'P-threshold-{index}', 'threshold', labels,
                         lambda: b''.join(design(case(row['ordinal']).glyphs[-1],
                                                 relabel('power', row['ordinal'])) for row in batch))
        threshold_maxima.update(zip(labels, saved['maxima'], strict=True))
    for index, ordinals in enumerate(power['control_batches']):
        labels = [f'control:{i}' for i in ordinals]
        saved = job.scan(pool, workers, f'P-control-{index}', 'control', labels,
                         lambda: b''.join(design(case(i).glyphs[-1]) for i in ordinals))
        controls.update(zip(labels, saved['maxima'], strict=True))
    if job.state['plants'] is None:
        job.state['plants'] = {str(i): plant_scores(case(i), pool)
                               for cell in power['cells'] for i in cell['plant_ordinals']}
        job.save()
    return grade_power(job, power, job.state['plants'], threshold_maxima, controls)


def eye_input(job, protocol):
    # Keep the input file itself outside all preflight and Phase P pin checks.
    if job.identity['mode'] != 'production' or job.state['phase'] != 'E':
        raise PermissionError('Eye glyph access requires production Phase E')
    durable = history.read(job.checkpoint)
    if (durable['identity'] != job.identity or durable['phase'] != 'E' or
            not durable['power'] or durable['power']['status'] != 'PASS'):
        raise PermissionError('Eye glyph access requires a durable Phase P pass')
    bodies, pin = history.old.historical.load_eyes()
    assert pin == protocol['eye']['input_pin']
    assert history.old.historical.inventory(bodies) == dict(glyphs=1027, labels=83, doubles=0)
    assert set().union(*map(set, bodies)) == set(scorer.IDENTITY)
    job.state['eye_input'] = pin
    job.save()
    return history.old.observations(bodies)


def eye_phase(job, protocol, pool, workers, glyphs):
    state = job.state
    eye = protocol['eye']
    for index, batch in enumerate(eye['batches']):
        history.tick(job.limit)
        draws = [scorer.IDENTITY if draw == 'observed' else relabel('eye', draw) for draw in batch]
        saved = job.scan(pool, workers, f'E-{index}', 'eye', list(batch),
                         lambda: scorer.design(glyphs, draws), top=index == 0)
        start = 0
        if index == 0:
            if state['eye_maximum'] is None:
                state['eye_maximum'] = saved['maxima'][0]
                state['top10'] = scorer.annotated_top(pool, saved['top'], glyphs)
                assert len(state['top10']) == 10
                assert state['top10'][0]['coverage'] == state['eye_maximum']
                job.save()
            start = 1
        for draw, maximum in zip(batch[start:], saved['maxima'][start:], strict=True):
            if draw < len(state['null_maxima']):
                assert state['null_maxima'][draw] == maximum
                continue
            assert draw == len(state['null_maxima'])
            state['null_maxima'].append(maximum)
            state['k'] += maximum >= state['eye_maximum']
            if state['k'] == eye['stop_k']:
                state['ungraded_final_batch'] = [d for d in batch[start:] if d > draw]
                complete = len(state['null_maxima']) == eye['nulls']
                tail = (1+state['k'])/(1+eye['nulls'])
                return job.finish(dict(status='NO_HIT', literal_line='CLOSED',
                                       p_exact=tail if complete else None,
                                       p_lower_bound=None if complete else tail,
                                       nulls_planned=eye['nulls'], stopped_at_null=draw))
        job.save()
    assert len(state['null_maxima']) == eye['nulls'] and state['k'] < eye['stop_k']
    job.finish(dict(status='HIT', literal_line='CLOSED', p_exact=(1+state['k'])/(1+eye['nulls']),
                    p_lower_bound=None, nulls_planned=eye['nulls'], next_gate='co2012-v1'))


def manifests():
    return [row['manifest'] for row in history.read(PRIOR/'SHEETS.json')['pairs']]


def verify_protocol(protocol):
    assert protocol['schema'] == 1 and protocol['name'] == 'keydeckjob_2091'
    assert protocol['native_block_decks'] == BLOCK
    assert protocol['checkpoint_seconds'] == CHECKPOINT_SECONDS
    assert protocol['max_hours'] == MAX_HOURS
    assert protocol['cap_close_seconds'] == CAP_CLOSE_SECONDS
    assert protocol['pool']['decks'] == scorer.TOTAL
    assert protocol['statistic']['clocks_sha256'] == history.digest(scorer.CLOCKS)
    for pin in protocol['verified_inputs']:
        history.verify(pin)
    power = protocol['power']
    for batch in power['threshold_batches']:
        for row in batch:
            assert row['relabel_sha256'] == history.digest(relabel('power', row['ordinal']))
    eye = protocol['eye']
    assert [label for batch in eye['batches'] for label in batch] == ['observed', *range(200)]
    assert eye['nulls'] == 200 and eye['stop_k'] == 2
    assert eye['relabel_sha256'] == history.digest(b''.join(relabel('eye', i) for i in range(200)))


def run_phases(job, protocol, pool, workers, case, load_glyphs):
    power = job.state['power']
    if power is None:
        if not power_phase(job, protocol, pool, workers, case):
            return
    elif power['status'] != 'PASS':
        # Recover a kill between the durable failure and final result.
        job.finish(dict(status='POWER_FAIL', eye_disposition='UNOPENED', literal_line='CLOSED'))
        return
    history.tick(job.limit)
    job.state.update(phase='E', stage='eye')
    job.save()
    eye_phase(job, protocol, pool, workers, load_glyphs(job, protocol))


def run(args):
    protocol = history.read(PROTOCOL)
    if protocol is None:
        raise FileNotFoundError(PROTOCOL)
    workers = min(2, int(os.environ.get('LONGJOB_WORKERS', '1')))
    if workers < 1:
        raise ValueError('LONGJOB_WORKERS must be positive')
    mode = args.test or 'production'
    directory = JOB if not args.test else WORK/f'test-{mode}'
    directory.mkdir(parents=True, exist_ok=True)
    with (directory/'LOCK').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise SystemExit('A job process already holds this output directory') from error
        return run_locked(directory, protocol, mode, workers, args.test_decks)


def run_locked(directory, protocol, mode, workers, test_decks):
    identity = dict(protocol=history.pin(PROTOCOL), mode=mode, test_decks=test_decks)
    expected = protocol['expected'] if mode == 'production' else dict(
        threshold=1 if mode == 'timing' else 2,
        control=2 if mode == 'fail' else 0, eye=0, eye_nulls=0)
    job = Job(directory, identity, expected, MAX_HOURS, interval=5 if mode != 'production' else 30)
    if job.state['result'] is not None:
        job.write_progress()
        job.write_result()
        return
    job.save()
    try:
        use_workspace()
        history.tick(job.limit)
        verify_protocol(protocol)
        verify_recipes(job.limit)
        scorer.SOURCE = ENGINE
        scorer.LIBRARY = directory/'score.dylib'
        scorer.build()
        with Pool(directory) as pool:
            history.tick(job.limit)
            originals = manifests()

            @cache
            def case(ordinal):
                item = checked_case(pool, ordinal, job.limit, originals)
                # Only the verified glyphs, witness and manifest are needed here.
                del item.indices
                return item

            if mode != 'production':
                if test_decks is not None:
                    pool.count = test_decks
                run_test(job, mode, pool, workers, case)
                return
            run_phases(job, protocol, pool, workers, case, eye_input)
    except TimeoutError:
        # An internal cap can be recovered only under the same frozen settings.
        # Keep the last exact prefix and expose the cap in both summary files.
        job.state['stage'] = 'AWAKE_CAP'
        job.save()
        history.write(directory/'RESULT.json', dict(status='AWAKE_CAP', phase=job.state['phase'],
                      k=job.state['k'], power=job.state['power'], resumable_checkpoint=True,
                      eye_input=job.state['eye_input'], utc=history.utc(),
                      spent_awake_seconds=job.state['spent_awake_seconds'],
                      cpu_seconds=job.state['cpu_seconds'], protocol=identity['protocol']))
        raise


def run_test(job, mode, pool, workers, case):
    """Isolated synthetic replay and interruption paths. No Eye loader is used."""
    if mode == 'fail':
        labels = ['toy-en', 'toy-fi']
        # An artificial impossible plant minimum forces failure in both cells.
        toy = dict(threshold_batches=[[dict(label=key, language=lang, ordinal=i)
                                      for key, lang, i in zip(labels, ('en', 'fi'), (0, 10),
                                                              strict=True)]],
                   cells=[dict(label=key, language=lang, plant_ordinals=[i], control_ordinals=[i])
                          for key, lang, i in zip(labels, ('en', 'fi'), (0, 10), strict=True)],
                   control_batches=[[0, 10]], plant_minimum=2, control_maximum=0,
                   historical_140_miss=None)

        def forbidden(*_):
            raise AssertionError('Phase E was reached after the synthetic failure')

        run_phases(job, {'power': toy}, pool, workers, case, forbidden)
        return

    original = case(0)
    scores, top_checked = [], 0
    for draw in range(2 if mode == 'resume' else 1):
        perm = scorer.renames(1, 'validation', original.label, draw)[0]
        glyphs = design(original.glyphs[-1], perm)
        saved = job.scan(pool, workers, f'test-{draw}', 'threshold', [f'test-{draw}'],
                         lambda: glyphs, top=draw == 1)
        scores.extend(saved['maxima'])
        if draw == 1:
            top = scorer.annotated_top(pool, saved['top'], glyphs)
            assert len(top) == 10 and top[0]['coverage'] == scores[-1]
            top_checked = len(top)
    if mode == 'timing':
        assert scores == [138] and pool.count == scorer.TOTAL
    job.finish(dict(status='TEST_COMPLETE', synthetic_maxima=scores, decks=pool.count,
                    independently_verified_top_settings=top_checked))


def main():
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', choices=('resume', 'fail', 'timing'))
    parser.add_argument('--test-decks', type=int)
    args = parser.parse_args()
    if args.test in ('resume', 'fail'):
        if not args.test_decks or not 10 <= args.test_decks < scorer.TOTAL:
            parser.error('Reduced tests require a deck prefix between 10 and the full pool')
    elif args.test_decks is not None:
        parser.error('--test-decks is only for reduced synthetic tests')
    run(args)


if __name__ == '__main__':
    main()
