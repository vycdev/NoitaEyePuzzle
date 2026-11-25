"""Reproduce, freeze, and run the step 1766 copy-map width ceiling test."""

from collections import Counter, defaultdict
import csv
from hashlib import sha256
from itertools import product
import json
import os
import subprocess
import sys
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / 'results/oraclewidth2_1766_20261125'
WORK = ROOT / 'generated/oraclewidth2_1766'
ARCHIVE = ROOT / 'results/oraclewidth_1765_20261125'
HISTORY = ROOT / 'results/commtrim_1761_20261125'
SIZES = (40, 160)
HOLDOUT = 20
ARMS = ('A', 'B', 'C')
MODES = ('extend', 'cut', 'mix')
ERRORS = (1, 2, 4, 6)
CLOCK_START = None


def elapsed():
    start = CLOCK_START if CLOCK_START is not None else read(OUT / 'START.json')['start_awake']
    return awake() - start


def remaining():
    left = read(OUT / 'START.json')['hard_awake_seconds'] - elapsed()
    if left <= 0:
        raise TimeoutError('Step 1766 exhausted its 9,000 awake seconds')
    return left


def cpu():
    times = os.times()
    return round(times.user + times.system + times.children_user + times.children_system, 3)


def record(name, **fields):
    remaining()
    row = dict(utc=utc(), awake_seconds=round(elapsed(), 3), cpu_seconds=cpu(), **fields)
    write(OUT / f'{name}.json', row)
    print(name, row.get('status', ''), row['cpu_seconds'], 'CPU s', flush=True)
    return row


def begin(stage, **fields):
    assert not (OUT / f'{stage}_START.json').exists(), f'{stage} already started'
    record(stage + '_START', status='RUNNING', free_bytes=free_disk(), **fields)


def invoke(*args):
    free_disk()
    return subprocess.check_output(args, cwd=ROOT, timeout=remaining(), text=True)


def seed(label):
    return int.from_bytes(sha256(f'ORACLEWIDTH2_1766/{label}'.encode()).digest()[:8], 'big')


def packed(path, data):
    """Write and pin ignored synthetic bulk output before evaluation."""
    temporary = path.with_suffix('.tmp')
    with temporary.open('w') as stream:
        json.dump(data, stream, separators=(',', ':'), sort_keys=True, allow_nan=False)
        stream.write('\n')
    temporary.replace(path)
    return pin(path)


def stage0():
    begin('STAGE0')
    output = invoke(sys.executable, '-B', 'scripts/ow1765_run.py', 'verify').strip()
    # FAIL labels the old research gate. A successful exit verifies its exact replay.
    assert output == 'Stage 0 reproduced: FAIL, 200 calls, 80 packets, 31 unmatched detections.'
    from ct1761_measure import trim
    from ow1766_measure import class_counts, classify
    from sq1764_measure import TRIM

    old = read(ARCHIVE / 'STAGE0.json')
    diagnostic = read(ARCHIVE / 'STAGE0_DIAGNOSTIC.json')
    verify(old['details'])
    reference = read(ROOT / old['details']['path'])
    saved = read(ROOT / 'results/sqwidth_1764_20261125/STAGE2.json')['generated']['fresh_packets']
    verify(saved)
    packets = read(ROOT / saved['path'])
    oracle = read(HISTORY / 'PROTOCOL.json')['framing']['planted_windows']
    details, extras, contaminated = [], [], []
    split, classes = Counter(), Counter()
    for case, archived in zip(packets, reference, strict=True):
        remaining()
        assert case['tag'] == archived['tag']
        windows = trim(case['maximal'], *TRIM)
        found = list(classify(case['key']['plaintext'], oracle, windows))
        assert [(hit['window'], hit['geometric']) for hit in found] == [
            (hit['window'], hit['class']) for hit in archived['detections']]
        counts = class_counts(found)
        classes.update(counts)
        split.update(hit['geometric'] for hit in found)
        details.append(dict(tag=case['tag'], classes=counts))
        for hit in found:
            item = dict(tag=case['tag'], window=hit['window'], unequal_offsets=hit['unequal_offsets'])
            if hit['geometric'] == 'unmatched':
                extras.append(item)
            if hit['kind'] == 'contaminated':
                contaminated.append(item)
    assert dict(split) == old['alignment_counts'] == dict(subset=1003, overlap=93, unmatched=31)
    assert extras == diagnostic['counterexamples']
    unmatched_contaminated = [item for item in extras if item['unequal_offsets']]
    assert len(unmatched_contaminated) == 2 and all(item in contaminated for item in unmatched_contaminated)
    assert sum(classes.values()) == 1127
    record('STAGE0', status='PASS', verify_command='python -B scripts/ow1765_run.py verify',
           archived_replay_stdout=output, archived_verifier_exit=0,
           archived_calls=200, archived_maps=1440, archived_pair_fits=10, packets=80,
           class_counts=dict(classes), geometric_counts=dict(split), contaminated=contaminated,
           contaminated_with_partial_overlap=len(contaminated) - len(unmatched_contaminated),
           contaminated_without_overlap=unmatched_contaminated,
           unmatched_packets=len({item['tag'] for item in extras}), per_packet=details,
           overlap_is_descriptive=True, eye_source_reads=0, solver_runs=0)


