"""One invented keyword-derived two-shear block rule in a nonhold83 channel.

Eight supplied lore words only. This is a Hill-style matrix construction, not
an attributed historical Hill key recipe or an authored Noita mechanism. No
scorer, null, key fitting, source downloads or additional parameter menu.
"""
import argparse
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import time
import unicodedata

ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
WORK = Path(__file__).resolve().parents[1]
OUT = WORK / 'results/tier1_keyword_shear_blocks_20261010'
KEYS = ROOT / 'results/tier1_keyword_autokey_20261010/generated/KEYS.json'
HELPER = ROOT / 'scripts/tier1_keyword_autokey.py'
HELPER_SHA = '67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817'
KEYS_SHA = '40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
EYE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
STARTERS = ['lumikki', 'Kolmisilmä', 'Noita', 'Sampo', 'Kalevala', 'Väinämöinen', 'Ilmarinen', 'Louhi']
BASE = ''.join(sorted(' ' + 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' + 'abcdefghijklmnopqrstuvwxyz'
                      + '0123456789' + 'ÅÄÖåäö' + '.,:;!?\'-"()/='))
REGENERATE = ('python scripts/tier1_keyword_shear_blocks.py --run --root-inputs '
              '"C:\\Users\\Vycto\\Documents\\GitHub\\NoitaEyePuzzle" --keys '
              '"C:\\Users\\Vycto\\Documents\\GitHub\\NoitaEyePuzzle\\results\\tier1_keyword_autokey_20261010\\generated\\KEYS.json"')
METHOD = {
    'keys': 'Exactly the first eight original lore starters; one supplied word per family/key row.',
    'independent_key_count': 1,
    'R': "Pinned alphabet(normalize(keyword), 'numeric_mixed')83-label order only.",
    'P_base': BASE,
    'P': 'Unicode-sorted complete82 printables, then unique normalized keyword characters first, followed by the remaining sorted characters. One ordering, not a menu.',
    'a': 'sum(ord(ch) for normalized_keyword[::2]) mod82',
    'b': 'sum(ord(ch) for normalized_keyword[1::2]) mod82',
    'matrix': 'M=[[1,a],[b,1+a*b]] mod82; determinant1. Column input [x,y].',
    'encode_pair': 'q0=(x+a*y) mod82; q1=(b*x+(1+a*b)*y) mod82.',
    'decode_pair': 'x=((1+a*b)*q0-a*q1) mod82; y=(-b*q0+q1) mod82.',
    'singleton': 'Final unmatched plaintext/digit coordinate is identity; explicit variable-length convention, no padding or dropping.',
    'outer_encode': 'R(next)=(R(previous)+1+q) mod83; q in0..81, so every supported increment is1..82.',
    'outer_decode': 'd=(R(c[t+1])-R(c[t])) mod83; q=d-1 if d!=0, otherwise UNKNOWN.',
    'framing': 'Full canonical forward only. c0 is observed channel seed metadata. Pairing starts eventt0=c1 and continues without reset through header and body.',
    'header_body': 'Header plaintext slots p0..p14 correspond to c1..c15; body starts p15, the outputevent at c16. Pair(p14,p15) crosses header/body. Body reencoder uses supplied decoded p14 and observed c15, emits q1 first, then ordinary pairs, then singleton if present.',
    'unknown': 'One UNKNOWN input digit makes both coordinates of its pair UNKNOWN. A singleton UNKNOWN stays UNKNOWN. Every position retained as [UNKNOWN]; no partial inverse or rescue.',
    'reset': 'Same keyword-derived alphabets/matrix and original pair alignment for every message; observed c0 seeds each frame.',
    'success': 'Substantive coherent Finnish/English under one shared supplied word/rule and exact full/carried-body numeric reencryption. Isolated words and printability are not evidence.',
    'inspection': 'All72 decoded full strings, retained15-slot headers plus body16, excluding c0 seed metadata; original case/punctuation/space/UNKNOWNs, without scoring/selection/pruning.',
    'no_adjacent_repeats': 'Exact for supported inputs, by nonzero increments and bijective R.',
    'isomorphism_limit': 'Same aligned plaintext blocks with the same framing/singleton convention produce the same q actions and preserve an R-conjugate translation. Arbitrary substring alignment or different preceding block context is not covered.',
    'other_limits': 'No universal explanation of observed isomorphs, flatness or mod101. All nine public already; not blind validation or unknown-key recovery.',
    'provenance': 'Explicitly invented alternating-ordinal two-shear keyword recipe and nonhold adaptation; Hill-style descriptive only. No historical/source algorithm vector or Noita-authored claim.',
    'nulls': 0, 'p_value': None,
}


