"""Write the 2091 protocol using the measured synthetic full-pool timing."""
from importlib.metadata import version
import sys

from kj2091_intake import OUT, PRIOR, ROOT, WORK, history, recipes, scorer
from kj2091_job import BLOCK, CAP_CLOSE_SECONDS, CHECKPOINT_SECONDS, MAX_HOURS, relabel
from kr2090_power import CASES
from tz2034_model import LAYOUT, TIES


def elapsed():
    return history.awake()-history.read(OUT/'START.json')['awake']


def begin(stage, seconds):
    start = history.read(OUT/'START.json')
    path = OUT/f'STAGE{stage}_START.json'
    if not path.exists():
        now = history.awake()
        history.write(path, dict(utc=history.utc(), awake_seconds=now-start['awake'],
                                 deadline_awake=min(now+seconds, start['awake']+
                                                    start['hard_seconds'])))
    saved = history.read(path)
    history.tick(saved['deadline_awake'])
    return saved['deadline_awake']


def complete_stage_zero():
    timing = history.read(WORK/'TIMING.json')
    assert timing['elapsed_awake'] < 1800 and timing['batch_maxima'] == [138, 137]
    assert history.read(OUT/'POOL_REPLAY.json')['status'] == 'PASS'
    assert history.read(OUT/'ARCHIVE_REPLAY.json')['maximum'] == 132
    assert history.read(OUT/'SHEET_REPLAY.json')['status'] == 'PASS'
    measured = {}
    for line in (WORK/'intake.log').read_text().splitlines():
        pieces = line.split()
        if len(pieces) == 2 and pieces[0] in ('real', 'user', 'sys'):
            measured[pieces[0]] = float(pieces[1])
    assert {'real', 'user', 'sys'} == measured.keys()
    timing['intake_process_awake_seconds'] = measured['real']
    timing['setup_and_sheet_replay_seconds'] = measured['real']-timing['batch_awake_seconds']
    history.write(OUT/'STAGE0.json', dict(status='PASS', timing=timing, eye_input_reads=0,
                  utc=history.utc(), awake_seconds=elapsed(),
                  initial_attempt='Reader tuple and JSON array compared unequal before normalization. '
                                  'All values and digests matched after serialization. '
                                  'CPU seconds for that initial attempt were not captured.'))
    return timing


