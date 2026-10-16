#!/usr/bin/env python3
"""58: literal nonlinear card books, exact small-letter affine-action propagation.

Preparation and given-key controls do not open the canonical ciphertext.
Scientific outputs are immutable; regenerate into a fresh --out directory.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = 'results/tier1_keyword_book_affine_20261016'
BASE = 'scripts/tier1_letter_affine_logs.py'
PACK = 'results/tier1_tablet_affine_20261016/generated/MODELS.json'
PAYLOAD = 'data/derived/messages.json'
PINS = {BASE: '134e74e76230e0e9f9de02fcbd85a59f5c94c3e5bf47bd757b8d263dbfa4e4cd',
        PACK: 'd6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86',
        PAYLOAD: 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
WORDS = ('LUMIKKI', 'KOLMISILM\u00c4', 'NOITA', 'SAMPO', 'KALEVALA',
         'V\u00c4IN\u00c4M\u00d6INEN', 'ILMARINEN', 'LOUHI')
DEADLINE = datetime(2026, 10, 16, 11, 5, tzinfo=timezone.utc)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def guard():
    assert datetime.now(timezone.utc) < DEADLINE, 'screen/global window not extended'


def save(p, x):
    p.parent.mkdir(parents=True, exist_ok=True)
    assert not p.exists(), str(p)
    p.write_bytes((json.dumps(x, ensure_ascii=False, indent=2) + '\n').encode('utf-8'))


def pinned(path, inputs):
    raw = (ROOT / path).read_bytes()
    assert sha(raw) == PINS[path], path
    inputs.append({'path': path, 'bytes': len(raw), 'SHA256': sha(raw)})
    return raw


def base_module(inputs):
    pinned(BASE, inputs)
    spec = importlib.util.spec_from_file_location('immutable27_for58', ROOT / BASE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def book(word):
    assert word == unicodedata.normalize('NFC', word).upper()
    result = list(dict.fromkeys([ord(ch) % 83 for ch in word] + list(range(83))))
    assert len(result) == 83 and set(result) == set(range(83))
    return result


def inverse(B):
    r = [None] * 83
    for i, label in enumerate(B):
        r[label] = i
    return r


def canonical(B):
    r = inverse(B)
    u, v = r[0], r[1]
    return tuple(B[(u + (v - u) * x) % 83] for x in range(83))


def source_coefficients(mod, text):
    letters = ''.join(sorted(set(text)))
    rows = mod.equations_for(text, list(range(len(text))), letters)
    zero_rows = [(c, 0) for c, _ in rows]
    ranks = [len(mod.Space(zero_rows, 2 * len(letters), p).rows) for p in (2, 41)]
    return letters, ranks


def prepare(out):
    guard()
    inputs = []
    mod = base_module(inputs)
    models = json.loads(pinned(PACK, inputs))
    assert len(models) == 24
    classes, books = {}, []
    for word in WORDS:
        B = book(word)
        key = canonical(B)
        representative = classes.setdefault(key, word)
        books.append({'word': word, 'book': B, 'canonical': list(key),
                      'representative': representative,
                      'raw_label_class': key == tuple(range(83))})
    ready, deficient = [], []
    for row in models:
        text = row['text']
        assert len(text) == 98 and sha(text.encode()) == row['UTF8_SHA256']
        letters, ranks = source_coefficients(mod, text)
        assert ranks == row['source_ranks'] and letters == row['active_letters']
        assert all(set(text) <= set(mod.ALPHABETS[a]) for a in row['membership_aliases'])
        row = dict(row, ranks58=ranks,
                   old_raw_label_contradictions_transfer=False)
        (ready if ranks == [2 * len(letters)] * 2 else deficient).append(row)
    save(out / 'BOOKS.json', books)
    save(out / 'generated/MODELS.json', ready)
    save(out / 'MODEL_METADATA.json', [{k: v for k, v in row.items() if k != 'text'}
                                      for row in ready + deficient])
    save(out / 'INPUTS_PREPARE.json', inputs)
    save(out / 'PREPARE.json', {
        'time': now(), 'literal_words': len(books),
        'affine_input_book_classes': len(classes),
        'non_raw_representatives': [b['word'] for b in books if
                                   b['representative'] == b['word'] and not b['raw_label_class']],
        'source_models': len(models), 'full_rank': len(ready),
        'rank_deficient_UNTESTED': [r['id'] for r in deficient],
        'formerly_prefix_closed_now_full_rank': [r['id'] for r in ready if
                                                r['transferred_prior_contradictions']],
        'canonical_payload_accesses': 0, 'actual_cipher_batches': 0})
    print(json.dumps(json.loads((out / 'PREPARE.json').read_text())), flush=True)


def scalar_trace(text, actions, rho, B):
    alpha, beta, wire, states = 1, rho, [], []
    for ch in text:
        a, b = actions[ch]
        beta, alpha = (beta + alpha * b) % 83, alpha * a % 83
        wire.append(B[beta])
        states.append((alpha, beta))
    return wire, states


def literal_trace(text, actions, rho, B):
    deck, wire, states = [B[(x + rho) % 83] for x in range(83)], [], []
    for ch in text:
        a, b = actions[ch]
        deck = [deck[(a * x + b) % 83] for x in range(83)]
        wire.append(deck[0])
        states.append(deck)
    return wire, states


def decode(wire, actions, rho, B):
    r = inverse(B)
    b_to_char = {b: ch for ch, (a, b) in actions.items()}
    assert len(b_to_char) == len(actions)
    alpha, beta, text = 1, rho, ''
    for C in wire:
        b = (r[C] - beta) * pow(alpha, -1, 83) % 83
        if b not in b_to_char:
            return text, 'UNIDENTIFIED_ACTION'
        ch = b_to_char[b]
        a, _ = actions[ch]
        beta, alpha = r[C], alpha * a % 83
        text += ch
    return text, 'COMPLETE_IDENTIFIED_PREFIX'


def controls(out):
    guard()
    inputs = []
    mod = base_module(inputs)
    models = json.loads((out / 'generated/MODELS.json').read_text(encoding='utf-8'))
    books = json.loads((out / 'BOOKS.json').read_text(encoding='utf-8'))
    assertions, state_checks, fixtures = 0, 0, []

    def check(x):
        nonlocal assertions
        assert x
        assertions += 1

    for i, (aid, alphabet) in enumerate(mod.ALPHABETS.items()):
        row = models[i]
        text, B = row['text'], books[i]['book']
        check(canonical(B) != tuple(range(83)))
        tail = 'THESE ARE THE SECRETS THESE ARE THE SECRETS'
        if row['origins'][0]['format'] == 'L':
            tail = tail.replace(' ', '')
        check(set(tail) <= set(text))
        rng = random.Random(58300 + i)
        bs = rng.sample(range(1, 83), len(alphabet))
        actions = {ch: [rng.randrange(1, 83), b] for ch, b in zip(alphabet, bs)}
        rho = rng.randrange(83)
        full = text + tail
        wire, scalar = scalar_trace(full, actions, rho, B)
        literal_wire, literal = literal_trace(full, actions, rho, B)
        check(wire == literal_wire and all(a != b for a, b in zip(wire, wire[1:])))
        for (a, b), deck in zip(scalar, literal):
            check(deck == [B[(a * x + b) % 83] for x in range(83)])
            state_checks += 1
        latent = [inverse(B)[c] for c in wire]
        result, spaces = mod.system([(text, latent[:98])])
        check(result['status'] == 'IDENTIFIED_ACTIVE_ACTIONS')
        recovered = result['identified_actions']
        check(recovered == {ch: actions[ch] for ch in result['letters']})
        first_b = recovered[text[0]][1]
        recovered_rho = (latent[0] - first_b) % 83
        check(recovered_rho == rho)
        decoded, status = decode(wire, recovered, recovered_rho, B)
        check(decoded == full and status == 'COMPLETE_IDENTIFIED_PREFIX')
        check(scalar_trace(decoded, recovered, recovered_rho, B)[0] == wire)
        check(literal_trace(decoded, recovered, recovered_rho, B)[0] == wire)
        check(scalar_trace(full[:15], actions, rho, B)[0] == wire[:15])
        unseen = next(ch for ch in alphabet if ch not in text)
        stopped_wire, _ = scalar_trace(text + unseen, actions, rho, B)
        stopped, stop = decode(stopped_wire, recovered, rho, B)
        check(stopped == text and stop == 'UNIDENTIFIED_ACTION')
        # A second initial book in the same affine-input class must be an alias.
        s, t = 2 + i, 7 + i
        B2 = [B[(s * x + t) % 83] for x in range(83)]
        actions2 = {ch: [a, b * pow(s, -1, 83) % 83] for ch, (a, b) in actions.items()}
        rho2 = (rho - t) * pow(s, -1, 83) % 83
        check(canonical(B) == canonical(B2))
        check(scalar_trace(full, actions2, rho2, B2)[0] == wire)
        check(literal_trace(full, actions2, rho2, B2)[0] == wire)
        fixtures.append({'inventory': aid, 'seed': 58300 + i, 'source': row['id'],
                         'word': books[i]['word'], 'rho': rho,
                         'active_actions': recovered, 'active_ranks': result['ranks'],
                         'crib_characters': 98, 'uncribbed_tail': tail,
                         'tail_characters_exact': len(tail), 'inactive_stop': unseen,
                         'status': 'EXACT_ACTIVE_ACTIONS_RHO_AND_TAIL'})
    check(book('KOLMISILM\u00c4') == book(unicodedata.normalize('NFC', 'KOLMISILMA\u0308')))
    check(mod.fixed82([mod.Space([([1], 57)], 1, p) for p in (2, 41)], [1]) == 57)
    collision_actions = {'A': [2, 1], 'B': [3, 1]}
    collision_text = 'AAABBB'
    collision_cipher = mod.scalar_encrypt(collision_text, collision_actions, 7)
    collision, _ = mod.system([(collision_text, collision_cipher)])
    check(collision['status'] == 'FORCED_B_COLLISION')
    save(out / 'CONTROLS.json', {'time': now(), 'status': 'PASS',
        'assertions': assertions, 'literal83_card_state_checks': state_checks,
        'fixtures': fixtures, 'blind_recovery_gate_credit': 0,
        'canonical_payload_accesses': 0, 'source': 'Given-key synthetic data, no optimizer'})
    print(json.dumps({'status': 'PASS', 'fixtures': len(fixtures),
                      'assertions': assertions, 'literal_state_checks': state_checks}), flush=True)


def contradiction_certificate(mod, text, latent):
    letters = ''.join(sorted(set(text)))
    equations = mod.equations_for(text, latent, letters)
    n, m = 2 * len(letters), len(equations)
    for prime in (2, 41):
        basis = {}
        for i, (coeff, rhs) in enumerate(equations):
            row = [c % prime for c in coeff] + [rhs % prime]
            weights = [0] * m
            weights[i] = 1
            for pivot in sorted(basis):
                factor = row[pivot]
                if factor:
                    old, ow = basis[pivot]
                    row = [(x - factor * y) % prime for x, y in zip(row, old)]
                    weights = [(x - factor * y) % prime for x, y in zip(weights, ow)]
            pivot = next((j for j in range(n) if row[j]), None)
            if pivot is None:
                if row[-1]:
                    terms = [{'equation': j, 'event_c': j + 2, 'weight': w,
                              'latent_gap': (latent[j + 1] - latent[j]) % 83}
                             for j, w in enumerate(weights) if w]
                    # A zero coefficient combination forces this product to1.
                    product = 1
                    for term in terms:
                        product = product * pow(term['latent_gap'],
                                                (82 // prime) * term['weight'], 83) % 83
                    assert product != 1
                    return {'prime': prime, 'first_conflict_c': i + 2,
                            'weighted_rhs': row[-1], 'required_gap_product': 1,
                            'observed_gap_product': product, 'terms': terms}
            else:
                inv = pow(row[pivot], -1, prime)
                basis[pivot] = ([x * inv % prime for x in row],
                                [x * inv % prime for x in weights])
    raise AssertionError('contradiction witness missing')


def actual(out):
    guard()
    assert json.loads((out / 'CONTROLS.json').read_text())['status'] == 'PASS'
    save(out / 'ACTUAL_STARTED.json', {'time': now(), 'cap_seconds': 300,
                                      'all_nine_exposed': True, 'tier': 1})
    started = time.monotonic()
    inputs = []
    mod = base_module(inputs)
    models = json.loads((out / 'generated/MODELS.json').read_text(encoding='utf-8'))
    books = json.loads((out / 'BOOKS.json').read_text(encoding='utf-8'))
    reps = [b for b in books if b['representative'] == b['word'] and not b['raw_label_class']]
    payload = json.loads(pinned(PAYLOAD, inputs))
    messages = {m['name']: m['values'][1:] for m in payload['messages']}
    assert list(messages) == list(mod.NAMES) and len(messages['east1']) == 98
    assert mod.lcp(messages['east1'], messages['west1']) == 24
    assert mod.lcp(messages['east1'], messages['east2']) == 24
    assert mod.lcp(messages['east4'], messages['west4']) == 20
    assert mod.lcp(messages['east4'], messages['east5']) == 20
    trials, outputs, unvisited, certificate_checks = [], [], [], 0
    for b in reps:
        B, R = b['book'], inverse(b['book'])
        latent = {name: [R[c] for c in values] for name, values in messages.items()}
        for row in models:
            if time.monotonic() - started >= 300 or datetime.now(timezone.utc) >= DEADLINE:
                unvisited.append([b['word'], row['id']])
                continue
            text = row['text']
            result, spaces = mod.system([(text, latent['east1'])])
            trial = {'word': b['word'], 'model': row['id'],
                     'inventory_aliases': row['membership_aliases'],
                     'status': result['status'], 'ranks': result['ranks']}
            if result['status'] == 'LINEAR_CONTRADICTION':
                cert = contradiction_certificate(mod, text, latent['east1'])
                for term in cert['terms']:
                    j = term['equation']
                    term['wire_pair'] = messages['east1'][j:j + 2]
                trial['certificate'] = cert
                certificate_checks += 1
            elif result['status'] == 'FORCED_B_COLLISION':
                trial['collision'] = result['collision']
            elif result['status'] == 'IDENTIFIED_ACTIVE_ACTIONS':
                actions = result['identified_actions']
                rho = (latent['east1'][0] - actions[text[0]][1]) % 83
                trial.update(active_actions=actions, rho=rho)
                for name in ('east1', 'west1', 'east2'):
                    decoded, stop = decode(messages[name], actions, rho, B)
                    shared = 98 if name == 'east1' else 24
                    assert decoded[:shared] == text[:shared], 'shared-start prediction failed'
                for name in mod.NAMES:
                    decoded, stop = decode(messages[name], actions, rho, B)
                    prefix = messages[name][:len(decoded)]
                    assert scalar_trace(decoded, actions, rho, B)[0] == prefix
                    assert literal_trace(decoded, actions, rho, B)[0] == prefix
                    masked = min(98, mod.lcp(messages['east1'], messages[name]))
                    outputs.append({'word': b['word'], 'model': row['id'], 'message': name,
                                    'text': decoded, 'stop': stop,
                                    'source_shared_mask_characters': min(masked, len(decoded)),
                                    'uncribbed': decoded[masked:]})
            else:
                raise AssertionError('source rank gate should preclude underidentification')
            trials.append(trial)
    save(out / 'INPUTS_ACTUAL.json', inputs)
    save(out / 'TRIALS.json', trials)
    save(out / 'generated/OUTPUTS.json', outputs)
    reading = [r for r in outputs if r['uncribbed']]
    save(out / 'READING_PACKET.json', reading)
    result = {'time': now(), 'elapsed_seconds': time.monotonic() - started,
              'status': 'CAPPED_UNDETERMINED' if unvisited else 'COMPLETE',
              'literal_words': len(books), 'non_raw_book_classes': len(reps),
              'source_models_full_rank': len(models), 'actual_cases': len(trials),
              'membership_alias_opportunities': sum(len(t['inventory_aliases']) for t in trials),
              'statuses': dict(Counter(t['status'] for t in trials)),
              'contradiction_certificates': certificate_checks,
              'unvisited': unvisited, 'output_prefixes': len(outputs),
              'reading_items': len(reading),
              'uncribbed_characters': sum(len(r['uncribbed']) for r in reading),
              'inactive_action_entries_filled': 0, 'blind_recovery_gate_credit': 0,
              'SIGNAL': 'PENDING_READING' if reading else False}
    save(out / 'RESULT.json', result)
    print(json.dumps(result), flush=True)


def manifest(out):
    paths = ['BOOKS.json', 'MODEL_METADATA.json', 'PREPARE.json', 'INPUTS_PREPARE.json',
             'CONTROLS.json', 'ACTUAL_STARTED.json', 'INPUTS_ACTUAL.json', 'TRIALS.json',
             'READING_PACKET.json', 'RESULT.json', 'generated/MODELS.json',
             'generated/OUTPUTS.json']
    def pin(p):
        raw = p.read_bytes()
        return {'path': p.relative_to(ROOT).as_posix(), 'bytes': len(raw), 'SHA256': sha(raw)}
    save(out / 'generated/SOURCE_SNAPSHOT.py.json', {'executed_source': Path(__file__).read_text(encoding='utf-8')})
    save(out / 'MANIFEST.json', {'source': pin(Path(__file__)),
        'artifacts': [pin(out / p) for p in paths if (out / p).exists()],
        'dependencies': 'Python3.12 standard library; pinned27 pure arithmetic and54 source packet',
        'regeneration': ['python scripts/tier1_keyword_book_affine.py prepare --out FRESH_OWNED_PATH',
                         'python scripts/tier1_keyword_book_affine.py controls --out FRESH_OWNED_PATH',
                         'python scripts/tier1_keyword_book_affine.py actual --out FRESH_OWNED_PATH',
                         'python scripts/tier1_keyword_book_affine.py manifest --out FRESH_OWNED_PATH'],
        'limits': 'Original deadline guards remain; source/key/preprocessing/frame unchanged'})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=('prepare', 'controls', 'actual', 'manifest'))
    ap.add_argument('--out', default=DEFAULT)
    args = ap.parse_args()
    out = (ROOT / args.out).resolve()
    assert out.is_relative_to((ROOT / 'results').resolve())
    out.mkdir(exist_ok=True, parents=True)
    globals()[args.mode](out)


if __name__ == '__main__':
    main()