def pin(path):
    raw = path.read_bytes()
    return {'path': str(path), 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')


def guarded_helpers():
    source_pin = pin(HELPER); assert source_pin['sha256'] == HELPER_SHA
    source = HELPER.read_text(encoding='utf-8'); tree = ast.parse(source); selected = []
    for name in ('normalize', 'alphabet', 'invert'):
        nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name]
        assert len(nodes) == 1 and not nodes[0].decorator_list
        assert not any(isinstance(n, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal)) for n in ast.walk(nodes[0]))
        selected.append(nodes[0])
    scope = {'unicodedata': unicodedata}
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(HELPER) + ':guarded-definitions', 'exec'), scope)
    source_pin['definitions'] = {n.name: hashlib.sha256(ast.get_source_segment(source, n).encode('utf-8')).hexdigest() for n in selected}
    source_pin['module_main_executed'] = False
    return scope, source_pin


def plaintext_order(keyword):
    assert all(ch in BASE for ch in keyword)
    prefix = ''.join(dict.fromkeys(keyword))
    return prefix + ''.join(ch for ch in BASE if ch not in prefix)


def parameters(keyword):
    return sum(ord(ch) for ch in keyword[::2]) % 82, sum(ord(ch) for ch in keyword[1::2]) % 82


def pair_encode(x, y, a, b, modulus=82):
    return (x + a * y) % modulus, (b * x + (1 + a * b) * y) % modulus


def pair_decode(q0, q1, a, b, modulus=82):
    if q0 is None or q1 is None:
        return None, None
    return ((1 + a * b) * q0 - a * q1) % modulus, (-b * q0 + q1) % modulus


def oracle_pair_encode(x, y, a, b, modulus=82):
    # Sequential independent shear oracle, not matrix multiplication.
    u = (x + a * y) % modulus
    return u, (y + b * u) % modulus


def oracle_pair_decode(u, v, a, b, modulus=82):
    y = (v - b * u) % modulus
    return (u - a * y) % modulus, y


def transform(values, a, b, inverse=False):
    result = []; operation = pair_decode if inverse else pair_encode
    for i in range(0, len(values) - 1, 2):
        result.extend(operation(values[i], values[i + 1], a, b))
    if len(values) % 2:
        result.append(values[-1])
    return result


def channel_encode(digits, sigma, seed):
    assert all(q is not None and 0 <= q < 82 for q in digits)
    previous = sigma.index(seed); wire = [seed]
    for q in digits:
        previous = (previous + 1 + q) % 83; wire.append(sigma[previous])
    return wire


def channel_decode(cipher, rank):
    digits = []; unsupported = []
    for index in range(1, len(cipher)):
        d = (rank[cipher[index]] - rank[cipher[index - 1]]) % 83
        digits.append(d - 1 if d else None)
        if not d:
            unsupported.append(index)
    return digits, unsupported


def encode(values, sigma, seed, a, b):
    assert all(p is not None for p in values)
    return channel_encode(transform(values, a, b), sigma, seed)


def oracle_encode(values, sigma, seed, a, b):
    wire = [seed]; position = sigma.index(seed)
    for start in range(0, len(values), 2):
        if start + 1 == len(values):
            outputs = [values[start]]
        else:
            outputs = oracle_pair_encode(values[start], values[start + 1], a, b)
        for digit in outputs:
            position += 1 + digit
            wire.append(sigma[position % 83])
    return wire


