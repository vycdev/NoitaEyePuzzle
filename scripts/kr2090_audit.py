"""Recount the compact step 2090 receipts without touching Eye glyphs."""
from array import array
import csv
from hashlib import sha256
from random import Random

from kr2090_pool import OUT, WORK, history
from kr2090_power import CASES, DRAWS, LEVELS, quantile, extrapolate
from kr2090_scan import TOTAL, renames, seed


def audit():
    pool = history.read(OUT/'POOL.json')
    for spec in pool['recipe_inputs']:
        history.verify(spec)
    stream_checks = 0
    for name in ('pool.csv', 'precheck.log', 'power.log'):
        lines = (WORK/name).read_text().splitlines()
        header = next(i for i, line in enumerate(lines) if line.startswith('group,declarations,'))
        rows = list(csv.DictReader(lines[header:header+8]))
        for got, pinned in zip(rows, pool['shards'], strict=True):
            for key, value in got.items():
                assert value == str(pinned[key])
            stream_checks += 1
    stage = history.read(OUT/'STAGE1.json')
    rows = history.read(OUT/'SHEETS.json')['pairs']
    assert len(rows) == 60 and stage['simulated_pair_count'] == len(rows)
    rates = {str(cap): {} for cap in LEVELS}
    maxima_count = [0]*3
    nested_comparisons = 0
    for i, (row, (size, lang, number)) in enumerate(zip(rows, CASES, strict=True)):
        m = row['manifest']
        assert (m['ordinal'], m['size'], m['language'], m['number']) == (i, size, lang, number)
        assert m['doubles'] == 0 and m['verified_cells_per_arm'] == 1027
        assert 0 <= m['deck_indices'][0] < TOTAL and all(1 <= d <= 82 for d in m['advances'])
        label = f'{size}-{lang}-{number}'
        assert sha256(b''.join(renames(DRAWS, 'pilot', label))).hexdigest() == m['relabel_sha256']
        if number == 0:
            sample = Random(seed('sample', label)).sample(range(TOTAL), LEVELS[-1])
            assert sha256(array('I', sample).tobytes()).hexdigest() == m['sample_sha256']
            assert all(m['deck_indices'][s+1] in sample[:cap] for s, cap in enumerate(LEVELS))
        for j, (cap, vals) in enumerate(zip(LEVELS, row['null_maxima'], strict=True)):
            assert len(vals) <= DRAWS and all(0 < val <= 179 for val in vals)
            maxima_count[j] += len(vals)
            if j:
                prev = row['null_maxima'][j-1][:len(vals)]
                assert all(big >= small for big, small in zip(vals, prev, strict=True))
                nested_comparisons += len(vals)
            seen = row['observed'][j]
            if seen is None:
                continue
            assert seen[0] >= m['known_setting_coverages'][j+1]
            if len(vals) == DRAWS:
                bound = quantile(vals, .99)
                cell = rates[str(cap)].setdefault(f'{size}-{lang}', dict(complete=0, keyed=0, random=0))
                cell['complete'] += 1
                cell['keyed'] += seen[0] > bound
                cell['random'] += seen[1] > bound
    assert rates == stage['sampled_power']
    for result in stage['exact_validation']:
        i, draw = result['case'], result['draw']
        row = rows[i]
        draws = result['fit_draws']
        fit = extrapolate([vals[:count] for vals, count in zip(row['null_maxima'], draws, strict=True)])
        assert fit == stage['validation_predictions'][str(i)]['fit']
        bounds = [fit['0.01']['full'], fit['0.99']['full']]
        assert result['interval'] == bounds
        assert (bounds[0] <= result['maximum'] <= bounds[1]) == result['inside']
        perm, = renames(1, 'validation', result['label'], draw)
        assert sha256(perm).hexdigest() == result['relabel_sha256']
    assert stage['eye_input_reads'] == stage['eye_readers'] == stage['eye_language_scores'] == 0
    return dict(pool_shards_checked=stream_checks, nested_pairs_checked=nested_comparisons,
                sampled_maxima=maxima_count, sheets=len(rows), sample_seeds_replayed=6,
                relabel_seeds_replayed=len(rows)+len(stage['exact_validation']),
                validation_intervals_recounted=len(stage['exact_validation']))


if __name__ == '__main__':
    history.environment(WORK/'tmp')
    result = audit()
    history.write(OUT/'AUDIT.json', dict(result, status='PASS', utc=history.utc(),
                                        cpu_seconds=history.cpu()))
    print(result)