def freeze(timing):
    eye_nulls = 200
    power_nulls = 18
    per_draw = timing['batch_per_null_awake_seconds']
    setup = timing['setup_and_sheet_replay_seconds']

    def projection(count):
        power = setup+(power_nulls+6*count)*per_draw
        eye = (eye_nulls+1)*per_draw
        return dict(power_hours=power/3600, eye_hours=eye/3600,
                    total_hours=(power+eye)/3600)

    default_cost = projection(10)
    controls = 5 if default_cost['total_hours'] > 44 else 10
    cells = []
    threshold_batches, control_batches = [], []
    for index, (size, lang) in enumerate(history.CELLS):
        ordinals = [i for i, row in enumerate(CASES) if row[:2] == (size, lang)]
        assert ordinals == list(range(index*10, (index+1)*10))
        cells.append(dict(label=f'{size}-{lang}', size=size, language=lang,
                          plant_ordinals=ordinals, control_ordinals=ordinals[:controls]))
    for index in range(3):
        threshold_batches.append([
            dict(label=f'{cell["label"]}/{index}', language=cell['language'], ordinal=ordinal,
                 relabel_sha256=history.digest(relabel('power', ordinal)))
            for cell in cells for ordinal in [cell['plant_ordinals'][index]]])
    for index in range(controls):
        control_batches.append([cell['control_ordinals'][index] for cell in cells])
    all_eye = ['observed', *range(eye_nulls)]
    eye_batches = [all_eye[i:i+6] for i in range(0, len(all_eye), 6)]
    rehearsal = history.read(OUT/'SHEET_REPLAY.json')
    scripts = ['kr2090_score.cpp', 'kr2090_pool.cpp', 'kr2090_scan.py', 'kr2090_pool.py',
               'kr2090_power.py', 'kr2090_precheck.py', 'kf2088_run.py', 'kf2088_menu.py',
               'kd2086_menu.py', 'kd2086_run.py', 'nd1802_run.py', 'tz2034_model.py',
               'sc2082k_pilot.py', 'wl2011_cases.py']
    pool = history.read(PRIOR/'POOL.json')
    books = history.pilot_books()
    pins = ([history.pin(ROOT/'scripts'/name) for name in scripts] +
            [history.pin(path) for path in (
                PRIOR/'POOL.json', PRIOR/'SHEETS.json', PRIOR/'POWER_PROTOCOL.json',
                history.OUT/'MENU_BUILD.json', history.HELD_OUT,
                recipes.recipe.old_menu.FROZEN, LAYOUT, TIES,
                history.old.historical.FRAME)] +
            [row[1] for lang in ('en', 'fi') for row in books[lang]] +
            history.read(history.OUT/'MENU_BUILD.json')['source_pins'])
    pins = list({pin['path']: pin for pin in pins}.values())
    # Regenerated recipe byte hashes are checked in their own work directory.
    previous_eye = history.read(PRIOR/'REPLAY_2088.json')
    protocol = dict(
        utc=history.utc(), schema=1, name='keydeckjob_2091', max_hours=MAX_HOURS,
        cap_close_seconds=CAP_CLOSE_SECONDS,
        workers='LONGJOB_WORKERS (at most two; one if unset)',
        checkpoint_seconds=CHECKPOINT_SECONDS, native_block_decks=BLOCK,
        python=sys.version.split()[0], python_sat=version('python-sat'),
        verified_inputs=pins,
        pool=dict(decks=scorer.TOTAL, exclusions='Step 2086 sample and step 2088 capped menu',
                  regeneration=history.pin(PRIOR/'POOL.json'), tally=pool['totals'],
                  recipe_pins=pool['recipe_inputs'], shard_hashes=pool['shards']),
        statistic=dict(name='Step 1802 32-clock reset-frame coverage',
                       formula='Count the 179 unique opening-node residues rank[g] - advance * clock '
                               'modulo 83 in the 27 most populated bins. Maximize over all 82 '
                               'nonzero advances and all decks in the remaining recorded pool.',
                       tie_order=['coverage descending', 'pool index ascending', 'advance ascending'],
                       clocks_sha256=history.digest(scorer.CLOCKS)),
        seed_rule='For each draw call kr2090_scan.renames(1, "kj2091-v1", phase, ordinal). '
                  'It uses random.Random seeded by the first 128 SHA-256 bits of '
                  '"kr2090-v1/global-relabel/kj2091-v1/{phase}/{ordinal}".',
        power=dict(cells=cells, threshold_batches=threshold_batches, control_batches=control_batches,
                   threshold='Separately for English and Finnish, the largest of nine exact '
                             'relabelling maxima, three independent draws per move size. '
                             'New seeds use the random-reset arms of sheet numbers 0, 1, 2.',
                   historical_maxima_counted=0, strict_above=True,
                   plants='Grade the known literal deck over all 82 advances under original '
                          'labels and a fixed simultaneous renaming of the sheet and deck. '
                          'The exact equal maxima are a lower bound on the pool maximum.',
                   plant_label_rule='kr2090_scan.renames(1, "kj2091-v1", '
                                    '"plant-label-parity", ordinal)',
                   plant_minimum=8, plant_count=60, controls_per_cell=controls,
                   control_maximum=0 if controls == 5 else 1,
                   control_rule='Exact remaining-pool maxima on the original names of each '
                                'random-reset arm. Round-robin batches cover every cell once.',
                   historical_140_miss=rehearsal['historic_140_miss'],
                   pass_rule='All six cells meet both requirements. Otherwise stop and '
                             'write POWER_FAIL with every power cell before opening the Eyes.'),
        eye=dict(input_pin=previous_eye['eye_input'], nulls=eye_nulls, stop_k=2, batches=eye_batches,
                 relabel_sha256=history.digest(b''.join(relabel('eye', i) for i in range(eye_nulls))),
                 setup='Read only after this job writes a durable Phase P pass and enters Phase E. '
                       'The input pin is carried forward from the archived score receipt.',
                 prior_information='Public opening tree, body lengths, 83 glyph labels, zero doubles '
                                   'and the earlier 132/179 score on the excluded archived menu.',
                 prediction='A previously unscored recorded reset order gives unusually high '
                            '32-clock coverage under exact full-pool global-relabelling maxima.',
                 null_rule='Each seeded 83-card bijection applies to all nine bodies, preserving '
                           'their equality pattern, opening tree and zero doubles. Projection on '
                           'the 179 scoring positions commutes with the same global bijection.',
                 tail_rule='Process exact maxima in frozen order. Match or beat the Eye maximum '
                           'to increment k. Stop at k=2, reporting lower bound 3/201 for a '
                           'short prefix. With all 200 graded report exact p=(1+k)/201. '
                           'Only all 200 with k<=1 give HIT.',
                 batching='One observed scan shares deck construction with the first five nulls. '
                          'Later batches include up to six nulls. If k=2 inside a completed '
                          'batch, discard its later entries from the graded prefix and identify them.',
                 hit_next_gate='co2012-v1', reader_runs=0),
        budget=dict(projection_basis=history.pin(OUT/'STAGE0.json'),
                    awake_seconds_per_draw=per_draw, one_time_setup_seconds=setup,
                    schedule_10_controls=default_cost, selected_schedule=projection(controls),
                    fallback_above_hours=44, max_hours=MAX_HOURS,
                    note='Plan all 200 nulls. The estimate uses the measured batch of two '
                         'for every draw and single setup. Early stopping is not assumed.'),
        expected=dict(threshold=power_nulls, control=6*controls, eye=1, eye_nulls=eye_nulls))
    path = OUT/'PROTOCOL.json'
    if path.exists():
        raise FileExistsError(path)
    history.write(path, protocol)
    print(protocol['budget'], flush=True)


if __name__ == '__main__':
    timing = complete_stage_zero()
    limit = begin(1, 1800)
    freeze(timing)
    history.tick(limit)
