#!/usr/bin/env python3
"""Tier1 letter-dependent affine83 deck, rank5 crib derivation only."""
import argparse
import collections
import datetime
import gzip
import hashlib
import json
import pathlib
import sys
import time

F = 83
SCRIPT = 'scripts/tier1_small_letter_affine_deck_cribs.py'
PACKET = 'results/small_plaintext_cribs_20261012/'
PINNED = {
 PACKET + 'ALPHABETS.json': (3855, 'a4bca7ad34bee22f81b2f5905991ec0d6e59bcafb54708e40cb179128c009d08'),
 PACKET + 'COMPACT_PREFIXES.json': (289672, '4625a7eb31d2e3cfd492265eca6a5f81995c79846317ba60b57c703d9c86a61f'),
 PACKET + 'RESULT.json': (9460, 'e46f305da3af686d29b114ce4e8a3bf806f5d53265b94dda9d608ffe96cf24c3'),
 PACKET + 'INPUTS.json': (3227, 'd9f19b03cace03c6cc51c842bf885e0009e12cf0b9715e110a44f22e5f22d3fb'),
 PACKET + 'MANIFEST.json': (2103, '676592272a956dc95fd1ebc4b0dbbd770b2cf45355eef8915e97a40f5c9c328f'),
}
OLD01 = 'results/tier1_small_affine_deck_cribs_20261012/run/final/'
HISTORY = {
 OLD01 + 'RESULT.json': (4091, '6872ac5fb1fbcb1d79d9e63d25e802f7932b20e24563ca22dae792e7c909b898'),
 OLD01 + 'INPUTS.json': (2370, '1a514d229d7dbb03b18f6d30ee8cab78305bfc801c379d0fa7fd9abc77518cab'),
}
CONTEXT = ['AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md',
 'notes/SMALL_ALPHABET_DECK_PLAN_20261012.md', 'data/research-map.json']
ORDERS = {'EN27': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'FI30': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ',
          'EN31': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?', 'FI34': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?'}
NAMES = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5']
LENGTHS = [99, 103, 118, 102, 137, 124, 119, 120, 114]
GROUPS = {'G24': ['east1', 'west1', 'east2'], 'G20': ['east4', 'west4', 'east5']}
CANONICAL = 'data/derived/messages.json'
CANONICAL_BYTES = 834847
CANONICAL_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
DEADLINE = datetime.datetime(2026, 10, 14, 18, 45, 18, tzinfo=datetime.timezone.utc)
CAP_SECONDS = 3600
MODEL = {
 'name': 'LETTER_DEPENDENT_AFFINE83_RANK5_ONLY', 'tier': 1, 'field': 83,
 'deck': 'D0(i)=i+rho mod83; common reset,known unit-scale literal numeric card book',
 'action': 'T_p(i)=(r*p+v)*i+(s*p+u); D_next=D_current composed with T_p; emit D_next(0)',
 'key_order': ['rho', 'r', 'v', 's', 'u'],
 'admissibility': 'r,s!=0; a_p=r*p+v and b_p=s*p+u both nonzero for EVERY rank in the selected literal small inventory',
 'frame': 'c0 opaque metadata,preserved only;c1 event0;common reset;header15 plaintext carries into body,no body reset',
 'derivation': 'd_t=c_(t+1)-c_t,t>=1;R_t=d_t/d_(t-1),t>=2;q=u/s. Full linear row[pprev*pcur,pcur,-R_t,pprev,1] RHS R_t*pprev; unknown(r,v,q,w,z)',
 'rank5': 'require consistent rank5;w=r*q,z=v*q;derive s=d1/[(r*p0+v)*(p1+q)],u=s*q,rho=c1-(s*p0+u);check entire crib/all group members',
 'rank_gap': 'consistent rank<5 remains UNKNOWN; nonlinear completion/search forbidden. Rank5 sufficient,not necessary',
 'linear_contradiction': 'inconsistent full lifted system contradicts every key in this declared class;zero observed text gap contradicts nonzero-cut law',
 'inverse': 'A0=1,C0=rho; p=((c-C)/A-u)/s mod83;then C=c,A=A*(r*p+v). Outside-inventory ranks INVALID,never reduced modulo inventory size',
 'numeric_extension': 'invalid rank with nonzero gain may continue only as explicit numeric diagnostic; gain0 makes subsequent inverse unreachable/UNKNOWN,no division by0 or invented state',
 'reencryption': 'ordinary character full/header/carried-body checks only for valid text; extended numeric complete/prefix roundtrips counted separately',
 'r0_scope': 'r=0 outside this selected family. Completed01 covers constant a2..82 over same packet/frame; a1 historical static-width preclusion,zero new credit',
 'old_scope': 'signed30 exponential multiplier update and direct previous-plaintext gain do not exclude this accumulated affine-deck state; no prior negative transfers',
 'no_repeat': 'for valid letters,nonzero a preserves permutation and nonzero b means D(b)!=D(0),so consecutive TEXT outputs differ. No guarantee for opaque c0 boundary',
 'limits': 'narrow declared rank5 screen,not general GAK/family exclusion;no flatness/mod101/author/source-choice claim',
 'evidence': 'identical group openings repeat imposed constraints,not independent plaintext/key confirmation;all nine already exposed,no blind claim',
 'controls': 'four fresh implemented rank5 exactkey/fulltext fixtures plus independent literal83deck composition/inverse and selected mathematical/framing guards',
 'budget': {'seconds': CAP_SECONDS, 'deadline_UTC': '2026-10-14 18:45:18', 'caps': 'remaining supported tuples UNKNOWN_CAP'},
 'launch': 'canonical access only after parent root approval; --launch-approved required in run stage',
 'reading': 'producer does not auto-score/read or claim language; complete outputs handed off for actual reading',
}

