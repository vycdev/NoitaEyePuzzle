"""Reconstruct omitted synthetic candidate keys using the unchanged frozen fit."""
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import time

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
PRODUCER = ROOT / 'results/unknown_step_wheel_recovery_v1'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def write_new(name, value):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(value, handle, indent=2)
        handle.write('\n')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(name):
    return json.loads((PRODUCER / name).read_text(encoding='utf-8-sig'))


def counts(key, streams):
    return Counter((key[v] - key[u]) % 83 for body in streams for u, v in zip(body, body[1:]))


def coverage(key, steps, streams):
    hist = counts(key, streams)
    return {'covered': sum(n for d, n in hist.items() if d in steps), 'total': sum(hist.values())}


def affine(candidate, truth):
    scale = (candidate[1] - candidate[0]) * pow((truth[1] - truth[0]) % 83, -1, 83) % 83
    offset = (candidate[0] - scale * truth[0]) % 83
    return bool(scale) and all((scale * x + offset) % 83 == y for x, y in zip(truth, candidate))


def main():
    started = time.monotonic()
    source_raw = (PRODUCER / 'recover.py').read_bytes()
    write_new('STARTED.json', {
        'started_utc': datetime.now(timezone.utc).isoformat(),
        'audit_source_sha256': sha(Path(__file__).read_bytes()),
        'producer_source_sha256': sha(source_raw),
        'menu': 'Replay fit(streams,27) on the two unchanged saved synthetic inputs; same frozen optimizer seed and settings. Save full candidates and independently recompute counts and affine equivalence.',
        'actual_input_access': False, 'timeout_seconds': 60,
        'repair': 'Producer omitted fitted keys; previous peer verifiers failed in setup/schema handling before any fit call. No tuning or source changes.',
    })
    namespace = {'__file__': str(PRODUCER / 'recover.py'), '__name__': 'frozen_fit_for_replay'}
    exec(compile(source_raw.decode('utf-8-sig'), str(PRODUCER / 'recover.py'), 'exec'), namespace)
    require((namespace['M'], namespace['RESTARTS'], namespace['SWAPS_PER_RESTART'],
             namespace['OPTIMIZER_SEED'], namespace['T_START'], namespace['T_END']) ==
            (83, 2, 30000, 314159265, 4.0, 0.2), 'Changed optimizer settings')
    inputs = read_json('optimizer_inputs.json')
    truth = read_json('truth_and_withheld.json')
    reported = read_json('result.json')['cases']
    require(len(inputs) == len(truth) == len(reported) == 2, 'Unexpected case count')
    cases = []
    for supplied, planted, old in zip(inputs, truth, reported):
        require(supplied['seed_label'] == planted['seed'] == old['seed'], 'Case identity mismatch')
        streams = supplied['training_streams']
        require(len(streams) == 8 and sum(map(len, streams)) == 914 and supplied['k'] == 27, 'Wrong fitting shape')
        fitted = namespace['fit'](streams, supplied['k'])
        candidate = fitted['key']
        require(sorted(candidate) == sorted(planted['planted_x']) == list(range(83)), 'Invalid key permutation')
        q = set(planted['planted_Q'])
        require(len(q) == 27 and 0 not in q, 'Invalid planted step set')
        require(not any(q == {(a + j) % 83 for j in range(27)} for a in range(83)), 'Plant is an interval')
        train_hist = counts(candidate, streams)
        learned_q = sorted(sorted(range(1, 83), key=lambda d: (-train_hist[d], d))[:27])
        train = coverage(candidate, set(learned_q), streams)
        holdout = coverage(candidate, set(learned_q), [planted['withheld_stream']])
        equivalent = affine(candidate, planted['planted_x'])
        planted_train = coverage(planted['planted_x'], q, streams)
        planted_hold = coverage(planted['planted_x'], q, [planted['withheld_stream']])
        require(planted_train == {'covered': 906, 'total': 906} and planted_hold == {'covered': 113, 'total': 113}, 'Invalid planted positive')
        require(906 - train['covered'] == fitted['training_uncovered'] == old['optimizer_training_uncovered'], 'Training score mismatch')
        require(fitted['best_random_start_uncovered'] == old['optimizer_best_initial_uncovered'], 'Initial score mismatch')
        require(equivalent == old['affine_equivalent_key_recovered']['equivalent'], 'Key equivalence mismatch')
        require(all(holdout[k] == old['learned_key_holdout_step_coverage'][k] for k in ('covered', 'total')), 'Heldout score mismatch')
        require(holdout['covered'] / holdout['total'] == old['learned_key_holdout_step_coverage']['fraction'], 'Heldout fraction mismatch')
        require(fitted['proposed_swaps'] == 60000, 'Changed search budget')
        cases.append({'seed': planted['seed'], 'candidate_key': candidate, 'learned_steps': learned_q,
                      'fitted': {k: v for k, v in fitted.items() if k != 'key'},
                      'independent_train_coverage': train, 'independent_heldout_coverage': holdout,
                      'affine_equivalent': equivalent, 'planted_train': planted_train,
                      'planted_holdout': planted_hold, 'original_metrics_match': True})
    elapsed = time.monotonic() - started
    require(elapsed < 60, 'Calibration replay exceeded declared time limit')
    result = {'status': 'PASS', 'recovery_status': 'UNKNOWN_NOT_READY_FOR_ACTUAL',
              'producer_source_sha256': sha(source_raw), 'cases': cases,
              'input_hashes': {name: sha((PRODUCER / name).read_bytes()) for name in
                               ('optimizer_inputs.json', 'truth_and_withheld.json', 'result.json', 'menu.json')},
              'elapsed_seconds': elapsed, 'actual_input_access': False,
              'scope': 'Exact frozen optimizer replay reconstructs omitted candidates. Coverage and affine equivalence independently recomputed; no new optimizer settings and no actual-data inference.'}
    write_new('result.json', result)
    write_new('COMPLETION.json', {'status': 'PASS', 'result_sha256': sha((OUT / 'result.json').read_bytes()),
                                  'actual_input_access': False, 'recovery_status': result['recovery_status']})
    print(json.dumps({'status': 'PASS', 'recovery_status': result['recovery_status'],
                      'heldout': [c['independent_heldout_coverage'] for c in cases], 'elapsed_seconds': elapsed}))


if __name__ == '__main__':
    main()
