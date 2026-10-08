"""Synthetic evaluator controls: 83 labels, three plaintext characters."""
import importlib.util
import json
from pathlib import Path
OUT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('evaluated_v6', OUT / 'evaluate.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
alphabet = 'AB\u00c4'
correct = [q % 3 for q in range(83)]
bodies = [list(range(83)) + [0] * 7, [1, 0, 1, 2, 0, 2]]
case = {'alphabet': alphabet, 'ciphertext_bodies': bodies}
truth = {'key_label_to_plain_character': [alphabet[x] for x in correct],
         'plain_bodies': [''.join(alphabet[correct[q]] for q in b) for b in bodies]}
checks = []
for name, mapping in [('exact', correct), ('one_wrong', [1] + correct[1:]),
                      ('all_wrong', [(x+1) % 3 for x in correct])]:
    result = module.evaluate_selected(case, {'map': mapping, 'joint_score': 0.0}, truth)
    decoded = [[alphabet[mapping[q]] for q in b] for b in bodies]
    expected_keys = sum(alphabet[mapping[q]] == truth['key_label_to_plain_character'][q] for q in range(83))
    expected_chars = sum(decoded[b][i] == truth['plain_bodies'][b][i] for b in range(2) for i in range(len(bodies[b])))
    assert result['exact_key_entries'] == expected_keys
    assert result['exact_characters'] == expected_chars
    assert result['key_entry_count'] == 83 and result['character_count'] == 96
    assert result['decoded_bodies'] == [''.join(x) for x in decoded]
    assert result['decoded_text_exact'] == (name == 'exact')
    if name == 'one_wrong':
        assert result['exact_key_entries'] == 82 and result['exact_characters'] == 86
    if name == 'all_wrong':
        assert result['exact_key_entries'] == result['exact_characters'] == 0
    checks.append({'case': name, 'key_matches': expected_keys, 'character_matches': expected_chars})
assert module.evaluate_selected(case, None, truth) == {'status': 'UNKNOWN_NO_SELECTION'}
for invalid in ([0] * 3, [3] * 83, [True] * 83):
    try:
        module.evaluate_selected(case, {'map': invalid}, truth)
    except ValueError:
        pass
    else:
        raise AssertionError('Invalid map accepted')
with (OUT / 'EVALUATOR_CONTROLS.json').open('x', encoding='utf-8', newline='\n') as f:
    json.dump({'status': 'PASS', 'checks': checks, 'no_selection': 'UNKNOWN_NO_SELECTION',
               'invalid_maps_rejected': 3, 'synthetic_only': True}, f, indent=2)
    f.write('\n')
print(json.dumps({'status': 'PASS', 'checks': checks}))
