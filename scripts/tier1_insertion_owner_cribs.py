#!/usr/bin/env python3
"""66: first-occurrence sign-owner equalities plus exact F83 rank projection.

No signs, rank palette, initial order or unknown plaintext completion fitted.
"""
import argparse
import ast
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import random
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_insertion_owner_20261016'
LIB = 'scripts/tier1_insertion_crib_projection.py'
PACK = 'results/tier1_tablet_affine_20261016/generated/MODELS.json'
WIRE = 'data/derived/messages.json'
PINS = {LIB: '860942dc27594210cdc06cd8a96634b7d5aae0ce8871ebe63dc3f87ab88d4208',
        PACK: 'd6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86',
        WIRE: 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
ALPHABETS = {'EN27': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'FI30': 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ',
             'EN31': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?', 'FI34': 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ .,!?'}
NAMES = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5')
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
MASKS = (98, 24, 24, 15, 15, 15, 15, 20, 20)
DEADLINE = datetime(2026, 10, 16, 12, 40, tzinfo=timezone.utc)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def save(path, value):
    assert not path.exists(), path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode())


def load(path, inputs):
    raw = (ROOT / path).read_bytes(); assert sha(raw) == PINS[path], path
    inputs.append({'path': path, 'bytes': len(raw), 'SHA256': sha(raw)})
    return raw


def library(inputs):
    tree = ast.parse(load(LIB, inputs).decode('utf-8-sig'))
    names = {'rank_forms', 'field_form', 'Homogeneous', 'encrypt', 'spans'}
    selected = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in names]
    assert {n.name for n in selected} == names
    env = {'ZERO82': (0,) * 82}
    exec(compile(ast.fix_missing_locations(ast.Module(body=selected, type_ignores=[])), LIB + ':pure66', 'exec'), env)
    return env


def compile_owners(cipher):
    labels = [c for c in range(83) if c != cipher[0]]
    owners = {c: i for i, c in enumerate(labels)}; owners[cipher[0]] = None
    trace = [None]; previous = cipher[0]
    for c in cipher[1:]:
        if c == previous:
            trace.append(None)
        else:
            selected = owners[c]; assert selected is not None
            trace.append(selected); owners[previous], owners[c] = selected, None
        previous = c
    return labels, trace


def unit(n, i):
    row = [0] * n; row[i] = 1; return row


def system(text, forms, owners, strengthened=True):
    letters = ''.join(sorted(set(text))); index = {ch: i for i, ch in enumerate(letters)}
    n = 82 + len(letters); rows, origins, anchors, nonhold = [], [], {}, set()
    for t, (ch, f, owner) in enumerate(zip(text, forms, owners, strict=True)):
        if f is not None:
            row = list(f) + [0] * len(letters); row[82 + index[ch]] = -1
            rows.append(row); origins.append({'kind': 'REPEATED_RANK', 'at_c': t + 1, 'character': ch})
        if owner is None:
            continue
        nonhold.add(ch)
        if strengthened and ch in anchors and owner != anchors[ch][0]:
            old_owner, old_t = anchors[ch]
            row = unit(n, owner); row[old_owner] -= 1
            rows.append(row); origins.append({'kind': 'SAME_PLAINTEXT_OWNER', 'at_c': t + 1,
                                              'first_at_c': old_t + 1, 'character': ch,
                                              'owners': [owner, old_owner]})
        anchors.setdefault(ch, (owner, t))
    return letters, rows, origins, nonhold


def analyze(lib, letters, rows, nonhold, all_forms):
    n = 82 + len(letters); zero = (0,) * n
    space = lib['Homogeneous'](rows, n)
    result = {'variables': n, 'equations': len(rows), 'rank': len(space.rows),
              'free_dimension': n - len(space.rows), 'status': 'RELAXATION_FEASIBILITY_UNPROVED'}
    for i in range(82):
        target = unit(n, i)
        if space.signature(target) == zero:
            result.update(status='FORCED_ZERO_SIDE', coordinate=i, target=target)
            return result, {}, space
    anchors = {}
    for i, ch in enumerate(letters):
        target = unit(n, 82 + i); signature = space.signature(target)
        if signature == zero and ch in nonhold:
            result.update(status='FORCED_NONHOLD_ZERO', character=ch, target=target)
            return result, {}, space
        if signature in anchors:
            other = anchors[signature]; target[82 + letters.index(other)] -= 1
            result.update(status='FORCED_RANK_COLLISION', characters=[other, ch], target=target)
            return result, {}, space
        anchors[signature] = ch
    projected = {}
    for f in all_forms:
        target = list(f) + [0] * len(letters); signature = space.signature(target)
        if any(f) and signature == zero:
            result.update(status='FORCED_NONPIVOT_ZERO', target=target)
            return result, {}, space
        projected[f] = anchors.get(signature)
    return result, projected, space


