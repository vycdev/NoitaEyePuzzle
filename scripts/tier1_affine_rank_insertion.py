#!/usr/bin/env python3
"""67: complete affine rank palette, arbitrary initial deck, no free completion."""
import argparse
import ast
from collections import Counter
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import random
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_affine_rank_insertion_20261016'
LIB = 'scripts/tier1_insertion_crib_projection.py'
OWNERS = 'scripts/tier1_insertion_owner_cribs.py'
PACK = 'results/tier1_tablet_affine_20261016/generated/MODELS.json'
WIRE = 'data/derived/messages.json'
PINS = {LIB: '860942dc27594210cdc06cd8a96634b7d5aae0ce8871ebe63dc3f87ab88d4208',
        OWNERS: '126ad77123dc328d4810ee71462ba149f630f44c5c8e706690143e6d4c6dbe0a',
        PACK: 'd6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86',
        WIRE: 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
ALPHABETS = {'EN27': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ',
             'FI30': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ',
             'EN31': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?',
             'FI34': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?'}
NAMES = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5')
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
MASKS = (98, 24, 24, 15, 15, 15, 15, 20, 20)
DEADLINE = datetime(2026, 10, 16, 12, 50, tzinfo=timezone.utc)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def save(path, obj):
    assert not path.exists(), path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(obj, ensure_ascii=False, indent=2) + '\n').encode())


def load(path, inputs):
    raw = (ROOT / path).read_bytes()
    assert sha(raw) == PINS[path], path
    inputs.append({'path': path, 'bytes': len(raw), 'SHA256': sha(raw)})
    return raw


def library(inputs):
    env = {'ZERO82': (0,) * 82}
    for path, names in ((LIB, {'rank_forms', 'field_form', 'Homogeneous', 'encrypt', 'spans'}),
                        (OWNERS, {'compile_owners'})):
        tree = ast.parse(load(path, inputs).decode('utf-8-sig'))
        selected = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in names]
        assert {n.name for n in selected} == names
        exec(compile(ast.fix_missing_locations(ast.Module(body=selected, type_ignores=[])), path + ':pure67', 'exec'), env)
    return env


def eligible(n):
    triples = []
    for a in range(1, 42):
        for b in range(83):
            palette = {(a * p + b) % 83 for p in range(n)}
            for k in range(83):
                if k in palette:
                    continue
                if k == 0 and 82 in palette or k == 82 and 0 in palette or 0 < k < 82 and {0, 82} <= palette:
                    triples.append((a, b, k))
    assert len(triples) * 2 == n * (n + 1) * (83 - n)
    return triples


def bindings(text, wire, alphabet, a, b, k):
    tape = list(range(83)); token_card = [-1] * 83; card_token = [-1] * 83
    for t, (ch, card) in enumerate(zip(text, wire)):
        rank = (a * alphabet.index(ch) + b) % 83
        token = tape[rank]
        if token_card[token] not in (-1, card) or card_token[card] not in (-1, token):
            return {'status': 'TOKEN_CARD_CONFLICT', 'at_c': t + 1, 'token': token,
                    'card': card, 'old_card': token_card[token], 'old_token': card_token[card]}
        token_card[token], card_token[card] = card, token
        tape.pop(rank); tape.insert(k, token)
    return {'status': 'PARTIAL_BIJECTION', 'known_slots': sum(c >= 0 for c in token_card),
            'token_card': token_card, 'post_tokens': tape}


def system(lib, text, forms, owners, alphabet, a, b, k):
    rows = [[1] * 82 + [-(82 - 2 * k)]]
    for ch, f, owner in zip(text, forms, owners):
        r = (a * alphabet.index(ch) + b) % 83
        if f is not None:
            rows.append(list(f) + [-(r - k)])
        if owner is not None:
            row = [0] * 83; row[owner] = 1; row[82] = -1 if r > k else 1
            assert r != k
            rows.append(row)
    return rows, lib['Homogeneous'](rows, 83)


def constant(space, values):
    signature = space.signature(list(values) + [0])
    return None if any(signature[:82]) else signature[82]


