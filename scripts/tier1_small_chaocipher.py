#!/usr/bin/env python3
"""41: small plaintext, two83-card books, reserved right-card82.

Eight literal words, all relative left rotations; each valid first-character
crib derives a complete key. No83-character plaintext catalog or fitted deck.
Unmodified move convention: Moshe Rubin's2010 Chaocipher disclosure. The marker
swap, card coding and83-card extension here are explicitly invented adaptations.
"""
import argparse
import ast
import collections
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_small_chaocipher_20261015'
BASE = 'scripts/tier1_lore_prefix_cuts.py'
BASE_PIN = 'fe8d5b964fee3d9098bcbf8e89ab8a63ab2db57742a41f1e1502699aeae52f44'
ORACLE = 'scripts/tier1_sourced_crib_chaocipher_c0.py'
ORACLE_PIN = '4d5dd274245be5624b812b484a16ae9391bca479894839eaf18f643c1150ae5d'
CONTROL = 'results/chaocipher_rotation_source_20261011/CONTROL.json'
CONTROL_PIN = 'e506f2adf43877242f786feccbf23a594c4f49e924411b4617c5d61a112ee3b3'
WORDS = ('LUMIKKI', 'KOLMISILM\u00c4', 'NOITA', 'SAMPO', 'KALEVALA',
         'V\u00c4IN\u00c4M\u00d6INEN', 'ILMARINEN', 'LOUHI')
LIMIT = 300
SIZE, MID, RESERVED = 83, 41, 82


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def helper():
    assert sha((ROOT / BASE).read_bytes()) == BASE_PIN
    spec = importlib.util.spec_from_file_location('immutable37_cribs_for41', ROOT / BASE)
    base = importlib.util.module_from_spec(spec); spec.loader.exec_module(base)
    return base


def oracle(base, inputs):
    raw = base.pinned(ORACLE, ORACLE_PIN, inputs)
    tree = ast.parse(raw.decode('utf-8-sig'))
    names = {'oracle_deal', 'oracle_update'}
    nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert {n.name for n in nodes} == names
    assert not any(isinstance(n, (ast.Import, ast.ImportFrom)) for top in nodes for n in ast.walk(top))
    env = {'MIDPOINT': MID}
    exec(compile(ast.fix_missing_locations(ast.Module(body=nodes, type_ignores=[])), ORACLE + ':pure-oracle', 'exec'), env)
    return env['oracle_update']


def unique(values):
    return list(dict.fromkeys(values))


def books(word, alphabet):
    assert word == unicodedata.normalize('NFC', word).upper()
    assert set(word) <= set(alphabet)
    left = unique([ord(ch) % SIZE for ch in word] + list(range(SIZE)))
    right = unique([alphabet.index(ch) for ch in word] + list(range(SIZE)))
    assert len(left) == len(right) == SIZE and set(left) == set(right) == set(range(SIZE))
    return left, right


def pin_right(right, literal=False):
    where = right.index(RESERVED)
    if literal:
        return [right[where] if i == 0 else right[0] if i == where else right[i] for i in range(SIZE)]
    right = list(right); right[0], right[where] = right[where], right[0]
    return right


def standard_update(left, right, j, midpoint=MID):
    n = len(left); assert len(right) == n
    left = left[j:] + left[:j]; left.insert(midpoint, left.pop(1))
    k = (j + 1) % n
    right = right[k:] + right[:k]; right.insert(midpoint, right.pop(2))
    return left, right


def encrypt_ids(ids, left, right, oracle_update=None):
    left, right = list(left), list(right)
    cipher, states = [], []
    for p in ids:
        assert 0 <= p < RESERVED
        right = pin_right(right, literal=oracle_update is not None)
        j = right.index(p); assert j > 0
        cipher.append(left[j])
        left, right = (oracle_update or standard_update)(left, right, j, MID)
        states.append((tuple(left), tuple(right)))
    return cipher, states