def projection(lib, forms, projected, known, mask):
    chars = [projected.get(f) if f is not None else None for f in forms]
    for i, ch in enumerate(known):
        assert chars[i] is None or chars[i] == ch
        chars[i] = ch
    return chars, [{'start_c': at + 1, 'text': text} for at, text in lib['spans'](chars, mask)]


def prepare():
    assert datetime.now(timezone.utc) < DEADLINE
    inputs = []; lib = library(inputs); models = json.loads(load(PACK, inputs))
    snapshot = OUT / 'generated/EXECUTED_SOURCE.py'; assert not snapshot.exists()
    snapshot.parent.mkdir(parents=True, exist_ok=True); snapshot.write_bytes(Path(__file__).read_bytes())
    records, side_checks, rank_checks = [], 0, 0
    for seed, (aid, alphabet), source, k in zip(range(66300, 66304), ALPHABETS.items(), models[:4],
                                              (0, 20, 62, 82), strict=True):
        rng = random.Random(seed); D = list(range(83)); rng.shuffle(D)
        endpoints = [82] if k == 0 else [0] if k == 82 else [0, 82]
        pool = [r for r in range(83) if r != k and r not in endpoints]
        rankbook = dict(zip(alphabet, endpoints + rng.sample(pool, len(alphabet) - len(endpoints)), strict=True))
        crib = source['text']; messages, wires, ranks, owners, forms = {}, {}, {}, {}, {}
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
            wire, selected_ranks, after_first = lib['encrypt'](text, D, k, rankbook)
            labels, doubles = lib['rank_forms'](wire); owner_labels, owner_trace = compile_owners(wire)
            assert labels == owner_labels
            signs = [1 if after_first.index(c) > k else -1 for c in labels]
            assert z is None or signs == z; z = signs
            for t, (f, owner) in enumerate(zip(doubles, owner_trace, strict=True)):
                if owner is not None:
                    assert z[owner] == (1 if selected_ranks[t] > k else -1); side_checks += 1
                if f is not None:
                    assert sum(a * b for a, b in zip(f, z, strict=True)) == 2 * (selected_ranks[t] - k)
                    rank_checks += 1
            messages[name], wires[name], ranks[name], owners[name] = text, wire, selected_ranks, owner_trace
            forms[name] = [None if f is None else lib['field_form'](f) for f in doubles]
        all_forms = set(f for values in forms.values() for f in values if f is not None)
        letters, rows, origins, nonhold = system(crib, forms['east1'], owners['east1'])
        truth = z + [rankbook[ch] - k for ch in letters]
        assert all(sum(x * y for x, y in zip(row, truth, strict=True)) % 83 == 0 for row in rows)
        result, projected, space = analyze(lib, letters, rows, nonhold, all_forms)
        assert result['status'] == 'RELAXATION_FEASIBILITY_UNPROVED'
        totals, longest = 0, 0
        for i, name in enumerate(NAMES):
            known = crib if i == 0 else crib[:24] if i in (1, 2) else crib[:1]
            chars, spans = projection(lib, forms[name], projected, known, MASKS[i])
            assert all(ch is None or ch == expected for ch, expected in zip(chars, messages[name], strict=True))
            totals += sum(len(s['text']) for s in spans)
            longest = max(longest, max((len(s['text']) for s in spans), default=0))
        old_letters, old_rows, _, old_nonhold = system(crib, forms['east1'], owners['east1'], False)
        old_result, _, _ = analyze(lib, old_letters, old_rows, old_nonhold, all_forms)
        useful = totals >= 24 and longest >= 12
        records.append({'seed': seed, 'inventory': aid, 'source': source['id'], 'depth': k,
                        'correctness': 'PASS', 'rank_before_owner_equalities': old_result['rank'],
                        'rank_after_owner_equalities': result['rank'], 'variables': result['variables'],
                        'added_owner_equations': sum(o['kind'] == 'SAME_PLAINTEXT_OWNER' for o in origins),
                        'uncribbed_projected_characters': totals, 'longest_uncribbed_span': longest,
                        'usefulness_pass': useful, 'full_key_or_blind_fitted_gate_credit': 0})
    # Pivot selections have no owner; a first-only hold letter is allowed.
    for text in ('XXXA', 'XAAA'):
        wire, _, _ = lib['encrypt'](text, list(range(83)), 41, {'X': 41, 'A': 0})
        _, owner_trace = compile_owners(wire)
        assert owner_trace[0] is None
        assert all(owner_trace[t] is None for t in range(1, len(wire)) if wire[t] == wire[t - 1])
    useful = sum(r['usefulness_pass'] for r in records)
    status = 'PASS' if useful >= 3 else 'FAIL_USEFULNESS_DO_NOT_RUN_EYE'
    save(OUT / 'CONTROL.json', {'status': status, 'timestamp': now(), 'inputs': inputs,
                              'correctness_passes': 4, 'usefulness_passes': useful, 'controls': records,
                              'literal_side_checks': side_checks, 'literal_repeated_rank_checks': rank_checks,
                              'pivot_toy_cases': 2, 'full_or_blind_fitted_gate_credit': 0})
    save(OUT / 'PREPARE.json', {'status': status, 'timestamp': now(), 'source_SHA256': sha(Path(__file__).read_bytes()),
                              'source_models': [m['id'] for m in models], 'actual_cap_seconds': 300,
                              'framing': 'c0metadata/c1text/header15carry/commonreset'})
    print((OUT / 'CONTROL.json').read_text(encoding='utf-8'))