def need(ok, why):
    if not ok:
        raise ValueError(why)

def sha(b):
    return hashlib.sha256(b).hexdigest()

def pin(path, b):
    return {'path': str(path).replace('\\', '/'), 'bytes': len(b), 'sha256': sha(b)}

def encode(obj, pretty=True):
    return (json.dumps(obj, ensure_ascii=False, indent=2 if pretty else None,
        separators=None if pretty else (',', ':')) + '\n').encode('utf-8')

def save(out, name, obj, pretty=True):
    b = encode(obj, pretty); (out / name).write_bytes(b); return pin(name, b)

def compressed(out, name, obj):
    raw = encode(obj, False); b = gzip.compress(raw, mtime=0); (out / name).write_bytes(b)
    return {**pin(name, b), 'uncompressed_bytes': len(raw), 'uncompressed_sha256': sha(raw)}

def inv(x):
    need(x % F != 0, 'division by zero forbidden')
    return pow(x % F, -1, F)

def source():
    b = pathlib.Path(__file__).resolve().read_bytes()
    return b, pin(SCRIPT, b)

def key_dict(rho, r, v, s, u):
    return dict(zip(MODEL['key_order'], [x % F for x in (rho, r, v, s, u)]))

def admissible(key, n):
    return (key['r'] != 0 and key['s'] != 0 and
        all((key['r'] * p + key['v']) % F and (key['s'] * p + key['u']) % F for p in range(n)))

def fast_encode(xs, key):
    A, C, ys = 1, key['rho'], []
    for p in xs:
        C = (C + A * (key['s'] * p + key['u'])) % F
        A = A * (key['r'] * p + key['v']) % F
        ys.append(C)
    return ys

def literal_encode(xs, key):
    deck = [(i + key['rho']) % F for i in range(F)]; ys = []
    for p in xs:
        a, b = (key['r'] * p + key['v']) % F, (key['s'] * p + key['u']) % F
        need(a != 0, 'literal permutation gain zero')
        deck = [deck[(a * i + b) % F] for i in range(F)]
        need(len(set(deck)) == F, 'literal deck lost permutation')
        ys.append(deck[0])
    return ys

def literal_inverse(ys, key):
    deck = [(i + key['rho']) % F for i in range(F)]; xs = []
    for c in ys:
        selected = deck.index(c)
        p = (selected - key['u']) * inv(key['s']) % F
        xs.append(p)
        a = (key['r'] * p + key['v']) % F
        need(a != 0, 'literal inverse cannot continue through gain zero')
        deck = [deck[(a * i + key['s'] * p + key['u']) % F] for i in range(F)]
    return xs

def decode(ys, key, alphabet):
    A, C, slots = 1, key['rho'], []
    for t, c in enumerate(ys):
        if A == 0:
            slots.append({'t': t, 'wire_index': t + 1, 'status': 'UNKNOWN_UNREACHABLE_AFTER_ZERO_GAIN',
                'rank': None, 'character': None, 'observed_label': c})
            continue
        p = ((c - C) * inv(A) - key['u']) * inv(key['s']) % F
        a = (key['r'] * p + key['v']) % F
        valid = p < len(alphabet)
        slots.append({'t': t, 'wire_index': t + 1, 'status': 'VALID' if valid else 'INVALID_RANK',
            'rank': p, 'character': alphabet[p] if valid else None, 'observed_label': c,
            'gain': a, 'zero_gain_after_this_event': a == 0})
        C, A = c, A * a % F
    return slots

def linear(rows):
    work = [[x % F for x in row] for row in rows]
    tags = list(range(len(rows))); pivot_cols, pivot_rows = [], []; k = 0
    for col in range(5):
        hit = next((j for j in range(k, len(work)) if work[j][col]), None)
        if hit is None:
            continue
        work[k], work[hit] = work[hit], work[k]; tags[k], tags[hit] = tags[hit], tags[k]
        factor = inv(work[k][col]); work[k] = [x * factor % F for x in work[k]]
        for j in range(len(work)):
            if j != k:
                factor = work[j][col]
                work[j] = [(x - factor * y) % F for x, y in zip(work[j], work[k])]
        pivot_cols.append(col); pivot_rows.append(tags[k]); k += 1
    consistent = not any(all(x == 0 for x in row[:5]) and row[5] for row in work)
    return {'rank': k, 'augmented_rank': k if consistent else k + 1, 'consistent': consistent,
        'pivots': pivot_cols, 'basis_row_indices': pivot_rows,
        'solution': [work[j][5] for j in range(5)] if consistent and k == 5 else None,
        'reduced_system': work}

def lift_key(solution, xs, ys, n):
    r, v, q, w, z = solution
    if w != r * q % F or z != v * q % F:
        return {'status': 'CONTRADICT_NONLINEAR_LIFT', 'lift': solution}
    if r == 0:
        return {'status': 'OUTSIDE_R_ZERO_PRIOR_SLICE', 'lift': solution}
    denominator = (r * xs[0] + v) * (xs[1] + q) % F
    if denominator == 0:
        return {'status': 'CONTRADICT_ZERO_RECOVERY_DENOMINATOR', 'lift': solution}
    s = (ys[1] - ys[0]) * inv(denominator) % F; u = s * q % F
    key = key_dict(ys[0] - s * xs[0] - u, r, v, s, u)
    if not admissible(key, n):
        return {'status': 'CONTRADICT_ALL_LETTER_ADMISSIBILITY', 'lift': solution, 'derived_key': key}
    if fast_encode(xs, key) != ys:
        return {'status': 'CONTRADICT_WHOLE_CRIB', 'lift': solution, 'derived_key': key}
    return {'status': 'CRIB_FIT', 'lift': solution, 'key': key}