def decode_ids(cipher, left, right):
    left, right = list(left), list(right)
    ids, states = [], []
    for c in cipher:
        right = pin_right(right); j = left.index(c)
        ids.append(right[j]); left, right = standard_update(left, right, j)
        states.append((tuple(left), tuple(right)))
    return ids, states


def derive(left, right, first_id, first_cipher):
    j = pin_right(right).index(first_id)
    assert j > 0
    return (left.index(first_cipher) - j) % SIZE


def rotate(left, rho):
    return left[rho:] + left[:rho]


def controls(base, inputs):
    independent = oracle(base, inputs)
    reference = json.loads(base.pinned(CONTROL, CONTROL_PIN, inputs))['control26']
    left, right = list(reference['left']), list(reference['right'])
    encoded, states = [], []
    for ch in reference['plaintext']:
        j = right.index(ch); encoded.append(left[j])
        assert standard_update(left, right, j, 13) == independent(left, right, j, 13)
        left, right = standard_update(left, right, j, 13)
        states.append((left, right))
    assert ''.join(encoded) == reference['ciphertext']
    assert ''.join(states[0][0]) == reference['after_first_W_left']
    assert ''.join(states[0][1]) == reference['after_first_W_right']
    fixtures, move_checks = [], 0
    selected_words = ('LUMIKKI', WORDS[5], 'NOITA', WORDS[1])
    for seed, (aid, alphabet), word in zip(range(41300, 41304), base.ALPHABETS.items(), selected_words, strict=True):
        rng = random.Random(seed); l0, r0 = books(word, alphabet); rho = rng.randrange(SIZE)
        left = rotate(l0, rho)
        known = (alphabet[0:3] * 8)
        tail = alphabet + alphabet[0] * 3 + ''.join(rng.choice(alphabet) for _ in range(197 - len(alphabet)))
        assert len(known) == 24 and len(tail) == 200
        text = known + tail; ids = [alphabet.index(ch) for ch in text]
        cipher, all_states = encrypt_ids(ids, left, r0)
        assert (cipher, all_states) == encrypt_ids(ids, left, r0, independent)
        decoded, decoded_states = decode_ids(cipher, left, r0)
        assert decoded == ids and decoded_states == all_states
        assert all(a != b for a, b in zip(cipher, cipher[1:]))
        assert derive(l0, r0, ids[0], cipher[0]) == rho
        assert encrypt_ids(decoded, left, r0)[0] == cipher
        # Full rotation space: exactly N give a valid first plaintext identity.
        first_ids = [decode_ids(cipher[:1], rotate(l0, r), r0)[0][0] for r in range(SIZE)]
        assert set(first_ids) == set(range(SIZE))
        derived = {derive(l0, r0, p, cipher[0]) for p in range(len(alphabet))}
        assert derived == {r for r, p in enumerate(first_ids) if p < len(alphabet)}
        # Carry fifteen text/header events into body c16, with no reset.
        body, body_states = decode_ids(cipher[15:], *all_states[14])
        assert body == ids[15:] and body_states == all_states[15:]
        metadata = [rng.randrange(SIZE)] + cipher
        assert decode_ids(metadata[1:], left, r0)[0] == ids
        for j in range(1, SIZE):
            assert standard_update(left, pin_right(r0), j) == independent(left, pin_right(r0, True), j, MID)
            move_checks += 1
        alternate = ids[:24] + [ids[24] ^ 1]
        assert encrypt_ids(alternate, left, r0)[0][:24] == cipher[:24]
        # Numeric dummy ID remains a dummy, rather than wrapping into N.
        dummy = len(alphabet)
        numeric, _ = encrypt_ids([ids[0], dummy, ids[-1]], left, r0)
        recovered, _ = decode_ids(numeric, left, r0)
        assert recovered == [ids[0], dummy, ids[-1]] and recovered[1] >= len(alphabet)
        sigma = list(range(SIZE)); rng.shuffle(sigma)
        relabeled = [sigma[x] for x in left]
        assert encrypt_ids(ids, relabeled, r0)[0] == [sigma[c] for c in cipher]
        fixtures.append({'public_seed': seed, 'inventory': aid, 'word': word, 'rho': rho,
            'known_characters': 24, 'exact_uncribbed_tail_characters': 200,
            'cipher_labels_observed': len(set(cipher)), 'marker_and_full_state_oracle_exact': True,
            'all_rotations_first_character_exhaustion': True, 'ordinary_reencryption': True,
            'shared_reset_header_carry_and_left_relabeling': True})
    return {'status': 'PASS', 'published26_control': True, 'all_nonzero83_position_move_checks': move_checks,
        'public_given_word_rho_fixtures': fixtures, 'exact_uncribbed_tail_characters': 800,
        'blind_recovery_gate_credit': 0, 'note': 'Literal words and finite phase derivation, no unknown deck fitting.'}