def freeze():
    import numpy as np

    from ct1761_run import EYE_FRAMED_SHA, EYE_NAMES, EYE_SOURCE_SHA, PUBLIC_EYE
    from ow1766_measure import FLOORS, MENUS
    from sq1764_measure import LANGUAGES, LAWS, PAIRS, TRIM
    from sq1764_run import INPUTS
    from sq1764_run import RULE_COMMIT

    assert read(OUT / 'STAGE0.json')['status'] == 'PASS'
    assert not (OUT / 'PROTOCOL.json').exists()
    begin('STAGE1')
    files = (*INPUTS, 'scripts/ow1765_run.py', 'scripts/ow1765_measure.py',
             'scripts/sq1764_replay.py', 'scripts/cz1760_rule.py', 'scripts/cz1760_runtime.py',
             'scripts/zr1750_data.py', 'scripts/lb1394_common.py',
             'scripts/ow1766_run.py', 'scripts/ow1766_measure.py',
             'results/oraclewidth_1765_20261125/STAGE0.json',
             'results/oraclewidth_1765_20261125/STAGE0_DIAGNOSTIC.json',
             'results/sqwidth_1764_20261125/PROTOCOL.json',
             'results/sqwidth_1764_20261125/STAGE2.json')
    books = read(HISTORY / 'SOURCES.json')['books']
    for book in books.values():
        verify(book['raw'])
    record('PROTOCOL', status='FROZEN', trim=TRIM, trim_commit=RULE_COMMIT,
           languages=LANGUAGES, laws=LAWS, pairs=PAIRS, menus=MENUS, scale_floors=FLOORS,
           calibration_sizes=SIZES, holdouts_per_law_language=HOLDOUT, workers=1,
           runtime=dict(python=sys.version.split()[0], numpy=np.__version__,
                        clang=invoke('clang++', '--version').splitlines()[0]),
           hard_awake_seconds=9000, solver_runs=0, eye_key_fit=False,
           setup=pin(OUT / 'STAGE0.json'), deadline_start=pin(OUT / 'START.json'),
           arms=dict(A='All 18 verified full-length oracle copy windows.',
                     B='The identical oracle windows with 9 glyphs trimmed per end.',
                     C='All unchanged 1764 Core751 detector windows with the unchanged 9/9 trim.'),
           audit='For every C packet record the four descriptive classes. Contamination takes precedence. Then single-window containment, aligned partial overlap, and unlisted literal copy. No filtering or reweighting.',
           seed='Big-endian first 64 bits of SHA256(ORACLEWIDTH2_1766/<fold>/<language>/<zero-based index>/text) and the same prefix followed by <fold>/<language>/<index>/<law>/key. Boundary mix seed suffix is boundary/<holdout tag>/<window index>.',
           drawing='Same 1764 opening-tree middle-half prose projection, four 1761 pinned public editions, 18 literal copies, 83 cards and floor readers. Alternate editions by ordinal and share each source within the same ordinal across laws. Exact 1764 draw laws and legality checks. Draw 160 plus 20 fresh per law/language. The 40 calibration subset is ordinals 0 to 39 of the same 160, sharing holdouts across all arms, sizes, and menus.',
           scoring='1764 per-language pairwise equal-prior LDA with pooled within-law covariance, 0.5 off-diagonals and per-feature squared diagonal floors. Same signed call with absolute margin <=1e-12 abstaining. The six added features are shares of distinct arrows in closed cycles of lengths 2, 3, 4+ and open paths of lengths 1, 2–3, 4+. Zero when there are no arrows.',
           gate='For each arm, size, menu and pair at least 16 correct and at most 4 wrong out of 20 in each of the four law-language cells. No aggregation across cells to pass.',
           subgroup='Within C split holdout calls into packets with any unlisted or contaminated window and packets with neither. Record by size, menu and pair with pooled calls as a descriptive summary.',
           branch={'C160_pass': 'Stage 4 for all passing C/160 pair-menu settings. Run Stage 3 too if A/160 passes and time permits.',
                   'A160_pass_only': 'Stage 3 and no Eye access.',
                   'neither_passes': 'Close the tested width route after Stage 2. Stage 3 and Stage 4 stay gated.'},
           boundary=dict(errors=ERRORS, modes=MODES,
                         rule='Reuse each passing clean A classifier and the identical holdouts. Extend both ends by the error, cut both ends, or randomly choose a direction independently per endpoint per window, holding signs across magnitudes. Clamp to body limits and count clipped endpoints. Extensions use aligned flank positions outside the nominated window. If any window is not a partial bijection, abstain for that packet. Report largest passing magnitude for each mode and across all three, with non-monotone results retained.'),
           eye=dict(source=PUBLIC_EYE, sha256=EYE_SOURCE_SHA, names=EYE_NAMES, framed_sha256=EYE_FRAMED_SHA,
                    max_reads=1, coordinates='1761 STAGE3.json trimmed positions, reused by 1764.',
                    prior='The Eye lengths, opening tree and 18 copy positions are public. Step 1761 reports retained lengths and 9/12 failed/defined squares. The joint signed margins and ranks under this new fit are unmeasured.',
                    rank='Use 1764 tied midranks and plus-one tails with 160 calibration plants. A pair separates only if both languages name the same nearest law, its two-sided tail is >.10, and the opposing one-sided tail is <=.10 in that direction. Report all calls, margin ranks and raw feature percentiles even if this check fails.'),
           books=books, dependencies=[pin(ROOT / path) for path in files])


