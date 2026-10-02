"""Offline preservation checks; no solver import or archived code execution."""
from pathlib import Path
import ast
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / 'results/adjacent_partial_crib_attempts.json'
ARCHIVE_SHA = '2981f16a3079493fb505236ca683bc791ae9b1069f2390a3d38972f0be4c6407'
sha = lambda data: hashlib.sha256(data).hexdigest()
blob = lambda value: (json.dumps(value, indent=2)+'\n').encode('utf-8')


def replay():
    raw = ARCHIVE.read_bytes()
    assert sha(raw) == ARCHIVE_SHA and b'\r' not in raw
    archive = json.loads(raw)
    assert archive['schema'] == 'adjacent_partial_crib_optional_archive_v1'
    assert not archive['real_eye_inference'] and not archive['partial_crib_recovery_gate_passed']
    assert not archive['solution_or_cipher_exclusion_claimed'] and not archive['formula_bytes_exported']
    members = archive['frozen_members']
    decoded = {}
    for path, item in members.items():
        data = item['utf8_lf_contents'].encode('utf-8')
        assert sha(data) == item['sha256'] and len(data) == item['byte_length'] and b'\r' not in data
        assert path.startswith('scratch/') and '..' not in Path(path).parts
        if path.endswith('.py'):
            ast.parse(data.decode('utf-8'))
        else:
            decoded[path] = json.loads(data)
    public = decoded['scratch/adjacent_matched_crib/public_input.json']
    assert sha(blob(public)) == archive['same_public_input_sha256'] == 'd8cb3305da09efd08e9d057384e7177127c008446f06615c12e68eaa461de60b'
    assert set(public) == {'size', 'allowed_ranks', 'ciphertext', 'specs', 'crib', 'limits'}
    assert public['size'] == 83 and public['allowed_ranks'] == [0] + list(range(33, 59))
    assert len(public['ciphertext']) == 8 and sum(map(len, public['ciphertext'].values())) == 914
    assert sum(spec['length'] for spec in public['specs']) == 122 and len(public['crib']['ranks']) == 8
    folders = archive['attempt_folders']
    assert len(folders) == 5
    for i, folder in enumerate(folders):
        recipe_path, attempt_path = folder+'/recipe.json', folder+'/attempt.json'
        recipe, attempt = decoded[recipe_path], decoded[attempt_path]
        assert attempt['recipe'] == recipe and attempt['public_input'] == public
        digest_key = 'frozen_recipe_sha256' if i < 2 else 'recipe_sha256'
        assert attempt[digest_key] == members[recipe_path]['sha256']
        inference = attempt['inference']
        assert inference['status'] in ('unknown', 'unknown (TIMEOUT)') and inference['solutions'] == []
        assert attempt['public_validation'] == []
        private_key = 'private_fixture_read_for_evaluation' if i < 2 else 'private_fixture_read'
        evaluation_key = 'private_evaluation_after_public' if i < 2 else 'private_evaluation'
        eye_key = 'eye_inference' if i < 2 else 'real_eye_inference'
        assert not attempt[private_key] and not attempt[eye_key] and attempt[evaluation_key] == []
        if i < 3:
            assert inference['stop_reason'] == 'node_limit'
            nodes_key = 'nodes' if i < 2 else 'search_nodes'
            terminals_key = 'terminal_permutations' if i < 2 else 'terminal_permutations_checked'
            assert inference['statistics'][nodes_key] == 100000
            assert inference['statistics'][terminals_key] == 0
        else:
            assert 'timeout' in inference['reason_unknown'].lower()
            assert not inference['key_or_remaining_plaintext_supplied']
        if i == 3:
            assert inference['timeout_ms_per_check'] == 120000 and inference['solver_version'] == '5.1.0'
            assert recipe['tiny_controls']['complete_relative_keys_examined'] == 1216
            assert recipe['tiny_controls']['exact_surviving_cycles'] == 17
        if i == 4:
            assert inference['solver_version'] == '1.4.1'
            assert inference['options']['tlimit-per'] == '120000' and inference['options']['bitblast'] == 'eager'
            assert inference['syntax_lowerings'] == []
            assert inference['formula_sha256'] == archive['cvc5_formula_sha256'] == recipe['formula_sha256']
            assert recipe['tiny_controls']['sat_fixtures'] == recipe['tiny_controls']['unsat_fixtures'] == 16
        wrappers = ['scratch/adjacent_matched_crib/assess.py', 'scratch/adjacent_matched_crib_return12/assess.py',
                    'scratch/adjacent_common_crib_assess.py', 'scratch/adjacent_partial_smt_assess.py',
                    'scratch/adjacent_partial_cvc5.py']
        assert recipe['source_sha256'] == members[wrappers[i]]['sha256']
        assert recipe['public_input_sha256'] == archive['same_public_input_sha256']
        for path, digest in recipe.get('source_bindings', recipe.get('old_source_bindings', {})).items():
            actual = members[path]['sha256'] if path in members else sha((ROOT / path).read_bytes())
            assert actual == digest, path
        if i >= 2:
            engine_path = 'scratch/adjacent_common_root_crib.py' if i == 2 else 'scratch/adjacent_partial_smt.py'
            assert recipe['engine_sha256'] == members[engine_path]['sha256']
            oracle_field = 'control_sha256' if i == 2 else 'oracle_source_sha256'
            assert recipe[oracle_field] == members['scratch/root_common_crib_gate.py']['sha256']
        if i == 4:
            assert recipe['public_wrapper_sha256'] == members['scratch/adjacent_partial_smt_assess.py']['sha256']
    baseline = decoded[folders[0]+'/recipe.json']
    for path, digest in baseline['source_bindings'].items():
        actual = members[path]['sha256'] if path in members else sha((ROOT / path).read_bytes())
        assert actual == digest, path
    private_path = 'scratch/adjacent_matched_crib/private_fixture.json'
    assert members[private_path]['sha256'] == baseline['private_fixture_sha256']
    return {'archive_sha256': ARCHIVE_SHA, 'frozen_members_verified': len(members),
            'saved_unknown_attempts_verified': len(folders), 'same_public_input_verified': True,
            'archived_python_executed': False, 'solver_imported': False,
            'timed_searches_regenerated': False, 'real_eye_inference': False,
            'partial_crib_recovery_gate_passed': False}


if __name__ == '__main__':
    print(json.dumps(replay(), indent=2))