def prepare_models(base):
    supported, unsupported, book_rows, seen = [], [], [], {}
    for number, word in enumerate(WORDS, 1):
        for aid, alphabet in base.ALPHABETS.items():
            model = {'id': f'K{number:04d}:{aid}', 'word': word, 'inventory': aid,
                     'alphabet': alphabet, 'size': len(alphabet)}
            if not set(word) <= set(alphabet):
                unsupported.append({**model, 'missing_keyword_characters': sorted(set(word) - set(alphabet))})
                continue
            left, right = books(word, alphabet); pair = tuple(left), tuple(right)
            if pair not in seen:
                bid = f'B{len(seen) + 1:04d}'; seen[pair] = bid
                book_rows.append({'id': bid, 'word': word, 'left_base': left, 'right_base': right,
                    'left_bytes_SHA256': sha(bytes(left)), 'right_bytes_SHA256': sha(bytes(right))})
            supported.append({**model, 'book_id': seen[pair]})
    assert len(supported) == 28 and len(unsupported) == 4 and len(book_rows) == 8
    assert sum(m['size'] for m in supported) == 860
    return supported, unsupported, book_rows


class DecoderCache:
    def __init__(self, wire, book_rows):
        self.wire, self.books, self.cache, self.events = wire, {r['id']: r for r in book_rows}, {}, 0

    def get(self, book_id, rho, name, event):
        key = book_id, rho, name
        if key not in self.cache:
            book = self.books[book_id]
            self.cache[key] = {'left': rotate(book['left_base'], rho), 'right': list(book['right_base']), 'values': []}
        state = self.cache[key]
        while len(state['values']) <= event:
            t = len(state['values']); state['right'] = pin_right(state['right'])
            j = state['left'].index(self.wire[name][t]); identity = state['right'][j]
            state['values'].append((identity, j))
            state['left'], state['right'] = standard_update(state['left'], state['right'], j)
            self.events += 1
        return state['values'][event]