def oracle_decode(cipher, sigma, a, b):
    digits = []
    for previous, current in zip(cipher, cipher[1:]):
        difference = (sigma.index(current) - sigma.index(previous)) % 83
        digits.append(difference - 1 if difference else None)
    values = []
    for start in range(0, len(digits), 2):
        if start + 1 == len(digits):
            values.append(digits[start])
        elif digits[start] is None or digits[start + 1] is None:
            values.extend([None, None])
        else:
            values.extend(oracle_pair_decode(digits[start], digits[start + 1], a, b))
    return values


def encode_carried_body(body, preceding_p14, sigma, observed_c15, a, b):
    """Do not reset pair alignment: body p15 is second of pair(p14,p15)."""
    if not body:
        return []
    assert preceding_p14 is not None and all(p is not None for p in body)
    _, first_digit = pair_encode(preceding_p14, body[0], a, b)
    remaining_digits = transform(body[1:], a, b)
    return channel_encode([first_digit] + remaining_digits, sigma, observed_c15)[1:]


def fixtures(h, entries):
    assert len(BASE) == len(set(BASE)) == 82 and BASE == ''.join(sorted(BASE))
    nonrepeat = 0
    for previous in range(83):
        for q in range(82):
            assert (previous + 1 + q) % 83 != previous
            nonrepeat += 1
    pairs = 0; smaller_pairs = 0; known = 0; parity = set(); reset_differences = 0
    known_bodies = ['This is a supplied key control.', 'Sampo ja Noita. ']
    for entry in entries:
        word = h['normalize'](entry['literal']); assert word == entry['normalized']
        pbook = plaintext_order(word); assert len(pbook) == len(set(pbook)) == 82 and set(pbook) == set(BASE)
        a, b = parameters(word)
        assert a == sum(ord(ch) for i, ch in enumerate(word) if i % 2 == 0) % 82
        assert b == sum(ord(ch) for i, ch in enumerate(word) if i % 2 == 1) % 82
        matrix = [[1, a], [b, (1 + a * b) % 82]]
        inverse = [[(1 + a * b) % 82, (-a) % 82], [(-b) % 82, 1]]
        assert (matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0]) % 82 == 1
        for row in range(2):
            for col in range(2):
                assert sum(matrix[row][k] * inverse[k][col] for k in range(2)) % 82 == int(row == col)
        for x in range(82):
            for y in range(82):
                q = pair_encode(x, y, a, b)
                dense = tuple(sum(matrix[row][k] * (x, y)[k] for k in range(2)) % 82 for row in range(2))
                assert q == dense == oracle_pair_encode(x, y, a, b)
                assert pair_decode(*q, a, b) == oracle_pair_decode(*q, a, b) == (x, y)
                pairs += 1
        for m in (2, 3, 5):
            for x in range(m):
                for y in range(m):
                    q = pair_encode(x, y, a, b, m)
                    assert q == oracle_pair_encode(x, y, a, b, m)
                    assert pair_decode(*q, a, b, m) == oracle_pair_decode(*q, a, b, m) == (x, y)
                    smaller_pairs += 1
        sigma = h['alphabet'](word, 'numeric_mixed'); rank = h['invert'](sigma)
        for body_text in known_bodies:
            prefix = [(11 * i + 4) % 82 for i in range(15)]
            values = prefix + [pbook.index(ch) for ch in body_text]; parity.add(len(values) % 2)
            for seed in (sigma[0], sigma[82]):
                wire = encode(values, sigma, seed, a, b)
                assert wire == oracle_encode(values, sigma, seed, a, b)
                qs, invalid = channel_decode(wire, rank); assert not invalid
                found = transform(qs, a, b, inverse=True)
                assert found == oracle_decode(wire, sigma, a, b) == values
                assert encode_carried_body(found[15:], found[14], sigma, wire[15], a, b) == wire[16:]
                assert ''.join(pbook[p] for p in found[15:]) == body_text
                reset = encode(found[15:], sigma, wire[15], a, b)[1:]
                reset_differences += reset != wire[16:]
                assert transform([], a, b) == [] and transform([37], a, b) == [37]
                known += 1
        assert encode([], sigma, sigma[0], a, b) == [sigma[0]]
        assert encode_carried_body([], 17, sigma, sigma[0], a, b) == []
        assert transform([None, 3, 5], a, b, inverse=True) == [None, None, 5]
        assert transform([3, None], a, b, inverse=True) == [None, None]
        assert transform([None], a, b, inverse=True) == [None]
        q, invalid = channel_decode([sigma[0], sigma[0], sigma[4]], rank)
        assert invalid == [1] and transform(q, a, b, inverse=True) == [None, None]
    assert parity == {0, 1} and reset_differences == known
    return {'status': 'PASS', 'mod82_exhaustive_pair_matrix_and_shear_oracles': pairs,
            'smaller_moduli_pair_oracles': smaller_pairs, 'smaller_moduli': [2, 3, 5],
            'all_nonzero_channel_transition_no_repeat_checks': nonrepeat,
            'known_supplied_key_full_and_carried_body_roundtrips': known,
            'pair_reset_wrong_at_header_checks': reset_differences,
            'odd15_header_split_and_final_singleton_parities': sorted(parity),
            'empty_input_and_singleton_identity': True, 'q0_whole_pair_UNKNOWN_and_singleton_preservation': True,
            'performed_before_this_candidate_decoding': True, 'not_unknown_key_recovery': True}