def pushed_protocol():
    path = OUT / 'PROTOCOL.json'
    rel = path.relative_to(ROOT)
    blob = invoke('git', 'rev-parse', f'origin/main:{rel}').strip()
    assert blob == invoke('git', 'hash-object', str(rel)).strip()
    frozen = read(path)
    for spec in [frozen['deadline_start'], frozen['setup'], *frozen['dependencies'],
                 *(book['raw'] for book in frozen['books'].values())]:
        verify(spec)
    commit = invoke('git', 'log', '-1', '--format=%H', 'origin/main', '--', str(rel)).strip()
    return frozen, commit


def mark_push():
    _, commit = pushed_protocol()
    record('STAGE1', status='PUSHED', protocol_commit=commit, new_draws=0)


def generate(frozen):
    import sq1764_run as previous
    from ow1765_measure import arm_windows, oracle_windows
    from ow1766_measure import class_counts, classify, stats
    from sq1764_measure import measure as baseline

    plants = previous.Plants()
    with patch.object(previous, 'WORK', WORK):
        detect = previous.detector()
    archive = read(ROOT / 'results/sqwidth_1764_20261125/STAGE2.json')['generated']
    for fold in ('calibration', 'holdout'):
        verify(archive[fold])
    old = [row for fold in ('calibration', 'holdout')
           for row in read(ROOT / archive[fold]['path'])]
    old_texts = {row['text_sha256'] for row in old}
    old_text_seeds = {row['source_seed'] for row in old}
    old_keys = {row['key_seed'] for row in old}
    text_hashes, text_seeds, key_seeds, cipher_hashes = set(), set(), set(), set()
    files, folds, packets = {}, {}, []
    for fold, count in [('calibration', max(SIZES)), ('holdout', HOLDOUT)]:
        rows = []
        for language in frozen['languages']:
            for index in range(count):
                remaining()
                label = f'{fold}/{language}/{index}'
                book = f'{language}{index % 2}'
                with patch.object(previous, 'seed', seed):
                    text, offsets = plants.source(label, book)
                text_seed = seed(label + '/text')
                text_hash = sha256(bytes(x for body in text for x in body)).hexdigest()
                assert text_hash not in text_hashes | old_texts
                assert text_seed not in text_seeds | old_text_seeds
                text_hashes.add(text_hash)
                text_seeds.add(text_seed)
                for law in frozen['laws']:
                    tag = f'{label}/{law}'
                    key_seed = seed(tag + '/key')
                    assert key_seed not in key_seeds | old_keys
                    key_seeds.add(key_seed)
                    packet, key, evidence = plants.plant(law, text, key_seed)
                    cipher = packet['ciphertext']
                    cipher_hash = sha256(bytes(x for body in cipher for x in body)).hexdigest()
                    assert cipher_hash not in cipher_hashes
                    cipher_hashes.add(cipher_hash)
                    with patch.object(previous, 'WORK', WORK):
                        maximal = detect(cipher)
                    oracle = oracle_windows(packet, key, plants.copies)
                    arms = arm_windows(oracle, maximal)
                    measurements = {arm: stats(cipher, windows) for arm, windows in arms.items()}
                    assert all(measurements['C'][name] == value
                               for name, value in baseline(cipher, maximal).items())
                    classes = class_counts(classify(text, oracle, arms['C']))
                    assert sum(classes.values()) == len(arms['C'])
                    row = dict(tag=tag, language=language, index=index, law=law,
                               book=plants.books[book]['id'], source_seed=text_seed,
                               key_seed=key_seed, offsets=offsets, text_sha256=text_hash,
                               ciphertext_sha256=cipher_hash, stats=measurements, c_classes=classes,
                               oracle_windows=len(oracle), checks=evidence)
                    rows.append(row)
                    if fold == 'holdout':
                        packets.append(dict(tag=tag, packet=packet, key=key, maximal=maximal, oracle=oracle))
                if (index + 1) % 20 == 0:
                    print(f'{fold} {language} through {index + 1}/{count}', flush=True)
        files[fold] = packed(WORK / f'{fold}.json', rows)
        folds[fold] = rows
    files['holdout_packets'] = packed(WORK / 'holdout_packets.json', packets)
    return folds, files, len(text_seeds), len(key_seeds)


