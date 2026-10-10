#!/usr/bin/env python3
"""One fixed, filler-free rectangular pair permutation and no-repeat83 channel.

Experimental Playfair-style adaptation; no historical/Noita source attribution.
Only eight original literal starter keys, no fitting, scorer, null or menu.
Prepare verifies synthetic controls BEFORE run is permitted to read Eye values.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import unicodedata

ROOT_DEFAULT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
RESULT_REL = Path('results/tier1_keyword_rectangle_pairs_20261010')
HELPER_REL = Path('scripts/tier1_keyword_autokey.py')
KEY_REL = Path('results/tier1_keyword_autokey_20261010/generated/KEYS.json')
MESSAGE_REL = Path('data/derived/messages.json')
HELPER_SHA = '67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817'
KEY_SHA = '40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
KEY_SIZE = 765762
DOCS = ['AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md', 'data/research-map.json']
INVENTORY = ''.join(sorted(' ' + 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' + 'abcdefghijklmnopqrstuvwxyz' + '0123456789' + '\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6' + '.,:;!?\'-"()/='))
assert len(INVENTORY) == len(set(INVENTORY)) == 82
UNKNOWN = '\u27e6UNKNOWN\u27e7'


def digest(b):
    return hashlib.sha256(b).hexdigest()


def normalized_digest(b):
    return digest(b.replace(b'\r\n', b'\n'))


def pin(path, relative=None):
    b = path.read_bytes()
    return {'path': str(path), 'relative': relative, 'bytes': len(b),
            'sha256': digest(b), 'lf_normalized_sha256': normalized_digest(b)}


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')


def write_text(path, s):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(s, encoding='utf-8', newline='\n')


def helpers(root):
    p = root / HELPER_REL
    b = p.read_bytes()
    assert digest(b) == HELPER_SHA, 'Guarded helper source changed'
    tree = ast.parse(b.decode('utf-8'))
    selected = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in {'normalize', 'alphabet', 'invert'}]
    assert sorted(n.name for n in selected) == ['alphabet', 'invert', 'normalize']
    # No imports, main, assignments, or transitive file reads from source execute.
    ns = {'unicodedata': unicodedata}
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(p), 'exec'), ns)
    return ns


def inputs_and_keys(root):
    h = helpers(root)
    b = (root / KEY_REL).read_bytes()
    assert len(b) == KEY_SIZE and digest(b) == KEY_SHA
    packet = json.loads(b)
    keys = packet['keys'][:8]
    assert len(packet['keys']) == 1176 and len(keys) == 8
    for i, k in enumerate(keys):
        assert k['origins'][0] == {'kind': 'explicit_user_starter', 'ordinal': i}
        assert h['normalize'](k['literal']) == k['normalized']
    return h, keys


def square(key):
    prefix = list(dict.fromkeys(c for c in key if c in INVENTORY))
    return ''.join(prefix + [c for c in INVENTORY if c not in prefix])


def pair(a, b, step=1):
    assert 0 <= a < 82 and 0 <= b < 82 and step in (-1, 1)
    ra, ca = divmod(a, 41)
    rb, cb = divmod(b, 41)
    if ra == rb:  # includes identical pairs; no filler/preprocessing
        return ra * 41 + (ca + step) % 41, rb * 41 + (cb + step) % 41
    if ca == cb:
        return ((ra + step) % 2) * 41 + ca, ((rb + step) % 2) * 41 + cb
    return ra * 41 + cb, rb * 41 + ca


def pair_oracle(a, b, step=1):
    # Independently materialized grid: searches and neighbor/corner lookups.
    rows = [list(range(41)), list(range(41, 82))]
    pa = next((r, row.index(a)) for r, row in enumerate(rows) if a in row)
    pb = next((r, row.index(b)) for r, row in enumerate(rows) if b in row)
    if pa[0] == pb[0]:
        return rows[pa[0]][(pa[1] + step) % len(rows[pa[0]])], rows[pb[0]][(pb[1] + step) % len(rows[pb[0]])]
    if pa[1] == pb[1]:
        col = [row[pa[1]] for row in rows]
        return col[(col.index(a) + step) % len(col)], col[(col.index(b) + step) % len(col)]
    return rows[pa[0]][pb[1]], rows[pb[0]][pa[1]]


def transform(items, step):
    out = []
    for t in range(0, len(items), 2):
        if t + 1 == len(items):
            out.append(items[t])  # fixed identity odd singleton
        elif items[t] is None or items[t+1] is None:
            out.extend([None, None])  # whole pair UNKNOWN, slots preserved
        else:
            out.extend(pair(items[t], items[t+1], step))
    return out


def wire(seed, indices, sigma, inverse):
    position = inverse[seed]
    out = []
    for x in indices:
        if x is None:
            return None  # no fabricated plaintext for unsupported increment
        position = (position + x + 1) % 83
        out.append(sigma[position])
    return out


def wire_diagnostics(seed, distances, sigma, inverse):
    position = inverse[seed]
    out = []
    for d in distances:
        position = (position + d) % 83
        out.append(sigma[position])
    return out


def encode(seed, plain, sigma, inverse):
    return [seed] + wire(seed, transform(plain, +1), sigma, inverse)


def decode(cipher, sigma, inverse):
    if not cipher:
        return {'seed': None, 'distances': [], 'encoded_indices': [], 'plain_indices': []}
    ds = [(inverse[b] - inverse[a]) % 83 for a, b in zip(cipher, cipher[1:])]
    qs = [d - 1 if d else None for d in ds]
    return {'seed': cipher[0], 'distances': ds, 'encoded_indices': qs,
            'plain_indices': transform(qs, -1)}


def body_encode(cipher_header, plain, sigma, inverse):
    if len(cipher_header) < 16:
        return []
    body = plain[15:]
    if not body:
        return []
    if plain[14] is None or body[0] is None:
        return None
    # Body begins with the second member of the c15/c16 pair: carry p14.
    first = pair(plain[14], body[0], +1)[1]
    rest = transform(body[1:], +1)
    return wire(cipher_header[15], [first] + rest, sigma, inverse)


def text(indices, sq):
    return ''.join(UNKNOWN if x is None else sq[x] for x in indices)


def fixtures(h, keys):
    outputs = set()
    case_counts = {'same_row': 0, 'same_column_different_row': 0, 'rectangle': 0}
    for a in range(82):
        for b in range(82):
            y = pair(a, b, +1)
            assert y == pair_oracle(a, b, +1)
            assert pair(*y, -1) == (a, b)
            assert pair(*y, -1) == pair_oracle(*y, -1)
            outputs.add(y)
            ra, ca = divmod(a, 41); rb, cb = divmod(b, 41)
            kind = 'same_row' if ra == rb else ('same_column_different_row' if ca == cb else 'rectangle')
            case_counts[kind] += 1
    assert len(outputs) == 82**2
    assert case_counts == {'same_row': 3362, 'same_column_different_row': 82, 'rectangle': 3280}
    assert pair(0, 0) == (1, 1)
    assert pair(40, 0) == (0, 1)
    assert pair(0, 41) == (41, 0)
    assert pair(0, 42) == (1, 41)
    assert transform([0, 42, 81], +1) == [1, 41, 81]
    assert transform([None, 42, 81], -1) == [None, None, 81]
    synthetic = ['', 'A', 'AA', 'AAA', 'AB', 'ABCDE', 'HELLO, WORLD!', 'Kalevala. Noita?', '\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6 0123', INVENTORY, INVENTORY[:17], INVENTORY[:18], INVENTORY[:19]]
    full = carry = empty = unknown = transport = 0
    sigmas, squares = [], []
    for k in keys:
        word = k['normalized']
        sigma = h['alphabet'](word, 'numeric_mixed')
        inverse = h['invert'](sigma)
        sq = square(word)
        assert sorted(sigma) == list(range(83)) and sorted(sq) == list(INVENTORY)
        sigmas.append(sigma); squares.append(sq)
        for sample in synthetic:
            plain = [sq.index(c) for c in sample]
            for seed_position in [0, 1, 82]:
                seed = sigma[seed_position]
                cipher = encode(seed, plain, sigma, inverse)
                decoded = decode(cipher, sigma, inverse)
                assert decoded['plain_indices'] == plain
                assert encode(seed, decoded['plain_indices'], sigma, inverse) == cipher
                assert all(a != b for a, b in zip(cipher, cipher[1:]))
                assert wire_diagnostics(seed, decoded['distances'], sigma, inverse) == cipher[1:]
                full += 1
                if not sample:
                    empty += 1
                if len(cipher) >= 16:
                    assert body_encode(cipher[:16], decoded['plain_indices'], sigma, inverse) == cipher[16:]
                    assert len(decoded['plain_indices'][15:]) == len(cipher[16:])
                    carry += 1
        # Unsupported zero increment marks BOTH members, state still uses observed c.
        bad = [sigma[0], sigma[0], sigma[1], sigma[2]]
        d = decode(bad, sigma, inverse)
        assert d['distances'] == [0, 1, 1]
        assert d['plain_indices'] == [None, None, 0]
        assert wire_diagnostics(bad[0], d['distances'], sigma, inverse) == bad[1:]
        assert transform(d['plain_indices'], +1) == [None, None, 0]
        assert decode([], sigma, inverse)['plain_indices'] == []
        assert decode([sigma[0]], sigma, inverse)['plain_indices'] == []
        unknown += 1
        # Conditional aligned block transport: rank translation is a label bijection.
        plain = list(range(82)) + [0]
        a = encode(sigma[0], plain, sigma, inverse)
        b = encode(sigma[17], plain, sigma, inverse)
        mapping = {c: sigma[(inverse[c] + 17) % 83] for c in range(83)}
        assert len(set(mapping.values())) == 83
        assert [mapping[c] for c in a] == b
        transport += 1
    assert len({tuple(s) for s in sigmas}) == 8
    assert len(set(squares)) == 8
    assert len({(tuple(s), sq) for s, sq in zip(sigmas, squares)}) == 8
    return {'status': 'PASS before any messages.json read/hash', 'ordered_pair_bijection_inverse_oracle_checks': 6724,
            'pair_cases': case_counts, 'identical_pairs_in_same_row': 82,
            'literal_full_roundtrip_reset_noadj_fi_en_and_empty_checks': full,
            'carried_header_body_checks': carry, 'empty_plaintext_checks': empty,
            'zero_increment_whole_pair_unknown_checks': unknown,
            'conditional_aligned_block_rank_translation_checks': transport,
            'distinct_cipher_alphabets': 8, 'distinct_plain_squares': 8, 'distinct_joint_derived_keys': 8,
            'fixture_limit': 'Known supplied-key implementation checks; not fresh-key recovery or unseen-text power.'}


def regeneration():
    stem = 'python scripts/tier1_keyword_rectangle_pairs.py --root-inputs <ROOT>'
    return {'commands': [stem + ' --prepare', stem + ' --run'],
            'manual_step': 'Read every generated/FULL_TRANSCRIPTS.txt output; only if none is coherent, record with --record-no-coherent.',
            'dependencies': 'Python3 standard library only; no random seed, scoring model, or external source.',
            'root_packet': str(KEY_REL).replace('\\', '/'), 'packet_sha256': KEY_SHA}


def prepare(root, out):
    h, keys = inputs_and_keys(root)
    controls = fixtures(h, keys)
    docs = [pin(root / x, x) for x in DOCS]
    source = pin(Path(__file__).resolve())
    data = {'screen': 'one-key filler-free rectangular conditional pair permutation / no-repeat83 channel',
            'date': '2026-10-10', 'tier': 1, 'ownership': ['scripts/tier1_keyword_rectangle_pairs.py', str(RESULT_REL).replace('\\', '/') + '/**'],
            'exact_read_allowlist': DOCS + [str(HELPER_REL).replace('\\', '/'), str(KEY_REL).replace('\\', '/'), str(MESSAGE_REL).replace('\\', '/')],
            'documents': docs, 'guarded_helper': pin(root / HELPER_REL, str(HELPER_REL).replace('\\', '/')),
            'guarded_helper_execution': 'AST definitions normalize/alphabet/invert only; supplied unicodedata, no main/imports/transitive file reads.',
            'keyword_packet': pin(root / KEY_REL, str(KEY_REL).replace('\\', '/')),
            'keys_used': [{'id': k['id'], 'literal': k['literal'], 'normalized': k['normalized'], 'origin': k['origins'][0]} for k in keys],
            'messages': {'path': str(root / MESSAGE_REL), 'relative': str(MESSAGE_REL).replace('\\', '/'), 'access': 'NOT read or hashed at prepare stage'},
            'executed_script': source, 'pre_eye_fixtures': controls,
            'menu': {'literal_keys': 8, 'rules_per_key': 1, 'independently_supplied_keys_per_rule': 1,
                     'derived_plain_square': 'Normalized key in-inventory characters deduplicated, then Unicode-sorted complete82 remainder; row-major2x41.',
                     'complete82_inventory_unicode_order': INVENTORY,
                     'cipher_alphabet': 'Pinned alphabet(normalized_word,numeric_mixed): ord(char)mod83 deduplicated, then remaining labels0..82.',
                     'pair_permutation': 'Same row: columns+1mod41; otherwise same column: rows+1mod2; otherwise swap columns. Identical pairs use same-row; inverse -1; odd final singleton identity. No fillers/deletions.',
                     'channel': 'c0 observed seed. d=(R(c_t)-R(c_(t-1)))mod83; q=d-1 for d1..82, d0 unsupported. Forward emits positive index+1; all plaintext actions forbid adjacent cipher repeats.',
                     'unknown': 'd0 makes both complete-pair plaintext slots UNKNOWN; an unsupported odd singleton stays UNKNOWN. State always advances to observed cipher card.',
                     'framing': 'One canonical forward stream. Pair index0 is c1. Decode n-1 slots;15 header slots precede body(c16). The c15/c16 pair crosses that boundary; carry p14 for body re-encryption. No body reset/other phases/primers.',
                     'success': 'Substantive coherent Finnish/English under this same rule across messages plus exact re-encryption; all-valid output/chance words not signal.',
                     'inspection': 'All8?9 full plaintexts including15 decoded header slots; no scorer/selection.'},
            'duplicate_scope': {'exact_match_found': False,
                'difference': 'This pair-conditional nonlinear substitution is not coordinate serialization/fractionation or a linear Hill shear; prior direct autokey trials lacked the pair transformation.',
                'claim': 'Bounded ledger/map check; no broader novelty/source audit.'},
            'limits': ['Invented filler-free rectangular82 adaptation, not historical Playfair/source-authored Noita rule.',
                       'One word derives two orders; no independent second key.',
                       'Same aligned plaintext pair blocks give equal increments and conditional R-rank translation; arbitrary actual isomorphs not thereby explained.',
                       'Observed c0 is a wire seed, not decoded plaintext; its protocol meaning remains unestablished.',
                       'No uniform/flat-output/mod101 claim, unknown-key recovery, blinding, held-out validation, p-value, null or generic family exclusion.'],
            'regeneration': regeneration()}
    write_json(out / 'INPUTS.json', data)
    write_text(out / 'generated' / 'EXECUTED_SOURCE.py.txt', Path(__file__).read_text(encoding='utf-8'))
    write_text(out / 'generated' / 'PREPARED_SOURCE.py.txt', Path(__file__).read_text(encoding='utf-8'))
    print(json.dumps({'stage': 'PREPARED_NO_EYE_ACCESS', 'fixtures': controls}, ensure_ascii=True))


def read_messages(root):
    b = (root / MESSAGE_REL).read_bytes()
    j = json.loads(b)
    # Canonical public packet schema only; no raw reconstruction/other inputs.
    return b, j


def manifest(out):
    return [pin(out / 'generated' / x, 'generated/' + x) for x in ['PREPARED_SOURCE.py.txt', 'EXECUTED_SOURCE.py.txt', 'CASE_DETAILS.json', 'FULL_TRANSCRIPTS.txt']]


def rows(result):
    lines = ['# One-key rectangular pair trial - fixed8-key screen', '',
             'Experimental filler-free2x41 pair permutation, not an authored Noita/historical cipher claim. One independently supplied keyword derives both orders. Every nine-message case is fully inspected after computation; no scores/nulls/fitting.', '',
             '| Literal key | Independent keys | Hypothesis / expected | Rules / messages / valid | Inspection / re-encryption | Tier1 result |',
             '| --- | ---: | --- | --- | --- | --- |']
    for k in result['keys']:
        status = 'NOTHING: no coherent passage in all9 full outputs.' if result['manual_inspection']['complete'] else 'UNCLEAR: computed; full inspection pending.'
        lines.append(f"| {k['literal']} (`{k['id']}`) | 1 | Keyword derives square+R; pair substitution gives coherent FI/EN. | 1 /9 /{k['all_valid_messages']} | {9 if result['manual_inspection']['complete'] else 0} read; {k['full_reencryptions']}/9 full +{k['body_reencryptions']}/9 carried-body exact. | {status} |")
    lines.extend(['', 'Validity is expected from the complete82 inventory. Conditional passage transport requires aligned pair phase; no actual-isomorph, flat-output or mod101 explanation is claimed. c0 is the observed wire seed, not plaintext. UNKNOWN slots and final odd singleton identity are fixed in INPUTS.'])
    return '\n'.join(lines) + '\n'


def run(root, out):
    inp = json.loads((out / 'INPUTS.json').read_text(encoding='utf-8'))
    assert inp['messages']['access'] == 'NOT read or hashed at prepare stage', 'Prepare explicitly before run'
    assert inp['executed_script']['sha256'] == digest(Path(__file__).read_bytes())
    assert inp['pre_eye_fixtures']['status'] == 'PASS before any messages.json read/hash'
    h, keys = inputs_and_keys(root)
    b, packet = read_messages(root)
    # Explicit packet shape inspected only after synthetic prepare succeeded.
    assert isinstance(packet, dict) and isinstance(packet.get('messages'), dict)
    messages = packet['messages']
    assert list(messages) == ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
    assert len(messages) == 9
    canonical = []
    for mid, m in messages.items():
        values = m['values']
        assert isinstance(values, list) and all(isinstance(x, int) and 0 <= x <= 82 for x in values)
        canonical.append((mid, values))
    inp['messages'] = pin(root / MESSAGE_REL, str(MESSAGE_REL).replace('\\', '/'))
    inp['messages']['access'] = 'Opened only after recorded exhaustive synthetic preparation; all-nine public values, no blinding/holdout.'
    records, key_counts, transcripts = [], [], []
    for k in keys:
        sigma = h['alphabet'](k['normalized'], 'numeric_mixed')
        inverse = h['invert'](sigma)
        sq = square(k['normalized'])
        counts = {'id': k['id'], 'literal': k['literal'], 'normalized': k['normalized'],
                  'rules': 1, 'messages': 9, 'all_valid_messages': 0, 'full_reencryptions': 0, 'body_reencryptions': 0,
                  'full_plain_slots': 0, 'body_slots': 0, 'unknown_full_slots': 0, 'unknown_body_slots': 0,
                  'unsupported_d0': 0, 'identity_singletons': 0,
                  'derived_key_sha256': digest(json.dumps({'sigma': sigma, 'square': sq}, ensure_ascii=False, separators=(',', ':')).encode('utf-8'))}
        transcripts.extend([f"KEY {k['id']}: {k['literal']} / {k['normalized']}", f"SQUARE: {json.dumps(sq,ensure_ascii=False)}", f"SIGMA: {json.dumps(sigma)}"])
        for mid, cipher in canonical:
            d = decode(cipher, sigma, inverse)
            plain = d['plain_indices']
            unknown = sum(x is None for x in plain)
            body_unknown = sum(x is None for x in plain[15:])
            numeric = wire_diagnostics(cipher[0], d['distances'], sigma, inverse) == cipher[1:]
            full = unknown == 0 and encode(cipher[0], plain, sigma, inverse) == cipher
            body = body_unknown == 0 and body_encode(cipher[:16], plain, sigma, inverse) == cipher[16:]
            assert numeric and full and body, 'Actual exact plaintext/wire re-encryption must pass'
            assert len(plain) == len(cipher) - 1 and len(plain[15:]) == len(cipher[16:])
            rec = {'case_id': k['id'] + ':' + str(mid), 'key_id': k['id'], 'message_id': mid,
                   'cipher_symbols': len(cipher), 'plain_slots': len(plain), 'header_slots': min(15,len(plain)), 'body_slots': len(plain[15:]),
                   'seed_cipher_c0': cipher[0], 'body_seed_c15': cipher[15], 'carried_plain_p14_index': plain[14],
                   'unsupported_d0': d['distances'].count(0), 'unknown_full_slots': unknown, 'unknown_body_slots': body_unknown,
                   'odd_final_identity_singleton': len(plain) % 2 == 1,
                   'numeric_wire_reencrypt_exact': numeric, 'literal_full_reencrypt_exact': full, 'literal_carried_body_reencrypt_exact': body,
                   'full_plaintext': text(plain,sq), 'header_plaintext': text(plain[:15],sq), 'body_plaintext': text(plain[15:],sq)}
            records.append(rec)
            transcripts.extend([f"MESSAGE {mid}; full={len(plain)} header15 body={len(plain[15:])}; UNKNOWN={unknown}; full/body exact={full}/{body}",
                                'FULL: ' + json.dumps(rec['full_plaintext'], ensure_ascii=False),
                                'HEADER15: ' + json.dumps(rec['header_plaintext'], ensure_ascii=False),
                                'BODY16: ' + json.dumps(rec['body_plaintext'], ensure_ascii=False), ''])
            counts['all_valid_messages'] += unknown == 0
            counts['full_reencryptions'] += full
            counts['body_reencryptions'] += body
            counts['full_plain_slots'] += len(plain)
            counts['body_slots'] += len(plain[15:])
            counts['unknown_full_slots'] += unknown
            counts['unknown_body_slots'] += body_unknown
            counts['unsupported_d0'] += rec['unsupported_d0']
            counts['identity_singletons'] += rec['odd_final_identity_singleton']
        key_counts.append(counts)
    assert len({k['derived_key_sha256'] for k in key_counts}) == 8
    write_json(out / 'generated' / 'CASE_DETAILS.json', records)
    write_text(out / 'generated' / 'FULL_TRANSCRIPTS.txt', '\n'.join(transcripts) + '\n')
    totals = {x: sum(k[x] for k in key_counts) for x in ['rules','messages','all_valid_messages','full_reencryptions','body_reencryptions','full_plain_slots','body_slots','unknown_full_slots','unknown_body_slots','unsupported_d0','identity_singletons']}
    result = {'date': '2026-10-10', 'tier': 1, 'status': 'UNCLEAR: computed, all72 full transcripts awaiting human-style manual inspection',
              'hypothesis': 'One lore word derives filler-free2x41 rectangular pair substitution and numeric_mixed83 no-repeat channel.',
              'expected': 'Substantive coherent Finnish/English with exact full/carried-body re-encryption.',
              'scope': 'Exactly8 original starter words;1 fixed forward rule/key; observed c0 seed; pair phase starts c1; body display after15 decoded header slots; odd final singleton identity.',
              'candidate_keys': 8, 'distinct_derived_keys': 8, 'executed_family_literal_pairs': 8, 'framed_rules': 8,
              'totals': totals, 'keys': key_counts, 'pre_eye_fixtures': inp['pre_eye_fixtures'],
              'manual_inspection': {'complete': False, 'full_outputs_read': 0, 'keys_read': 0, 'coherent_passages': None,
                                    'criterion': 'All72 full outputs including decoded header are read. Chance fragments/punctuation/all-valid text are insufficient.'},
              'limits': inp['limits'], 'generated_manifest': manifest(out), 'regeneration': regeneration()}
    inp['generated_manifest'] = result['generated_manifest']
    write_json(out / 'INPUTS.json', inp)
    write_json(out / 'RESULT.json', result)
    write_text(out / 'KEY_TRIAL_ROWS.md', rows(result))
    print(json.dumps({'stage': 'COMPUTED', 'keys': 8, 'distinct_derived_keys': 8, 'totals': totals}, ensure_ascii=True))


def assess(out):
    result = json.loads((out / 'RESULT.json').read_text(encoding='utf-8'))
    for item in result['generated_manifest']:
        b = (out / item['relative']).read_bytes()
        assert digest(b) == item['sha256'] and len(b) == item['bytes']
    assert result['totals']['messages'] == 72 and result['distinct_derived_keys'] == 8
    result['status'] = 'NOTHING in all72 full outputs: no substantive coherent Finnish/English'
    result['manual_inspection'] = {'complete': True, 'full_outputs_read': 72, 'keys_read': 8, 'coherent_passages': 0,
                                  'all_case_ids_read': [k['id'] + ':*all9' for k in result['keys']],
                                  'method': 'Assistant read every full/header/body transcript from the pinned artifact; no scores, filtering, ranking, p-values or word fitting.',
                                  'assessment': 'Random-looking mixed case, digits and punctuation; no sustained coherent Finnish/English. Isolated fragments/validity are not signals.',
                                  'criterion': 'Substantive coherent passage under a shared fixed rule plus exact re-encryption.'}
    write_json(out / 'RESULT.json', result)
    write_text(out / 'KEY_TRIAL_ROWS.md', rows(result))
    print(json.dumps({'stage': 'MANUAL_ASSESSMENT_RECORDED', 'status': result['status'], 'read': 72, 'keys': 8}, ensure_ascii=True))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root-inputs', type=Path, default=ROOT_DEFAULT)
    p.add_argument('--out', type=Path)
    m = p.add_mutually_exclusive_group(required=True)
    m.add_argument('--prepare', action='store_true')
    m.add_argument('--run', action='store_true')
    m.add_argument('--record-no-coherent', action='store_true', help='Only after explicitly reading all72 full outputs')
    a = p.parse_args()
    out = a.out or Path(__file__).resolve().parents[1] / RESULT_REL
    if a.prepare: prepare(a.root_inputs, out)
    elif a.run: run(a.root_inputs, out)
    else: assess(out)


if __name__ == '__main__':
    main()