def derive(xs, ys, n):
    need(len(xs) == len(ys), 'crib length mismatch')
    if len(xs) < 2:
        return {'status': 'UNKNOWN_TOO_SHORT', 'rank': 0, 'equation_count': 0}
    d = [None] + [(ys[t] - ys[t - 1]) % F for t in range(1, len(ys))]
    if any(x == 0 for x in d[1:]):
        return {'status': 'CONTRADICT_ZERO_TEXT_GAP', 'equation_count': 0}
    rows = []
    for t in range(2, len(xs)):
        ratio = d[t] * inv(d[t - 1]) % F
        x, y = xs[t - 1], xs[t]
        rows.append([x * y % F, y, -ratio % F, x, 1, ratio * x % F])
    solved = linear(rows)
    result = {'rank': solved['rank'], 'augmented_rank': solved['augmented_rank'],
        'equation_count': len(rows), 'basis_ratio_t': [i + 2 for i in solved['basis_row_indices']], 'linear_rows': rows}
    if not solved['consistent']:
        return {**result, 'status': 'CONTRADICT_LINEAR_SYSTEM'}
    if solved['rank'] < 5:
        return {**result, 'status': 'UNKNOWN_RANK_DEFICIENT', 'missing_lift_dimensions': 5 - solved['rank'],
            'reduced_system': solved['reduced_system'], 'nonlinear_completion_performed': False}
    return {**result, **lift_key(solved['solution'], xs, ys, n)}

def char_encode(text, key, alphabet, metadata):
    need(all(c in alphabet for c in text), 'unsupported character in ordinary reencryption')
    xs = [alphabet.index(c) for c in text]
    need(admissible(key, len(alphabet)), 'inadmissible ordinary key')
    return [metadata] + fast_encode(xs, key)

def canonical_schema(doc, expected_lengths=None):
    need(isinstance(doc, dict) and isinstance(doc.get('messages'), dict), 'canonical messages dictionary missing')
    records = doc['messages']; need(set(records) == set(NAMES), 'canonical nine message keys')
    result = {}
    for i, name in enumerate(NAMES):
        record = records[name]
        need(isinstance(record, dict) and isinstance(record.get('values'), list), 'canonical record.values list')
        values = record['values']
        need(all(type(x) is int and 0 <= x < F for x in values), 'canonical literal integer labels')
        if expected_lengths is not None:
            need(len(values) == expected_lengths[i], 'canonical known message length')
        result[name] = values
    return result

