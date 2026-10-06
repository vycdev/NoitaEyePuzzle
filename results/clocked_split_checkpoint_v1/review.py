"""Review saved outputs and fixture physics; never open Eye corpus input."""
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
SPLIT = 'results/recency_split_solver_v1/attempt_05/'
NATURAL = 'results/recency_natural_plant_v1/recency_natural_plant_v1_'
ROTOR = 'results/clocked_rotor_union_root_v1/'
PEER = 'results/clocked_rotor_peer_v1/'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    return json.loads((ROOT / path).read_bytes())


def save(name, obj):
    with (OUT/name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, indent=2)
        f.write('\n')


def main():
    assert sys.flags.optimize == 0
    paths = [ROTOR+'actual/result.json', ROTOR+'actual/STARTED.json',
             ROTOR+'controls/result.json', ROTOR+'actual/COMPLETION.json',
             'scripts/clocked_rotor_union.py', PEER+'actual/result.json',
             PEER+'actual/STARTED.json', PEER+'actual/COMPLETION.json',
             PEER+'run_actual.py', PEER+'peer_controls.py',
             SPLIT+'recency_split_solver_v1.py', SPLIT+'controls.json', SPLIT+'result.json',
             'results/recency_split_independent_review_v1/attempt_05_INDEPENDENT_REVIEW.json',
             NATURAL+'PUBLIC_CIPHERTEXT_ONLY.json', NATURAL+'TRUTH_SEPARATE_DO_NOT_SUPPLY.json',
             NATURAL+'SOLVER_INPUT.json', NATURAL+'INDEPENDENT_AUDIT.json',
             NATURAL+'SCOPE_ADDENDUM.json']
    pins = {p: sha((ROOT/p).read_bytes()) for p in paths}
    save('REVIEW_STARTED.json', {'utc': datetime.now(timezone.utc).isoformat(),
         'source_sha256': sha(Path(__file__).read_bytes()), 'pins': pins,
         'scope': 'Saved result/source audit and public constructed fixture replay only. No Eye corpus or reference source access.'})
    root, peer = read(ROTOR+'actual/result.json'), read(PEER+'actual/result.json')
    root_start, peer_start = read(ROTOR+'actual/STARTED.json'), read(PEER+'actual/STARTED.json')
    assert root['status'] == peer['status'] == 'COMPLETE'
    assert root['input_sha256'] == peer['input_sha256'] == root_start['expected_sha256']
    assert root_start['source_sha256'] == pins['scripts/clocked_rotor_union.py']
    assert peer_start['source_sha256'] == pins[PEER+'run_actual.py']
    assert peer_start['controls_source_sha256'] == pins[PEER+'peer_controls.py']
    assert read(ROTOR+'controls/result.json')['status'] == 'PASS'
    assert root_start['controls_sha256'] == pins[ROTOR+'controls/result.json']
    assert read(ROTOR+'actual/COMPLETION.json')['result_sha256'] == pins[ROTOR+'actual/result.json']
    assert read(PEER+'actual/COMPLETION.json')['result_sha256'] == pins[PEER+'actual/result.json']
    assert root['label_residual_cardinalities'] == peer['label_residual_cardinalities']
    assert root['selected_labels'] == peer['selected_top_four_labels'] == [13,64,26,60]
    assert root['strongest_complete_lower_bound'] == peer['strongest_complete_lower_bound'] == 37
    for r, p, expected_count, expected_value in zip(root['bounds'], peer['bounds'], [6642,531360], [32,37]):
        for field in ('width','status','lower_bound','witness_coordinates','settings'):
            assert r[field] == p[field]
        assert r['settings'] == expected_count and r['lower_bound'] == expected_value
        width = r['width']
        assert root['selected_residual_sets'][:width] == p['residual_sets']
        support = { (residue+coordinate) % 83
                    for values,coordinate in zip(p['residual_sets'],p['witness_coordinates'])
                    for residue in values }
        assert len(support) == expected_value
    split = read(SPLIT+'result.json')
    split_source = pins[SPLIT+'recency_split_solver_v1.py']
    assert split_source == '7cf6070936c1dfec581b279499fb1999cd79acf2247f57472f1348cbb2c0a8ba'
    assert read(SPLIT+'controls.json')['source_sha256'] == split_source == split['source_sha256']
    independent = read('results/recency_split_independent_review_v1/attempt_05_INDEPENDENT_REVIEW.json')
    assert independent['status'] == 'PASS'
    assert independent['source']['result_sha256'] == pins[SPLIT+'result.json']
    spec = importlib.util.spec_from_file_location('split_reviewed', ROOT/SPLIT/'recency_split_solver_v1.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    cap_checks=[]
    for cap in range(4):
        r = module.solve_split([[0,1,0],[2,3,2]], range(4), cap)
        assert r['nodes'] <= cap
        assert r['status'] == ('UNKNOWN' if cap < 2 else 'SAT')
        cap_checks.append({'cap':cap,'status':r['status'],'nodes':r['nodes']})
    assert split['controls']['cases'] == 3536
    public, truth = read(NATURAL+'PUBLIC_CIPHERTEXT_ONLY.json'), read(NATURAL+'TRUTH_SEPARATE_DO_NOT_SUPPLY.json')
    sanitized = read(NATURAL+'SOLVER_INPUT.json')
    assert set(sanitized) == {'schema','cases'}
    fixture_checks=[]
    for pub, target, safe in zip(public['cases'],truth['cases'],sanitized['cases']):
        assert set(safe) == {'case_id','alphabet','ciphertext_bodies'}
        assert safe['ciphertext_bodies'] == pub['ciphertext']['bodies']
        assert safe['alphabet'] == pub['alphabet']
        bodies = safe['ciphertext_bodies']
        key = target['key_label_to_plain_character']
        assert len(key) == 83
        decoded = [''.join(key[label] for label in body) for body in bodies]
        assert decoded == target['plain_bodies']
        assert ''.join(decoded) == target['plain_target']
        assert sha(target['plain_target'].encode('utf-8')) == pub['target']['sha256_utf8']
        assert len(target['plain_target']) == 914
        assert {x for body in bodies for x in body} == set(range(83))
        for body in bodies:
            memory = {}
            for label in body:
                char = key[label]
                assert memory.get(char) != label
                memory[char] = label
        fixture_checks.append({'case_id':safe['case_id'],'events':914,'all83labels':True,
                               'literal_replay':'PASS','per_body_class_memory':'PASS'})
    for path, digest in pins.items():
        assert sha((ROOT/path).read_bytes()) == digest
    result = {'status':'PASS', 'rotor':{'selected_labels':root['selected_labels'],
              'bounds':root['bounds'],'complete_class_lower_bound':37,
              'independence':'Separate input extraction; bitset rotations versus literal modular sets; all cardinalities, selected sets, minima, witnesses and counts agree.',
              'scope':root['scope'],'attainability_or_full_key':False},
              'split':{'cases':3536,'physical_peer_oracle_cases':12800,'cap_checks':cap_checks,
                       'discovered_batch_split':True,'text_or_key_recovery':False},
              'natural_fixtures':fixture_checks,
              'provenance':['First eight Eye bodies are heavily reused, not blind; no ninth accessed in these tests.',
                 'Split attempt03 had false CNF prose and inaccurate global caps. Attempt04 source was changed after its pin; only corrected attempt05 supports solver claims.',
                 'Original natural fixture exposes source offsets, per-character counts and pool sizes; it is not blinded. Sanitized input removes these fields, but no solver has run.',
                 'Natural source hashes and fixed target recipe precede source access, but executed builder was not STARTED-pinned; parser repairs are disclosed.',
                 'Original rotor control repeats its comparison expression and misstates settings count. Independent full-coordinate controls and the two fresh actual implementations support the new bound.'],
              'plaintext_or_key':False,'all_nine_decoder':False}
    save('REVIEW_RESULT.json', result)
    save('REVIEW_COMPLETION.json',{'utc':datetime.now(timezone.utc).isoformat(),
          'status':'PASS','result_sha256':sha((OUT/'REVIEW_RESULT.json').read_bytes())})
    print(json.dumps(result))


if __name__ == '__main__':
    main()
