"""Preserve v5 and create v6 with a dimension-correct selected-key evaluator."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
OLD = ROOT / 'results/recency_legal_seed_design_v1/attempt_05'
NEW = ROOT / 'results/recency_legal_seed_design_v1/attempt_06'
old_freeze = json.loads((OLD / 'SOURCE_FREEZE.json').read_bytes())
NEW.mkdir(exist_ok=False)
for row in old_freeze['pins']:
    p = ROOT / row['path']
    raw = p.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == row['sha256'], row['path']
    if p.parent == OLD:
        if p.suffix == '.py' and p.name == 'freeze.py':
            raw = raw.replace(b'attempt_05', b'attempt_06')
        (NEW / p.name).write_bytes(raw)
source = (NEW / 'evaluate.py').read_text(encoding='utf-8')
begin = source.index('def evaluate_selected(')
end = source.index('\ndef main():', begin)
replacement = '''def evaluate_selected(case, selected, truth_case):
    if selected is None:
        return {'status': 'UNKNOWN_NO_SELECTION'}
    alphabet = case['alphabet']
    key = truth_case['key_label_to_plain_character']
    if not isinstance(key, list) or any(c not in alphabet for c in key):
        raise ValueError('Truth must contain one alphabet character per ciphertext label.')
    mapping = selected['map']
    if len(mapping) != len(key) or any(type(v) is not int or not 0 <= v < len(alphabet) for v in mapping):
        raise ValueError('Selected map must cover ciphertext labels with plaintext alphabet indices.')
    bodies = case['ciphertext_bodies']
    gold = truth_case['plain_bodies']
    if len(bodies) != len(gold) or any(len(b) != len(g) for b, g in zip(bodies, gold)):
        raise ValueError('Truth and ciphertext body dimensions differ.')
    if any(type(q) is not int or not 0 <= q < len(mapping) for b in bodies for q in b):
        raise ValueError('Ciphertext label is outside the key.')
    selected_chars = [alphabet[v] for v in mapping]
    decoded = [''.join(selected_chars[q] for q in body) for body in bodies]
    key_matches = sum(a == b for a, b in zip(selected_chars, key))
    char_matches = sum(a == b for body, target in zip(decoded, gold) for a, b in zip(body, target))
    char_count = sum(map(len, gold))
    exact_bodies = sum(body == target for body, target in zip(decoded, gold))
    return {
        'status': 'EVALUATED',
        'selected_map_exact': key_matches == len(key),
        'exact_key_entries': key_matches,
        'key_entry_count': len(key),
        'key_accuracy': key_matches / len(key) if key else None,
        'exact_characters': char_matches,
        'character_count': char_count,
        'character_accuracy': char_matches / char_count if char_count else None,
        'decoded_bodies': decoded,
        'truth_bodies': gold,
        'exact_body_count': exact_bodies,
        'body_count': len(gold),
        'decoded_text_exact': decoded == gold,
        'selected_objective': selected.get('joint_score')
    }
'''
(NEW / 'evaluate.py').write_text(source[:begin] + replacement + source[end:], encoding='utf-8', newline='\n')
control = '''"""Synthetic evaluator controls: 83 labels, three plaintext characters."""
import importlib.util
import json
from pathlib import Path
OUT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('evaluated_v6', OUT / 'evaluate.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
alphabet = 'AB\\u00c4'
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
with (OUT / 'EVALUATOR_CONTROLS.json').open('x', encoding='utf-8', newline='\\n') as f:
    json.dump({'status': 'PASS', 'checks': checks, 'no_selection': 'UNKNOWN_NO_SELECTION',
               'invalid_maps_rejected': 3, 'synthetic_only': True}, f, indent=2)
    f.write('\\n')
print(json.dumps({'status': 'PASS', 'checks': checks}))
'''
(NEW / 'evaluator_control.py').write_text(control, encoding='utf-8', newline='\n')
note = {'status': 'PREPARED_BEFORE_FREEZE_AND_CONTROLS',
        'base_version': OLD.relative_to(ROOT).as_posix(),
        'change': 'Only evaluator and its synthetic controls change; freeze helper points to v6. Runner, scorer, kernel, source menu, generation and selection procedure retain exact v5 bytes.',
        'no_target_generation': True}
(NEW / 'PREPARATION_NOTE.json').write_text(json.dumps(note, indent=2) + '\n', encoding='utf-8')
print(json.dumps(note))