def context():
    files = ('AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md', 'data/research-map.json')
    receipts = [pin(ROOT / name) for name in files]
    ledger = (ROOT / 'notes/IDEAS.md').read_text(encoding='utf-8')
    research_map = json.loads((ROOT / 'data/research-map.json').read_text(encoding='utf-8'))
    relevant = [node for node in research_map['nodes'] if node.get('id') in ('affine-coordinate', 'mod101-sliding-window-states')]
    return receipts, {'exact_prior_trial_found': False, 'checked_named_files': list(files),
                      'prior_scope': [{'id': node['id'], 'rule': node['rule'], 'limits': node['limits']} for node in relevant],
                      'distinction': 'No exact keyword shear/mod82 nonoverlapping block route found. F5 affine-coordinate canonical0..29 and fixed-width overlapping stationary-codeword certificates test different models.',
                      'ledger_registration_seen': 'tier1_keyword_shear_blocks' in ledger}


def render(values, book):
    return ''.join('[UNKNOWN]' if value is None else book[value] for value in values)


def rows(result):
    inspected = bool(result.get('manual_inspection'))
    lines = ['# Keyword two-shear block trial rows\n\n',
             f"Explicitly invented recipe;8 literal rows/{result['distinct_derived_key_count']} distinct derived(P,R,a,b) keys. Header15-slot pair alignment is carried into body p15. All72 full decoded strings selected, retaining15 header characters and every body slot, without scoring or extra settings.\n\n",
             '| literal key (ID) | a | b | bodies | UNKNOWN body slots | full/carried roundtrips | result |\n',
             '|---|---:|---:|---:|---:|---:|---|\n']
    for key in result['keys']:
        status = 'NOTHING: all9 full strings/header+body read, no coherent text' if inspected else 'UNCLEAR: awaiting all9 full string inspection'
        if key['same_derived_key_as'] is not None:
            status += '; identical derived key to ' + key['same_derived_key_as']
        lines.append(f"| {key['literal']} ({key['key_id']}) | {key['a']} | {key['b']} | {key['bodies']} | {key['unknown_body_slots']} | {key['full_roundtrips']}/{key['carried_roundtrips']} | {status} |\n")
    return ''.join(lines)


