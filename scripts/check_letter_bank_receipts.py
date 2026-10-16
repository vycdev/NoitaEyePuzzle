#!/usr/bin/env python3
"""73 independent inverse-Q scatter: pre-Eye controls, then source certificates."""
import argparse
import ast
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_arbitrary_letter_bank_20261016'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(name, value):
    path = OUT / name; assert not path.exists()
    path.write_bytes((json.dumps(value, indent=2) + '\n').encode())


def scatter_trace(text, initial, bank):
    D = list(initial); wire, states = [], []
    for ch in text:
        r = 1 + bank['P'].index(ch); wire.append(D[r])
        inverse = [None] * 83
        for target, old in enumerate(bank['Q'][r]):
            inverse[old] = target
        new = [None] * 83
        for old, card in enumerate(D):
            new[inverse[old]] = card
        D = new; states.append(tuple(D))
    return wire, states


def run(mode):
    original = (ROOT / 'scripts/tier1_arbitrary_letter_bank.py').read_bytes()
    prepared = json.loads((OUT / 'PREPARE.json').read_bytes())
    assert sha(original) == prepared['source_SHA256'] and original == (OUT / 'generated/EXECUTED_SOURCE.py').read_bytes()
    raw_banks = (OUT / 'generated/RETAINED_BANKS.json.gz').read_bytes()
    assert sha(raw_banks) == prepared['prepared_banks_SHA256']
    banks = json.loads(gzip.decompress(raw_banks))
    for bank in banks:
        bank['Q'] = {int(k): tuple(v) for k, v in bank['Q'].items()}
    by_bank = {b['id']: b for b in banks}
    source_raw = (ROOT / 'results/tier1_tablet_affine_20261016/generated/MODELS.json').read_bytes()
    assert sha(source_raw) == 'd6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86'
    sources = json.loads(source_raw); by_source = {s['id']: s['text'] for s in sources}
    snapshot = OUT / 'generated/CHECK_EXECUTED_SOURCE.py'
    if mode == 'controls':
        assert not snapshot.exists(); snapshot.write_bytes(Path(__file__).read_bytes())
        tree = ast.parse(original.decode()); names = {'scatter_encode', 'token_trace', 'bind'}
        nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
        assert {n.name for n in nodes} == names
        env = {}; exec(compile(ast.fix_missing_locations(ast.Module(body=nodes, type_ignores=[])), '<73-pure-controls>', 'exec'), env)
        events = 0
        for seed, bank, source, c0 in zip(range(73300, 73304), banks[:4], sources[:4], (0, 82, 17, 66), strict=True):
            rng = random.Random(seed); D = list(range(83)); rng.shuffle(D)
            pos = D.index(c0); D[0], D[pos] = D[pos], D[0]
            text = source['text'] + 'THESE ARE THE SECRETS' * 2
            cards, states = scatter_trace(text, D, bank)
            gathered, gathered_states = env['scatter_encode'](text, D, bank)
            assert cards == gathered and states == gathered_states
            tokens = env['token_trace'](text, bank); assert cards == [D[t] for t in tokens]
            mapping = env['bind'](tokens[:98], cards[:98], c0)
            assert mapping['status'] == 'PARTIAL_EFFECTIVE_E1_DECK'
            assert all(c is None or c == D[s] for s, c in enumerate(mapping['slot_card']))
            events += len(text)
        save('CONTROL_INVERSE_SCATTER.json', {'status': 'PASS', 'timestamp': datetime.now(timezone.utc).isoformat(),
                                             'source_SHA256': sha(Path(__file__).read_bytes()),
                                             'independent_inverse_scatter_events': events, 'public_controls': 4,
                                             'Eye_payload_accesses': 0, 'new_keys_or_sources': 0})
        print((OUT / 'CONTROL_INVERSE_SCATTER.json').read_text())
    else:
        assert snapshot.read_bytes() == Path(__file__).read_bytes()
        control = json.loads((OUT / 'CONTROL_INVERSE_SCATTER.json').read_bytes())
        assert control['status'] == 'PASS' and control['source_SHA256'] == sha(Path(__file__).read_bytes())
        raw = (ROOT / 'data/derived/messages.json').read_bytes()
        assert sha(raw) == 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
        packet = json.loads(raw)['messages']['east1']['values']; c0, wire = packet[0], packet[1:]
        systems = json.loads((OUT / 'SYSTEMS.json').read_bytes()); events = 0
        for system in systems:
            tokens, _ = scatter_trace(by_source[system['source']], list(range(83)), by_bank[system['bank']])
            assert tokens == system['token_trace']; events += len(tokens)
            proof = system['binding']; assert proof['status'] in ('SLOT_TWO_CARDS', 'CARD_TWO_SLOTS')
            at = proof['at_c']; old_at = proof['earlier_c']
            old_slot = 0 if old_at == 0 else tokens[old_at - 1]
            old_card = c0 if old_at == 0 else wire[old_at - 1]
            if proof['status'] == 'SLOT_TWO_CARDS':
                assert tokens[at - 1] == old_slot == proof['slot']
                assert wire[at - 1] != old_card and proof['card'] == wire[at - 1] and proof['old_card'] == old_card
            else:
                assert tokens[at - 1] != old_slot and proof['slot'] == tokens[at - 1] and proof['old_slot'] == old_slot
                assert wire[at - 1] == old_card == proof['card']
        save('ROOT_CHECK.json', {'status': 'PASS', 'source_SHA256': sha(Path(__file__).read_bytes()),
                                 'independent_inverse_scatter_trace_events': events, 'exact_certificates': len(systems),
                                 'metadata_head_binding_checked': True, 'new_keys_or_source_expansion': 0})
        print((OUT / 'ROOT_CHECK.json').read_text())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('mode', choices=('controls', 'actual'))
    run(parser.parse_args().mode)
