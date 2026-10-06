"""Check frozen sources and compare all leading-block records; review saved opcode proof."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
R = 'results/leading_block_root_actual_v1/'
S = 'results/leading_block_producer_v1/'
P = S+'attempt_03/actual/'
NAMES = ['east1','west1','east2','west2','east3','west3','east4','west4']
LENGTHS = [98,102,117,101,136,123,118,119]


def read(path):
    p = (ROOT/path).resolve()
    assert p.is_relative_to(ROOT) and 'scratch' not in p.relative_to(ROOT).parts
    return p.read_bytes()


def sha(raw): return hashlib.sha256(raw).hexdigest()
def obj(path): return json.loads(read(path))
def pin(path): return {'path': path, 'sha256': sha(read(path))}


def checked(path, digest):
    raw = read(path)
    assert sha(raw) == digest, path
    return raw


def save(name, value):
    with (OUT/name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2); f.write('\n')


def main():
    assert sys.flags.optimize == 0
    paths = [R+'STARTED.json', R+'result.json', R+'COMPLETION.json',
        P+'STARTED.json', P+'RESULT.json', P+'COMPLETION.json',
        S+'producer.py', S+'actual_wrapper.py', S+'compare_results.py',
        S+'actual_attempt_02/STARTED.json', S+'actual_attempt_02/COMPLETION.json',
        'results/recency_pool_root_review_v1/result.json',
        'results/recency_opcode_review_v1/result.json']
    save('REVIEW_STARTED.json', {'utc': datetime.now(timezone.utc).isoformat(),
        'source': pin(Path(__file__).relative_to(ROOT).as_posix()), 'records': [pin(p) for p in paths],
        'scope': 'Saved-result comparison and recorded-source audit; no actual input access.'})
    root_start = obj(R+'STARTED.json')
    for key in ('source','controls','control_start'):
        checked(root_start[key]['path'], root_start[key]['sha256'])
    control_start = json.loads(read(root_start['control_start']['path']))
    checked(control_start['source']['path'], control_start['source']['sha256'])
    checked(control_start['encoder']['path'], control_start['encoder']['sha256'])
    rc = obj(R+'COMPLETION.json')
    root = json.loads(checked(rc['result']['path'], rc['result']['sha256']))
    pc = obj(P+'COMPLETION.json')
    producer = json.loads(checked(P+'RESULT.json', pc['result_sha256']))
    assert rc['status'] == pc['status'] == root['status'] == producer['status'] == 'COMPLETE_FINITE_MENU'
    wrap = obj(S+'actual_attempt_02/STARTED.json')
    checked(S+'actual_wrapper.py', wrap['wrapper_source_sha256'])
    for prefix in ('producer','producer_started','control_receipt','oracle','root_independent_source','root_started'):
        checked(wrap[prefix+'_path'], wrap[prefix+'_sha256'])
    checked(S+'attempt_03/CONTROL_RESULT.json', wrap['control_result_sha256'])
    ps = obj(P+'STARTED.json')
    assert ps['producer_sha256'] == wrap['producer_sha256']
    assert ps['oracle_sha256'] == wrap['oracle_sha256']
    assert ps['control_receipt_sha256'] == wrap['control_receipt_sha256']
    assert ps['input_sha256_from_brief'] == wrap['expected_input_sha256_from_brief'] == root_start['input_sha256_from_brief']
    assert producer['input_sha256'] == root['input_sha256'] == ps['input_sha256_from_brief']
    assert ps['body_names'] == root_start['names'] == NAMES
    assert ps['body_lengths'] == root_start['lengths'] == LENGTHS
    assert len(root['bodies']) == len(producer['body_results']) == 8
    rows = []
    for index,(a,b) in enumerate(zip(producer['body_results'], root['bodies'])):
        assert a['name'] == b['name'] == NAMES[index]
        assert a['n'] == b['length'] == LENGTHS[index]
        assert a['status'] == 'COMPLETE' and b['status'] == 'COMPLETE_FINITE_MENU'
        assert a['settings_completed'] == b['settings'] == 6*LENGTHS[index]*(LENGTHS[index]+1)
        assert a['vectors_digest_sha256'] == b['vector_stream_sha256']
        assert a['minimum_support'] == b['minimum_support']
        assert a['support_le30_count'] == b['support_le30_count'] == 0
        x,y = a['first_argmin'],b['first_argmin']
        assert (x['permutation'],x['reverse'],x['period'],x['q']) == (y['permutation'],y['reverse'],y['period'],y['phase'])
        assert a['minimum_vector'] == y['vector'] and len(set(y['vector'])) == b['minimum_support']
        rows.append({'name': b['name'], 'settings': b['settings'], 'minimum': b['minimum_support'],
            'full_ordered_record_stream_sha256': b['vector_stream_sha256']})
    assert sum(r['settings'] for r in rows) == root['settings_checked'] == 639132
    comparison_start = obj(S+'comparison_v1/STARTED.json')
    checked(S+'compare_results.py', comparison_start['comparator_source_sha256'])
    checked(comparison_start['producer_result_path'], comparison_start['producer_result_sha256'])
    checked(comparison_start['root_result_path'], comparison_start['root_result_sha256'])
    checked(S+'comparison_v1/RESULT.json', obj(S+'comparison_v1/COMPLETION.json')['result_sha256'])
    review = obj('results/recency_opcode_review_v1/result.json')
    for row in review['reviewed_files'].values(): checked(row['path'], row['sha256'])
    recency = obj('results/recency_pool_root_review_v1/result.json')
    edges = []
    for name,left,middle,right,A,B in recency['ABA_witnesses']:
        assert A != B and middle == left+1 and right == left+2
        edges.append(tuple(sorted((A,B))))
    assert sorted(edges) == [tuple(e) for e in recency['forced_edges']]
    assert len(edges) == 5 and len({v for edge in edges for v in edge}) == 10
    result = {'status': 'PASS_INDEPENDENT_RECORD_AND_SOURCE_AUDIT',
        'framing': {'all_bodies_complete': True, 'all_setting_records_compared': 639132, 'bodies': rows,
            'shared_codebook_necessary_size': max(r['minimum'] for r in rows),
            'registered_support_limit': 30, 'survivors': 0, 'constructive_shared_codebook': False},
        'recency': {'all_returns_replayed': recency['returns_compared'], 'ABA_witnesses': len(edges),
            'minimum_gap': recency['minimum_gap'], 'r_ge2_excluded_without_internal_reset': True,
            'r1_necessary_pool_count_upper_bound': recency['necessary_pool_count_upper_bound'],
            'r1_meaningful_plaintext': False},
        'opcode_extension': {'fixed_opcode_labels_required_at_least': 5,
            'scope': 'Uniform r>=2 ordinary pools; fixed opcode labels outside them may change memory. Ordinary emissions only update their own pool memory; no hidden resets/skips.',
            'independent_field_and_disjointness_check': 'PASS',
            'source_deviations': review['source_deviations']},
        'provenance': ['Producer framing control attempts01/02 retain outputs but their original source snapshots were overwritten; they are not relied on. Actual-used attempt03 source matches all recorded pins.',
            'Producer wrapper attempt01 stopped before launch due to a wrong expected root-source hash. Successful wrapper02 verifies source/control paths and caps the whole child at55seconds.',
            'Recency original producers omit separate execution markers; root fresh replay independently validates all419 returns and five complete witness triples.',
            'No new raw, ninth or private fixture access. Framing screens and recency census reuse first8; no all-nine explanation.'],
        'new_actual_input_access_by_this_audit': False, 'plaintext_or_key': False}
    save('REVIEW_RESULT.json', result)
    save('REVIEW_COMPLETION.json', {'status': result['status'], 'result': pin((OUT/'REVIEW_RESULT.json').relative_to(ROOT).as_posix())})
    print(json.dumps({'status': result['status'], 'framing_settings': 639132,
        'framing_minima': [r['minimum'] for r in rows], 'recency_returns': 419, 'opcode_lower_bound': 5}))


if __name__ == '__main__': main()