def run(keys_path):
    started = time.monotonic(); OUT.mkdir(parents=True, exist_ok=True); generated = OUT / 'generated'; generated.mkdir(exist_ok=True)
    execution_source = generated / 'EXECUTED_SOURCE.py'; execution_source.write_bytes(Path(__file__).read_bytes())
    key_pin = pin(keys_path); assert key_pin['bytes'] == 765762 and key_pin['sha256'] == KEYS_SHA
    entries = json.loads(keys_path.read_text(encoding='utf-8'))['keys'][:8]; assert [e['literal'] for e in entries] == STARTERS
    h, helper_pin = guarded_helpers(); context_pins, duplicate = context(); checks = fixtures(h, entries)
    inputs = {'date': '2026-10-10', 'owned_paths': ['scripts/tier1_keyword_shear_blocks.py', 'results/tier1_keyword_shear_blocks_20261010/**'],
              'exact_read_allowlist': [str(ROOT / name) for name in ('AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md', 'data/research-map.json', 'data/derived/messages.json')]
                                      + [str(keys_path) + ': first8 keywords only', str(HELPER) + ': normalize/alphabet/invert AST definitions only'],
              'context_pins': context_pins, 'keyword_packet': key_pin, 'keyword_subset': entries, 'guarded_helper': helper_pin,
              'duplicate_check': duplicate, 'method_declared_before_this_decoding': METHOD, 'synthetic_checks': checks,
              'source_access': 'No new source access. Hill-style describes the matrix; ordinal key recipe and nonhold83 layer are explicitly invented.',
              'dependencies': 'Python3 standard library, three pinned guarded helper definitions', 'random_seeds': [],
              'regenerate': REGENERATE, 'all_nine_public_not_blinded': True}
    write(OUT / 'INPUTS.json', inputs)
    # First actual candidate input access follows the complete synthetic checks.
    message_path = ROOT / 'data/derived/messages.json'; eye_pin = pin(message_path); assert eye_pin['sha256'] == EYE_SHA
    messages = json.loads(message_path.read_text(encoding='utf-8'))['messages']; assert len(messages) == 9
    inputs['Eye_receipt'] = eye_pin; write(OUT / 'INPUTS.json', inputs)
    records = []; keys = []; counts = Counter(); derived_groups = {}
    for entry in entries:
        keyword = entry['normalized']; a, b = parameters(keyword); pbook = plaintext_order(keyword)
        sigma = h['alphabet'](keyword, 'numeric_mixed'); rank = h['invert'](sigma)
        local = Counter({'bodies': 0, 'body_slots': 0, 'decoded_header_slots': 0, 'decoded_full_slots': 0, 'unknown_body_slots': 0, 'unsupported_q0_events': 0,
                         'final_singletons': 0, 'full_roundtrips': 0, 'carried_roundtrips': 0})
        for name, message in messages.items():
            cipher = message['values']; assert len(cipher) >= 16 and all(0 <= c < 83 for c in cipher)
            qs, invalid = channel_decode(cipher, rank); values = transform(qs, a, b, inverse=True)
            assert values == oracle_decode(cipher, sigma, a, b) and len(values) == len(cipher) - 1
            body = values[15:]; assert len(body) == len(cipher) - 16
            full = None if any(p is None for p in values) else encode(values, sigma, cipher[0], a, b) == cipher
            carried = None if any(p is None for p in values) else encode_carried_body(body, values[14], sigma, cipher[15], a, b) == cipher[16:]
            assert full is not False and carried is not False
            rec = {'key_id': entry['id'], 'literal': entry['literal'], 'message': name,
                   'a': a, 'b': b, 'P': pbook, 'seed_cipher_c0': cipher[0], 'seed_rank': rank[cipher[0]],
                   'header_plaintext_slots_p0_to_p14': values[:15], 'header_not_claimed_readable_text': True,
                   'cross_header_pair_p14_p15': values[14:16], 'carried_observed_cipher_c15': cipher[15],
                   'body_first_plaintext_index': 15, 'body_first_full_cipher_index': 16,
                   'body_plaintext_ranks': body, 'body_text': render(body, pbook), 'body_slots': len(body),
                   'header_text': render(values[:15], pbook), 'full_decoded_text_excluding_seed': render(values, pbook),
                   'unknown_body_indices': [j for j, p in enumerate(body) if p is None],
                   'unsupported_q0_full_cipher_indices': invalid, 'final_singleton_identity': bool(len(values) % 2),
                   'exact_full_numeric_reencryption': full, 'exact_carried_body_numeric_reencryption': carried}
            records.append(rec); local['bodies'] += 1; local['body_slots'] += len(body)
            local['decoded_header_slots'] += 15; local['decoded_full_slots'] += len(values)
            local['unknown_body_slots'] += len(rec['unknown_body_indices']); local['unsupported_q0_events'] += len(invalid)
            local['final_singletons'] += rec['final_singleton_identity']; local['full_roundtrips'] += full is True; local['carried_roundtrips'] += carried is True
        derivation = json.dumps([pbook, sigma, a, b], ensure_ascii=False, separators=(',', ':'))
        group = derived_groups.setdefault(derivation, [])
        duplicate_of = group[0] if group else None; group.append(entry['id'])
        keys.append({'key_id': entry['id'], 'literal': entry['literal'], 'normalized': keyword, 'a': a, 'b': b, 'P': pbook,
                     'R_order': sigma, 'derived_key_sha256': hashlib.sha256(derivation.encode('utf-8')).hexdigest(), 'same_derived_key_as': duplicate_of,
                     'M': [[1, a], [b, (1 + a * b) % 82]], 'M_inverse': [[(1 + a * b) % 82, (-a) % 82], [(-b) % 82, 1]], **dict(local)})
        counts.update(local)
    transcript_path = generated / 'TRANSCRIPTS.json'; write(transcript_path, {'method': METHOD, 'body_readouts': records})
    result = {'date': '2026-10-10', 'tier': 1, 'status': 'UNCLEAR: awaiting all72 body inspection',
              'method': METHOD, 'counts': dict(counts), 'keys': keys, 'synthetic_checks': checks,
              'distinct_derived_key_count': len(derived_groups),
              'derived_key_groups': [{'key_ids': group, 'derived_key_sha256': hashlib.sha256(derivation.encode('utf-8')).hexdigest()} for derivation, group in derived_groups.items()],
              'per_message': [{k: v for k, v in rec.items() if k not in ('body_text', 'body_plaintext_ranks', 'header_plaintext_slots_p0_to_p14', 'header_text', 'full_decoded_text_excluding_seed')} for rec in records],
              'original_execution_script': pin(Path(__file__)), 'artifacts': [dict(pin(transcript_path), regenerate=REGENERATE),
                  dict(pin(execution_source), role='Exact source bytes of actual trial execution; regenerated by --run snapshotting its own source.', regenerate=REGENERATE)],
              'regenerate': REGENERATE, 'elapsed_seconds': time.monotonic() - started, 'nulls': 0, 'p_value': None}
    write(OUT / 'RESULT.json', result); (OUT / 'KEY_TRIAL_ROWS.md').write_text(rows(result), encoding='utf-8', newline='\n')
    print(json.dumps({'counts': dict(counts), 'fixtures': checks, 'elapsed_seconds': result['elapsed_seconds']}), flush=True)