def analyze(space, all_forms, alphabet, a, b, k):
    unit_h = [0] * 82 + [1]
    result = {'variables': 83, 'rank': len(space.rows), 'free_sign_dimension': 82 - len(space.rows),
              'status': 'RELAXATION_FEASIBILITY_UNPROVED'}
    if not any(space.signature(unit_h)):
        result['status'] = 'INCONSISTENT_CONSTANT'; return result, {}
    for i in range(82):
        row = [0] * 82; row[i] = 1
        value = constant(space, row)
        if value is not None and value not in (1, 82):
            result.update(status='FORCED_INVALID_OWNER', owner=i, value=value); return result, {}
    projected = {}; inv = pow(a, -1, 83)
    for f in all_forms:
        value = constant(space, f)
        if value is None:
            projected[f] = None; continue
        rank = (k + value) % 83
        p = inv * (rank - b) % 83
        if p >= len(alphabet) or any(f) and rank == k:
            result.update(status='FORCED_INVALID_RANK', rank_value=rank, plaintext_index=p,
                          witness_form=list(f)); return result, {}
        projected[f] = alphabet[p]
    return result, projected


def prepare():
    assert datetime.now(timezone.utc) < DEADLINE
    inputs = []; lib = library(inputs); models = json.loads(load(PACK, inputs))
    snapshot = OUT / 'generated/EXECUTED_SOURCE.py'
    assert not snapshot.exists()
    snapshot.parent.mkdir(parents=True, exist_ok=True); snapshot.write_bytes(Path(__file__).read_bytes())
    records, bulk, side_checks, rank_checks, binding_checks = [], [], 0, 0, 0
    for seed, (aid, alphabet), source, k in zip(range(67300, 67304), ALPHABETS.items(), models[:4],
                                              (0, 20, 62, 82), strict=True):
        rng = random.Random(seed)
        tuples = eligible(len(alphabet)); a, b, _ = rng.choice([t for t in tuples if t[2] == k])
        D = list(range(83)); rng.shuffle(D)
        rankbook = {ch: (a * p + b) % 83 for p, ch in enumerate(alphabet)}
        crib = source['text']; assert len(crib) == 98
        messages, wires, ranks, forms, owners = {}, {}, {}, {}, {}
        z = None
        for i, (name, length) in enumerate(zip(NAMES, LENGTHS, strict=True)):
            content = (crib[24:] + alphabet) * 5; offset = (i * 17) % len(crib)
            text = crib[0] + content[offset:offset + length - 1]
            if i in (0, 1, 2):
                text = crib[:24] + text[24:]
            if i in (6, 7, 8):
                text = crib[0] + alphabet[::-1][:19] + text[20:]
            if i == 0:
                text = crib
            wire, selected, post_first = lib['encrypt'](text, D, k, rankbook)
            assert len(wire) == length and all(x != y for x, y in zip(wire, wire[1:]))
            labels, doubles = lib['rank_forms'](wire)
            other_labels, trace = lib['compile_owners'](wire); assert labels == other_labels
            signs = [1 if post_first.index(c) > k else -1 for c in labels]
            assert sum(signs) == 82 - 2 * k
            assert z is None or signs == z; z = signs
            for t, (f, owner) in enumerate(zip(doubles, trace, strict=True)):
                assert selected[t] == rankbook[text[t]]
                if owner is not None:
                    assert z[owner] == (1 if selected[t] > k else -1); side_checks += 1
                if f is not None:
                    assert sum(x * y for x, y in zip(f, z, strict=True)) == 2 * (selected[t] - k)
                    rank_checks += 1
            receipt = bindings(text, wire, alphabet, a, b, k)
            assert receipt['status'] == 'PARTIAL_BIJECTION'
            assert all(c == -1 or c == D[token] for token, c in enumerate(receipt['token_card']))
            binding_checks += len(text)
            messages[name], wires[name], ranks[name], owners[name] = text, wire, selected, trace
            forms[name] = [None if f is None else lib['field_form'](f) for f in doubles]
        all_forms = {f for values in forms.values() for f in values if f is not None}
        rows, space = system(lib, crib, forms['east1'], owners['east1'], alphabet, a, b, k)
        assert all(sum(x * y for x, y in zip(row, z + [1], strict=True)) % 83 == 0 for row in rows)
        result, projected = analyze(space, all_forms, alphabet, a, b, k)
        assert result['status'] == 'RELAXATION_FEASIBILITY_UNPROVED', result
        totals, longest, arrays = 0, 0, []
        for i, name in enumerate(NAMES):
            chars = [projected.get(f) if f is not None else None for f in forms[name]]
            known = crib if i == 0 else crib[:24] if i in (1, 2) else crib[:1]
            for t, ch in enumerate(known):
                assert chars[t] is None or chars[t] == ch; chars[t] = ch
            assert all(ch is None or ch == actual for ch, actual in zip(chars, messages[name], strict=True))
            spans = [{'start_c': t + 1, 'text': text} for t, text in lib['spans'](chars, MASKS[i])]
            totals += sum(len(s['text']) for s in spans)
            longest = max(longest, max((len(s['text']) for s in spans), default=0))
            arrays.append({'message': name, 'nullable_characters': chars, 'spans': spans})
        useful = totals >= 24 and longest >= 12
        records.append({'seed': seed, 'inventory': aid, 'source': source['id'], 'a': a, 'b': b, 'k': k,
                        'eligible_representatives': len(tuples), 'logical_keys': 2 * len(tuples),
                        'correctness': 'PASS', 'matrix': result,
                        'known_initial_slots': bindings(crib, wires['east1'], alphabet, a, b, k)['known_slots'],
                        'uncribbed_projected_characters': totals, 'longest_uncribbed_span': longest,
                        'usefulness_pass': useful, 'full_or_blind_fitted_gate_credit': 0})
        bulk.append({'seed': seed, 'deck': D, 'rankbook': rankbook, 'plaintexts': messages,
                     'wires': wires, 'systems': rows, 'readings': arrays})
    useful = sum(r['usefulness_pass'] for r in records)
    status = 'PASS' if useful >= 3 else 'FAIL_USEFULNESS_DO_NOT_RUN_EYE'
    bulk_path = OUT / 'generated/PUBLIC_CONTROLS.json.gz'
    bulk_path.write_bytes(gzip.compress(json.dumps(bulk, ensure_ascii=False).encode(), mtime=0))
    save(OUT / 'CONTROL.json', {'status': status, 'timestamp': now(), 'inputs': inputs,
                              'correctness_passes': 4, 'usefulness_passes': useful, 'controls': records,
                              'literal_owner_checks': side_checks, 'literal_repeated_rank_checks': rank_checks,
                              'literal_token_binding_checks': binding_checks, 'depth_count_checks': 36,
                              'full_or_blind_fitted_gate_credit': 0})
    save(OUT / 'PREPARE.json', {'status': status, 'timestamp': now(), 'source_SHA256': sha(Path(__file__).read_bytes()),
                              'actual_cap_seconds': 300, 'source_models': [m['id'] for m in models],
                              'framing': 'c0metadata/c1text/header15carry/commonreset'})
    print((OUT / 'CONTROL.json').read_text(encoding='utf-8'))


