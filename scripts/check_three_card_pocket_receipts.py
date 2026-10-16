#!/usr/bin/env python3
"""71: physical scatter oracle plus exact source/key receipt verification."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_three_card_pockets_20261016'
raw_source = (ROOT / 'scripts/tier1_three_card_pockets.py').read_bytes()
assert hashlib.sha256(raw_source).hexdigest() == json.loads((OUT / 'PREPARE.json').read_bytes())['source_SHA256']
assert raw_source == (OUT / 'generated/EXECUTED_SOURCE.py').read_bytes()
tree = ast.parse(raw_source.decode()); wanted = {'book', 'slots', 'encrypt', 'decrypt'}
nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in wanted]
import unicodedata
env = {'unicodedata': unicodedata}
exec(compile(ast.fix_missing_locations(ast.Module(body=nodes, type_ignores=[])), '<71-pure-check>', 'exec'), env)
payload = (ROOT / 'data/derived/messages.json').read_bytes()
assert hashlib.sha256(payload).hexdigest() == 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
wire = json.loads(payload)['messages']['east1']['values'][1:]
pack = (ROOT / 'results/tier1_tablet_affine_20261016/generated/MODELS.json').read_bytes()
assert hashlib.sha256(pack).hexdigest() == 'd6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86'
models = {r['id']: r['text'] for r in json.loads(pack)}
alphabets = {'FI30': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ',
             'EN31': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?', 'FI34': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?'}
keys = json.loads((OUT / 'KEY_DIAGNOSTICS.json').read_bytes())
rows = json.loads((OUT / 'TRIALS.json').read_bytes())
events = 0; cache = {}
for key in keys:
    D = env['book'](key['word']); alphabet = alphabets[key['inventory']]; v = key['v']; text = ''
    for t, card in enumerate(wire):
        j = D.index(card)
        if j == 0:
            status = 'HEAD_REPEAT'; break
        p = pow(3, -1, 82) * (j - 1 - v) % 82
        if p >= len(alphabet):
            status = 'OUTSIDE_ALPHABET'; break
        k = 1 + j % 82; l = 1 + (j + 1) % 82
        new = list(D)
        for target, old in ((0, j), (j, k), (k, l), (l, 0)):
            new[target] = D[old]
        D = new; text += alphabet[p]; events += 1
    assert text == key['text'] and status == key['status'] and t + 1 == key['invalid_at_c']
    cache[(key['word'], key['inventory'], v)] = text
for row in rows:
    D = env['book'](row['word']); alphabet = alphabets[row['inventory']]; source = models[row['source']]
    assert row['v'] == (D.index(66) - 1 - 3 * alphabet.index(source[0])) % 82
    text = cache[(row['word'], row['inventory'], row['v'])]
    conflict = next((t + 1 for t, (a, b) in enumerate(zip(text, source)) if a != b), None)
    assert conflict == row['source_conflict_at_c']
    assert (conflict if conflict is not None else row['invalid_at_c']) == 2
# Complete all82 possible read slots, including81/82 wrap, with fixed known text.
for j in range(1, 83):
    v = j - 1; text = 'AAAABABA'; alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ '
    ciphertext, states = env['encrypt'](text, list(range(83)), alphabet, v)
    decoded = env['decrypt'](ciphertext, list(range(83)), alphabet, v, True)
    assert decoded['status'] == 'COMPLETE' and decoded['text'] == text and decoded['states'] == states
receipt = {'status': 'PASS', 'source_SHA256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
           'actual_complete_keys_checked': len(keys), 'source_checks': len(rows),
           'independent_scatter_prefix_events': events, 'additional_all82_slot_roundtrip_cases': 82,
           'new_target_keys_or_source_expansion': 0, 'SIGNAL': False}
path = OUT / 'ROOT_CHECK.json'; assert not path.exists()
path.write_bytes((json.dumps(receipt, indent=2) + '\n').encode())
print(json.dumps(receipt, indent=2))