def actual():
    assert datetime.now(timezone.utc) < DEADLINE
    inputs = []; lib = library(inputs); start = time.monotonic()
    prepared = json.loads((OUT / 'PREPARE.json').read_bytes())
    assert prepared['status'] == 'PASS' and prepared['source_SHA256'] == sha(Path(__file__).read_bytes())
    payload = json.loads(load(WIRE, inputs))['messages']; wires = {n: payload[n]['values'][1:] for n in NAMES}
    assert tuple(map(len, wires.values())) == LENGTHS and all(w[0] == 66 for w in wires.values())
    models = json.loads(load(PACK, inputs)); forms, owners = {}, {}
    for name, wire in wires.items():
        labels, doubles = lib['rank_forms'](wire); owner_labels, owners[name] = compile_owners(wire)
        assert labels == owner_labels
        forms[name] = [None if f is None else lib['field_form'](f) for f in doubles]
    all_forms = set(f for values in forms.values() for f in values if f is not None)
    trials, systems, readings = [], [], []
    for source in models:
        assert time.monotonic() - start < 300 and datetime.now(timezone.utc) < DEADLINE
        text = source['text']; assert len(text) == 98
        letters, rows, origins, nonhold = system(text, forms['east1'], owners['east1'])
        result, projected, space = analyze(lib, letters, rows, nonhold, all_forms)
        row = {'source': source['id'], 'memberships': [a for a, chars in ALPHABETS.items() if set(text) <= set(chars)],
               'letters': letters, 'owner_equations': sum(o['kind'] == 'SAME_PLAINTEXT_OWNER' for o in origins), **result}
        assert len(row['memberships']) == 4
        if projected:
            for i, name in enumerate(NAMES):
                known = text if i == 0 else text[:24] if i in (1, 2) else text[:1]
                chars, spans = projection(lib, forms[name], projected, known, MASKS[i])
                readings.append({'source': source['id'], 'message': name, 'mask': MASKS[i],
                                 'nullable_characters': chars, 'conditional_spans': spans})
        systems.append({'source': source['id'], 'letters': letters, 'rows': rows, 'origins': origins,
                        'nonhold': sorted(nonhold), 'rejection_target': result.get('target')})
        trials.append(row)
    save(OUT / 'TRIALS.json', trials)
    spans = sorted({s['text'] for r in readings for s in r['conditional_spans']})
    save(OUT / 'READING_SPANS.json', spans)
    bulk = OUT / 'generated/SYSTEMS_READINGS.json.gz'; assert not bulk.exists(); bulk.parent.mkdir(parents=True, exist_ok=True)
    bulk.write_bytes(gzip.compress(json.dumps({'systems': systems, 'readings': readings}, ensure_ascii=False).encode(), mtime=0))
    statuses = {s: sum(r['status'] == s for r in trials) for s in sorted({r['status'] for r in trials})}
    save(OUT / 'RESULT.json', {'status': 'READING_PENDING' if readings else 'NO_SURVIVING_RELAXATION',
                             'timestamp': now(), 'elapsed_seconds': time.monotonic() - start, 'inputs': inputs,
                             'source_models': len(trials), 'logical_membership_cases': sum(len(r['memberships']) for r in trials),
                             'statuses': statuses, 'reading_arrays': len(readings), 'distinct_spans': len(spans),
                             'span_characters': sum(map(len, spans)), 'full_or_blind_fitted_gate_credit': 0,
                             'no_holdout_claim': True,
                             'bulk': {'path': str(bulk.relative_to(ROOT)).replace('\\', '/'), 'bytes': bulk.stat().st_size,
                                      'SHA256': sha(bulk.read_bytes())}})
    print((OUT / 'RESULT.json').read_text(encoding='utf-8'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('mode', choices=('prepare', 'actual'))
    (prepare if parser.parse_args().mode == 'prepare' else actual)()