def controls():
    fixtures = [
      ('EN27', key_dict(5, 3, 1, 4, 8), 'THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG', 7),
      ('FI30', key_dict(29, 4, 2, 6, 18), 'Y\u00d6LL\u00c4 NOITA ETSII VANHAA SALAISUUTTA', 24),
      ('EN31', key_dict(61, 6, 1, 8, 32), 'OPEN THE DOOR, THEN READ THIS SECRET!', 40),
      ('FI34', key_dict(74, 8, 2, 9, 45), 'MISS\u00c4 ON SALAISUUS? LUE T\u00c4M\u00c4 VIESTI, ETSIJ\u00c4!', 80),
    ]
    exact, guards, independent_cells = [], [], 0
    for name, planted, text, metadata in fixtures:
        alphabet = ORDERS[name]; xs = [alphabet.index(c) for c in text]
        need(admissible(planted, 34), 'fresh planted key full34letter admissibility')
        labels = literal_encode(xs, planted)
        need(labels == fast_encode(xs, planted), 'independent literal composition versus state formula')
        fit = derive(xs[:24], labels[:24], len(alphabet))
        need(fit['status'] == 'CRIB_FIT' and fit['rank'] == 5 and fit['key'] == planted, 'fresh exact key recovery')
        need(literal_inverse(labels, fit['key']) == xs, 'independent literal inverse')
        slots = decode(labels, fit['key'], alphabet)
        need([slot['rank'] for slot in slots] == xs and all(slot['status'] == 'VALID' for slot in slots), 'fresh exact full plaintext')
        full = ''.join(slot['character'] for slot in slots)
        need(full == text and char_encode(full, fit['key'], alphabet, metadata) == [metadata] + labels, 'ordinary fulltext reencryption')
        need(fast_encode(xs[15:], planted) != labels[15:], 'body reset differs from carry witness')
        altered_meta = (metadata + 11) % F
        need(char_encode(full, planted, alphabet, altered_meta)[1:] == labels, 'c0 metadata does not enter state')
        # Independent full83-card action arrays for every one of34 possible letters.
        for p in range(34):
            a = (planted['r'] * p + planted['v']) % F; b = (planted['s'] * p + planted['u']) % F
            before = [(17 * i + planted['rho']) % F for i in range(F)]
            after = [before[(a * i + b) % F] for i in range(F)]
            expected = [(17 * a * i + planted['rho'] + 17 * b) % F for i in range(F)]
            need(after == expected and len(set(after)) == F and after[0] != before[0], 'independent allposition action/norepeat')
            recovered_p = (before.index(after[0]) - planted['u']) * inv(planted['s']) % F
            need(recovered_p == p, 'independent selectedposition letter inverse')
            independent_cells += F
        exact.append({'id': 'FRESH%02d' % (len(exact) + 1), 'inventory': name, 'planted_key': planted,
            'recovered_key': fit['key'], 'rank': fit['rank'], 'known_crib_length': 24,
            'full_text': text, 'full_length': len(text), 'full_UTF8_sha256': sha(text.encode('utf-8')),
            'cipher_labels': labels, 'basis_ratio_t': fit['basis_ratio_t'], 'status': 'PASS',
            'body_carry_differs_from_reset': True, 'metadata_passthrough_only': True})
    planted = fixtures[0][1]; alphabet = ORDERS['EN27']
    for n in [0, 1, 2, 6]:
        xs = [4] * n; fit = derive(xs, literal_encode(xs, planted), len(alphabet))
        need(fit['status'].startswith('UNKNOWN') and fit.get('rank', 0) < 5, 'short/constant identification gap')
    guards.append({'test': 'empty,singleton,short6,constant rank gaps remain UNKNOWN,no free-value fill', 'status': 'PASS'})
    inconsistent = linear([[1, 0, 0, 0, 0, 0], [1, 0, 0, 0, 0, 1]])
    need(not inconsistent['consistent'] and inconsistent['augmented_rank'] > inconsistent['rank'], 'full linear inconsistency')
    guards.append({'test': 'full augmented inconsistency detected independently of rank5', 'status': 'PASS'})
    xs = [0, 1]; ys = fast_encode(xs, planted)
    q = planted['u'] * inv(planted['s']) % F
    incompatible = [planted['r'], planted['v'], q, (planted['r'] * q + 1) % F, planted['v'] * q % F]
    need(lift_key(incompatible, xs, ys, 27)['status'] == 'CONTRADICT_NONLINEAR_LIFT', 'nonlinear lift check')
    need(lift_key([3, 1, 82, 80, 82], [0, 1], ys, 27)['status'] == 'CONTRADICT_ZERO_RECOVERY_DENOMINATOR', 'recovery denominator zero')
    guards.append({'test': 'nonlinear rq/vq compatibility and zero recovery denominator guarded', 'status': 'PASS'})
    widened = key_dict(5, 8, 1, 4, 8)
    need(admissible(widened, 27) and not admissible(widened, 34), 'unused letter gain zero must reject')
    cut_zero = key_dict(5, 3, 1, 1, 56)
    need(not admissible(cut_zero, 34) and not admissible(key_dict(5, 0, 2, 4, 8), 27), 'allletter cuts/r0 outside')
    guards.append({'test': 'allvalidletter admissibility includes uncribbed letters; zero cuts and r0 excluded', 'status': 'PASS'})
    # INVALID rank27 must not wrap into EN27; a zero gain outside that inventory stops further inverses.
    numeric = [27, 1, 2]; labels = fast_encode(numeric, planted)
    invalid = decode(labels, planted, alphabet)
    need(invalid[0]['rank'] == 27 and invalid[0]['status'] == 'INVALID_RANK' and invalid[0]['character'] is None
        and [s['rank'] for s in invalid] == numeric, 'invalid rank kept,not modulo27')
    zero_gain_rank = (-planted['v'] * inv(planted['r'])) % F
    first = fast_encode([zero_gain_rank], planted)[0]
    unreachable = decode([first, 11, 13], planted, alphabet)
    need(unreachable[0]['rank'] == zero_gain_rank and unreachable[0]['gain'] == 0
        and all(s['rank'] is None and s['status'].startswith('UNKNOWN_UNREACHABLE') for s in unreachable[1:]), 'unreachable tail after gain zero')
    guards.append({'test': 'invalid numeric extension distinct from character text; gain0 leaves two retained UNKNOWNtail slots', 'status': 'PASS'})
    need(derive([0, 1, 2], [4, 4, 5], 27)['status'] == 'CONTRADICT_ZERO_TEXT_GAP', 'zero observed gap rejected')
    try:
        inv(0)
    except ValueError:
        pass
    else:
        raise ValueError('inverse0 must stop')
    guards.append({'test': 'zero text gap and zero-field inverse handled without division/state invention', 'status': 'PASS'})
    x = [alphabet.index(c) for c in fixtures[0][2]]; y = literal_encode(x, planted)
    bad = y[:24]; bad[8] = (bad[8] + 1) % F
    need(derive(x[:24], bad, 27)['status'] != 'CRIB_FIT', 'corrupted complete crib must not fit')
    guards.append({'test': 'single-label corruption rejects the full known crib', 'status': 'PASS'})
    valid_doc = {'messages': {name: {'values': [0, 1]} for name in NAMES}}
    need(canonical_schema(valid_doc) == {name: [0, 1] for name in NAMES}, 'canonical dictionary/list parser')
    for invalid_doc in [{'message': {}}, {'messages': {}},
            {'messages': {name: {'values': [False, 1]} for name in NAMES}},
            {'messages': {name: {'values': [0, 83]} for name in NAMES}}]:
        try:
            canonical_schema(invalid_doc)
        except ValueError:
            pass
        else:
            raise ValueError('malformed schema/label must stop')
    guards.append({'test': 'canonical schema/integer/range controls without canonical file access', 'status': 'PASS'})
    return {'schema': 'small_letter_affine_controls_v1', 'status': 'PASS',
        'fresh_exact_key_fulltext_recoveries': len(exact), 'fresh_cases': exact,
        'guard_cases': guards, 'independent_full_deck_action_cells': independent_cells,
        'math_preflight_examples_reused': False, 'canonical_accesses': 0, 'key_fit_optimizer': False,
        'blindness_claim': False, 'known-key tests are not a fitted-key campaign': True}