def actual(args, base):
    out = args.out.resolve()
    if out.exists():
        raise RuntimeError('Fresh output path required.')
    out.mkdir(parents=True); generated = out / 'generated'; generated.mkdir()
    source = Path(__file__).read_bytes(); (generated / 'SOURCE_SNAPSHOT.py').write_bytes(source)
    inputs = []; base.pinned(BASE, BASE_PIN, inputs)
    base.save(out / 'CONTROLS.json', controls(base, inputs))
    models, unsupported, book_rows = prepare_models(base)
    base.save(out / 'MODELS.json', {'supported': models, 'unsupported': unsupported})
    base.save(out / 'BOOKS.json', book_rows)
    began = time.monotonic()
    base.save(out / 'ACTUAL_STARTED.json', {'time': base.now(), 'source_SHA256': sha(source), 'cap_seconds': LIMIT,
        'candidate_space': 'all8 words/4 inventories/83left rotations; firstcharacter validity is exhaustive'})
    canonical = json.loads(base.pinned('data/derived/messages.json', base.PINS['data/derived/messages.json'], inputs))['messages']
    wire = {n: canonical[n]['values'][1:] for n in base.NAMES}
    cache, counts, coverage, valid_keys, origins = DecoderCache(wire, book_rows), collections.Counter(), [], [], collections.defaultdict(list)
    book_by_id = {r['id']: r for r in book_rows}; capped = False
    with (out / 'TRIAL_ROWS.jsonl').open('w', encoding='ascii', newline='\n') as trials, \
         gzip.open(generated / 'PREFIX_OUTPUTS.jsonl.gz', 'wt', encoding='ascii', newline='\n') as outputs:
        for model in models:
            alphabet, n = model['alphabet'], model['size']; book = book_by_id[model['book_id']]
            rotations = [derive(book['left_base'], book['right_base'], p, wire['east1'][0]) for p in range(n)]
            assert len(set(rotations)) == n
            coverage.append({'model': model['id'], 'valid_first_card_rotations': sorted(rotations),
                             'first_card_invalid_rotations': sorted(set(range(SIZE)) - set(rotations))})
            counts['first_card_invalid_rotation_preclusions'] += SIZE - n
            for first_id, rho in enumerate(rotations):
                if time.monotonic() - began > LIMIT:
                    capped = True; break
                case = model['id'] + f':rho{rho:02d}'
                counts['complete_keys_checked'] += 1
                segments, failure = [], None
                for name in base.NAMES:
                    text = []
                    for t in range(len(wire[name])):
                        identity, j = cache.get(model['book_id'], rho, name, t)
                        counts['inventory_event_checks_including_cache_reuse'] += 1
                        if identity >= n:
                            failure = {'message': name, 'canonical_index': t + 1, 'text_index': t,
                                'observed_cipher': wire[name][t], 'decoded_unused_card': identity, 'selected_position': j,
                                'valid_prefix': ''.join(text), 'message_slots_not_evaluated_after_invalid': len(wire[name]) - t - 1,
                                'later_messages_not_evaluated': list(base.NAMES[base.NAMES.index(name) + 1:])}
                            break
                        text.append(alphabet[identity])
                    shown = ''.join(text)
                    if name == 'east1':
                        assert shown and shown[0] == alphabet[first_id]
                    if shown:
                        encoded, _ = encrypt_ids([alphabet.index(ch) for ch in shown], rotate(book['left_base'], rho), book['right_base'])
                        assert encoded == wire[name][:len(shown)]
                        counts['ordinary_valid_prefix_reencryptions'] += 1
                    segments.append((name, shown))
                    if failure:
                        break
                    counts['complete_valid_message_checks'] += 1
                status = 'INVALID_COMPLETE_KEY' if failure else 'FULLY_VALID_NINE_NEEDS_READING'
                counts[status] += 1
                base.emit(trials, {'case': case, 'model': model['id'], 'book_id': model['book_id'], 'rho': rho,
                    'first_character_crib': alphabet[first_id], 'first_card_id': first_id, 'status': status, 'failure': failure,
                    'fully_valid_messages': [name for name, text in segments if len(text) == len(wire[name])], 'free_key_entries': 0})
                if not failure:
                    texts = dict(segments)
                    for members, length in ((('east1', 'west1', 'east2'), 24), (('east4', 'west4', 'east5'), 20)):
                        assert len({texts[name][:length] for name in members}) == 1
                    valid_keys.append({'case': case, 'model': model['id'], 'book_id': model['book_id'], 'rho': rho, 'texts': texts})
                for name, text in segments:
                    known = min(1, base.lcp(wire[name], wire['east1']))
                    uncribbed = text[known:]
                    base.emit(outputs, {'case': case, 'message': name, 'text_before_invalid_or_end': text,
                        'first_character_mask': known, 'candidate_known_invalid': failure is not None,
                        'positions_not_interpreted_for_this_inventory': len(wire[name]) - len(text),
                        'free_entries_filled': 0})
                    if uncribbed:
                        origins[uncribbed].append({'case': case, 'message': name, 'canonical_start': known + 1,
                                                   'candidate_known_invalid': failure is not None})
            if capped:
                break
    base.save(out / 'FIRST_CHAR_COVERAGE.json', coverage)
    if valid_keys:
        rows = base.crib_rows(inputs)
        for key in valid_keys:
            key['opening_source_annotations'] = [r['id'] for r in rows if all(key['texts'][m].startswith(r['text']) for m in r['members'])]
    base.save(out / 'VALID_KEYS.json', valid_keys)
    packet = [{'id': i, 'text': text, 'origin_count': len(refs),
               'all_origins_known_invalid': all(r['candidate_known_invalid'] for r in refs), 'sample_origins': refs[:3]}
              for i, (text, refs) in enumerate(sorted(origins.items()), 1)]
    with gzip.open(generated / 'READING_ORIGINS.jsonl.gz', 'wt', encoding='ascii', newline='\n') as stream:
        for row in packet:
            for ref in origins[row['text']]:
                base.emit(stream, {'reading_id': row['id'], **ref})
    base.save(out / 'READING_PACKET.json', packet); base.save(out / 'INPUTS.json', inputs)
    result = {'status': 'CAPPED_UNKNOWN' if capped else 'NEEDS_READING' if packet or valid_keys else 'NOTHING', 'is_SIGNAL': False, 'time': base.now(),
        'elapsed_seconds': time.monotonic() - began, 'cap_seconds': LIMIT, 'counts': dict(counts),
        'supported_word_inventory_models': 28, 'unsupported_models': 4, 'unique_book_pairs': len(book_rows),
        'nominal_supported_rotations': 28 * SIZE, 'derived_complete_keys_total': 860,
        'derived_keys_unvisited': 860 - counts['complete_keys_checked'], 'unsupported_rotations': 4 * SIZE,
        'fully_valid_nine_message_keys': len(valid_keys), 'source_crib_files_opened': bool(valid_keys),
        'unique_reading_items': len(packet), 'unique_reading_characters': sum(len(r['text']) for r in packet),
        'unique_numeric_cipher_events_decoded': cache.events, 'free_key_entries_filled': 0,
        'frame': 'c0metadata/c1text/header15carry/commonreset; one first-character crib imposes rotation',
        'limits': 'Invented reserved-right82 Chaocipher adaptation,8 exact uppercase words/card-book rule only. '
                  'Invalid keys stop at their first unused card, all later positions remain unevaluated for that inventory. '
                  'Invalid-key prefixes alone do not validate the all-nine model; substantive exactly reencrypted text needs scoped human review.'}
    base.save(out / 'RESULT.json', result)
    base.save(out / 'MANIFEST.json', {'source': {'path': Path(__file__).relative_to(ROOT).as_posix(), 'bytes': len(source), 'SHA256': sha(source)},
        'artifacts': [{'path': p.relative_to(out).as_posix(), 'bytes': p.stat().st_size, 'SHA256': sha(p.read_bytes())}
                      for p in sorted(out.rglob('*')) if p.is_file()],
        'dependencies': 'Python3.12 standard library; immutable37 helper and public26-vector/old pure mutation oracle',
        'regeneration': 'python scripts/tier1_small_chaocipher.py actual --out ' + out.relative_to(ROOT).as_posix() + '/generated/reproduction',
        'note': 'Fresh output path; exact pins enforced, no key cache/download; bulk ignored; gzip timestamps vary.'})
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('controls', 'actual'))
    parser.add_argument('--out', type=Path, default=OUT)
    args = parser.parse_args(); base = helper()
    if args.mode == 'controls':
        print(json.dumps(controls(base, []), indent=2))
    else:
        actual(args, base)
