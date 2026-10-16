#!/usr/bin/env python3
"""72: independent three-swap token traces and two-event all-deck certificates."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_arbitrary_pocket_deck_20261016'
source = (ROOT / 'scripts/tier1_arbitrary_pocket_deck.py').read_bytes()
assert hashlib.sha256(source).hexdigest() == json.loads((OUT / 'PREPARE.json').read_bytes())['source_SHA256']
assert source == (OUT / 'generated/EXECUTED_SOURCE.py').read_bytes()
raw = (ROOT / 'data/derived/messages.json').read_bytes()
assert hashlib.sha256(raw).hexdigest() == 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
wire = json.loads(raw)['messages']['east1']['values'][1:]
assert wire[0] == wire[11] == 66
pack = (ROOT / 'results/tier1_tablet_affine_20261016/generated/MODELS.json').read_bytes()
assert hashlib.sha256(pack).hexdigest() == 'd6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86'
models = {r['id']: r['text'] for r in json.loads(pack)}
alphabets = {'FI30': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ',
             'EN31': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?', 'FI34': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?'}
systems = json.loads((OUT / 'SYSTEMS.json').read_bytes()); by_id = {r['id']: r for r in systems}
rows = json.loads((OUT / 'TRIALS.json').read_bytes()); events = 0


def physical_trace(text, alphabet):
    positions = list(range(83)); output = []
    for ch in text:
        r = 3 * alphabet.index(ch) % 82
        a, b, c = r + 1, 1 + (r + 1) % 82, 1 + (r + 2) % 82
        output.append(positions[a])
        positions[0], positions[a] = positions[a], positions[0]
        positions[a], positions[b] = positions[b], positions[a]
        positions[b], positions[c] = positions[c], positions[b]
    return output


for system in systems:
    tokens = physical_trace(models[system['source_representative']], alphabets[system['inventory_representative']])
    assert tokens == system['token_trace']; events += len(tokens)
    proof = system['binding']; assert proof['status'] == 'CARD_TWO_SLOTS'
    at, earlier = proof['at_c'] - 1, proof['earlier_c'] - 1
    assert at == 11 and earlier == 0 and wire[at] == wire[earlier] == proof['card']
    assert tokens[at] != tokens[earlier] and tokens[at] == proof['slot'] and tokens[earlier] == proof['old_slot']
for row in rows:
    tokens = physical_trace(models[row['source']], alphabets[row['inventory']])
    assert tokens == by_id[row['system']]['token_trace']
    assert row['status'] == 'CARD_TWO_SLOTS'
receipt = {'status': 'PASS', 'source_SHA256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
           'physical_token_traces': len(systems), 'independent_three_swap_events': events,
           'logical_source_inventory_aliases': len(rows), 'exact_two_event_certificates': len(systems),
           'common_target_equality': 'E1 c1=c12=66', 'new_key_search_or_completion': False}
path = OUT / 'ROOT_CHECK.json'; assert not path.exists()
path.write_bytes((json.dumps(receipt, indent=2) + '\n').encode())
print(json.dumps(receipt, indent=2))