def read_pinned(root, paths):
    docs, pins, raw = {}, [], {}
    for path, (size, digest) in paths.items():
        b = (root / path).read_bytes()
        need(len(b) == size and sha(b) == digest, 'pinned input mismatch: ' + path)
        docs[path] = json.loads(b); pins.append(pin(path, b)); raw[path] = b
    return docs, pins, raw

def prepare(root, out):
    need(not out.exists(), 'prepare needs fresh --out')
    context = []
    for path in CONTEXT:
        b = (root / path).read_bytes(); context.append({'pin': pin(path, b), 'raw_UTF8_text': b.decode('utf-8')})
    need('Treat83 as deck size/card positions' in context[0]['raw_UTF8_text'], 'authoritative primary --root required')
    need('Selected small screen03' in context[2]['raw_UTF8_text'], 'root ledger must record scope before preparation')
    out.mkdir(parents=True); (out / 'generated').mkdir()
    raw_source, executed = source(); (out / 'generated/EXECUTED_SOURCE.py').write_bytes(raw_source)
    context_pin = compressed(out, 'generated/CONTEXT_SNAPSHOTS.json.gz', context)
    try:
        tested = controls()
    except Exception as error:
        save(out, 'FAILED_PREPARATION.json', {'stage': 'controls', 'error_type': type(error).__name__,
            'error': str(error), 'source': executed, 'canonical_accesses': 0})
        raise
    save(out, 'CONTROLS.json', tested)
    docs, packet_pins, raw = read_pinned(root, PINNED)
    alphabets = docs[PACKET + 'ALPHABETS.json']['inventories']
    need({a['id']: a['characters'] for a in alphabets} == ORDERS, 'exact four inventory orders')
    packet = docs[PACKET + 'COMPACT_PREFIXES.json']; hypotheses = packet['hypotheses']
    need(len(hypotheses) == len({(h['group'], h['text']) for h in hypotheses}) == 219, 'exact unique source packet')
    eligibility = collections.Counter()
    for h in hypotheses:
        need(h['group'] in GROUPS and h['members'] == GROUPS[h['group']] and len(h['text']) == h['length'], 'source schema/group/length')
        actual = [name for name, chars in ORDERS.items() if all(c in chars for c in h['text'])]
        need(actual == h['eligible_inventory_ids'], 'source eligibility must agree without repair')
        eligibility.update(actual)
    need(dict(eligibility) == {'EN27': 99, 'FI30': 145, 'EN31': 130, 'FI34': 188}, 'exact source eligibility counts')
    snapshots = []
    for i, (path, b) in enumerate(raw.items()):
        name = 'generated/INPUT_%02d_%s' % (i, pathlib.Path(path).name)
        (out / name).write_bytes(b); snapshots.append({**pin(name, b), 'original_path': path})
    hist, history_pins, _ = read_pinned(root, HISTORY)
    need(hist[OLD01 + 'RESULT.json']['counts']['crib_fit_branches'] == 0, 'screen01 complete r0 overlap receipt')
    save(out, 'MODEL.json', MODEL)
    save(out, 'INPUTS.json', {'schema': 'small_letter_affine_inputs_v1', 'primary_root': str(root),
        'packet_pins': packet_pins, 'packet_snapshots': snapshots, 'prior01_metadata_pins': history_pins,
        'prior01_assumptions': hist[OLD01 + 'RESULT.json']['assumptions'],
        'context_pins': [c['pin'] for c in context], 'raw_context': context_pin, 'executed_source': executed,
        'canonical_expected_pin': {'path': CANONICAL, 'bytes': CANONICAL_BYTES, 'sha256': CANONICAL_SHA},
        'canonical_accesses': 0, 'all_nine_previously_exposed': True,
        'dependencies': {'Python': '3.9+ standard library', 'runtime': sys.version, 'seeds': 'none,deterministic algebra'},
        'forbidden_accesses': 'no private/truth/scratch/broad search,old code import/exec,source fetch/login/download'})
    save(out, 'READY.json', {'schema': 'small_letter_affine_ready_v1', 'status': 'CONTROLS_PASS_AWAIT_ROOT_LAUNCH',
        'executed_source': executed, 'fresh_controls': 4, 'nominal_source_inventory_tuples': 876,
        'supported_source_inventory_tuples': sum(eligibility.values()), 'unsupported': 876 - sum(eligibility.values()),
        'canonical_accesses': 0, 'source_unchanged': True, 'actual_runs': 0})
    commands = ('Python3.9+ standard library,no seed. Mandatory primary --root.\n'
        'Fresh prepare:\npython scripts/tier1_small_letter_affine_deck_cribs.py --root . --out results/tier1_small_letter_affine_deck_cribs_FRESH --stage prepare\n'
        'Only after explicit root launch approval:\npython scripts/tier1_small_letter_affine_deck_cribs.py --root . --out results/tier1_small_letter_affine_deck_cribs_FRESH --stage run --launch-approved\n'
        'Verify saved artifact bytes/data without original/canonical input reread:\npython scripts/tier1_small_letter_affine_deck_cribs.py --out results/tier1_small_letter_affine_deck_cribs_20261012 --stage verify\n')
    (out / 'COMMANDS.md').write_bytes(commands.encode('utf-8'))
    write_manifest(out, 'prepared')
    print(json.dumps({'stage': 'prepare', 'status': 'CONTROLS_PASS_AWAIT_ROOT_LAUNCH', 'source': executed,
        'nominal': 876, 'supported': 562, 'unsupported': 314, 'canonical_accesses': 0,
        'manifest': pin('MANIFEST.json', (out / 'MANIFEST.json').read_bytes())}))

