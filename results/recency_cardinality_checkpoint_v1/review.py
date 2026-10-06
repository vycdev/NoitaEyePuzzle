"""Compare the independent completed small-pool censuses without reopening input."""
from datetime import datetime, timezone
from fractions import Fraction
import hashlib
import itertools
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
ROOT_RUN = 'results/recency_small_pool_root_v1/actual/'
PRODUCER = 'results/recency_small_pool_actual_v1/'


def sha(raw): return hashlib.sha256(raw).hexdigest()


def read(name): return json.loads((ROOT/name).read_bytes())


def pin(name): return {'path': name, 'sha256': sha((ROOT/name).read_bytes())}


def check_pin(record):
    path = (ROOT/record['path']).resolve()
    assert path.is_relative_to(ROOT) and 'scratch' not in path.relative_to(ROOT).parts
    assert sha(path.read_bytes()) == record['sha256'], record['path']


def save(name, obj):
    with (OUT/name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, indent=2); f.write('\n')


def main():
    save('REVIEW_STARTED.json', {'utc': datetime.now(timezone.utc).isoformat(),
        'source': pin('results/recency_cardinality_checkpoint_v1/review.py'),
        'scope': 'Saved result, source and control comparison; no Eye input access.'})
    root = read(ROOT_RUN+'result.json')
    producer = read(PRODUCER+'COMPLETION.json')
    start = read(ROOT_RUN+'STARTED.json')
    execution = read(ROOT_RUN+'EXECUTION_STARTED.json')
    completion = read(ROOT_RUN+'COMPLETION.json')
    for record in (root['source'], start['source'], start['control'], completion['result']):
        check_pin(record)
    assert execution['source'] == start['source'] == root['source']
    assert execution['before_input_access'] is True
    assert root['status'] == completion['status'] == 'COMPLETE'
    pstart = read(PRODUCER+'STARTED.json')
    for record in pstart['pinned_files']: check_pin(record)
    assert producer['status'] == 'PASS_COMPLETE_CENSUS'
    assert producer['source_sha256'] == pstart['pinned_files'][0]['sha256']
    assert read(PRODUCER+'EXECUTION_STARTED.json')['source_sha256'] == producer['source_sha256']
    assert root['input_sha256'] == producer['input_sha256'] == start['expected_sha256'] == pstart['input_sha256_from_brief']
    assert root['input_sha256'] == 'f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa'
    assert root['body_names'] == [x[0] for x in producer['body_rows']]
    assert root['body_lengths'] == [x[1] for x in producer['body_rows']]
    pairs = [('tested','candidate_count'), ('verdict_stream_sha256','candidate_verdict_sha256'),
             ('legal_pools','valid_subsets_by_size'), ('per_label_L','per_label_L'),
             ('L_histogram','L_histogram'), ('reciprocal_sum','exact_sum_reciprocals'),
             ('observed_pool_upper_bound','observed_pool_count_upper_bound')]
    for a,b in pairs: assert root[a] == producer[b], (a,b)
    digest = hashlib.sha256()
    lower = [4]*83
    total_count = 0
    for size in (1,2,3):
        accepted = {tuple(x) for x in root['legal_pools'][str(size)]}
        assert len(accepted) == len(root['legal_pools'][str(size)])
        for subset in accepted:
            assert len(subset) == size and tuple(sorted(set(subset))) == subset
            for a in subset: lower[a] = min(lower[a], size)
        for subset in itertools.combinations(range(83), size):
            digest.update(bytes([size, *subset, int(subset in accepted)]))
            total_count += 1
    assert digest.hexdigest() == root['verdict_stream_sha256']
    assert total_count == root['tested'] == 95367
    assert lower == root['per_label_L']
    reciprocal = sum((Fraction(1,x) for x in lower), Fraction())
    assert reciprocal == Fraction(319,12)
    assert reciprocal.numerator//reciprocal.denominator == root['observed_pool_upper_bound'] == 26
    proof = read('results/recency_cardinality_proof_v1/receipt.json')
    check_pin({'path':proof['source'], 'sha256':proof['source_sha256']})
    check_pin({'path':proof['result'], 'sha256':proof['result_sha256']})
    gate = read('results/observable_reset_gate_v1/COMPLETION.json')
    check_pin({'path':gate['run_path'], 'sha256':gate['run_sha256']})
    check_pin({'path':gate['result_path'], 'sha256':gate['result_sha256']})
    result = {'status': 'PASS_INDEPENDENT_COMPLETE_CENSUS_COMPARISON',
        'compared_fields': pairs, 'candidate_verdicts': total_count,
        'verdict_stream_sha256': digest.hexdigest(), 'legal_counts': root['legal_counts'],
        'L_histogram': root['L_histogram'], 'exact_reciprocal_sum': str(reciprocal),
        'observed_class_upper_bound': 26, 'attaining_partition_constructed': False,
        'plaintext_or_key_recovered': False, 'all_nine_solution': False,
        'scope': 'Fixed disjoint pools; avoid only the previous output of that pool; independent body resets; no within-body resets/skips/opcodes. Counts classes represented in the reused first eight bodies, with markers omitted.',
        'independence': 'Producer tests return-gap bitmasks; root filters each body literally for every candidate subset. All ordered verdicts and complete valid-set lists agree.',
        'provenance': ['Producer EXECUTION_STARTED and completion use replace-capable atomic writes, despite an inline claim of exclusivity. No overwrite is observed; root replay independently uses exclusive file creation for all its markers and results.',
            'Synthetic producer attempts 01 through 05 failed and remain preserved; only attempt06 source and controls are authoritative.',
            'Synthetic proof and observable-key controls have completion source hashes; they do not constitute pre-registered actual-data experiments.',
            'L=4 means no legal pool of size at most3 was found in the complete enumeration; it is a lower bound, not an assertion that a size4 pool exists.'],
        'root_result': pin(ROOT_RUN+'result.json'), 'producer_result': pin(PRODUCER+'COMPLETION.json')}
    save('REVIEW_RESULT.json', result)
    save('REVIEW_COMPLETION.json', {'status': 'PASS', 'result': pin('results/recency_cardinality_checkpoint_v1/REVIEW_RESULT.json')})
    print(json.dumps({'status': result['status'], 'candidates': total_count, 'bound': 26}))


if __name__ == '__main__': main()