def expand_full_rendering():
    """Display-only update from saved ranks; no message read or cipher decoding."""
    result = json.loads((OUT / 'RESULT.json').read_text(encoding='utf-8'))
    transcript_path = OUT / 'generated/TRANSCRIPTS.json'; old_artifact = result['artifacts'][0]
    assert pin(transcript_path)['sha256'] == old_artifact['sha256']
    execution_source = OUT / 'generated/EXECUTED_SOURCE.py'
    assert pin(execution_source)['sha256'] == result['original_execution_script']['sha256']
    packet = json.loads(transcript_path.read_text(encoding='utf-8')); records = packet['body_readouts']
    for record in records:
        record['header_text'] = render(record['header_plaintext_slots_p0_to_p14'], record['P'])
        record['full_decoded_text_excluding_seed'] = record['header_text'] + record['body_text']
    packet['method'] = METHOD; write(transcript_path, packet)
    result['original_execution_counts'] = dict(result['counts'])
    result['counts']['decoded_header_slots'] = sum(len(r['header_plaintext_slots_p0_to_p14']) for r in records)
    result['counts']['decoded_full_slots'] = result['counts']['body_slots'] + result['counts']['decoded_header_slots']
    for key in result['keys']:
        subset = [r for r in records if r['key_id'] == key['key_id']]
        key['decoded_header_slots'] = sum(len(r['header_plaintext_slots_p0_to_p14']) for r in subset)
        key['decoded_full_slots'] = key['body_slots'] + key['decoded_header_slots']
    result['method'] = METHOD
    result['display_only_postprocessing'] = {'reason': 'Parent requested retained15 header characters be inspected alongside every full decoded body.',
        'saved_numeric_slots_changed': False, 'new_decryption_trials': 0, 'new_settings': 0,
        'original_body_transcript_sha256': old_artifact['sha256'],
        'source_snapshot_matches_original_execution': True}
    result['render_source'] = pin(Path(__file__))
    result['artifacts'] = [dict(pin(transcript_path), regenerate=REGENERATE),
        dict(pin(execution_source), role='Exact retained source bytes used for original numeric trial execution before display-only header rendering.',
             regenerate='Original execution-source snapshot is retained exactly; future --run snapshots the source used by that future run.')]
    write(OUT / 'RESULT.json', result)
    (OUT / 'KEY_TRIAL_ROWS.md').write_text(rows(result), encoding='utf-8', newline='\n')
    print(json.dumps({'body_slots': result['counts']['body_slots'], 'decoded_header_slots': result['counts']['decoded_header_slots'],
                      'decoded_full_slots': result['counts']['decoded_full_slots'], 'new_decryption_trials': 0}))