def groups(rows):
    grouped = defaultdict(list)
    for row in rows:
        grouped[row['language'], row['law']].append(row)
    for block in grouped.values():
        assert [row['index'] for row in block] == list(range(len(block)))
    return grouped


def samples(rows, language, pair, arm, size, menu):
    import numpy as np
    from ow1766_measure import vector

    return [np.array([vector(row['stats'][arm], menu) for row in rows[language, law][:size]])
            for law in pair]


def predict(frozen, training, validation):
    import numpy as np
    from ow1766_measure import check_score, fit, vector
    from sq1764_measure import call, fit as legacy_fit, margins

    results = []
    for arm, size, menu, pair in product(ARMS, SIZES, frozen['menus'], frozen['pairs']):
        by_language = {}
        for language in frozen['languages']:
            inputs = samples(training, language, pair, arm, size, menu)
            model = fit(*inputs, menu)
            if size == 40 and menu == 'six':
                assert model == legacy_fit(*inputs)
            by_tag = {}
            for law in pair:
                cases = validation[language, law]
                values = np.array([vector(row['stats'][arm], menu) for row in cases])
                scores = margins(values, model).tolist()
                assert len(cases) == len(scores) == HOLDOUT
                for row, score in zip(cases, scores, strict=True):
                    check_score(row['stats'][arm], model, menu, score)
                    by_tag[row['tag']] = dict(call=call(score, pair), margin=score)
            by_language[language] = dict(model=model, predictions=by_tag)
        results.append(dict(arm=arm, size=size, menu=menu, pair=pair, languages=by_language))
    return results