def actual():
    assert datetime.now(timezone.utc) < DEADLINE
    prepared = json.loads((OUT / 'PREPARE.json').read_bytes())
    assert prepared['status'] == 'PASS' and prepared['source_SHA256'] == sha(Path(__file__).read_bytes())
    inputs = []; lib = library(inputs); models = json.loads(load(PACK, inputs))
    payload = json.loads(load(WIRE, inputs))['messages']; wires = {name: payload[name]['values'][1:] for name in NAMES}
    assert tuple(map(len, wires.values())) == LENGTHS and all(w[0] == 66 for w in wires.values())
    assert set(c for w in wires.values() for c in w) == set(range(83))
    forms, owners = {}, {}
    for name, wire in wires.items():
        labels, doubles = lib['rank_forms'](wire)
        other, owners[name] = lib['compile_owners'](wire); assert labels == other
        forms[name] = [None if f is None else lib['field_form'](f) for f in doubles]
    all_forms = {f for fs in forms.values() for f in fs if f is not None}
    tuples = {aid: eligible(len(alphabet)) for aid, alphabet in ALPHABETS.items()}
    start = time.monotonic(); rows, readings, survivors, systems, capped = [], [], [], [], False
    for source in models:
        for aid, alphabet in ALPHABETS.items():
            counts = Counter(); fail_positions = Counter(); tried = 0; examples = []
            for a, b, k in tuples[aid]:
                if tried % 256 == 0 and (time.monotonic() - start >= 300 or datetime.now(timezone.utc) >= DEADLINE):
                    capped = True; break
                tried += 1
                binding = bindings(source['text'], wires['east1'], alphabet, a, b, k)
                if binding['status'] != 'PARTIAL_BIJECTION':
                    counts[binding['status']] += 1; fail_positions[binding['at_c']] += 1
                    if len(examples) < 4:
                        examples.append({'a': a, 'b': b, 'k': k, **binding})
                    continue
                equations, space = system(lib, source['text'], forms['east1'], owners['east1'], alphabet, a, b, k)
                result, projected = analyze(space, all_forms, alphabet, a, b, k)
                counts[result['status']] += 1
                systems.append({'source': source['id'], 'inventory': aid, 'a': a, 'b': b, 'k': k,
                                'binding': binding, 'equations': equations, 'analysis': result})
                if result['status'] != 'RELAXATION_FEASIBILITY_UNPROVED':
                    continue
                key_id = f"{source['id']}/{aid}/{a}/{b}/{k}"
                survivors.append({'id': key_id, **result, 'known_slots': binding['known_slots']})
                for i, name in enumerate(NAMES):
                    chars = [projected.get(f) if f is not None else None for f in forms[name]]
                    known = source['text'] if i == 0 else source['text'][:24] if i in (1, 2) else source['text'][:1]
                    for t, ch in enumerate(known):
                        assert chars[t] is None or chars[t] == ch; chars[t] = ch
                    spans = [{'start_c': t + 1, 'text': text} for t, text in lib['spans'](chars, MASKS[i])]
                    readings.append({'id': key_id, 'message': name, 'mask': MASKS[i],
                                     'nullable_characters': chars, 'conditional_spans': spans})
            rows.append({'source': source['id'], 'inventory': aid, 'eligible_representatives': len(tuples[aid]),
                         'tried_representatives': tried, 'logical_keys_tried': 2 * tried,
                         'statuses': dict(counts), 'conflict_at_c': dict(sorted(fail_positions.items())),
                         'examples': examples})
            if capped:
                break
        if capped:
            break
    save(OUT / 'TRIALS.json', rows)
    spans = sorted({span['text'] for r in readings for span in r['conditional_spans']})
    save(OUT / 'READING_SPANS.json', spans)
    bulk = OUT / 'generated/SYSTEMS_READINGS.json.gz'
    bulk.write_bytes(gzip.compress(json.dumps({'systems': systems, 'readings': readings}, ensure_ascii=False).encode(), mtime=0))
    save(OUT / 'RESULT.json', {'status': 'CAPPED_INCOMPLETE' if capped else 'READING_PENDING' if readings else 'NO_SURVIVOR',
                             'timestamp': now(), 'elapsed_seconds': time.monotonic() - start, 'inputs': inputs,
                             'source_inventory_rows': len(rows), 'tried_representatives': sum(r['tried_representatives'] for r in rows),
                             'logical_keys_tried': sum(r['logical_keys_tried'] for r in rows),
                             'survivors': survivors, 'reading_arrays': len(readings), 'distinct_spans': len(spans),
                             'full_or_blind_fitted_gate_credit': 0, 'no_holdout_claim': True})
    print((OUT / 'RESULT.json').read_text(encoding='utf-8'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('mode', choices=('prepare', 'actual'))
    mode = parser.parse_args().mode
    prepare() if mode == 'prepare' else actual()