def finalize():
    result = json.loads((OUT / 'RESULT.json').read_text(encoding='utf-8')); artifact = result['artifacts'][0]
    assert pin(Path(artifact['path']))['sha256'] == artifact['sha256']
    assert pin(Path(__file__))['sha256'] == result.get('render_source', result['original_execution_script'])['sha256']
    result['manual_inspection'] = {'bodies_read': 72, 'full_strings_with15_header_characters_read': 72, 'distinct_literal_keys_read': 8,
                                   'assessment': 'All72 full decoded strings, including all15 retained header characters and entire bodies, were read with original punctuation, case, spaces and any UNKNOWN metadata; no substantive coherent English/Finnish. Short common header fragments are not solved passages. No scoring, branches, setting changes or fitted plaintext.',
                                   'transcript_sha256': artifact['sha256'], 'execution_source_sha256': result['original_execution_script']['sha256']}
    result['status'] = 'NOTHING: all72 full header+body strings inspected; no coherent English/Finnish'
    result['numeric_line'] = f"8 supplied words/{result['distinct_derived_key_count']} distinct derived keys x1 rule=72 full strings; {result['counts']['decoded_full_slots']} decoded full/{result['counts']['body_slots']} body slots/{result['counts']['unknown_body_slots']} body UNKNOWN; {result['counts']['full_roundtrips']} full/{result['counts']['carried_roundtrips']} exact carried-body roundtrips; {result['counts']['final_singletons']} explicit final identity singletons;0 coherent passages."
    write(OUT / 'RESULT.json', result); (OUT / 'KEY_TRIAL_ROWS.md').write_text(rows(result), encoding='utf-8', newline='\n')
    print(result['numeric_line'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--run', action='store_true'); parser.add_argument('--finalize-inspection', action='store_true'); parser.add_argument('--expand-full-rendering', action='store_true')
    parser.add_argument('--root-inputs', type=Path, default=ROOT); parser.add_argument('--keys', type=Path, default=KEYS)
    args = parser.parse_args(); assert sum((args.run, args.finalize_inspection, args.expand_full_rendering)) == 1
    ROOT = args.root_inputs; HELPER = ROOT / 'scripts/tier1_keyword_autokey.py'
    if args.run:
        run(args.keys)
    elif args.expand_full_rendering:
        expand_full_rendering()
    else:
        finalize()