def grade(results, validation):
    from ow1766_measure import counts, passed

    graded = []
    for spec in results:
        by_language, split = {}, defaultdict(list)
        for language, data in spec['languages'].items():
            by_law = {}
            for law in spec['pair']:
                cases = validation[language, law]
                answers = [data['predictions'][row['tag']]['call'] for row in cases]
                by_law[law] = counts(answers, law)
                if spec['arm'] == 'C':
                    for row, choice in zip(cases, answers, strict=True):
                        audit = row['c_classes']
                        group = 'any' if audit['unlisted'] or audit['contaminated'] else 'neither'
                        split[group].append('correct' if choice == law else 'wrong' if choice else None)
            by_language[language] = by_law
        item = {name: spec[name] for name in ('arm', 'size', 'menu', 'pair')}
        item.update(cells=by_language, passed=passed(by_language))
        if spec['arm'] == 'C':
            item['detector_split'] = {group: counts(split[group], 'correct') for group in ('any', 'neither')}
        graded.append(item)
    return graded


def tables(folds, graded):
    from ow1766_measure import CLASSES

    with (OUT / 'DETECTION_COUNTS.csv').open('w', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(('packet', *CLASSES))
        for rows in folds.values():
            for row in rows:
                writer.writerow((row['tag'], *(row['c_classes'][name] for name in CLASSES)))
    with (OUT / 'POWER.csv').open('w', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        columns = ['arm', 'size', 'menu', 'first_law', 'second_law', 'pass']
        fields = ['correct', 'wrong', 'abstain']
        cells = ('en_first', 'en_second', 'fi_first', 'fi_second')
        writer.writerow(columns + [f'{cell}_{field}' for cell in cells for field in fields])
        for item in graded:
            cells = [item['cells'][lang][law] for lang in ('en', 'fi') for law in item['pair']]
            writer.writerow([item['arm'], item['size'], item['menu'], *item['pair'],
                             int(item['passed']), *(cell[k] for cell in cells for k in fields)])


def stage2():
    frozen, commit = pushed_protocol()
    assert read(OUT / 'STAGE1.json')['protocol_commit'] == commit
    begin('STAGE2', protocol_commit=commit)
    folds, files, text_seeds, key_seeds = generate(frozen)
    training, validation = groups(folds['calibration']), groups(folds['holdout'])
    predictions = predict(frozen, training, validation)
    files['fitted_predictions'] = packed(WORK / 'fitted_predictions.json', predictions)
    record('STAGE2_SEAL', status='SEALED', generated=files)
    graded = grade(predictions, validation)
    tables(folds, graded)
    passing = [{k: row[k] for k in ('arm', 'size', 'menu', 'pair')} for row in graded if row['passed']]
    a160 = any(row['arm'] == 'A' and row['size'] == 160 for row in passing)
    c160 = any(row['arm'] == 'C' and row['size'] == 160 for row in passing)
    branch = 'C160_pass' if c160 else 'A160_pass_only' if a160 else 'neither_passes'
    subgroup = {}
    for size, menu in product(SIZES, frozen['menus']):
        sub = {}
        for group in ('any', 'neither'):
            total = Counter()
            for row in graded:
                if (row['arm'], row['size'], row['menu']) == ('C', size, menu):
                    total.update(row['detector_split'][group])
            sub[group] = dict(total)
        subgroup[f'{size}/{menu}'] = sub
    class_totals = {}
    for fold, rows in folds.items():
        total = Counter()
        for row in rows:
            total.update(row['c_classes'])
        class_totals[fold] = dict(total)
    record('STAGE2', status='COMPLETE', protocol_commit=commit, branch=branch,
           run_stage3=a160, run_stage4=c160, passed=passing,
           calibration=len(folds['calibration']), holdout=len(folds['holdout']),
           source_draws=text_seeds, key_draws=key_seeds, checked_oracle_windows=sum(
               row['oracle_windows'] for rows in folds.values() for row in rows),
           graded_holdout_calls=len(graded) * len(frozen['languages']) * 2 * HOLDOUT,
           c_class_totals=class_totals, c_holdout_subgroup=subgroup, table=graded,
           power_csv=pin(OUT / 'POWER.csv'), detection_counts=pin(OUT / 'DETECTION_COUNTS.csv'),
           eye_source_reads=0, solver_runs=0)


def gate(stage):
    frozen, commit = pushed_protocol()
    result = read(OUT / 'STAGE2.json')
    assert result['protocol_commit'] == commit and result['status'] == 'COMPLETE'
    if not result[f'run_stage{stage}']:
        record(f'STAGE{stage}', status='GATED', branch=result['branch'],
               protocol_commit=commit, eye_source_reads=0, solver_runs=0)
        return None
    begin(f'STAGE{stage}', protocol_commit=commit)
    seal = read(OUT / 'STAGE2_SEAL.json')['generated']
    files = {}
    for kind in (('holdout_packets', 'holdout', 'fitted_predictions') if stage == 3
                 else ('calibration', 'fitted_predictions')):
        verify(seal[kind])
        files[kind] = read(ROOT / seal[kind]['path'])
    return frozen, commit, result, files


def powered_settings(result, files, arm, size=None):
    def tag(item):
        return item['arm'], item['size'], item['menu'], tuple(item['pair'])

    powers = {tag(item) for item in result['passed']
              if item['arm'] == arm and (size is None or item['size'] == size)}
    return [row for row in files['fitted_predictions'] if tag(row) in powers]


def stage3():
    import numpy as np
    from ow1766_measure import passed, perturb, shape_conflicts, stats, tallies, vector
    from sq1764_measure import call, margins

    opened = gate(3)
    if opened is None:
        return
    frozen, commit, result, files = opened
    settings = powered_settings(result, files, 'A')
    holdout = groups(files['holdout'])
    evaluations = []
    for error, mode in product(ERRORS, MODES):
        values, clipped, conflicts, invalid = {}, 0, 0, 0
        for stored in files['holdout_packets']:
            remaining()
            tag = stored['tag']
            cipher = stored['packet']['ciphertext']
            windows, clipped_here = perturb(
                stored['oracle'], list(map(len, cipher)), error, mode,
                lambda window: seed(f'boundary/{tag}/{window}'))
            clipped += clipped_here
            bad = shape_conflicts(cipher, windows)
            conflicts += bad
            invalid += bool(bad)
            values[tag] = None if bad else stats(cipher, windows)
        rows = []
        for fit_row in settings:
            pair, menu = fit_row['pair'], fit_row['menu']
            cells = {}
            for language in frozen['languages']:
                model = fit_row['languages'][language]['model']
                calls = defaultdict(list)
                for law in pair:
                    for row in holdout[language, law]:
                        data = values[row['tag']]
                        choice = None if data is None else call(
                            margins(np.array(vector(data, menu)), model), pair)
                        calls[law].append(choice)
                cells[language] = calls
            tallied = tallies(cells)
            rows.append(dict(pair=pair, menu=menu, size=fit_row['size'],
                             cells=tallied, passed=passed(tallied)))
        evaluations.append(dict(error=error, mode=mode, invalid_packets=invalid,
                                invalid_windows=conflicts, clipped_endpoints=clipped, rows=rows))
    tolerance = []
    for index, setting in enumerate(settings):
        levels = {mode: [item['error'] for item in evaluations
                         if item['mode'] == mode and item['rows'][index]['passed']] for mode in MODES}
        common = set.intersection(*(set(level) for level in levels.values()))
        tolerance.append(dict(pair=setting['pair'], menu=setting['menu'], size=setting['size'],
                              max_by_mode={mode: max(level, default=0) for mode, level in levels.items()},
                              max_all_modes=max(common, default=0)))
    record('STAGE3', status='COMPLETE', protocol_commit=commit, tolerance=tolerance,
           evaluations=evaluations, eye_source_reads=0, solver_runs=0)


def stage4():
    from ow1766_measure import eye_rank, stats

    opened = gate(4)
    if opened is None:
        return
    frozen, commit, result, files = opened
    source = frozen['eye']
    raw = (ROOT / source['source']).read_bytes()
    assert sha256(raw).hexdigest() == source['sha256']
    messages = json.loads(raw)['messages']
    cipher = [messages[name]['values'][1:] for name in source['names']]
    framed = (json.dumps(dict(ciphertext=cipher), indent=2, sort_keys=True) + '\n').encode()
    assert sha256(framed).hexdigest() == source['framed_sha256']
    saved = read(HISTORY / 'STAGE3.json')
    measured = stats(cipher, saved['trimmed'])
    assert (measured['failed'], measured['defined']) == (saved['failed'], saved['defined'])
    rows, training = [], groups(files['calibration'])
    for setting in powered_settings(result, files, 'C', size=160):
        by_language = {}
        pair, menu = setting['pair'], setting['menu']
        for language in frozen['languages']:
            model = setting['languages'][language]['model']
            inputs = samples(training, language, pair, 'C', 160, menu)
            by_language[language] = eye_rank(measured, inputs, model, pair, menu)
        en, fi = (by_language[language]['qualifies'] for language in frozen['languages'])
        rows.append(dict(pair=pair, menu=menu, languages=by_language, separates_for=en if en == fi else None))
    record('STAGE4', status='COMPLETE', protocol_commit=commit, statistics=measured,
           rows=rows, eye_source_reads=1, eye_key_fit=False, solver_runs=0)


def retention():
    begin('RETENTION')
    files = read(OUT / 'STAGE2_SEAL.json')['generated']
    for spec in files.values():
        verify(spec)
    bulk = sum(spec['bytes'] for spec in files.values())
    owned = sum(path.stat().st_size for path in WORK.rglob('*') if path.is_file())
    assert owned < 2**30
    stages = ('STAGE0', 'PROTOCOL', 'STAGE1', 'STAGE2', 'STAGE3', 'STAGE4')
    figures = {stage: read(OUT / f'{stage}.json')['cpu_seconds'] for stage in stages}
    figures['initial_standalone_archived_replay'] = 7.29
    figures['retention'] = cpu()
    record('RETENTION', status='COMPLETE', generated=files, retained_bulk_bytes=bulk,
           total_owned_generated_bytes=owned, deleted_bytes=0, stage_cpu_seconds=figures,
           experiment_cpu_seconds=round(sum(figures.values()), 3),
           eye_source_reads=read(OUT / 'STAGE4.json')['eye_source_reads'],
           regeneration='python -B scripts/ow1766_run.py regenerate')


def regenerate():
    """Replay the frozen synthetic generation to a separate ignored directory."""
    global CLOCK_START
    CLOCK_START = awake()
    frozen, commit = pushed_protocol()
    assert read(OUT / 'STAGE2.json')['protocol_commit'] == commit
    replay = WORK / 'replay'
    replay.mkdir()
    with patch(f'{__name__}.WORK', replay):
        folds, actual, _, _ = generate(frozen)
        training, validation = groups(folds['calibration']), groups(folds['holdout'])
        predictions = predict(frozen, training, validation)
        actual['fitted_predictions'] = packed(WORK / 'fitted_predictions.json', predictions)
    manifest = read(OUT / 'STAGE2_SEAL.json')['generated']
    for name, spec in manifest.items():
        verify(spec, ROOT / actual[name]['path'])
    assert grade(predictions, validation) == read(OUT / 'STAGE2.json')['table']
    print('Regenerated the four synthetic files and all 60 power rows.', flush=True)


if __name__ == '__main__':
    free_disk()
    environment(WORK / 'cache')
    stages = ('stage0', 'freeze', 'mark_push', 'stage2', 'stage3', 'stage4', 'retention', 'regenerate')
    {name: globals()[name] for name in stages}[sys.argv[1]]()