def saved_inputs(out):
    receipt = json.loads((out / 'INPUTS.json').read_bytes()); docs = {}
    for snap in receipt['packet_snapshots']:
        b = (out / snap['path']).read_bytes()
        need(len(b) == snap['bytes'] and sha(b) == snap['sha256'], 'prepared snapshot mismatch')
        docs[snap['original_path']] = json.loads(b)
    return receipt, docs

def rendered(slots):
    return ''.join(s['character'] if s['status'] == 'VALID' else
        ('[INVALID:%d]' % s['rank'] if s['rank'] is not None else '[UNKNOWN]') for s in slots)

def prediction(wire, key, alphabet, key_id, message):
    slots = decode(wire[1:], key, alphabet); all_valid = all(s['status'] == 'VALID' for s in slots)
    known = []
    for s in slots:
        if s['rank'] is None:
            break
        known.append(s['rank'])
    numeric_prefix_ok = fast_encode(known, key) == wire[1:1 + len(known)]
    numeric_full_ok = len(known) == len(slots) and numeric_prefix_ok
    valid_header = all(s['status'] == 'VALID' for s in slots[:15])
    ordinary_header = valid_header and char_encode(rendered(slots[:15]), key, alphabet, wire[0])[1:] == wire[1:16]
    ordinary_full = all_valid and char_encode(rendered(slots), key, alphabet, wire[0]) == wire
    ordinary_body = ordinary_full and char_encode(rendered(slots), key, alphabet, wire[0])[16:] == wire[16:]
    return {'id': key_id + '/' + message, 'message': message, 'key_id': key_id,
        'metadata_label': wire[0], 'metadata_plaintext_credit': 0, 'text_slot_count': len(slots),
        'valid_slots': sum(s['status'] == 'VALID' for s in slots),
        'invalid_slots': sum(s['status'] == 'INVALID_RANK' for s in slots),
        'unknown_slots': sum(s['rank'] is None for s in slots), 'full_text': rendered(slots),
        'header15_text': rendered(slots[:15]), 'body_carry_text': rendered(slots[15:]),
        'text_UTF8_sha256': sha(rendered(slots).encode('utf-8')), 'slots': slots,
        'ordinary_full_reencryption': ordinary_full, 'ordinary_header15_reencryption': ordinary_header,
        'ordinary_carried_body_reencryption': ordinary_body,
        'numeric_complete_roundtrip': numeric_full_ok, 'numeric_known_prefix_roundtrip': numeric_prefix_ok,
        'numeric_known_prefix_length': len(known), 'numeric_is_not_ordinary_plaintext': not all_valid,
        'manually_read': False, 'coherent_language_claim': False}

