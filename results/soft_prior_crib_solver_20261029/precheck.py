"""No old files are written. Regenerate old plants and known-action control."""
import itertools
import json
from common import *

clock('before_stage0_precheck')
names = ['model.py', 'solver.py', 'run.py', 'freeze_controls.py',
         'PROTOCOL.json', 'N11_INPUT_SEALS.json', 'GENERATED_MANIFEST.json',
         'CONTROLS_PASS.json', 'SOLVER_COMMITMENT.json']
save('MODULE_PINS.json', {'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
     'files': [{'path': str((OLD / name).relative_to(REPO)),
                'bytes': (OLD / name).stat().st_size, 'sha256': digest(OLD / name)}
               for name in names]})
old = load_old()
pins = json.loads((OLD / 'N11_INPUT_SEALS.json').read_text())['manifest']
manifest = json.loads((OLD / 'GENERATED_MANIFEST.json').read_text())['files']
expected = {x['path']: x['sha256'] for x in manifest}
answers = {}; rows = []
for i in range(4):
    tag = 142100000 + i
    packet, answer = old.plant(old.params(11), tag)
    answers[str(tag)] = answer
    path = f'generated/precheck/N11_{i}_plant_input.json'
    save(path, packet)
    pin = next(x for x in pins if x['case'] == i and x['kind'] == 'plant')
    assert digest(ROOT / path) == pin['sha256']
    assert old.encode(answer['key'], answer['plaintext']) == packet['ciphertext']
    rows.append({'id': tag, 'ciphertext_packet_exact': True,
                 'sha256': digest(ROOT / path), 'characters': sum(map(len, answer['plaintext']))})
save('generated/precheck/N11_answers.json', answers)
assert digest(ROOT / 'generated/precheck/N11_answers.json') == expected['generated/N11_answers.json']
# Recreate the historical known-text fixture from exactly its unchanged stream.
p = {'n': 7, 'a': 2, 'f': 3, 'm': 1}; r = old.rng('known_control')
for attempt in range(100000):
    key = old.make_key(p, r); seen = set(key['read'])
    for _ in range(4):
        seen |= {U[x] for U in key['actions'] for x in seen}
    if len(seen) == 7:
        break
else:
    raise RuntimeError('known fixture generation failed')
words = [list(w) for length in range(1, 7) for w in itertools.product(range(2), repeat=length)]
key, words = old.canonical(key, words)
ct = old.encode(key, words)
packet = {'params': p, 'plaintext': words, 'ciphertext': ct}
save('generated/precheck/fully_known_input.json', packet)
save('generated/precheck/fully_known_answer.json', key)
for name in ['fully_known_input.json', 'fully_known_answer.json']:
    assert digest(ROOT / 'generated/precheck' / name) == expected['generated/' + name]
# This recovery reads reset words and output labels, never the key.
last = {tuple(w): row[-1] for w, row in zip(words, ct)}
read = [last[(a,)] for a in range(2)]; actions = []
for a in range(2):
    U = [None] * 7
    for w, x in last.items():
        if len(w) <= 5:
            y = last[(a,) + w]
            assert U[x] in (None, y)
            U[x] = y
    actions.append(U)
assert read == key['read'] and actions == key['actions']
verify_pins()
save('PRECHECK.json', {'verdict': 'PASS', 'plants': rows, 'keys_exact': '4/4; full answer-file hash matches historical seal',
     'answer_sha256': digest(ROOT / 'generated/precheck/N11_answers.json'),
     'known_action_entries_exact': 14, 'known_action_entries_total': 14,
     'known_fixture_attempts': attempt + 1, 'known_input_exact': True,
     'known_key_exact': True, 'old_files_modified': False,
     'checkpoint': clock('stage0_precheck_checkpoint')})
print(json.dumps({'precheck': 'PASS', 'ciphertexts_keys': '4/4', 'known_action_entries': '14/14'}))
