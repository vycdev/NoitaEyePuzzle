"""Post-run, read-only-input audit of the frozen synthetic receipts."""
import csv
import itertools
import math
import time

from ft1578_runtime import ROOT, awake, free_disk, read, utc, verify, write


def setting(row):
    return row['arm'], row['size'], row['menu'], tuple(row['pair'])


START = time.process_time()
OUT = ROOT / 'results/oraclewidth2_1766_20261125'
free_disk()
protocol, experiment = (read(OUT / file) for file in ('PROTOCOL.json', 'STAGE2.json'))
start_awake = read(OUT / 'START.json')['start_awake']
assert awake() - start_awake < 9000
manifest = read(OUT / 'STAGE2_SEAL.json')['generated']
for spec in [*manifest.values(), experiment['power_csv'], experiment['detection_counts']]:
    verify(spec)
calibration, holdout, packets, predictions = [
    read(ROOT / manifest[label]['path'])
    for label in ('calibration', 'holdout', 'holdout_packets', 'fitted_predictions')]

expected = set(itertools.product('ABC', (40, 160), ('six', 'extended'),
                                 map(tuple, protocol['pairs'])))
assert len(expected) == 60
assert {setting(row) for row in predictions} == {setting(row) for row in experiment['table']} == expected
with (OUT / 'POWER.csv').open() as stream:
    power_csv = list(csv.DictReader(stream))
with (OUT / 'DETECTION_COUNTS.csv').open() as stream:
    classes_csv = list(csv.DictReader(stream))
assert len(power_csv) == 60
assert len(classes_csv) == len(calibration) + len(holdout) == 1440
assert len({row['tag'] for row in calibration + holdout}) == 1440
assert len({row['key_seed'] for row in calibration + holdout}) == 1440
assert len({row['ciphertext_sha256'] for row in calibration + holdout}) == 1440
assert len({row['source_seed'] for row in calibration + holdout}) == 360
assert not ({row['source_seed'] for row in calibration} & {row['source_seed'] for row in holdout})
for saved, row in zip(classes_csv, calibration + holdout, strict=True):
    assert saved['packet'] == row['tag']
    assert {name: int(saved[name]) for name in row['c_classes']} == row['c_classes']
    assert sum(row['c_classes'].values()) == row['stats']['C']['windows']

pick = {row['tag']: row for row in holdout}
total_windows = 0
for case in packets:
    case_row = pick[case['tag']]
    expected_classes = dict(inside=0, partial=0, unlisted=0, contaminated=0)
    planted = [{(i, s + k, j, t + k) for k in range(count)} for i, s, j, t, count in case['oracle']]
    text = case['key']['plaintext']
    for i, s, j, t, count in case['maximal']:
        if count <= 18:
            continue
        total_windows += 1
        observed = {(i, s + k, j, t + k) for k in range(9, count - 9)}
        if any(text[a][b] != text[c][d] for a, b, c, d in observed):
            expected_classes['contaminated'] += 1
        elif any(observed <= cells for cells in planted):
            expected_classes['inside'] += 1
        elif any(observed & cells for cells in planted):
            expected_classes['partial'] += 1
        else:
            expected_classes['unlisted'] += 1
    assert expected_classes == case_row['c_classes']

recounted, passes = 0, []
for pred, grade, csv_row in zip(predictions, experiment['table'], power_csv, strict=True):
    arm, size, menu, pair = setting(pred)
    assert setting(pred) == setting(grade)
    assert (csv_row['arm'], int(csv_row['size']), csv_row['menu'],
            (csv_row['first_law'], csv_row['second_law'])) == setting(pred)
    good = True
    audit_split = {g: dict(correct=0, wrong=0, abstain=0) for g in ('any', 'neither')}
    for language in ('en', 'fi'):
        model = pred['languages'][language]['model']
        for role, law in zip(('first', 'second'), pair, strict=True):
            counts = dict(correct=0, wrong=0, abstain=0)
            for tag, saved in pred['languages'][language]['predictions'].items():
                row = pick[tag]
                if row['law'] != law:
                    continue
                assert row['language'] == language
                features = row['stats'][arm]
                terms = zip(protocol['menus'][menu], model['midpoint'], model['weight'], strict=True)
                score = math.fsum((features[name] - center) * weight for name, center, weight in terms)
                assert math.isclose(score, saved['margin'], abs_tol=1e-12, rel_tol=1e-12)
                call = pair[0] if score < -1e-12 else pair[1] if score > 1e-12 else None
                assert call == saved['call']
                category = 'correct' if call == law else 'wrong' if call else 'abstain'
                counts[category] += 1
                extras = row['c_classes']
                audit_split['any' if extras['unlisted'] or extras['contaminated'] else 'neither'][category] += 1
            assert counts == grade['cells'][language][law]
            assert counts == {c: int(csv_row[f'{language}_{role}_{c}']) for c in counts}
            assert sum(counts.values()) == 20
            good &= counts['correct'] >= 16 and counts['wrong'] <= 4
            recounted += 20
    assert good == grade['passed'] == bool(int(csv_row['pass']))
    if arm == 'C':
        assert audit_split == grade['detector_split']
    if good:
        passes.append({name: pred[name] for name in ('arm', 'size', 'menu', 'pair')})
assert recounted == 4800 and passes == experiment['passed']
write(OUT / 'AUDIT.json', dict(status='PASS', utc=utc(), awake_seconds=round(awake() - start_awake, 3),
      cpu_seconds=round(time.process_time() - START, 3), power_rows=60, calls_recounted=recounted,
      detector_packet_counts=1440, holdout_windows_independently_reclassified=total_windows,
      validated_pass_count=len(passes), eye_source_reads=0, solver_runs=0))