def run(root, out, approved):
    need(approved, 'root launch approval must be supplied before canonical access')
    need((out / 'READY.json').exists() and not (out / 'RESULT.json').exists(), 'exactly one actual run after ready')
    ready = json.loads((out / 'READY.json').read_bytes()); raw_source, executed = source()
    need(ready['status'] == 'CONTROLS_PASS_AWAIT_ROOT_LAUNCH' and ready['executed_source'] == executed
        and (out / 'generated/EXECUTED_SOURCE.py').read_bytes() == raw_source, 'source changed after controls')
    receipt, docs = saved_inputs(out); need(receipt['primary_root'] == str(root), 'primary root changed')
    verify(out, announce=False)
    need(datetime.datetime.now(datetime.timezone.utc) < DEADLINE, 'hard deadline reached before canonical launch')
    prepared_manifest = (out / 'MANIFEST.json').read_bytes()
    (out / 'generated/PREPARE_MANIFEST.json').write_bytes(prepared_manifest)
    started = time.monotonic(); launch_utc = datetime.datetime.now(datetime.timezone.utc).isoformat()
    raw_canonical = (root / CANONICAL).read_bytes()
    need(len(raw_canonical) == CANONICAL_BYTES and sha(raw_canonical) == CANONICAL_SHA, 'canonical raw pin mismatch,do not repin')
    messages = canonical_schema(json.loads(raw_canonical), LENGTHS)
    (out / 'generated/CANONICAL_SNAPSHOT.json').write_bytes(raw_canonical)
    packet = docs[PACKET + 'COMPACT_PREFIXES.json']
    for group, names in GROUPS.items():
        cap = 24 if group == 'G24' else 20
        need(all(messages[n][1:1 + cap] == messages[names[0]][1:1 + cap] for n in names), 'known common raw prefix geometry')
    tuples, keys, by_key = [], [], {}
    for h in packet['hypotheses']:
        for name, alphabet in ORDERS.items():
            row = {'id': h['id'] + '/' + name, 'hypothesis_id': h['id'], 'group': h['group'],
                'text': h['text'], 'length': h['length'], 'inventory_id': name,
                'source_origin_ids': [o['id'] for o in h['origins']], 'new_actual_check': False}
            absent = sorted(set(h['text']) - set(alphabet))
            if absent:
                row.update(status='UNSUPPORTED_SOURCE', unsupported_characters=absent)
                tuples.append(row); continue
            if time.monotonic() - started >= CAP_SECONDS or datetime.datetime.now(datetime.timezone.utc) >= DEADLINE:
                row.update(status='UNKNOWN_CAP'); tuples.append(row); continue
            xs = [alphabet.index(c) for c in h['text']]; members = GROUPS[h['group']]
            ys = messages[members[0]][1:1 + len(xs)]
            derived = derive(xs, ys, len(alphabet)); row.update(derived); row['new_actual_check'] = True
            if row['status'] == 'CRIB_FIT':
                key = row['key']; encoded = literal_encode(xs, key)
                group_ok = all(encoded == messages[m][1:1 + len(xs)] for m in members)
                row['group_members_checked'] = members; row['group_crib_events_checked'] = len(xs) * len(members)
                row['shared_member_checks_are_not_independent_confirmation'] = True
                if not group_ok:
                    row['status'] = 'CONTRADICT_GROUP_CRIB'
                else:
                    identity = (name,) + tuple(key[k] for k in MODEL['key_order'])
                    if identity not in by_key:
                        item = {'id': 'LAK%04d' % (len(keys) + 1), 'inventory_id': name, 'key': key,
                            'crib_tuple_ids': [], 'character_actions': [
                                {'character': c, 'rank': p, 'gain': (key['r'] * p + key['v']) % F,
                                 'cut': (key['s'] * p + key['u']) % F} for p, c in enumerate(alphabet)]}
                        keys.append(item); by_key[identity] = item
                    by_key[identity]['crib_tuple_ids'].append(row['id']); row['key_id'] = by_key[identity]['id']
            tuples.append(row)
    outputs = []
    for item in keys:
        for message in NAMES:
            outputs.append(prediction(messages[message], item['key'], ORDERS[item['inventory_id']], item['id'], message))
    counts = {'nominal_source_inventory_tuples': len(tuples), 'status_counts': dict(collections.Counter(t['status'] for t in tuples)),
        'new_actual_eligible_checks': sum(t['new_actual_check'] for t in tuples),
        'supported_source_inventory_tuples': 562, 'unsupported_source_inventory_tuples': 314,
        'consistent_rank_deficient_UNKNOWN': sum(t['status'] == 'UNKNOWN_RANK_DEFICIENT' for t in tuples),
        'capped_UNKNOWN': sum(t['status'] == 'UNKNOWN_CAP' for t in tuples),
        'rank5_crib_fit_tuples': sum(t['status'] == 'CRIB_FIT' for t in tuples), 'unique_complete_keys': len(keys),
        'complete_key_alias_tuples': sum(t['status'] == 'CRIB_FIT' for t in tuples) - len(keys),
        'lifted_equations': sum(t.get('equation_count', 0) for t in tuples),
        'group_crib_events_checked': sum(t.get('group_crib_events_checked', 0) for t in tuples),
        'full_outputs_generated': len(outputs),
        'ordinary_full_reencryptions': sum(o['ordinary_full_reencryption'] for o in outputs),
        'ordinary_header15_reencryptions': sum(o['ordinary_header15_reencryption'] for o in outputs),
        'ordinary_carried_body_reencryptions': sum(o['ordinary_carried_body_reencryption'] for o in outputs),
        'numeric_complete_roundtrips': sum(o['numeric_complete_roundtrip'] for o in outputs),
        'numeric_known_prefix_roundtrips': sum(o['numeric_known_prefix_roundtrip'] for o in outputs),
        'output_valid_slots': sum(o['valid_slots'] for o in outputs), 'output_invalid_slots': sum(o['invalid_slots'] for o in outputs),
        'output_unknown_slots': sum(o['unknown_slots'] for o in outputs), 'reading_credit': 0, 'unread_outputs': len(outputs),
        'prior_r0_new_branches': 0, 'prior_negative_reuses': 0, 'actual_runs': 1, 'canonical_reads': 1,
        'blindness_claim': False}
    need(len(tuples) == 876 and sum(t['status'] == 'UNSUPPORTED_SOURCE' for t in tuples) == 314, 'complete tuple accounting')
    trial_pin = compressed(out, 'generated/KEY_TRIAL_ROWS.json.gz', tuples)
    output_pin = compressed(out, 'generated/OUTPUTS.json.gz', outputs)
    keys_pin = save(out, 'KEYS.json', {'schema': 'small_letter_affine_keys_v1', 'key_order': MODEL['key_order'], 'keys': keys})
    summary = ['id\\tinventory\\tgroup\\tstatus\\trank\\tkey\\n']
    summary.extend('%s\\t%s\\t%s\\t%s\\t%s\\t%s\\n' % (t['hypothesis_id'], t['inventory_id'], t['group'],
        t['status'], t.get('rank', ''), t.get('key_id', '')) for t in tuples)
    (out / 'KEY_TRIAL_ROWS.tsv').write_bytes(''.join(summary).encode('utf-8'))
    save(out, 'ACCOUNTING.json', {'schema': 'small_letter_affine_accounting_v1', 'counts': counts,
        'by_inventory': {name: dict(collections.Counter(t['status'] for t in tuples if t['inventory_id'] == name)) for name in ORDERS},
        'rank_distribution': dict(collections.Counter(t.get('rank') for t in tuples if t['new_actual_check'])),
        'UNKNOWN_tuples': [{'id': t['id'], 'rank': t.get('rank'), 'status': t['status']} for t in tuples if t['status'].startswith('UNKNOWN')],
        'trial_rows': trial_pin, 'independence': 'repeated shared groups and source/key aliases are not fresh independent constraints'})
    save(out, 'READING.json', {'schema': 'small_letter_affine_reading_v1', 'status': 'NEEDS_READING_HANDOFF' if outputs else 'NO_OUTPUTS_ZERO_READING',
        'generated_outputs': len(outputs), 'read_outputs': 0, 'reading_credit': 0, 'coherent_outputs': None if outputs else 0,
        'unread_output_ids': [o['id'] for o in outputs], 'output_pin': output_pin,
        'limits': 'no automatic language claim; invalid numeric ranks and UNKNOWN tails are not plaintext'})
    status = ('CRIB_HITS_NEED_READING' if keys else
        'NOTHING_RANK5_KEYS_UNCLEAR_RANK_GAPS' if counts['consistent_rank_deficient_UNKNOWN'] or counts['capped_UNKNOWN'] else 'NOTHING')
    save(out, 'RESULT.json', {'schema': 'small_letter_affine_result_v1', 'status': status, 'is_SIGNAL': False,
        'model': MODEL, 'counts': counts, 'executed_source': executed, 'source_unchanged_after_controls_canonical': source()[1] == executed,
        'canonical': pin(CANONICAL, raw_canonical), 'launch_UTC': launch_utc, 'elapsed_seconds': time.monotonic() - started,
        'root_launch_approved': True, 'reading_handoff': bool(outputs), 'keys': keys_pin,
        'output_pin': output_pin, 'trial_pin': trial_pin,
        'scope': 'only exact inventory/crib/model/reset tuples; consistent rank gaps UNKNOWN,not arbitrary-family exclusion'})
    write_manifest(out, 'actual_complete')
    print(json.dumps({'stage': 'run', 'status': status, 'counts': counts, 'source': executed,
        'manifest': pin('MANIFEST.json', (out / 'MANIFEST.json').read_bytes()), 'needs_reading': bool(outputs)}))

def write_manifest(out, stage):
    names = ['MODEL.json', 'CONTROLS.json', 'INPUTS.json', 'READY.json', 'COMMANDS.md',
        'generated/EXECUTED_SOURCE.py', 'generated/CONTEXT_SNAPSHOTS.json.gz']
    receipt = json.loads((out / 'INPUTS.json').read_bytes())
    names.extend(s['path'] for s in receipt['packet_snapshots'])
    if stage == 'actual_complete':
        names += ['KEYS.json', 'KEY_TRIAL_ROWS.tsv', 'ACCOUNTING.json', 'READING.json', 'RESULT.json',
            'generated/PREPARE_MANIFEST.json', 'generated/CANONICAL_SNAPSHOT.json',
            'generated/KEY_TRIAL_ROWS.json.gz', 'generated/OUTPUTS.json.gz']
    files = []
    for name in names:
        b = (out / name).read_bytes(); item = pin(name, b)
        if name.endswith('.gz'):
            raw = gzip.decompress(b); item.update(uncompressed_bytes=len(raw), uncompressed_sha256=sha(raw))
        files.append(item)
    save(out, 'MANIFEST.json', {'schema': 'small_letter_affine_raw_manifest_v1', 'stage': stage,
        'algorithm': 'SHA256 raw bytes; gzip raw and decoded payload pins', 'files': files,
        'source': source()[1], 'manifest_self_pin': 'reported externally,not recursive', 'regeneration': 'COMMANDS.md fresh --out'})

def verify(out, announce=True):
    b = (out / 'MANIFEST.json').read_bytes(); manifest = json.loads(b)
    for item in manifest['files']:
        p = out / item['path']; need(p.resolve().is_relative_to(out.resolve()), 'unsafe manifest path')
        raw = p.read_bytes(); need(len(raw) == item['bytes'] and sha(raw) == item['sha256'], 'manifest mismatch: ' + item['path'])
        if 'uncompressed_sha256' in item:
            payload = gzip.decompress(raw)
            need(len(payload) == item['uncompressed_bytes'] and sha(payload) == item['uncompressed_sha256'], 'gzip payload mismatch')
    need((out / 'generated/EXECUTED_SOURCE.py').read_bytes() == pathlib.Path(__file__).resolve().read_bytes(), 'saved source differs')
    if manifest['stage'] == 'actual_complete':
        result = json.loads((out / 'RESULT.json').read_bytes())
        rows = json.loads(gzip.decompress((out / 'generated/KEY_TRIAL_ROWS.json.gz').read_bytes()))
        outputs = json.loads(gzip.decompress((out / 'generated/OUTPUTS.json.gz').read_bytes()))
        need(len(rows) == 876 and dict(collections.Counter(t['status'] for t in rows)) == result['counts']['status_counts'], 'saved tuple counts')
        need(len(outputs) == result['counts']['full_outputs_generated'], 'saved output count')
    if announce:
        print(json.dumps({'stage': 'verify', 'status': 'PASS', 'manifest_entries': len(manifest['files']),
            'manifest': pin('MANIFEST.json', b), 'actual_reruns': 0, 'original_input_reads': 0}))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root'); parser.add_argument('--out', required=True)
    parser.add_argument('--stage', choices=['prepare', 'run', 'verify'], default='prepare')
    parser.add_argument('--launch-approved', action='store_true')
    args = parser.parse_args(); out = pathlib.Path(args.out).resolve()
    if args.stage == 'verify':
        verify(out); return
    need(args.root is not None, 'mandatory authoritative primary --root')
    root = pathlib.Path(args.root).resolve()
    if args.stage == 'prepare':
        prepare(root, out)
    else:
        run(root, out, args.launch_approved)
        verify(out)

if __name__ == '__main__':
    main()
